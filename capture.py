"""Capture actual Studio widgets with disposable settings and fictional data."""
import base64
import io
import json
import tempfile
from pathlib import Path
from PIL import Image
from PySide6.QtCore import QSettings
from PySide6.QtGui import QIcon, QFont, QFontMetrics
from PySide6.QtWidgets import QApplication
from app import Studio
from desktop import Welcome, release_dialog
from engine import render

app = QApplication([])
if app.platformName() == "windows":
    app.setFont(QFont("Segoe UI", 10))
if not QFontMetrics(app.font()).inFont("A"):
    raise RuntimeError("Cannot capture without a usable UI font")
app.setWindowIcon(QIcon("assets/icon.png"))
folder = tempfile.TemporaryDirectory()
prefs = QSettings(folder.name + "/prefs.ini", QSettings.Format.IniFormat)
prefs.setValue("interfaceLanguage","en")
window = Studio(prefs)
project = json.loads(Path("examples/01.jwstudio").read_text(encoding="utf-8"))
window.title.setText(project["title"])
window.editor.setHtml(str(render(project["html"],True)[0]))
out = Path("captures")
out.mkdir(exist_ok=True)


def capture(name, widget):
    widget.show()
    app.processEvents()
    path = out / (name + ".png")
    if not widget.grab().save(str(path)):
        raise RuntimeError(name)
    with Image.open(path) as source:
        small = source.convert("RGB").quantize(128)
    small.save(path, optimize=True)
    # A portable review preview of the fictional fixture for text-only CI clients.
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    for start in range(0,len(payload),3000):
        print(f"STUDIO_PREVIEW {name} {start} {payload[start:start+3000]}")


capture("editor",window)
from engine import export
export(window.editor.toHtml(), project["title"], out / "Attention.jwpub", 0, True, True)
sample = base64.b64encode((out / "Attention.jwpub").read_bytes()).decode("ascii")
for start in range(0,len(sample),3000):
    print(f"STUDIO_SAMPLE {start} {sample[start:start+3000]}")
guide = Welcome(window)
capture("welcome",guide)
guide.move(1)
guide.combo.setCurrentIndex(guide.combo.findData("es"))
capture("language",guide)
guide.close()
preview = release_dialog(window,dict(tag_name="v0.1.2",body="Example only · Fictional release notes\n\n• Improved keyboard navigation.\n• Updated translations."))
capture("update-example",preview)
