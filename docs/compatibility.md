# v0.1.1 validation notes

## Migration and privacy

QSettings retains the original organization and application names. All profiles lacking the dedicated intro/0.1.1 flag see the wizard. Pending page and language survive cancellation. Closing first run exits before opening a document. Finish records onboarding_completed_version and the flag independently of the installed version. Settings can replay it. No project migration is required. An older editor may silently strip embedded pictures, so keep illustrated originals separate.

Automatic checks use the public GitHub latest-release endpoint at most daily in a background thread. GitHub receives ordinary connection metadata. Disable checks under Settings. Only release tags with three numeric components qualify. Notes are plain text. Download opens a browser and requires an exact repository URL and asset name, otherwise the tag page opens. This does not authenticate the binary. Skip applies to automatic checks only.

## Media path

1. The visual editor stores PNG/JPEG data URIs inside the existing JSON html field. Original bytes may include camera metadata. Remove private metadata before adding a photo. Maximum 4 MiB and 8 megapixels each, 12 occurrences and 24 megapixels overall.
2. Rich rendering drops external image paths. Only validated raster payloads pass to the document. Markdown image links become alt text. The export path keeps validated data URIs for display and adds SHA-256-based data-resource names. These are Studio bookkeeping attributes. Internal files are deduplicated. Inline copies increase package size.
3. The outer ZIP contains manifest.json and contents. The inner ZIP contains the SQLite database and image files at its root. The creator records Multimedia.FilePath and MimeType and links DocumentMultimedia to the current document immediately after insertion, before the optional scripture index. Database and contents hashes are checked separately.
4. The bundled creator initializes publication.images to an empty list. No verified mapping to a user-selected library thumbnail has been established. A picture at the start of document zero is ordinary body content. No cover picker ships. To establish support, compare an authorized known-good personal sample with a control, then test both imports in a clean JW Library profile and record platform, version, thumbnail after restart and in-document rendering.

Internal tests inspect encrypted document round trips, colors, media, ordering and links. On 14 December 2026 a manual A/B test in JW Library 15.3.1 (618027), iPad app on macOS 26.7.3 arm64, used the English “The gift of attention” fixture from CI run 49287071442. Import and the scripture index worked. Two relative PNG src paths produced broken images despite valid database links and hashes. Repackaging that same fixture with the same symbol, refreshed hashes, inline PNG data and data-resource attributes showed both original landscapes between the intended sections. The blue italic conclusion and James 1:19 link were visible. The exporter now replicates the tested markup. This was a targeted fixture comparison. JPEG display, cover display and other clients remain unverified.

## Packaging

The matrix requests CPython 3.13, PySide6, PyInstaller, Pillow and the project requirements on matching GitHub runners. pip check validates resolved dependencies. Pure Python dependencies are exercised by the test suite. Native Qt and cryptography are exercised by editor and export tests. No emulation or personal hardware test is claimed. Runner success is evidence for its own OS image only. Older supported OS versions need separate testing before raising dependency minimums.

Windows uses Inno Setup for architecture-specific payloads. The PE Machine check covers the portable and silently installed application. The setup bootstrapper can use a different architecture. Windows ARM64 initially lacked OpenSSL for the cryptography source build ([log](https://github.com/Bib007/JWPUB_Studio/actions/runs/49284806414/job/151636584653)). CI provisions static ARM64 OpenSSL via vcpkg. If unavailable, use a native ARM64 runner with MSVC, Rust, Perl, NASM and a prebuilt matching OpenSSL development tree and OPENSSL_DIR. Never rename an x64 executable.

macOS runs lipo on the .app executable, mounted DMG payload and expanded PKG payload. Offscreen startup is tested with temporary settings. PKG expansion does not test privileged installation or Gatekeeper.

No signing credentials are configured. Before trusted distribution, use [SignTool](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool) to sign and timestamp the Windows payload before packaging, then the installer. On macOS sign nested code and the app with Developer ID Application and hardened runtime, sign the PKG with Developer ID Installer, then [notarize](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution) and staple the distributed containers. Keep all identities and tokens out of pull request builds.

The release page remains unchanged. Use the README table in release notes only for artifacts verified at the approved commit.
