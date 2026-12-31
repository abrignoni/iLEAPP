
---

## Which file to download

| Platform | File |
|---|---|
| Windows 10 or 11, 64-bit Intel or AMD | `-windows-x64-portable.zip` |
| Windows 11 on ARM | `-windows-arm64-portable.zip` |
| macOS, Apple silicon | `-macos-arm64.dmg` |
| macOS, Intel | `-macos-x64.dmg` |
| Linux, 64-bit Intel or AMD | `-linux-x64.AppImage` |
| Linux on ARM | `-linux-arm64.AppImage` |

Every download holds one program, `ileapp`. Started without arguments, from the
Applications folder or a double-click, it opens the window. Given arguments in a terminal,
it is the command line. On macOS the command line is inside the app:

```bash
/Applications/iLEAPP.app/Contents/MacOS/ileapp --help
```

**For tools that run iLEAPP themselves.** The options and output of `ileapp`
are those of earlier releases. From v2026.5.1 it exits 1 when it refuses to run or a
run fails, where it exited 0 before. There is no `ileappGUI` any more, since `ileapp`
without arguments opens the window. On Windows the zip holds the whole program as one
file, `ileapp.exe`, which can be put wherever the tool expects it; there is no installer.
The executable inside the macOS app needs the folder it came in; on Linux the AppImage is
the whole program.

**`ileapp.exe` on Windows** unpacks itself to a temporary folder each time it starts, so it
takes a few seconds to start, and it does not run where a policy (AppLocker, WDAC) forbids
running programs from the temporary folder. There, run iLEAPP from source; the README has
the steps.

## First launch

The macOS disk images are signed with a Developer ID and notarised by Apple, so they open
without a warning.

`ileapp.exe` on Windows is signed, and Windows shows Alexis Brignoni as its publisher.
SmartScreen may still say "Windows protected your PC" while a release is new. Check that
the publisher is that name, then choose More info and Run anyway.

On Linux, make the AppImage executable once (`chmod +x iLEAPP-*.AppImage`). It needs FUSE
to start; where FUSE is not available, run it with `--appimage-extract-and-run`.

If you would rather not clear a warning, run from source instead; the README has the steps.

## Verify what you downloaded

`SHA256SUMS.txt` covers every file in this release. On macOS or Linux, from the folder you
downloaded into:

```bash
grep <the file you downloaded> SHA256SUMS.txt | shasum -a 256 -c -
```

Use `sha256sum` in place of `shasum -a 256` on Linux. On Windows, in PowerShell:

```powershell
(Get-FileHash -Algorithm SHA256 .\<the file you downloaded>).Hash
```

and compare it with the line in `SHA256SUMS.txt`, which is lower case.

## Linux

The build is made on Ubuntu 22.04, so it needs glibc 2.35 or newer and will not start on
an older distribution.

## HEIC images

iLEAPP shows HEIC images with the decoder of the computer it runs on. Without one, the original
file is attached instead and the log says so. macOS has one. On Windows, install the HEIF Image
Extensions and the HEVC Video Extensions from the Microsoft Store. On Linux, install libheif 1.x
with its HEVC plugin (Ubuntu 24.04, Debian 13 and newer: `libheif1` and `libheif-plugin-libde265`.
Ubuntu 22.04 and Debian 12: `libheif1`. Fedora: `libheif-freeworld`, from RPM Fusion).

## Third-party licences

iLEAPP's own code is MIT. To show HEIC images the packaged programs include heicreader, which is
MIT and built from MIT, BSD-3-Clause and Apache-2.0 code. The licence texts are in the `LICENSES` folder
inside every download and in `LICENSES/THIRD-PARTY-NOTICES.md` in the repository.
`LICENSES/bundled/` in every download holds the licence of each Python package the program
carries and of each library it takes from the build machine, and its index names the ones under copyleft terms, such as simplekml (LGPL), with a
link to their source.

## Code signing policy

The [code signing policy](https://github.com/abrignoni/iLEAPP#code-signing-policy) covers
Windows signing, team roles and privacy.
