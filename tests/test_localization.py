import os
import unittest
import tempfile
import json
import io
import zipfile
import sqlite3
from pathlib import Path
from unittest.mock import patch
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication, QFileDialog
from PySide6.QtCore import QSettings, QLocale
from PySide6.QtGui import QColor
from app import Studio, ReferenceDialog
from localization import interface_language, tr, error_text
from jwpub_toolkit.crypto import decrypt

class LocalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.store=QSettings(str(self.root/"settings.ini"),QSettings.Format.IniFormat)
    def tearDown(self):
        self.temp.cleanup()
    def test_default_and_persistence(self):
        self.assertEqual(interface_language(self.store,QLocale("da_DK")),"da")
        self.assertEqual(interface_language(self.store,QLocale("de_DE")),"en")
        self.store.setValue("interfaceLanguage","en")
        w=Studio(self.store)
        try:
            self.assertEqual(w.tabs.tabText(0),"Visual editor")
            w.interface.setCurrentIndex(w.interface.findData("da"))
            self.assertEqual(w.tabs.tabText(0),"Visuel editor")
            self.assertEqual(w.color_button.text(),"Tekstfarve")
            self.assertIsNotNone(getattr(self.app,"_studio_qt_translator",None))
        finally:
            w.close()
        fresh=QSettings(str(self.root/"settings.ini"),QSettings.Format.IniFormat)
        w=Studio(fresh)
        try:
            self.assertEqual(w.ui_language,"da")
            self.assertEqual(w.tabs.tabText(0),"Visuel editor")
        finally:
            w.close()
    def cross_language(self,ui,pub,book,quick_title):
        self.store.setValue("interfaceLanguage",ui)
        self.store.sync()
        source=self.root/"source.jwstudio"
        saved=self.root/"saved.jwstudio"
        target=self.root/"export.jwpub"
        label=f"{book} 14:28"
        original_title="Fictional test"
        original_html=f'<p><span style="color:#d32f2f">Example</span> <a href="jwpub://b/NWTR/43:14:28">{label}</a></p>'
        source.write_text(json.dumps({"title":original_title,"language":pub,"quick":True,"html":original_html,"markdown":"separate draft"}),encoding="utf-8")
        w=Studio(self.store)
        try:
            with patch.object(QFileDialog,"getOpenFileName",return_value=(str(source),"")),patch.object(w,"message") as msg:
                w.open_file()
                msg.assert_not_called()
            self.assertEqual(w.language.currentData(),pub)
            self.assertEqual(w.ui_language,ui)
            self.assertEqual(w.title.text(),original_title)
            self.assertIn(label,w.editor.toPlainText())
            self.assertIn("#d32f2f",w.editor.toHtml())
            dialog=ReferenceDialog(pub,parent=w,ui_language=ui)
            try:
                self.assertEqual(dialog.windowTitle(),tr(ui,"Indsæt bibelhenvisning"))
                dialog.book.setCurrentIndex(42)
                dialog.chapter.setValue(14)
                dialog.first.setValue(28)
                dialog.last.setValue(28)
                self.assertEqual(dialog.result_link(),("jwpub://b/NWTR/43:14:28",label))
            finally:
                dialog.close()
            before=(w.title.text(),w.editor.toHtml(),w.markdown.toPlainText(),w.language.currentData(),w.quick.isChecked())
            other="da" if ui=="en" else "en"
            w.interface.setCurrentIndex(w.interface.findData(other))
            self.assertEqual(before,(w.title.text(),w.editor.toHtml(),w.markdown.toPlainText(),w.language.currentData(),w.quick.isChecked()))
            w.interface.setCurrentIndex(w.interface.findData(ui))
            self.assertEqual(w.color_button.text(),tr(ui,"Tekstfarve"))
            with patch.object(QFileDialog,"getSaveFileName",return_value=(str(saved),"")),patch.object(w,"message") as msg:
                w.save_project()
                msg.assert_not_called()
            data=json.loads(saved.read_text(encoding="utf-8"))
            self.assertEqual(data["language"],pub)
            self.assertNotIn("interfaceLanguage",data)
            self.assertIn("#d32f2f",data["html"])
            with patch.object(QFileDialog,"getSaveFileName",return_value=(str(target),"")),patch.object(w,"message") as msg:
                w.export_file()
                self.assertEqual(msg.call_args.args[1],"Eksport gennemført")
            with zipfile.ZipFile(target) as outer:
                manifest=json.loads(outer.read("manifest.json"))["publication"]
                self.assertEqual(manifest["language"],pub)
                with zipfile.ZipFile(io.BytesIO(outer.read("contents"))) as inner:
                    db=self.root/"export.db"
                    db.write_bytes(inner.read(manifest["fileName"]))
            con=sqlite3.connect(db)
            try:
                self.assertEqual(con.execute("SELECT MepsLanguageIndex FROM Publication").fetchone()[0],pub)
                rows=con.execute("SELECT Title,Content FROM Document ORDER BY DocumentId").fetchall()
                self.assertEqual(rows[1][0],quick_title)
                html=decrypt(rows[0][1],pub,manifest["symbol"],manifest["year"])
                self.assertIn("#d32f2f",html)
                self.assertIn("jwpub://b/NWTR/43:14:28",html)
                self.assertIn(label,html)
            finally:
                con.close()
        finally:
            w.close()
    def test_danish_project_in_english_ui(self):
        self.cross_language("en",54,"Johannes","Bibelvers – hurtigt opslag")
    def test_english_project_in_danish_ui(self):
        self.cross_language("da",0,"John","Bible verses – quick access")
    def test_translated_errors(self):
        self.assertEqual(error_text("en",ValueError("Indtast både titel og manuskript."),"unused"),"Enter both a title and a manuscript.")
        self.assertIn("Technical details",error_text("en",OSError("test"),"Filen kunne ikke gemmes. Kontrollér placering og tilladelser."))
