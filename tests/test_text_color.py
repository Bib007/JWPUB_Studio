import os
import unittest
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QColor,QTextCursor,QFont
from app import Studio
from engine import render

class TextColorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def test_selection_color_and_reset(self):
        window=Studio()
        try:
            window.editor.setHtml("<p><b>Markeret</b> normal</p>")
            cursor=window.editor.textCursor()
            cursor.setPosition(0)
            cursor.setPosition(8,QTextCursor.MoveMode.KeepAnchor)
            window.editor.setTextCursor(cursor)
            window.apply_text_color(QColor("#d32f2f"))
            soup,_=render(window.editor.toHtml(),rich=True)
            self.assertIn("#d32f2f",str(soup))
            window.reset_text_color()
            soup,_=render(window.editor.toHtml(),rich=True)
            self.assertNotIn("#d32f2f",str(soup))
            cursor=window.editor.textCursor()
            cursor.setPosition(1)
            self.assertGreaterEqual(cursor.charFormat().fontWeight(),QFont.Weight.Bold)
        finally:
            window.close()
    def test_typing_color(self):
        window=Studio()
        try:
            window.editor.clear()
            window.apply_text_color(QColor("#2878c8"))
            window.editor.insertPlainText("Blå")
            self.assertIn("#2878c8",str(render(window.editor.toHtml(),rich=True)[0]))
        finally:
            window.close()

if __name__=="__main__":
    unittest.main()
