import sys
import desktop
import updates
from localization import LANGUAGES
from PySide6.QtWidgets import QStyle, QScrollArea
import json
import html
from pathlib import Path
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QTextCharFormat, QTextListFormat, QKeySequence, QIcon, QColor, QTextCursor, QPixmap
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,
    QTextEdit,QPlainTextEdit,QTextBrowser,QLineEdit,QLabel,QPushButton,QComboBox,
    QCheckBox,QFileDialog,QMessageBox,QTabWidget,QFontComboBox,QSpinBox,QDialog,
    QDialogButtonBox,QFormLayout,QCompleter,QColorDialog,QToolButton,QMenu)
from engine import DA, EN, render, export, chapter_count, verse_count, bible_href
from localization import TEMPLATE, GUIDE, tr, settings, interface_language, install_qt_language, error_text

class ReferenceDialog(QDialog):
    def __init__(self, language, selection="", parent=None, ui_language="en"):
        super().__init__(parent)
        self.ui_language = ui_language
        t = lambda key: tr(self.ui_language, key)
        self.setWindowTitle(t("Indsæt bibelhenvisning"))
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
        form.addRow(t("Bibelbog (søg):"), self.book)
        form.addRow(t("Kapitel:"), self.chapter)
        form.addRow(t("Fra vers:"), self.first)
        form.addRow(t("Til vers:"), self.last)
        form.addRow(t("Linktekst (valgfri):"), self.label)
        form.addRow(self.example)
        hint=QLabel(t("Kontrolleret mod almindelig versnummerering; enkelte oversættelser kan afvige."))
        hint.setWordWrap(True)
        form.addRow(hint)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(t("OK"))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(t("Annuller"))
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
        self.example.setText(self.reference_text() if b else tr(self.ui_language, "Vælg en bibelbog fra listen"))
    def reference_text(self):
        b=self.book_id()
        name=self.book.itemText(b-1) if b else ""
        c,v,e=self.chapter.value(),self.first.value(),self.last.value()
        return f"{name} {c}:{v}" + (f"-{e}" if e!=v else "")
    def result_link(self):
        return bible_href(self.book_id(),self.chapter.value(),self.first.value(),self.last.value()), self.label.text().strip() or self.reference_text()

class Studio(QMainWindow):
    def __init__(self, store=None):
        super().__init__()
        self.store = store if store is not None else settings()
        self.ui_language = interface_language(self.store)
        install_qt_language(self.ui_language)
        self._texts = []
        self.bind(self, "JWPUB Studio — Visuel editor", "setWindowTitle")
        self.resize(1100,760)
        self.setStyleSheet(desktop.STYLE)
        root=QWidget()
        layout=QVBoxLayout(root)
        filebar=QHBoxLayout()
        logo=QLabel()
        logo.setPixmap(self.windowIcon().pixmap(38,38))
        filebar.addWidget(logo)
        icons=iter([QStyle.SP_DirOpenIcon,QStyle.SP_DialogSaveButton,QStyle.SP_MessageBoxInformation,QStyle.SP_FileDialogDetailedView,QStyle.SP_ArrowUp])
        for label, fn in [("Åbn",self.open_file),("Gem projekt",self.save_project),("Formateringsguide",self.guide),("Indstillinger",lambda:desktop.preferences(self)),("Eksportér JWPUB",self.export_file)]:
            b=self.bind(QPushButton(),label); b.clicked.connect(fn); filebar.addWidget(b)
            b.setIcon(QApplication.style().standardIcon(next(icons)))
            if label=="Eksportér JWPUB": b.setObjectName("primary")
        layout.addLayout(filebar)
        meta=QHBoxLayout()
        self.title=QLineEdit(self.t("Mit foredrag"))
        self.language=QComboBox()
        self.language.setMinimumWidth(118)
        self.language.addItem("Dansk",54); self.language.addItem("English",0)
        self.language.setCurrentIndex(0 if self.ui_language == "da" else 1)
        self.bind(self.language,"Publikationssprog bestemmer bibelbogsnavne og eksportens sprog.","setToolTip")
        self.quick=self.bind(QCheckBox(),"Bibelvers-menu"); self.quick.setChecked(True)
        self.interface=QComboBox()
        for code,name in LANGUAGES.items(): self.interface.addItem(name,code)
        self.interface.setCurrentIndex(self.interface.findData(self.ui_language))
        self.bind(self.interface,"Brugerfladesprog ændrer kun menuer og dialoger, ikke projektet.","setToolTip")
        self.interface.hide()
        meta.addWidget(self.bind(QLabel(),"Bogtitel:")); meta.addWidget(self.title,1)
        meta.addWidget(self.bind(QLabel(),"Publikationssprog:")); meta.addWidget(self.language); meta.addWidget(self.quick)
        layout.addLayout(meta)
        tools=QHBoxLayout()
        self.font=QFontComboBox()
        self.font.currentFontChanged.connect(lambda f:self.editor.setCurrentFont(f))
        self.size=QComboBox(); self.size.setEditable(True); self.size.addItems(["10","12","14","16","18","20","24","28","32","36","48"])
        self.size.setCurrentText("14")
        self.size.setMinimumWidth(84)
        self.size.currentTextChanged.connect(self.font_size)
        self.style=QComboBox()
        for key in ["Afsnit","Overskrift 1","Overskrift 2","Overskrift 3"]:
            self.style.addItem(self.t(key))
            index=self.style.count()-1
            self._texts.append((lambda text,i=index:self.style.setItemText(i,text),key))
        self.bind(self.style,"Afsnitstype","setToolTip")
        self.bind(self.font,"Skrifttype","setToolTip")
        self.bind(self.size,"Skriftstørrelse","setToolTip")
        self.style.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.style.setMinimumContentsLength(14)
        self.style.activated.connect(self.heading)
        tools.addWidget(self.style); tools.addWidget(self.font,1); tools.addWidget(self.size)
        self.editor=desktop.Editor()
        self.editor.setAcceptRichText(True)
        self.editor.document().setDocumentMargin(30)
        formatting=QHBoxLayout()
        for label, fn, shortcut in [
            ("B",lambda:self.editor.setFontWeight(QFont.Weight.Normal if self.editor.fontWeight()>=QFont.Weight.Bold else QFont.Weight.Bold),"Ctrl+B"),
            ("I",lambda:self.editor.setFontItalic(not self.editor.fontItalic()),"Ctrl+I"),
            ("U",lambda:self.editor.setFontUnderline(not self.editor.fontUnderline()),"Ctrl+U"),
            ("• Liste",lambda:self.list_style(QTextListFormat.Style.ListDisc),None),
            ("1. Liste",lambda:self.list_style(QTextListFormat.Style.ListDecimal),None),
            ("Bibelhenvisning…",self.reference,None)]:
            b=self.bind(QPushButton(),label); b.clicked.connect(fn)
            self.bind(b,{"B":"Fed","I":"Kursiv","U":"Understreget"}.get(label,label),"setToolTip")
            if shortcut: b.setShortcut(QKeySequence(shortcut))
            if shortcut:
                b.setFixedWidth(42)
            formatting.addWidget(b)
        formatting.addStretch()
        self.color_button=QToolButton()
        self.bind(self.color_button,"Tekstfarve")
        self.bind(self.color_button,"Skift farve på markeret tekst eller næste tekst du skriver","setToolTip")
        self.color_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        color_menu=QMenu(self.color_button)
        self.bind(color_menu.addAction("", self.reset_text_color),"Automatisk (tema)")
        color_menu.addSeparator()
        for name, value in [("Sort","#000000"),("Grå","#777777"),("Rød","#d32f2f"),
                            ("Orange","#e67e22"),("Guld","#b8860b"),("Grøn","#258447"),
                            ("Turkis","#008b8b"),("Blå","#2878c8"),("Lilla","#8854c0"),
                            ("Pink","#c43f87"),("Hvid","#ffffff")]:
            swatch=QPixmap(16,16); swatch.fill(QColor(value))
            action=self.bind(color_menu.addAction(QIcon(swatch),self.t(name)),name)
            action.triggered.connect(lambda checked=False, v=value:self.apply_text_color(QColor(v)))
        color_menu.addSeparator()
        self.bind(color_menu.addAction("",self.choose_text_color),"Vælg egen farve…")
        self.color_button.setMenu(color_menu)
        tools.addWidget(self.color_button)
        picture_button=self.bind(QPushButton(),"Billede")
        picture_button.clicked.connect(lambda:desktop.picture(self))
        tools.addWidget(picture_button)
        layout.addLayout(tools)
        layout.addLayout(formatting)
        self.tabs=QTabWidget()
        self.markdown=QPlainTextEdit(self.t(TEMPLATE))
        self.preview=QTextBrowser(); self.preview.setOpenLinks(False); self.preview.setOpenExternalLinks(False)
        self.editor.setHtml(str(render(self.t(TEMPLATE))[0]))
        for widget,key in [(self.editor,"Visuel editor"),(self.markdown,"Markdown"),(self.preview,"Eksportvisning")]:
            index=self.tabs.addTab(widget,self.t(key))
            self._texts.append((lambda text,i=index:self.tabs.setTabText(i,text),key))
        layout.addWidget(self.tabs,1)
        convert=QHBoxLayout()
        b=self.bind(QPushButton(),"Indlæs Markdown i visuel editor"); b.clicked.connect(self.apply_markdown); convert.addWidget(b)
        convert.addWidget(self.bind(QLabel(),"Markdown er et separat kladdeområde. Indlæs det før eksport."),1)
        layout.addLayout(convert)
        self.status=QLabel(); layout.addWidget(self.status)
        warning=self.bind(QLabel(),"Uofficielt værktøj · JWPUB-eksport er eksperimentel · skrifttyper og layout kan afvige i JW Library.")
        warning.setWordWrap(True); layout.addWidget(warning)
        scroll=QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(root)
        self.setCentralWidget(scroll)
        layout.setContentsMargins(18,14,18,14)
        layout.setSpacing(10)
        for i in range(convert.count()):
            item=convert.itemAt(i).widget()
            item.hide()
            self.tabs.currentChanged.connect(lambda index,w=item:w.setVisible(index==1))
        self.timer=QTimer(self); self.timer.setSingleShot(True); self.timer.setInterval(200)
        self.timer.timeout.connect(self.refresh)
        self.editor.textChanged.connect(lambda:self.timer.start())
        self.tabs.currentChanged.connect(lambda _:self.refresh())
        self.interface.currentIndexChanged.connect(self.change_interface)
        self.refresh()
    def t(self,key,**values):
        return tr(self.ui_language,key,**values)
    def bind(self,widget,key,setter="setText"):
        fn=getattr(widget,setter)
        self._texts.append((fn,key))
        fn(self.t(key))
        return widget
    def change_interface(self,index):
        language=self.interface.itemData(index)
        if language not in LANGUAGES or language == self.ui_language:
            return
        self.ui_language=language
        self.store.setValue("interfaceLanguage",language)
        self.store.sync()
        install_qt_language(language)
        for setter,key in self._texts:
            setter(self.t(key))
        self.refresh()
    def message(self,kind,title,body,question=False):
        box=QMessageBox(self)
        box.setWindowTitle(self.t(title)); box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(self.t(body)); box.setIcon(kind)
        if question:
            box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            box.button(QMessageBox.StandardButton.Yes).setText(self.t("Ja"))
            box.button(QMessageBox.StandardButton.No).setText(self.t("Nej"))
            box.setDefaultButton(QMessageBox.StandardButton.No)
        else:
            box.setStandardButtons(QMessageBox.StandardButton.Ok)
            box.button(QMessageBox.StandardButton.Ok).setText(self.t("OK"))
        return box.exec()
    def apply_text_color(self,color):
        if not color.isValid():
            return
        self.tabs.setCurrentIndex(0)
        fmt=QTextCharFormat()
        fmt.setForeground(color)
        self.editor.mergeCurrentCharFormat(fmt)
        self.editor.setFocus()
    def choose_text_color(self):
        color=QColorDialog.getColor(self.editor.textColor(),self,self.t("Vælg tekstfarve"),QColorDialog.ColorDialogOption.DontUseNativeDialog)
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
        dialog=ReferenceDialog(self.language.currentData(),cursor.selectedText(),self,self.ui_language)
        if dialog.exec()==QDialog.DialogCode.Accepted:
            href,label=dialog.result_link()
            fmt=QTextCharFormat(); fmt.setAnchor(True); fmt.setAnchorHref(href); fmt.setFontUnderline(True)
            cursor.insertText(label,fmt)
            cursor.insertText(" ",QTextCharFormat())
            self.editor.setTextCursor(cursor); self.editor.setCurrentCharFormat(QTextCharFormat())
            self.editor.setFocus()
    def release_result(self,data):
        desktop.show_result(self,data)
    def refresh(self):
        try:
            soup,refs=render(self.editor.toHtml(),rich=True)
        except ValueError:
            self.preview.clear()
            self.status.setText(self.t("Billedfejl"))
            return
        self.preview.setHtml(str(soup))
        self.status.setText(self.t("{count} unikke gyldige henvisninger (almindelig versnummerering)",count=len(refs)))
    def apply_markdown(self):
        if self.message(QMessageBox.Icon.Question,"Indlæs Markdown","Erstat indholdet i den visuelle editor med Markdown-kladden?",question=True)==QMessageBox.StandardButton.Yes:
            self.editor.setHtml(str(render(self.markdown.toPlainText())[0])); self.tabs.setCurrentIndex(0)
    def open_file(self):
        name,_=QFileDialog.getOpenFileName(self,self.t("Åbn manuskript"),"",self.t("Manuskript (*.txt *.md *.jwstudio)"),options=QFileDialog.Option.DontUseNativeDialog)
        if not name:return
        try:
            raw=Path(name).read_text(encoding="utf-8-sig")
            if name.endswith(".jwstudio"):
                obj=json.loads(raw); safe=str(render(obj["html"],rich=True)[0]); self.title.setText(obj["title"]); self.language.setCurrentIndex(max(0,self.language.findData(obj["language"])))
                self.quick.setChecked(obj.get("quick",True)); self.editor.setHtml(safe); self.markdown.setPlainText(obj.get("markdown",""))
            else:
                self.markdown.setPlainText(raw); self.editor.setHtml(str(render(raw)[0]))
                self.title.setText(next((x[2:].strip() for x in raw.splitlines() if x.startswith("# ")),Path(name).stem))
            self.tabs.setCurrentIndex(0)
        except Exception as exc: self.message(QMessageBox.Icon.Critical,"Kunne ikke åbne",error_text(self.ui_language,exc,"Filen kunne ikke læses eller indeholder et ugyldigt projekt."))
    def save_project(self):
        name,_=QFileDialog.getSaveFileName(self,self.t("Gem redigerbart projekt"),self.t("manuskript.jwstudio"),self.t("JWPUB Studio (*.jwstudio)"),options=QFileDialog.Option.DontUseNativeDialog)
        if not name:return
        try:
            render(self.editor.toHtml(),rich=True)
            Path(name).write_text(json.dumps({"title":self.title.text(),"language":self.language.currentData(),"quick":self.quick.isChecked(),"html":self.editor.toHtml(),"markdown":self.markdown.toPlainText()},ensure_ascii=False),encoding="utf-8")
        except Exception as exc: self.message(QMessageBox.Icon.Critical,"Kunne ikke gemme",error_text(self.ui_language,exc,"Filen kunne ikke gemmes. Kontrollér placering og tilladelser."))
    def guide(self):
        self.message(QMessageBox.Icon.Information,"Formateringsguide",GUIDE)
    def export_file(self):
        if self.tabs.currentIndex()==1:
            self.message(QMessageBox.Icon.Information,"Markdown","Indlæs Markdown-kladden i den visuelle editor før eksport."); return
        name,_=QFileDialog.getSaveFileName(self,self.t("Gem JWPUB"),self.t("Foredrag.jwpub"),self.t("JWPUB (*.jwpub)"),options=QFileDialog.Option.DontUseNativeDialog)
        if not name:return
        if not name.lower().endswith(".jwpub"):name+=".jwpub"
        try:
            export(self.editor.toHtml(),self.title.text(),name,self.language.currentData(),self.quick.isChecked(),rich=True)
            self.message(QMessageBox.Icon.Information,"Eksport gennemført","Filen har bestået interne kontroller. Import i JW Library er ikke garanteret.")
        except Exception as exc: self.message(QMessageBox.Icon.Critical,"Eksport mislykkedes",error_text(self.ui_language,exc,"JWPUB-filen kunne ikke oprettes. Kontrollér placering, titel og manuskript."))

if __name__=="__main__":
    app=QApplication(sys.argv); app.setApplicationName("JWPUB Studio")
    icon_path = Path(__file__).resolve().parent / "assets" / "icon.png"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))
    if "--smoke-test" in sys.argv:
        from PySide6.QtCore import QTemporaryDir, QSettings
        folder=QTemporaryDir()
        window=Studio(QSettings(folder.filePath("smoke.ini"),QSettings.Format.IniFormat))
        window.show()
        app.processEvents()
        window.close()
        sys.exit(0)
    window=Studio()
    if updates.needs_intro(window.store) and not desktop.Welcome(window).exec():
        sys.exit(0)
    window.show()
    QTimer.singleShot(500,lambda:desktop.start_check(window))
    result=app.exec()
    if getattr(window,"checker",None):
        window.checker.wait()
    sys.exit(result)
