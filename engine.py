"""Local manuscript rendering and unsigned JWPUB export."""
import hashlib
import io
import json
import re
import tempfile
import uuid
import zipfile
from datetime import datetime
from pathlib import Path

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from jwpub_toolkit.creator import JwpubCreator
from jwpub_toolkit.crypto import decrypt

DA = ("1. Mosebog|2. Mosebog|3. Mosebog|4. Mosebog|5. Mosebog|Josva|Dommerne|Ruth|"
      "1. Samuel|2. Samuel|1. Kongebog|2. Kongebog|1. Krønikebog|2. Krønikebog|Ezra|Nehemias|Ester|Job|"
      "Salmerne|Ordsprogene|Prædikeren|Højsangen|Esajas|Jeremias|Klagesangene|Ezekiel|Daniel|Hoseas|Joel|Amos|"
      "Obadias|Jonas|Mika|Nahum|Habakkuk|Sefanias|Haggaj|Zakarias|Malakias|Matthæus|Markus|Lukas|Johannes|"
      "Apostlenes Gerninger|Romerne|1. Korinther|2. Korinther|Galaterne|Efeserne|Filipperne|Kolossenserne|"
      "1. Thessaloniker|2. Thessaloniker|1. Timotheus|2. Timotheus|Titus|Filemon|Hebræerne|Jakob|1. Peter|"
      "2. Peter|1. Johannes|2. Johannes|3. Johannes|Judas|Åbenbaringen").split("|")
EN = ("Genesis|Exodus|Leviticus|Numbers|Deuteronomy|Joshua|Judges|Ruth|1 Samuel|2 Samuel|1 Kings|2 Kings|"
      "1 Chronicles|2 Chronicles|Ezra|Nehemiah|Esther|Job|Psalms|Proverbs|Ecclesiastes|Song of Solomon|Isaiah|"
      "Jeremiah|Lamentations|Ezekiel|Daniel|Hosea|Joel|Amos|Obadiah|Jonah|Micah|Nahum|Habakkuk|Zephaniah|"
      "Haggai|Zechariah|Malachi|Matthew|Mark|Luke|John|Acts|Romans|1 Corinthians|2 Corinthians|Galatians|"
      "Ephesians|Philippians|Colossians|1 Thessalonians|2 Thessalonians|1 Timothy|2 Timothy|Titus|Philemon|"
      "Hebrews|James|1 Peter|2 Peter|1 John|2 John|3 John|Jude|Revelation").split("|")
BOOKS = {name.casefold(): i for names in (DA, EN) for i, name in enumerate(names, 1)}
BOOKS.update({"salme":19,"salmer":19,"matt":40,"matt.":40,"joh":43,"joh.":43,
              "1. kor":46,"1. kor.":46,"2. kor":47,"2. kor.":47,"psalm":19})
# Prefer longest match, especially numbered books.
REF = re.compile(r"(?<!\w)(" + "|".join(re.escape(n) for n in sorted(BOOKS,key=len,reverse=True))
                 + r")\s+(\d{1,3}):(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?(?![\d:])", re.I)
MD = MarkdownIt("commonmark", {"html": False})
TEMPLATE = """# Mit foredrag

## Indledning

Skriv din egen tekst her.

**Læs Johannes 14:28**

*En vigtig pointe.*

- Første punkt
- Andet punkt

## Afslutning

Saml hovedpunkterne.
"""
GUIDE = """# Stor overskrift
## Mellemstor overskrift
### Lille overskrift
**Fed tekst**
*Kursiv*
***Fed og kursiv***
- Punktliste
1. Nummereret liste
> Citat
--- (vandret skillelinje)
Blank linje = nyt afsnit

Johannes 14:28
1. Korinther 11:3
Matthæus 4:10-11

Skriftsteder genkendes automatisk. Brug fulde bibelbogsnavne på dansk eller engelsk.
Versintervaller inden for samme kapitel understøttes. Kontroller altid henvisningerne.
Første # overskrift kan bruges som bogtitel. Hele teksten forbliver på din computer.
"""

def render(text):
    soup = BeautifulSoup(MD.render(text), "html.parser")
    refs = {}
    for node in list(soup.find_all(string=True)):
        if node.find_parent(["a","code","pre"]):
            continue
        value = str(node)
        matches = list(REF.finditer(value))
        if not matches:
            continue
        pos = 0
        for match in matches:
            book, ch, v, end = match.groups()
            b, c, start = BOOKS[book.casefold()], int(ch), int(v)
            last = int(end) if end else start
            if not (1 <= c <= 150 and 1 <= start <= last <= 176):
                continue
            node.insert_before(value[pos:match.start()])
            href = f"jwpub://b/NWTR/{b}:{c}:{start}"
            if last != start:
                href += f"-{b}:{c}:{last}"
            a = soup.new_tag("a", href=href, attrs={"class":"b"})
            a.string = match.group()
            node.insert_before(a)
            refs.setdefault(href, match.group())
            pos = match.end()
        if pos:
            node.insert_before(value[pos:])
            node.extract()
    return soup, refs

def document(soup):
    # Assign paragraph IDs to rendered block elements.
    for i, p in enumerate(soup.find_all(["p","h1","h2","h3","h4","h5","h6","li"]), 1):
        p["id"] = f"p{i}"
        p["data-pid"] = str(i)
    return '<html><head><meta charset="UTF-8"/></head><body>' + str(soup) + "</body></html>"

def make_documents(text, title, quick=True):
    soup, refs = render(text)
    docs = [(title, document(soup))]
    if quick and refs:
        quick_soup = BeautifulSoup("<h1>Bibelvers – hurtigt opslag</h1>", "html.parser")
        for href, label in refs.items():
            p = quick_soup.new_tag("p")
            a = quick_soup.new_tag("a", href=href, attrs={"class":"b"})
            a.string = label
            p.append(a)
            quick_soup.append(p)
        docs.append(("Bibelvers – hurtigt opslag", document(quick_soup)))
    return docs

def export(text, title, target, language=54, quick=True):
    title = title.strip()
    if not title or not text.strip():
        raise ValueError("Indtast både titel og manuskript.")
    target = Path(target)
    symbol = "personal" + uuid.uuid4().hex[:12]
    year = datetime.now().year
    docs = make_documents(text, title, quick)
    with tempfile.TemporaryDirectory() as folder:
        creator = JwpubCreator(folder, symbol)
        try:
            creator.insert_publication(title, symbol, year, language)
            for doc_title, html in docs:
                creator.insert_document(doc_title, html)
            db = creator.conn
            # Match the locally inspected personal-publication layout.
            for table in ("Publication","RefPublication"):
                db.execute(f"UPDATE {table} SET RootMepsLanguageIndex=?, VersionNumber=9, "
                           "PublicationType='Personal', PublicationCategorySymbol='personal', "
                           "HasPublicationChapterNumbers=0, HasPublicationSectionNumbers=0",
                           (language,))
            db.execute("UPDATE PublicationCategory SET Category='personal'")
            for i, (_, html) in enumerate(docs):
                count = len(BeautifulSoup(html, "html.parser").select("[data-pid]"))
                db.execute("UPDATE Document SET Class='39', ParagraphCount=?, HasLinks=?, ContentLength=? "
                           "WHERE DocumentId=?", (count, int("jwpub://b/" in html), len(html.encode("utf-8")), i))
            db.commit()
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("Databasens integritetstest mislykkedes.")
            for i, blob in db.execute("SELECT DocumentId, Content FROM Document ORDER BY DocumentId"):
                if decrypt(blob, language, symbol, year) != docs[i][1]:
                    raise ValueError("Indholdskontrol mislykkedes.")
            source = creator.finalize_jwpub()
        finally:
            creator.conn.close()
        with zipfile.ZipFile(source) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            contents = archive.read("contents")
        manifest["publication"].update(schemaVersion=9, publicationType="Personal",
                                       categories=["personal"], rootLanguage=language)
        manifest["hash"] = hashlib.sha256(contents).hexdigest()
        with zipfile.ZipFile(io.BytesIO(contents)) as inner:
            if inner.testzip() is not None:
                raise ValueError("Intern ZIP-kontrol mislykkedes.")
            db_bytes = inner.read(manifest["publication"]["fileName"])
            assert hashlib.sha1(db_bytes).hexdigest() == manifest["publication"]["hash"]
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False))
            archive.writestr("contents", contents)
    return target
