import io
import os
import json
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QFileDialog
from PIL import Image
from app import Studio
from desktop import Welcome, picture, release_dialog
from PySide6.QtWidgets import QDialog, QPlainTextEdit, QSpinBox, QComboBox
from PySide6.QtGui import QTextCursor
from engine import export, render
from catalog import LANGUAGES, MESSAGES
from localization import EN
from jwpub_toolkit.crypto import decrypt
from pictures import uri
import updates


class Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.settings = lambda: QSettings(str(self.root/"prefs.ini"), QSettings.Format.IniFormat)
        self.store = self.settings()

    def test_upgrade(self):
        for old in (False, True):
            self.store.clear()
            if old:
                self.store.setValue("interfaceLanguage","da")
                self.store.setValue("color","#2878c8")
                self.store.setValue("onboarding_completed_version","0.1.0")
            w = Studio(self.store)
            self.assertTrue(updates.needs_intro(w.store))
            wizard = Welcome(w)
            if old:
                self.assertEqual(wizard.combo.currentData(),"da")
            wizard.move(1)
            wizard.combo.setCurrentIndex(wizard.combo.findData("es"))
            wizard.reject()
            wizard = Welcome(w)
            self.assertEqual((wizard.step,wizard.combo.currentData()),(1,"es"))
            for _ in range(3):
                wizard.move(1)
            self.assertFalse(updates.needs_intro(self.settings()))
            with patch.object(updates,"VERSION","0.1.2"):
                self.assertFalse(updates.needs_intro(self.settings()))
            if old:
                self.assertEqual(self.settings().value("color"),"#2878c8")
            self.assertEqual(self.settings().value("interfaceLanguage"),"es")
            w.close()

    def test_image_controls_and_plain_notes(self):
        w = Studio(self.store)
        self.addCleanup(w.close)
        path = self.root / "source.png"
        Image.new("RGB", (200,100), "navy").save(path)
        w.editor.setPlainText("BeforeAfter")
        cursor = w.editor.textCursor()
        cursor.setPosition(6)
        w.editor.setTextCursor(cursor)
        with patch.object(QFileDialog, "getOpenFileName", return_value=(str(path),"")), \
                patch.object(QDialog, "exec", return_value=QDialog.DialogCode.Accepted):
            picture(w)
        path.unlink()
        self.assertEqual(w.editor.toPlainText(), "Before\n\ufffc\nAfter")
        cursor = w.editor.textCursor()
        cursor.setPosition(8)
        w.editor.setTextCursor(cursor)

        def resize(dialog):
            dialog.findChild(QSpinBox).setValue(80)
            dialog.findChild(QComboBox).setCurrentIndex(2)
            return QDialog.DialogCode.Accepted

        with patch.object(QDialog,"exec",new=resize):
            picture(w)
        soup, _ = render(w.editor.toHtml(),True)
        self.assertEqual((soup.img["width"],soup.img["height"]),("80","40"))
        self.assertEqual(soup.img.parent.get("align"),"right")
        self.assertEqual(len(soup.find_all("img")),1)
        notes = '<a href="file:///example">example</a>'
        dlg = release_dialog(w,dict(tag_name="v0.1.2",body=notes))
        self.assertEqual(dlg.findChild(QPlainTextEdit).toPlainText(),notes)

    def test_media(self):
        w = Studio(self.store)
        self.addCleanup(w.close)
        failure = patch.object(w,"message",side_effect=AssertionError("unexpected file dialog"))
        failure.start()
        self.addCleanup(failure.stop)
        for language in LANGUAGES:
            self.assertFalse(EN.keys() - MESSAGES[language].keys())
            before = w.language.currentData(), w.editor.toHtml()
            w.interface.setCurrentIndex(w.interface.findData(language))
            self.assertEqual(before,(w.language.currentData(),w.editor.toHtml()))
        images = []
        for kind in ("PNG","JPEG"):
            buffer = io.BytesIO()
            Image.new("RGB",(40,20),"navy").save(buffer,kind)
            images.append(uri(buffer.getvalue()))
        with self.assertRaises(ValueError):
            uri(b"<svg/>")
        self.assertFalse(render('<img src="file:///private"/>',True)[0].find("img"))
        w.editor.setHtml(f'<p>John 14:28</p><p><img src="{images[0]}" width="32"/></p>'
                         f'<p style="color:#d32f2f">Middle</p><p><img src="{images[1]}"/></p><p>End</p>')
        path = str(self.root/"demo.jwstudio")
        with patch.object(QFileDialog,"getSaveFileName",return_value=(path,"")):
            w.save_project()
        w.editor.clear()
        with patch.object(QFileDialog,"getOpenFileName",return_value=(path,"")):
            w.open_file()
        self.assertEqual(w.editor.toHtml().count("data:image/"),2)
        for lang in (54,0):
            target = self.root/"test.jwpub"
            export(w.editor.toHtml(),"Demo",target,lang,True,True)
            with zipfile.ZipFile(target) as outer:
                pub = json.loads(outer.read("manifest.json"))["publication"]
                with zipfile.ZipFile(io.BytesIO(outer.read("contents"))) as inner:
                    db = self.root/"test.db"
                    db.write_bytes(inner.read(pub["fileName"]))
                    con = sqlite3.connect(db)
                    try:
                        rows = con.execute("SELECT FilePath, MimeType, DocumentId FROM Multimedia JOIN DocumentMultimedia USING(MultimediaId) ORDER BY MultimediaId").fetchall()
                        self.assertEqual([(m,d) for _,m,d in rows],[("image/png",0),("image/jpeg",0)])
                        for name,_,_ in rows:
                            self.assertTrue(inner.read(name))
                        blob = con.execute("SELECT Content FROM Document WHERE DocumentId=0").fetchone()[0]
                        html = decrypt(blob,lang,pub["symbol"],pub["year"])
                        self.assertLess(html.index(rows[0][0]),html.index("Middle"))
                        self.assertLess(html.index("Middle"),html.index(rows[1][0]))
                        self.assertIn("#d32f2f",html)
                        self.assertEqual(html.count("data:image/"),2)
                        for image, row in zip(images, rows):
                            self.assertIn('src="' + image + '"',html)
                            self.assertIn('data-resource="' + row[0] + '"',html)
                        self.assertNotIn("file://",html)
                    finally:
                        con.close()
