import sys
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QPlainTextEdit, QTextBrowser, QLineEdit, QLabel, QPushButton, QComboBox,
    QCheckBox, QFileDialog, QMessageBox)
from engine import TEMPLATE, GUIDE, render, export

class Studio(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JWPUB Studio — Development preview")
        self.resize(1100, 720)
        self.setMinimumSize(680, 440)
        root = QWidget()
        layout = QVBoxLayout(root)
        row = QHBoxLayout()
        for label, fn in [("Åbn tekstfil", self.open_text), ("Gem tekst", self.save_text),
                          ("Formateringsguide", self.guide), ("Eksportér JWPUB", self.export_file)]:
            b = QPushButton(label)
            b.clicked.connect(fn)
            row.addWidget(b)
        layout.addLayout(row)
        meta = QHBoxLayout()
        meta.addWidget(QLabel("Bogtitel:"))
        self.title = QLineEdit("Mit foredrag")
        meta.addWidget(self.title, 1)
        self.language = QComboBox()
        self.language.addItem("Dansk", 54)
        self.language.addItem("English", 0)
        meta.addWidget(self.language)
        self.quick = QCheckBox("Bibelvers-menu")
        self.quick.setChecked(True)
        meta.addWidget(self.quick)
        layout.addLayout(meta)
        split = QSplitter(Qt.Orientation.Horizontal)
        self.editor = QPlainTextEdit(TEMPLATE)
        self.editor.setPlaceholderText("Skriv Markdown her...")
        self.preview = QTextBrowser()
        self.preview.setOpenLinks(False)
        for label, widget in [("MANUSKRIPT", self.editor), ("FORHÅNDSVISNING", self.preview)]:
            pane = QWidget()
            col = QVBoxLayout(pane)
            col.addWidget(QLabel(label))
            col.addWidget(widget)
            split.addWidget(pane)
        split.setSizes([550,550])
        layout.addWidget(split, 1)
        self.status = QLabel()
        layout.addWidget(self.status)
        warning = QLabel("Uofficielt værktøj. JWPUB-eksport er eksperimentel og kan afvises af JW Library.")
        warning.setWordWrap(True)
        layout.addWidget(warning)
        self.setCentralWidget(root)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(180)
        self.timer.timeout.connect(self.refresh)
        self.editor.textChanged.connect(lambda: self.timer.start())
        self.refresh()

    def refresh(self):
        soup, refs = render(self.editor.toPlainText())
        self.preview.setHtml(str(soup))
        self.status.setText(f"{len(refs)} unikke bibelhenvisninger fundet · forhåndsvisning er vejledende")

    def open_text(self):
        name, _ = QFileDialog.getOpenFileName(self, "Åbn manuskript", "", "Tekst (*.txt *.md);;Alle filer (*)")
        if not name:
            return
        try:
            text = Path(name).read_text(encoding="utf-8-sig")
            self.editor.setPlainText(text)
            first = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), None)
            self.title.setText(first or Path(name).stem)
        except Exception as exc:
            QMessageBox.critical(self, "Kunne ikke åbne", str(exc))

    def save_text(self):
        name, _ = QFileDialog.getSaveFileName(self, "Gem manuskript", "manuskript.md", "Markdown (*.md);;Tekst (*.txt)")
        if name:
            try:
                Path(name).write_text(self.editor.toPlainText(), encoding="utf-8")
            except Exception as exc:
                QMessageBox.critical(self, "Kunne ikke gemme", str(exc))

    def guide(self):
        box = QMessageBox(self)
        box.setWindowTitle("Formateringsguide")
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(GUIDE)
        box.exec()

    def export_file(self):
        name, _ = QFileDialog.getSaveFileName(self, "Gem JWPUB", "Foredrag.jwpub", "JWPUB (*.jwpub)")
        if not name:
            return
        if not name.lower().endswith(".jwpub"):
            name += ".jwpub"
        try:
            export(self.editor.toPlainText(), self.title.text(), name,
                   self.language.currentData(), self.quick.isChecked())
            QMessageBox.information(self, "Eksport gennemført",
                "Filen er oprettet og har bestået de interne kontroller. Import i JW Library er ikke garanteret.")
        except Exception as exc:
            QMessageBox.critical(self, "Eksport mislykkedes", str(exc))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("JWPUB Studio")
    window = Studio()
    window.show()
    sys.exit(app.exec())
