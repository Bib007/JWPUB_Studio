"""Central English/Danish UI catalog; project/publication language is independent."""
from catalog import LANGUAGES, MESSAGES
from pathlib import Path
from PySide6.QtCore import QSettings, QLocale, QTranslator, QLibraryInfo
from PySide6.QtWidgets import QApplication

EN = {
    "JWPUB Studio — Visual editor": "JWPUB Studio — Visual editor",
    "JWPUB Studio — Visuel editor": "JWPUB Studio — Visual editor",
    "Indsæt bibelhenvisning": "Insert Bible reference",
    "Bibelbog (søg):": "Bible book (search):",
    "Kapitel:": "Chapter:",
    "Fra vers:": "From verse:",
    "Til vers:": "To verse:",
    "Linktekst (valgfri):": "Link text (optional):",
    "Kontrolleret mod almindelig versnummerering; enkelte oversættelser kan afvige.": "Checked against general verse numbering; some translations may differ.",
    "Vælg en bibelbog fra listen": "Select a Bible book from the list",
    "Åbn": "Open",
    "Gem projekt": "Save project",
    "Formateringsguide": "Formatting guide",
    "Eksportér JWPUB": "Export JWPUB",
    "Mit foredrag": "My talk",
    "Bibelvers-menu": "Quick Bible references",
    "Bogtitel:": "Publication title:",
    "Publikationssprog:": "Publication language:",
    "Brugerfladesprog:": "Interface language:",
    "Brugerfladesprog ændrer kun menuer og dialoger, ikke projektet.": "Interface language changes only menus and dialogs, not the project.",
    "Publikationssprog bestemmer bibelbogsnavne og eksportens sprog.": "Publication language determines Bible book names and export language.",
    "Afsnit": "Paragraph",
    "Overskrift 1": "Heading 1",
    "Overskrift 2": "Heading 2",
    "Overskrift 3": "Heading 3",
    "• Liste": "• List",
    "1. Liste": "1. List",
    "Bibelhenvisning…": "Bible reference…",
    "Fed": "Bold",
    "Kursiv": "Italic",
    "Understreget": "Underline",
    "Skrifttype": "Font family",
    "Skriftstørrelse": "Font size",
    "Afsnitstype": "Paragraph style",
    "Tekstfarve": "Text color",
    "Skift farve på markeret tekst eller næste tekst du skriver": "Change the color of selected text or the next text you type",
    "Automatisk (tema)": "Automatic (theme)",
    "Sort": "Black",
    "Grå": "Gray",
    "Rød": "Red",
    "Orange": "Orange",
    "Guld": "Gold",
    "Grøn": "Green",
    "Turkis": "Teal",
    "Blå": "Blue",
    "Lilla": "Purple",
    "Pink": "Pink",
    "Hvid": "White",
    "Vælg egen farve…": "Choose custom color…",
    "Visuel editor": "Visual editor",
    "Markdown": "Markdown",
    "Eksportvisning": "Export preview",
    "Indlæs Markdown i visuel editor": "Load Markdown into visual editor",
    "Markdown er et separat kladdeområde. Indlæs det før eksport.": "Markdown is a separate draft area. Load it before exporting.",
    "Uofficielt værktøj · JWPUB-eksport er eksperimentel · skrifttyper og layout kan afvige i JW Library.": "Unofficial tool · JWPUB export is experimental · fonts and layout may differ in JW Library.",
    "Vælg tekstfarve": "Choose text color",
    "{count} unikke gyldige henvisninger (almindelig versnummerering)": "{count} unique valid references (general verse numbering)",
    "Indlæs Markdown": "Load Markdown",
    "Erstat indholdet i den visuelle editor med Markdown-kladden?": "Replace the visual editor contents with the Markdown draft?",
    "Åbn manuskript": "Open manuscript",
    "Manuskript (*.txt *.md *.jwstudio)": "Manuscript (*.txt *.md *.jwstudio)",
    "Kunne ikke åbne": "Could not open",
    "Gem redigerbart projekt": "Save editable project",
    "manuskript.jwstudio": "manuscript.jwstudio",
    "JWPUB Studio (*.jwstudio)": "JWPUB Studio (*.jwstudio)",
    "Kunne ikke gemme": "Could not save",
    "Indlæs Markdown-kladden i den visuelle editor før eksport.": "Load the Markdown draft into the visual editor before exporting.",
    "Gem JWPUB": "Save JWPUB",
    "Foredrag.jwpub": "Talk.jwpub",
    "JWPUB (*.jwpub)": "JWPUB (*.jwpub)",
    "Eksport gennemført": "Export completed",
    "Filen har bestået interne kontroller. Import i JW Library er ikke garanteret.": "The file passed internal checks. Import into JW Library is not guaranteed.",
    "Eksport mislykkedes": "Export failed",
    "Indtast både titel og manuskript.": "Enter both a title and a manuscript.",
    "Databasens integritetstest mislykkedes.": "Database integrity check failed.",
    "Indholdskontrol mislykkedes.": "Content verification failed.",
    "Intern ZIP-kontrol mislykkedes.": "Internal ZIP check failed.",
    "Invalid Bible reference": "Invalid Bible reference",
    "Filen kunne ikke læses eller indeholder et ugyldigt projekt.": "The file could not be read or contains an invalid project.",
    "Filen kunne ikke gemmes. Kontrollér placering og tilladelser.": "The file could not be saved. Check the location and permissions.",
    "JWPUB-filen kunne ikke oprettes. Kontrollér placering, titel og manuskript.": "The JWPUB file could not be created. Check the location, title and manuscript.",
    "OK": "OK",
    "Annuller": "Cancel",
    "Ja": "Yes",
    "Nej": "No",
    "Detaljer": "Details",
    "Tekniske detaljer (kan være på systemets sprog):": "Technical details (may be in the system language):",
    "# Mit foredrag\n\n## Indledning\n\nSkriv din egen tekst her.\n\n**Læs Johannes 14:28**\n\n*En vigtig pointe.*\n\n- Første punkt\n- Andet punkt\n\n## Afslutning\n\nSaml hovedpunkterne.\n": "# My talk\n\n## Introduction\n\nWrite your own text here.\n\n**Read John 14:28**\n\n*An important point.*\n\n- First point\n- Second point\n\n## Conclusion\n\nSummarize the main points.\n",
    "# Stor overskrift\n## Mellemstor overskrift\n### Lille overskrift\n**Fed tekst**\n*Kursiv*\n***Fed og kursiv***\n- Punktliste\n1. Nummereret liste\n> Citat\n--- (vandret skillelinje)\nBlank linje = nyt afsnit\n\nJohannes 14:28\n1. Korinther 11:3\nMatthæus 4:10-11\n\nSkriftsteder genkendes automatisk. Brug fulde bibelbogsnavne på dansk eller engelsk.\nVersintervaller inden for samme kapitel understøttes. Kontroller altid henvisningerne.\nFørste # overskrift kan bruges som bogtitel. Hele teksten forbliver på din computer.\n": "# Large heading\n## Medium heading\n### Small heading\n**Bold text**\n*Italic*\n***Bold and italic***\n- Bullet list\n1. Numbered list\n> Quotation\n--- (horizontal divider)\nBlank line = new paragraph\n\nJohn 14:28\n1 Corinthians 11:3\nMatthew 4:10-11\n\nScripture references are detected automatically. Use full Danish or English Bible book names.\nVerse ranges within a single chapter are supported. Always check references.\nThe first # heading can be used as the publication title. All text stays on your computer.\n"
}
TEMPLATE = "# Mit foredrag\n\n## Indledning\n\nSkriv din egen tekst her.\n\n**Læs Johannes 14:28**\n\n*En vigtig pointe.*\n\n- Første punkt\n- Andet punkt\n\n## Afslutning\n\nSaml hovedpunkterne.\n"
GUIDE = "# Stor overskrift\n## Mellemstor overskrift\n### Lille overskrift\n**Fed tekst**\n*Kursiv*\n***Fed og kursiv***\n- Punktliste\n1. Nummereret liste\n> Citat\n--- (vandret skillelinje)\nBlank linje = nyt afsnit\n\nJohannes 14:28\n1. Korinther 11:3\nMatthæus 4:10-11\n\nSkriftsteder genkendes automatisk. Brug fulde bibelbogsnavne på dansk eller engelsk.\nVersintervaller inden for samme kapitel understøttes. Kontroller altid henvisningerne.\nFørste # overskrift kan bruges som bogtitel. Hele teksten forbliver på din computer.\n"

# Danish text is the source key, with English translations in EN.
def tr(language, source, **values):
    text = MESSAGES.get(language, {}).get(source, source if language == "da" else EN.get(source, source))
    return text.format(**values) if values else text


def settings():
    return QSettings("JWPUB Studio", "JWPUB Studio")


def interface_language(store, system_locale=None):
    value = store.value("interfaceLanguage", "", type=str)
    if value in LANGUAGES:
        return value
    locale = system_locale or QLocale.system()
    code = locale.name().split("_")[0]
    return "pt-BR" if code == "pt" else code if code in LANGUAGES else "en"


def install_qt_language(language):
    """Translate Qt's own non-native dialogs, buttons and context menus."""
    app = QApplication.instance()
    previous = getattr(app, "_studio_qt_translator", None)
    if previous is not None:
        app.removeTranslator(previous)
    app._studio_qt_translator = None
    if language in LANGUAGES and language != "en":
        base = "qtbase_" + language.replace("-", "_")
        translator = QTranslator(app)
        bundled = Path(__file__).resolve().parent / "assets" / (base + ".qm")
        system = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
        if translator.load(str(bundled)) or translator.load(base, system):
            app.installTranslator(translator)
            app._studio_qt_translator = translator
        else:
            translator.deleteLater()


def error_text(language, exc, fallback):
    # Known engine errors have localized explanations. Unknown OS diagnostics stay secondary.
    raw = str(exc)
    if raw in EN:
        return tr(language, raw)
    return tr(language, fallback) + "\n\n" + tr(language, "Tekniske detaljer (kan være på systemets sprog):") + "\n" + raw
