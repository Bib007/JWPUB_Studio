import io
import json
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path
from engine import render, make_documents, export
from jwpub_toolkit.crypto import decrypt

class ExportTests(unittest.TestCase):
    def test_links(self):
        soup, refs = render("**Johannes 14:28** og 1. Johannes 4:8. Matthæus 4:10-11.")
        self.assertIn("jwpub://b/NWTR/43:14:28", refs)
        self.assertIn("jwpub://b/NWTR/62:4:8", refs)
        self.assertIn("jwpub://b/NWTR/40:4:10-40:4:11", refs)
        self.assertIsNotNone(soup.find("strong").find("a"))
    def test_escape_and_dedup(self):
        soup, refs = render("<script>alert(1)</script>\n\nJohannes 14:28. Johannes 14:28")
        self.assertIsNone(soup.find("script"))
        self.assertEqual(len(refs), 1)
    def test_validation_and_rich(self):
        from engine import valid_ref, bible_href
        self.assertTrue(valid_ref(43,14,28,28))
        self.assertFalse(valid_ref(43,14,99,99))
        self.assertFalse(valid_ref(43,99,1,1))
        soup, refs = render('<html><body><p><span style="font-size: 24pt; color:red">Titel</span> <a href="jwpub://b/NWTR/43:14:28">Læs</a> Johannes 14:99</p></body></html>', rich=True)
        self.assertEqual(list(refs), [bible_href(43,14,28,28)])
        self.assertIn('font-size: 24pt', str(soup))
        self.assertNotIn('color:red', str(soup))
    def test_text_color(self):
        soup, refs = render('<p><span style="color:#D32F2F; font-weight:700">Læs Johannes 14:28</span><span style="color:url(evil)">x</span></p>', rich=True)
        self.assertIn("color: #d32f2f", str(soup))
        self.assertIn("font-weight: 700", str(soup))
        self.assertNotIn("url(evil)", str(soup))
        self.assertIn("jwpub://b/NWTR/43:14:28", refs)
        with tempfile.TemporaryDirectory() as directory:
            path=export(str(soup), "Farvetest", Path(directory)/"color.jwpub", rich=True)
            with zipfile.ZipFile(path) as outer:
                pub=json.loads(outer.read("manifest.json"))["publication"]
                with zipfile.ZipFile(io.BytesIO(outer.read("contents"))) as inner:
                    db=Path(directory)/"color.db"
                    db.write_bytes(inner.read(pub["fileName"]))
            con=sqlite3.connect(db)
            try:
                blob=con.execute("SELECT Content FROM Document ORDER BY DocumentId LIMIT 1").fetchone()[0]
                self.assertIn("color: #d32f2f", decrypt(blob,54,pub["symbol"],pub["year"]))
            finally:
                con.close()
    def test_export(self):
        with tempfile.TemporaryDirectory() as directory:
            path = export("# Eksempel\n\n**Læs Johannes 14:28**", "Eksempel", Path(directory)/"test.jwpub")
            with zipfile.ZipFile(path) as outer:
                self.assertIsNone(outer.testzip())
                manifest = json.loads(outer.read("manifest.json"))
                with zipfile.ZipFile(io.BytesIO(outer.read("contents"))) as inner:
                    db = Path(directory)/"test.db"
                    db.write_bytes(inner.read(manifest["publication"]["fileName"]))
            pub = manifest["publication"]
            self.assertEqual(pub["language"], 54)
            con = sqlite3.connect(db)
            try:
                self.assertEqual(con.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                rows = con.execute("SELECT Title,Content FROM Document ORDER BY DocumentId").fetchall()
                self.assertEqual(len(rows), 2)
                for _, blob in rows:
                    self.assertIn("jwpub://b/NWTR/43:14:28", decrypt(blob,54,pub["symbol"],pub["year"]))
            finally:
                con.close()

if __name__ == "__main__":
    unittest.main()
