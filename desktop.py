"""First run, preferences and non-blocking release check."""
import time
from PySide6.QtWidgets import QTextEdit
import base64
from datetime import datetime
from PySide6.QtCore import Qt, QThread, Signal, QUrl
from PySide6.QtGui import QTextCharFormat, QDesktopServices, QTextImageFormat, QTextCursor, QTextBlockFormat
from PySide6.QtWidgets import (QDialog, QLabel, QPushButton, QComboBox, QVBoxLayout,
    QHBoxLayout, QCheckBox, QMessageBox, QPlainTextEdit, QFileDialog, QSpinBox)
from localization import tr, LANGUAGES
import updates
import pictures

STYLE = """
QPushButton, QToolButton, QComboBox, QLineEdit { padding: 5px 8px; }
QPushButton, QToolButton { border: 1px solid palette(mid); border-radius: 6px; }
QPushButton:hover, QToolButton:hover { background: palette(midlight); }
QPushButton#primary { background: #355994; color: white; border: 1px solid #355994; padding: 7px 16px; }
QPushButton:focus, QComboBox:focus, QLineEdit:focus { border: 2px solid #508dd5; }
QLabel#heading { font-size: 21px; font-weight: bold; }
QTabWidget::pane { border: 0; }
QTabBar::tab { padding: 8px 14px; }
QTabBar::tab:selected { border-bottom: 3px solid #508dd5; }
"""


class Editor(QTextEdit):
    """Only allow images from the validated insertion and project paths."""
    def insertFromMimeData(self, source):
        if source.hasHtml():
            from engine import render
            try:
                soup, _ = render(source.html(), rich=True)
                for image in soup.find_all("img"):
                    image.decompose()
                self.insertHtml(str(soup))
                return
            except ValueError:
                pass
        self.insertPlainText(source.text())


def panel(window, title):
    dialog = QDialog(window)
    dialog.setWindowTitle(title)
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(28, 26, 28, 26)
    layout.setSpacing(16)
    dialog.setMinimumWidth(440)
    return dialog, layout


def button(layout, text, slot, primary=False):
    item = QPushButton(text)
    if primary:
        item.setObjectName("primary")
    item.clicked.connect(slot)
    layout.addWidget(item)
    return item


class Welcome(QDialog):
    def __init__(self, window, manual=False):
        super().__init__(window)
        self.store = window.store
        self.manual = manual
        self.step = 0 if manual else max(0, min(3, self.store.value("wizard/page", 0, type=int)))
        lang = window.ui_language if manual else self.store.value("wizard/lang", window.ui_language)
        self.setWindowTitle("JWPUB Studio")
        self.setMinimumSize(500, 360)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 32, 36, 30)
        layout.setSpacing(18)
        logo = QLabel()
        logo.setPixmap(window.windowIcon().pixmap(68, 68))
        layout.addWidget(logo)
        self.heading = QLabel()
        self.heading.setObjectName("heading")
        self.heading.setWordWrap(True)
        layout.addWidget(self.heading)
        self.copy = QLabel()
        self.copy.setWordWrap(True)
        layout.addWidget(self.copy)
        self.combo = QComboBox()
        for code, name in LANGUAGES.items():
            self.combo.addItem(name, code)
        self.combo.setCurrentIndex(self.combo.findData(lang if lang in LANGUAGES else window.ui_language))
        self.combo.currentIndexChanged.connect(self.draw)
        layout.addWidget(self.combo)
        layout.addStretch()
        row = QHBoxLayout()
        layout.addLayout(row)
        self.back = button(row, "", lambda: self.move(-1))
        self.progress = QLabel()
        row.addWidget(self.progress, 1, Qt.AlignmentFlag.AlignCenter)
        self.next = button(row, "", lambda: self.move(1), True)
        self.next.setDefault(True)
        self.draw()

    def draw(self):
        lang = self.combo.currentData()
        t = lambda key: tr(lang, key)
        self.heading.setText(t(["Velkommen", "Brugerfladesprog:", "Visuel editor", "Klar til brug"][self.step]))
        self.copy.setText([t("Introduktion"), t("Brugerfladesprog ændrer kun menuer og dialoger, ikke projektet."),
            "✎   " + t("Visuel editor") + "\n\n◉   " + t("Tekstfarve") + "\n\n↗   " + t("Eksportér JWPUB"),
            t("Mit foredrag") + "   ·   " + t("Gem projekt") + "   ·   " + t("Eksportér JWPUB")][self.step])
        self.combo.setVisible(self.step == 1)
        self.back.setEnabled(self.step > 0)
        self.back.setText(t("Tilbage"))
        self.next.setText(t("Kom i gang" if self.step == 3 else "Næste"))
        self.progress.setText(f"{self.step+1} / 4")
        if not self.manual:
            self.store.setValue("wizard/page", self.step)
            self.store.setValue("wizard/lang", lang)
            self.store.sync()

    def move(self, delta):
        if self.step == 3 and delta == 1:
            lang = self.combo.currentData()
            updates.finish(self.store, lang)
            self.parent().interface.setCurrentIndex(self.parent().interface.findData(lang))
            self.accept()
        else:
            self.step += delta
            self.draw()


class Check(QThread):
    result = Signal(object)

    def run(self):
        self.result.emit(updates.check())


def preferences(window):
    t, store = window.t, window.store
    dialog, layout = panel(window, t("Indstillinger"))
    combo = QComboBox()
    for code, name in LANGUAGES.items():
        combo.addItem(name, code)
    combo.setCurrentIndex(combo.findData(window.ui_language))
    layout.addWidget(QLabel(t("Brugerfladesprog:")))
    layout.addWidget(combo)
    combo.activated.connect(lambda i: (window.interface.setCurrentIndex(i), dialog.accept()))
    button(layout, t("Velkommen"), lambda: (dialog.accept(), Welcome(window, True).exec()))
    last = store.value("checked", 0, type=int)
    stamp = datetime.fromtimestamp(last).strftime("%Y-%m-%d %H:%M") if last else "—"
    layout.addWidget(QLabel(f"JWPUB Studio v{updates.VERSION}   ·   " + t("Sidste kontrol") + " " + stamp))
    auto = QCheckBox(t("Søg automatisk"))
    auto.setChecked(store.value("automatic", True, type=bool))
    auto.toggled.connect(lambda value: store.setValue("automatic", value))
    layout.addWidget(auto)
    button(layout, t("Søg nu"), lambda: (dialog.accept(), start_check(window, True)), True)
    dialog.exec()


def start_check(window, manual=False):
    if getattr(window, "checker", None) and window.checker.isRunning():
        window.manual |= manual
        return
    if not manual and not updates.due(window.store):
        return
    window.manual = manual
    window.store.setValue("checked", int(time.time()))
    window.checker = Check(window)
    window.checker.result.connect(window.release_result, Qt.ConnectionType.QueuedConnection)
    window.checker.start()


def release_dialog(window, data):
    t = window.t
    tag = data["tag_name"]
    dialog, layout = panel(window, t("Ny version"))
    layout.addWidget(QLabel(f"JWPUB Studio  v{updates.VERSION}  →  {tag}"))
    notes = QPlainTextEdit()
    notes.setReadOnly(True)
    notes.setPlainText(data.get("body") or "")
    layout.addWidget(notes)
    button(layout, t("Download"), lambda: (QDesktopServices.openUrl(QUrl(updates.installer(data))), dialog.accept()), True)
    button(layout, t("Senere"), dialog.reject)
    button(layout, t("Spring over"), lambda: (window.store.setValue("skipped", tag), dialog.reject()))
    return dialog


def show_result(window, data):
    if updates.available(data, window.store.value("skipped"), window.manual):
        release_dialog(window, data).exec()
    elif window.manual:
        QMessageBox.information(window, "JWPUB Studio", window.t("Opdateret" if data else "Ingen forbindelse"))


def picture(window):
    t = window.t
    window.tabs.setCurrentIndex(0)
    cursor = window.editor.textCursor()
    fmt = cursor.charFormat()
    editing = fmt.isImageFormat() and not cursor.hasSelection()
    try:
        if editing:
            image = fmt.toImageFormat()
            src = image.name()
            if not src.startswith("data:image/"):
                return
            raw = base64.b64decode(src.split(",", 1)[1], validate=True)
        else:
            name, _ = QFileDialog.getOpenFileName(window, t("Billede"), "", "PNG / JPEG (*.png *.jpg *.jpeg)")
            if not name:
                return
            with open(name, "rb") as stream:
                raw = stream.read(pictures.LIMIT + 1)
            src = pictures.uri(raw)
            image = QTextImageFormat()
            image.setName(src)
        _, w, h = pictures.inspect_image(raw)
        dialog, layout = panel(window, t("Billede"))
        width = QSpinBox()
        width.setRange(1, max(1, min(1200, w * 1600 // h)))
        width.setSuffix(" px")
        width.setValue(int(image.width()) if editing else min(w, 560))
        layout.addWidget(width)
        align = QComboBox()
        options = [Qt.AlignmentFlag.AlignLeft, Qt.AlignmentFlag.AlignHCenter, Qt.AlignmentFlag.AlignRight]
        align.addItems([t("Venstre"), t("Centreret"), t("Højre")])
        align.setCurrentIndex(next((i for i, a in enumerate(options) if cursor.blockFormat().alignment() & a), 1) if editing else 1)
        layout.addWidget(align)
        button(layout, t("OK"), dialog.accept, True)
        if not dialog.exec():
            return
        image.setWidth(width.value())
        image.setHeight(max(1, round(width.value() * h / w)))
        block = QTextBlockFormat()
        block.setAlignment(options[align.currentIndex()])
        cursor.beginEditBlock()
        if editing:
            if cursor.positionInBlock() > 0:
                cursor.movePosition(QTextCursor.MoveOperation.PreviousCharacter)
            cursor.movePosition(QTextCursor.MoveOperation.NextCharacter, QTextCursor.MoveMode.KeepAnchor)
            cursor.setCharFormat(image)
            cursor.mergeBlockFormat(block)
            cursor.clearSelection()
        else:
            cursor.clearSelection()
            cursor.insertBlock(block)
            cursor.insertImage(image)
            cursor.insertBlock(QTextBlockFormat(), QTextCharFormat())
        cursor.endEditBlock()
        window.editor.setTextCursor(cursor)
        try:
            from engine import render
            render(window.editor.toHtml(), rich=True)
        except ValueError:
            window.editor.undo()
            raise
    except (ValueError, OSError, IndexError):
        QMessageBox.warning(window, t("Billede"), t("Billedfejl"))
