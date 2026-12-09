# JWPUB Studio — personal writing tool for JW Library

**Create personal Bible study notes, talk outlines and manuscripts with a visual text editor and experimental JWPUB export for JW Library.** JWPUB Studio is an independent, unofficial desktop tool for Windows and macOS (Apple Silicon), intended for people looking for practical tools for personal Bible study and meeting preparation, including Jehovah's Witnesses.

[Releases](https://github.com/Bib007/JWPUB_Studio/releases) · [Development builds](https://github.com/Bib007/JWPUB_Studio/actions) · [Report an issue](https://github.com/Bib007/JWPUB_Studio/issues) · [Danish guide](#visuel-editor)

## What can I use JWPUB Studio for?

- Prepare personal five-minute talks, Bible-based presentations and talk outlines in a WordPad-like editor.
- Write personal Bible study notes or meeting preparation material with formatted headings, lists and scripture references.
- Import TXT or Markdown manuscripts, edit formatted text, and save editable JWPUB Studio projects.
- Search Bible book names, select chapters and verses, and create scripture hyperlinks.
- Export experimental personal JWPUB files with an optional quick scripture-reference page for JW Library.

JWPUB Studio is a **personal manuscript editor and experimental text-to-JWPUB converter**. It is not an official JW Library app, publication editor or service from Jehovah's Witnesses. JW Library may reject unsigned custom publications; compatibility is not guaranteed.

## English quick start

Choose **Interface language** at the top of the editor to switch between English and Danish immediately; the choice is remembered locally. On a new installation, Danish systems default to Danish and other systems to English. Both languages use the same installer. Open a text or Markdown file, or type directly in the visual editor. Choose **Publication language** separately: it controls Bible book names in the reference picker and exported publication metadata, not the interface. Switching interface language does not alter the open manuscript, project language or export. Apply formatting, and insert scripture references with the Bible book picker. Save an editable `.jwstudio` project, or try exporting a `.jwpub` file. See [the starter template](examples/Skabelon.md). Download builds from Releases when available.

## Official JW resources

These independent links are useful for personal study and checking scripture references:

- [JW.org — official website of Jehovah's Witnesses](https://www.jw.org/en/)
- [JW Library — official app information](https://www.jw.org/en/online-help/jw-library/)
- [Watchtower ONLINE LIBRARY (WOL)](https://wol.jw.org/en/wol/h/r1/lp-e)
- [Read the Bible online — jw.org](https://www.jw.org/en/library/bible/)
- [JW.org på dansk](https://www.jw.org/da/)
- [Watchtower ONLINE LIBRARY på dansk](https://wol.jw.org/da/wol/h/r9/lp-d)

These links do not imply endorsement or affiliation. JWPUB Studio does not redistribute official publications or Bible text.

## Dansk — tekstbehandling til personlig bibelstudie og foredrag

JWPUB Studio er et uofficielt skriveværktøj til personlige foredrag, dispositioner, mødeforberedelse og studienoter. Programmet kan omdanne tekstfiler til eksperimentelle JWPUB-filer med klikbare bibelhenvisninger til JW Library. Import afhænger af JW Library-versionen.

## Dansk quick start

Vælg **Brugerfladesprog** øverst i editoren for straks at skifte mellem Dansk og English. Valget gemmes lokalt og huskes ved genstart; samme installationsfil indeholder begge sprog. Ved første start bruges dansk på danske systemer og engelsk på andre systemer. Vælg **Publikationssprog** separat: det bestemmer bibelbogsnavnene i henvisningsvælgeren og eksportens sprog. Brugerfladeskift ændrer ikke det åbne manuskript eller projektets publikationssprog. Åbn en tekstfil, skriv og formatér, indsæt bibelhenvisninger, gem projektet eller eksportér JWPUB.

## Visuel editor

WordPad-lignende tekstredigering med skrifttype, størrelse, fed/kursiv/understreget, overskrifter, lister og tekstfarver. Tekstfarve-menuen giver standardfarver, brugerdefinerede farver og automatisk temafarve. Eksplicitte farver gemmes i projekter og eksporteres som HTML; JW Library kan dog gengive eller tilsidesætte dem anderledes. Vælg automatisk farve til almindelig tekst for læsbarhed i lyst og mørkt tema. Vælg Bibelhenvisning for at søge blandt de 66 bibelbøger på dansk eller engelsk og vælge kapitel, start- og slutvers. Gyldige kapitel- og versgrænser hentes lokalt fra [pythonbible](https://docs.python.bible/); dens almindelige nummerering er ikke en specifik kontrol mod Ny Verden-Oversættelsen. Eksplicitte links kan have valgfri linktekst. Projekter gemmes som .jwstudio med tekstformatering og metadata. Markdown-kladden kan indlæses i den visuelle editor efter bekræftelse; ændringer synkroniseres ikke automatisk. Eksportvisningen viser renset HTML, ikke den faktiske JW Library-rendering. Skrifttyper kan afvige i JW Library.

## Udviklingsversion

Åbn en UTF-8 tekstfil (.txt eller .md), redigér teksten, se forhåndsvisningen og eksportér en JWPUB. Dansk (54) og engelsk (0) er understøttede sprogvalg. En valgfri ekstra side samler bibelhenvisninger. Publikationer får et unikt internt symbol ved hver eksport.

Formateringsguide: [Skabelon](examples/Skabelon.md). Markdown understøtter overskrifter, fed, kursiv, punktlister, nummerering, citater og skillelinjer. Fulde danske og engelske bibelbogsnavne med kapitel:vers genkendes automatisk; versintervaller inden for samme kapitel understøttes. Kontrollér selv, at versene eksisterer.

## Downloads

GitHub Actions bygger Windows x64 som både portabel EXE og klassisk Setup EXE, samt macOS Apple Silicon som en drag-and-drop DMG med originalt appikon og en alternativ PKG-installer. På Mac anbefales DMG til normal installation. PKG installerer i /Applications og kan kræve administratorgodkendelse. Installationspakkerne er endnu ikke signeret/notariseret med et udviklercertifikat. Udviklingsbuilds findes under Actions efter en vellykket kørsel. Tags med v-prefix udløser en release. Ingen binærfiler er verificeret på fysiske enheder endnu.

## Kør fra kildekode

Python 3.12 anbefales. Installer med `python -m pip install -r requirements.txt` og start med `python app.py`. Tests: `python -m unittest discover -s tests -v`.

## Begrænsninger

JWPUB-eksport er eksperimentel. Nyere JW Library-versioner kan afvise usignerede filer; ældre versioner kan også vise tomme sider. Intern validering beviser ikke kompatibilitet med JW Library. Kategori og formatering i JW Library styres af appen. Mac- og Windows-builds er ikke notariseret eller signeret med et udviklercertifikat. Manuskripter sendes ikke til en server. Ingen officielle publikationer eller private manuskripter følger med.

## Credits

Export foundation: [thenights20/jwpub-toolkit](https://github.com/thenights20/jwpub-toolkit), MIT, copyright Dario Ragusa (see THIRD_PARTY_LICENSE.txt). The vendored toolkit files retain their original implementation.
