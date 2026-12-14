<p align="center"><img src="docs/images/logo.svg" width="88" alt="JWPUB Studio"></p>

<h1 align="center">JWPUB Studio</h1>
<p align="center">Write personal talks and study notes. Format your manuscript, link Bible passages and export an experimental JWPUB on Windows or Mac.</p>

<p align="center"><a href="https://bib007.github.io/JWPUB_Studio/">Website</a> · <a href="https://bib007.github.io/JWPUB_Studio/da/">Dansk hjemmeside</a> · <a href="https://github.com/Bib007/JWPUB_Studio/releases/latest">Stable download</a> · <a href="examples">Example projects</a> · <a href="https://github.com/Bib007/JWPUB_Studio/issues">Report an issue</a> · <a href="docs/compatibility.md">Compatibility</a> · <a href="#dansk">Dansk</a></p>

**Independent, unofficial project.** JW Library may reject personal publications or render them differently. Compatibility is not guaranteed.

![Studio editor showing an illustrated talk](docs/images/editor.png)

<p align="center"><img width="48%" alt="Welcome" src="docs/images/welcome.png"> <img width="48%" alt="Choose a language" src="docs/images/language.png"></p>

<details><summary>Update dialog with fictional release notes</summary>

![Studio update example](docs/images/update-example.png)

</details>

## Choose a download

**[v0.1.1 Stable](https://github.com/Bib007/JWPUB_Studio/releases/tag/v0.1.1)** · Choose your computer below. [SHA-256 checksums](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/SHA256SUMS.txt)

| Computer | Recommended | Alternative |
|---|---|---|
| Windows · Intel or AMD 64-bit | [Setup](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-Windows-x64-Setup.exe) | [Portable](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-Windows-x64-Portable.exe) |
| Windows · ARM64 | [Setup](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-Windows-arm64-Setup.exe) | [Portable](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-Windows-arm64-Portable.exe) |
| Mac · Apple Silicon | [DMG](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-macOS-arm64.dmg) | [PKG](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-macOS-arm64.pkg) |
| Mac · Intel | [DMG](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-macOS-x86_64.dmg) | [PKG](https://github.com/Bib007/JWPUB_Studio/releases/download/v0.1.1/JWPUB-Studio-macOS-x86_64.pkg) |

On Windows, check **Settings → System → About → System type**. Run Setup for a per-user installation or launch Portable directly. On Mac, check **About This Mac** for Chip or Processor. Open the DMG and drag the app to Applications, or use the PKG installer. These builds lack developer certificates and Apple notarization.

## From outline to publication

1. **Start with a draft.** Open TXT, Markdown or an editable .jwstudio file. Markdown has its own draft tab. Apply the draft before exporting.
2. **Edit visually.** Use headings, lists, custom text colors and Bible links. Insert a PNG or JPEG with Image. Put the cursor directly after an image and choose Image again to adjust width or alignment.
3. **Keep the original.** Save the project with embedded pictures. Back up files before opening them in older versions. The first example includes two offline illustrations.
4. **Export a copy.** Check the preview and optional quick-reference page. Test the resulting JWPUB on your own device. Two inline PNGs rendered in a [manual JW Library 15.3.1 test on Mac](docs/compatibility.md). Other clients and JPEG display remain experimental. A publication thumbnail is unverified.

## First launch and updates

Everyone sees the four-step guide once on the first v0.1.1 launch, including upgrades. Settings lets you reopen it, change language or disable daily update checks. Downloads open in your browser. Updates never install automatically.

**Interface** · Dansk, English, Deutsch, Español, Français, Italiano, Português (Brasil), Nederlands, Polski, Svenska, Norsk bokmål, Suomi, Українська and Русский. System dialogs may fall back to English. **Publication** · Danish and English. Switching the interface leaves an open project unchanged.

## Try a sample

![Fictional personal library design concept](docs/images/library-concept.svg)

These are original fictional outlines. The illustration is a concept, not a JW Library screenshot. Its artwork is illustrative only.

- [The gift of attention](examples/01.jwstudio) · 30-minute outline
- [When plans change](examples/02.jwstudio) · 30-minute outline
- [Small acts of courage](examples/03.jwstudio) · 30-minute outline
- [Learning through questions](examples/04.jwstudio) · teaching notes
- [Two short talks](examples/05.jwstudio) · two short talks

## Dansk

[Hent v0.1.1 Stable](#choose-a-download) til Windows eller Mac. På Windows kan du vælge mellem installation og en bærbar version. På Mac skal du vælge Apple Silicon eller Intel under **Om denne Mac**.

Åbn en tekstfil eller et af eksemplerne. Vælg brugerfladesprog under **Indstillinger** og publikationssprog i editoren. Vælg **Billede** for at indsætte en PNG eller JPEG. Gem som .jwstudio, så du kan redigere videre. Eksport til JWPUB er eksperimentel. Vi har set begge PNG-billeder i ét prøveforedrag i JW Library 15.3.1 på Mac. Biblioteksforsider er ikke bekræftet.

## Development

Use Python 3.13 in a virtual environment. Install with `python -m pip install -r requirements.txt pillow`. Run `python packaging/generate_artwork.py`, then `python packaging/copy_qt_translations.py` and `python app.py`. Run tests with `python -m unittest discover -s tests -v`. Generate the review captures with `python capture.py`.

## Official JW resources

These independent links are useful for personal study and checking scripture references:

- [JW.org — official website of Jehovah's Witnesses](https://www.jw.org/en/)
- [JW Library — official app information](https://www.jw.org/en/online-help/jw-library/)
- [Watchtower ONLINE LIBRARY (WOL)](https://wol.jw.org/en/wol/h/r1/lp-e)
- [Read the Bible online — jw.org](https://www.jw.org/en/library/bible/)
- [JW.org på dansk](https://www.jw.org/da/)
- [Watchtower ONLINE LIBRARY på dansk](https://wol.jw.org/da/wol/h/r9/lp-d)

These links do not imply endorsement or affiliation. JWPUB Studio does not redistribute official publications or Bible text.

## Credits

Export foundation: [thenights20/jwpub-toolkit](https://github.com/thenights20/jwpub-toolkit), MIT, copyright Dario Ragusa (see THIRD_PARTY_LICENSE.txt). The vendored toolkit files retain their original implementation.
