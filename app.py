import sys
import json
import html
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QTextCharFormat, QTextListFormat, QKeySequence, QIcon, QColor, QTextCursor, QPixmap
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,
    QTextEdit,QPlainTextEdit,QTextBrowser,QLineEdit,QLabel,QPushButton,QComboBox,
    QCheckBox,QFileDialog,QMessageBox,QTabWidget,QFontComboBox,QSpinBox,QDialog,
    QDialogButtonBox,QFormLayout,QCompleter,QColorDialog,QToolButton,QMenu)
from engine import TEMPLATE, GUIDE, DA, EN, render, export, chapter_count, verse_count, bible_href

class ReferenceDialog(QDialog):
    def __init__(self, language, selection="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Indsæt bibelhenvisning")
        form = QFormLayout(self)
        self.book = QComboBox()
        self.book.setEditable(True)
        self.book.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        for i,name in enumerate(DA if language == 54 else EN,1):
            self.book.addItem(name,i)
        self.book.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.book.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.chapter, self.first, self.last = (QSpinBox() for _ in range(3))
        self.label = QLineEdit(selection)
        self.example = QLabel()
        form.addRow("Bibelbog (søg):", self.book)
        form.addRow("Kapitel:", self.chapter)
        form.addRow("Fra vers:", self.first)
        form.addRow("Til vers:", self.last)
        form.addRow("Linktekst (valgfri):", self.label)
        form.addRow(self.example)
        hint=QLabel("Kontrolleret mod almindelig versnummerering; enkelte oversættelser kan afvige.")
        hint.setWordWrap(True)
        form.addRow(hint)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        form.addRow(self.buttons)
        self.book.currentTextChanged.connect(self.update_chapters)
        self.chapter.valueChanged.connect(self.update_verses)
        self.first.valueChanged.connect(self.update_end)
        self.last.valueChanged.connect(self.refresh)
        self.book.setCurrentIndex(42)
        self.update_chapters()
    def book_id(self):
        names = [self.book.itemText(i).casefold() for i in range(self.book.count())]
        name = self.book.currentText().strip().casefold()
        return names.index(name)+1 if name in names else None
    def update_chapters(self):
        b=self.book_id()
        if b:
            self.chapter.setRange(1,chapter_count(b))
        self.update_verses()
    def update_verses(self):
        b=self.book_id()
        if b:
            self.first.setRange(1,verse_count(b,self.chapter.value()))
        self.update_end()
    def update_end(self):
        b=self.book_id()
        if b:
            self.last.setRange(self.first.value(),verse_count(b,self.chapter.value()))
        self.refresh()
    def refresh(self):
        b=self.book_id()
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(bool(b))
        self.example.setText(self.reference_text() if b else "Vælg en bibelbog fra listen")
    def reference_text(self):
        b=self.book_id()
        name=self.book.itemText(b-1) if b else ""
        c,v,e=self.chapter.value(),self.first.value(),self.last.value()
        return f"{name} {c}:{v}" + (f"-{e}" if e!=v else "")
    def result_link(self):
        return bible_href(self.book_id(),self.chapter.value(),self.first.value(),self.last.value()), self.label.text().strip() or self.reference_text()

class Studio(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JWPUB Studio — Visual editor")
        self.resize(1100,760)
        root=QWidget()
        layout=QVBoxLayout(root)
        filebar=QHBoxLayout()
        for label, fn in [("Åbn",self.open_file),("Gem projekt",self.save_project),("Formateringsguide",self.guide),("Eksportér JWPUB",self.export_file)]:
            b=QPushButton(label); b.clicked.connect(fn); filebar.addWidget(b)
        layout.addLayout(filebar)
        meta=QHBoxLayout()
        self.title=QLineEdit("Mit foredrag")
        self.language=QComboBox()
        self.language.addItem("Dansk",54); self.language.addItem("English",0)
        self.quick=QCheckBox("Bibelvers-menu"); self.quick.setChecked(True)
        meta.addWidget(QLabel("Bogtitel:")); meta.addWidget(self.title,1)
        meta.addWidget(QLabel("Publikationssprog:")); meta.addWidget(self.language); meta.addWidget(self.quick)
        layout.addLayout(meta)
        tools=QHBoxLayout()
        self.font=QFontComboBox()
        self.font.currentFontChanged.connect(lambda f:self.editor.setCurrentFont(f))
        self.size=QComboBox(); self.size.setEditable(True); self.size.addItems(["10","12","14","16","18","20","24","28","32","36","48"])
        self.size.setCurrentText("14")
        self.size.currentTextChanged.connect(self.font_size)
        self.style=QComboBox(); self.style.addItems(["Afsnit","Overskrift 1","Overskrift 2","Overskrift 3"])
        self.style.activated.connect(self.heading)
        tools.addWidget(self.style); tools.addWidget(self.font,1); tools.addWidget(self.size)
        self.editor=QTextEdit()
        self.editor.setAcceptRichText(True)
        for label, fn, shortcut in [
            ("B",lambda:self.editor.setFontWeight(QFont.Weight.Normal if self.editor.fontWeight()>=QFont.Weight.Bold else QFont.Weight.Bold),"Ctrl+B"),
            ("I",lambda:self.editor.setFontItalic(not self.editor.fontItalic()),"Ctrl+I"),
            ("U",lambda:self.editor.setFontUnderline(not self.editor.fontUnderline()),"Ctrl+U"),
            ("• Liste",lambda:self.list_style(QTextListFormat.Style.ListDisc),None),
            ("1. Liste",lambda:self.list_style(QTextListFormat.Style.ListDecimal),None),
            ("Bibelhenvisning…",self.reference,None)]:
            b=QPushButton(label); b.clicked.connect(fn)
            if shortcut: b.setShortcut(QKeySequence(shortcut))
            tools.addWidget(b)
        self.color_button=QToolButton()
        self.color_button.setText("Tekstfarve")
        self.color_button.setToolTip("Skift farve på markeret tekst eller næste tekst du skriver")
        self.color_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        color_menu=QMenu(self.color_button)
        color_menu.addAction("Automatisk (tema)", self.reset_text_color)
        color_menu.addSeparator()
        for name, value in [("Sort","#000000"),("Grå","#777777"),("Rød","#d32f2f"),
                            ("Orange","#e67e22"),("Guld","#b8860b"),("Grøn","#258447"),
                            ("Turkis","#008b8b"),("Blå","#2878c8"),("Lilla","#8854c0"),
                            ("Pink","#c43f87"),("Hvid","#ffffff")]:
            swatch=QPixmap(16,16); swatch.fill(QColor(value))
            action=color_menu.addAction(QIcon(swatch),name)
            action.triggered.connect(lambda checked=False, v=value:self.apply_text_color(QColor(v)))
        color_menu.addSeparator()
        color_menu.addAction("Vælg egen farve…",self.choose_text_color)
        self.color_button.setMenu(color_menu)
        tools.addWidget(self.color_button)
        layout.addLayout(tools)
        self.tabs=QTabWidget()
        self.markdown=QPlainTextEdit(TEMPLATE)
        self.preview=QTextBrowser(); self.preview.setOpenLinks(False); self.preview.setOpenExternalLinks(False)
        self.editor.setHtml(str(render(TEMPLATE)[0]))
        self.tabs.addTab(self.editor,"Visuel editor")
        self.tabs.addTab(self.markdown,"Markdown")
        self.tabs.addTab(self.preview,"Eksportvisning")
        layout.addWidget(self.tabs,1)
        convert=QHBoxLayout()
        b=QPushButton("Indlæs Markdown i visuel editor"); b.clicked.connect(self.apply_markdown); convert.addWidget(b)
        convert.addWidget(QLabel("Markdown er et separat kladdeområde. Indlæs det før eksport."),1)
        layout.addLayout(convert)
        self.status=QLabel(); layout.addWidget(self.status)
        warning=QLabel("Uofficielt værktøj · JWPUB-eksport er eksperimentel · skrifttyper og layout kan afvige i JW Library.")
        warning.setWordWrap(True); layout.addWidget(warning)
        self.setCentralWidget(root)
        self.timer=QTimer(self); self.timer.setSingleShot(True); self.timer.setInterval(200)
        self.timer.timeout.connect(self.refresh)
        self.editor.textChanged.connect(lambda:self.timer.start())
        self.tabs.currentChanged.connect(lambda _:self.refresh())
        self.refresh()
    def apply_text_color(self,color):
        if not color.isValid():
            return
        self.tabs.setCurrentIndex(0)
        fmt=QTextCharFormat()
        fmt.setForeground(color)
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()
    def choose_text_color(self):
        color=QColorDialog.getColor(self.editor.textColor(),self,"Vælg tekstfarve")
        self.apply_text_color(color)
    def reset_text_color(self):
        self.tabs.setCurrentIndex(0)
        cursor=self.editor.textCursor()
        if cursor.hasSelection():
            start,end=cursor.selectionStart(),cursor.selectionEnd()
            doc=self.editor.document()
            block=doc.findBlock(start)
            segments=[]
            while block.isValid() and block.position()<end:
                it=block.begin()
                while not it.atEnd():
                    frag=it.fragment()
                    if frag.isValid():
                        a=max(start,frag.position())
                        b=min(end,frag.position()+frag.length())
                        if a<b:
                            fmt=frag.charFormat()
                            fmt.clearForeground()
                            segments.append((a,b,fmt))
                    it+=1
                block=block.next()
            edit=QTextCursor(doc)
            edit.beginEditBlock()
            for a,b,fmt in segments:
                edit.setPosition(a)
                edit.setPosition(b,QTextCursor.MoveMode.KeepAnchor)
                edit.setCharFormat(fmt)
            edit.endEditBlock()
            self.editor.setTextCursor(cursor)
        else:
            fmt=self.editor.currentCharFormat()
            fmt.clearForeground()
            self.editor.setCurrentCharFormat(fmt)
        self.editor.setFocus()
    def font_size(self,value):
        try:
            n=float(value)
            if 6<=n<=96: self.editor.setFontPointSize(n)
        except ValueError: pass
    def heading(self,index):
        cursor=self.editor.textCursor()
        block=cursor.blockFormat(); block.setHeadingLevel(index); cursor.mergeBlockFormat(block)
        fmt=QTextCharFormat(); fmt.setFontPointSize([14,26,21,17][index]); fmt.setFontWeight(QFont.Weight.Bold if index else QFont.Weight.Normal)
        cursor.mergeCharFormat(fmt); self.editor.mergeCurrentCharFormat(fmt)
    def list_style(self,style):
        cursor=self.editor.textCursor()
        fmt=QTextListFormat(); fmt.setStyle(style); cursor.createList(fmt)
        self.editor.setFocus()
    def reference(self):
        self.tabs.setCurrentIndex(0)
        cursor=self.editor.textCursor()
        dialog=ReferenceDialog(self.language.currentData(),cursor.selectedText(),self)
        if dialog.exec()==QDialog.DialogCode.Accepted:
            href,label=dialog.result_link()
            fmt=QTextCharFormat(); fmt.setAnchor(True); fmt.setAnchorHref(href); fmt.setFontUnderline(True)
            cursor.insertText(label,fmt)
            cursor.insertText(" ",QTextCharFormat())
            self.editor.setTextCursor(cursor); self.editor.setCurrentCharFormat(QTextCharFormat())
            self.editor.setFocus()
    def refresh(self):
        soup,refs=render(self.editor.toHtml(),rich=True)
        self.preview.setHtml(str(soup))
        self.status.setText(f"{len(refs)} unikke gyldige henvisninger (almindelig versnummerering)")
    def apply_markdown(self):
        if QMessageBox.question(self,"Indlæs Markdown","Erstat indholdet i den visuelle editor med Markdown-kladden?")==QMessageBox.StandardButton.Yes:
            self.editor.setHtml(str(render(self.markdown.toPlainText())[0])); self.tabs.setCurrentIndex(0)
    def open_file(self):
        name,_=QFileDialog.getOpenFileName(self,"Åbn manuskript","","Manuskript (*.txt *.md *.jwstudio)")
        if not name:return
        try:
            raw=Path(name).read_text(encoding="utf-8-sig")
            if name.endswith(".jwstudio"):
                obj=json.loads(raw); self.title.setText(obj["title"]); self.language.setCurrentIndex(max(0,self.language.findData(obj["language"])))
                self.quick.setChecked(obj.get("quick",True)); self.editor.setHtml(str(render(obj["html"],rich=True)[0])); self.markdown.setPlainText(obj.get("markdown",""))
            else:
                self.markdown.setPlainText(raw); self.editor.setHtml(str(render(raw)[0]))
                self.title.setText(next((x[2:].strip() for x in raw.splitlines() if x.startswith("# ")),Path(name).stem))
            self.tabs.setCurrentIndex(0)
        except Exception as exc: QMessageBox.critical(self,"Kunne ikke åbne",str(exc))
    def save_project(self):
        name,_=QFileDialog.getSaveFileName(self,"Gem redigerbart projekt","manuskript.jwstudio","JWPUB Studio (*.jwstudio)")
        if not name:return
        try:
            Path(name).write_text(json.dumps({"title":self.title.text(),"language":self.language.currentData(),"quick":self.quick.isChecked(),"html":self.editor.toHtml(),"markdown":self.markdown.toPlainText()},ensure_ascii=False),encoding="utf-8")
        except Exception as exc: QMessageBox.critical(self,"Kunne ikke gemme",str(exc))
    def guide(self):
        box=QMessageBox(self); box.setWindowTitle("Formateringsguide"); box.setTextFormat(Qt.TextFormat.PlainText); box.setText(GUIDE); box.exec()
    def export_file(self):
        if self.tabs.currentIndex()==1:
            QMessageBox.information(self,"Markdown","Indlæs Markdown-kladden i den visuelle editor før eksport."); return
        name,_=QFileDialog.getSaveFileName(self,"Gem JWPUB","Foredrag.jwpub","JWPUB (*.jwpub)")
        if not name:return
        if not name.lower().endswith(".jwpub"):name+=".jwpub"
        try:
            export(self.editor.toHtml(),self.title.text(),name,self.language.currentData(),self.quick.isChecked(),rich=True)
            QMessageBox.information(self,"Eksport gennemført","Filen har bestået interne kontroller. Import i JW Library er ikke garanteret.")
        except Exception as exc: QMessageBox.critical(self,"Eksport mislykkedes",str(exc))

if __name__=="__main__":
    app=QApplication(sys.argv); app.setApplicationName("JWPUB Studio")
    icon_path = Path(__file__).resolve().parent / "assets" / "icon.png"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))
    window=Studio(); window.show(); sys.exit(app.exec())
