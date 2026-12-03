# JWPUB Studio

An unofficial, local desktop editor for personal manuscripts and experimental JWPUB export. Not affiliated with JW Library or jw.org.

## Udviklingsversion

Åbn en UTF-8 tekstfil (.txt eller .md), redigér teksten, se forhåndsvisningen og eksportér en JWPUB. Dansk (54) og engelsk (0) er understøttede sprogvalg. En valgfri ekstra side samler bibelhenvisninger. Publikationer får et unikt internt symbol ved hver eksport.

Formateringsguide: [Skabelon](examples/Skabelon.md). Markdown understøtter overskrifter, fed, kursiv, punktlister, nummerering, citater og skillelinjer. Fulde danske og engelske bibelbogsnavne med kapitel:vers genkendes automatisk; versintervaller inden for samme kapitel understøttes. Kontrollér selv, at versene eksisterer.

## Downloads

GitHub Actions bygger Windows x64 EXE og macOS Apple Silicon DMG. Udviklingsbuilds findes under Actions efter en vellykket kørsel. Tags med v-prefix udløser en release. Ingen binærfiler er verificeret på fysiske enheder endnu.

## Kør fra kildekode

Python 3.12 anbefales. Installer med `python -m pip install -r requirements.txt` og start med `python app.py`. Tests: `python -m unittest discover -s tests -v`.

## Begrænsninger

JWPUB-eksport er eksperimentel. Nyere JW Library-versioner kan afvise usignerede filer; ældre versioner kan også vise tomme sider. Intern validering beviser ikke kompatibilitet med JW Library. Kategori og formatering i JW Library styres af appen. Mac- og Windows-builds er ikke notariseret eller signeret med et udviklercertifikat. Manuskripter sendes ikke til en server. Ingen officielle publikationer eller private manuskripter følger med.

## Credits

Export foundation: [thenights20/jwpub-toolkit](https://github.com/thenights20/jwpub-toolkit), MIT, copyright Dario Ragusa (see THIRD_PARTY_LICENSE.txt). The vendored toolkit files retain their original implementation.
