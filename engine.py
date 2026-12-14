"""Local manuscript rendering and unsigned JWPUB export."""
import hashlib
import pictures
import io
import json
import re
import tempfile
import uuid
import zipfile
import pythonbible as pb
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

def chapter_count(book):
    return pb.get_number_of_chapters(pb.Book(book))

def verse_count(book, chapter):
    return pb.get_number_of_verses(pb.Book(book), chapter)

def valid_ref(book, chapter, first, last):
    return (1 <= book <= 66 and 1 <= chapter <= chapter_count(book)
            and 1 <= first <= last <= verse_count(book, chapter))

def bible_href(book, chapter, first, last):
    if not valid_ref(book, chapter, first, last):
        raise ValueError("Invalid Bible reference")
    href = f"jwpub://b/NWTR/{book}:{chapter}:{first}"
    return href if last == first else href + f"-{book}:{chapter}:{last}"

def parse_href(href):
    m = re.fullmatch(r"jwpub://b/NWTR/(\d+):(\d+):(\d+)(?:-(\d+):(\d+):(\d+))?", href)
    if not m:
        return None
    b,c,v,b2,c2,last = m.groups()
    b,c,v = int(b),int(c),int(v)
    if b2 and (int(b2) != b or int(c2) != c):
        return None
    last = int(last) if last else v
    return (b,c,v,last) if valid_ref(b,c,v,last) else None

def render(text, rich=False):
    soup = BeautifulSoup(text if rich else MD.render(text), "html.parser")
    if not rich:
        for image in soup.find_all("img"):
            image.replace_with(image.get("alt", ""))
    if rich:
        # Keep document body only; remove potentially active/external content.
        if soup.body:
            soup = BeautifulSoup(soup.body.decode_contents(), "html.parser")
        for tag in soup.find_all(["script","style","iframe","object","embed","link","meta","svg","form"]):
            tag.decompose()
        allowed = {"p","div","span","h1","h2","h3","h4","h5","h6","ul","ol","li",
                   "a","b","strong","i","em","u","s","br","hr","blockquote","pre","code","sub","sup"}
        budget = [12, 24000000]
        for tag in list(soup.find_all(True)):
            if tag.name == "img":
                pictures.clean(tag, budget)
                continue
            if tag.name not in allowed:
                tag.unwrap()
                continue
            style = tag.get("style","")
            safe = []
            for part in style.split(";"):
                k, sep, v = part.partition(":")
                k,v = k.strip().lower(),v.strip()
                if sep and k == "color":
                    # Qt serializes explicit text colors as hex. Preserve only safe CSS color values.
                    if re.fullmatch(r"#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}", v):
                        safe.append(f"color: {v.lower()}")
                    continue
                if sep and k in {"font-family","font-size","font-weight","font-style","text-decoration","text-align","margin-left","margin-right","margin-top","margin-bottom","white-space"} and not re.search(r"url|expression|[<>{}]",v,re.I):
                    safe.append(f"{k}: {v}")
            href = tag.get("href","") if tag.name == "a" else ""
            align = tag.get("align","")
            tag.attrs = {}
            if safe:
                tag["style"] = "; ".join(safe)
            if align in ("left","right","center","justify"):
                tag["align"] = align
            if tag.name == "a":
                if parse_href(href):
                    tag["href"] = href
                    tag["class"] = "b"
                else:
                    tag.unwrap()
    refs = {}
    for link in soup.find_all("a", href=True):
        if parse_href(link["href"]):
            link["class"] = "b"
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
            if not valid_ref(b, c, start, last):
                continue
            node.insert_before(value[pos:match.start()])
            href = bible_href(b,c,start,last)
            a = soup.new_tag("a", href=href, attrs={"class":"b"})
            a.string = match.group()
            node.insert_before(a)
            refs.setdefault(href, match.group())
            pos = match.end()
        if pos:
            node.insert_before(value[pos:])
            node.extract()
    # Preserve reading order for both explicit and automatically detected links.
    refs = {}
    for link in soup.find_all('a', href=True):
        if parse_href(link['href']):
            refs.setdefault(link['href'], link.get_text())
    return soup, refs

def document(soup):
    # Assign paragraph IDs to rendered block elements.
    for i, p in enumerate(soup.find_all(["p","h1","h2","h3","h4","h5","h6","li"]), 1):
        p["id"] = f"p{i}"
        p["data-pid"] = str(i)
    return '<html><head><meta charset="UTF-8"/></head><body>' + str(soup) + "</body></html>"

def make_documents(text, title, quick=True, rich=False, language=54, assets=None):
    soup, refs = render(text, rich)
    if rich and assets is not None:
        assets.update(pictures.package(soup))
    docs = [(title, document(soup))]
    if quick and refs:
        quick_title = "Bibelvers – hurtigt opslag" if language == 54 else "Bible verses – quick access"
        quick_soup = BeautifulSoup(f"<h1>{quick_title}</h1>", "html.parser")
        for href, label in refs.items():
            p = quick_soup.new_tag("p")
            a = quick_soup.new_tag("a", href=href, attrs={"class":"b"})
            a.string = label
            p.append(a)
            quick_soup.append(p)
        docs.append((quick_title, document(quick_soup)))
    return docs

def export(text, title, target, language=54, quick=True, rich=False):
    title = title.strip()
    if not title or not text.strip():
        raise ValueError("Indtast både titel og manuskript.")
    target = Path(target)
    symbol = "personal" + uuid.uuid4().hex[:12]
    year = datetime.now().year
    assets = {}
    docs = make_documents(text, title, quick, rich, language, assets)
    with tempfile.TemporaryDirectory() as folder:
        creator = JwpubCreator(folder, symbol)
        try:
            creator.insert_publication(title, symbol, year, language)
            for doc_title, html in docs:
                doc_id = creator.insert_document(doc_title, html)
                if doc_id == 0:
                    for name, (mime, raw) in assets.items():
                        path = Path(folder) / name
                        path.write_bytes(raw)
                        creator.insert_media(name, mime, str(path))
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
            for name, (_, raw) in assets.items():
                if inner.read(name) != raw:
                    raise ValueError("Indholdskontrol mislykkedes.")
            db_bytes = inner.read(manifest["publication"]["fileName"])
            assert hashlib.sha1(db_bytes).hexdigest() == manifest["publication"]["hash"]
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False))
            archive.writestr("contents", contents)
    return target
