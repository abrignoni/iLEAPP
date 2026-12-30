# Build and release

One driver, `packaging/build.py`, on every platform, in two phases so a signed build is
possible. It replaced six PyInstaller specs, one per program and platform, each with its own
hand-kept list of hidden imports and its own copy of the version.

    python packaging/build.py exe               phase 1: dist/iLEAPP/ holding ileapp; on macOS also dist/iLEAPP.app
    python packaging/build.py exe --onefile     phase 1: dist/ileapp, a single file; no installer from this
    python packaging/build.py smoke             run what phase 1 built (xvfb-run on Linux)
    python packaging/build.py installer         phase 2: Windows dist/iLEAPP-Setup-<v>.exe, macOS dist/iLEAPP-<v>.dmg,
                                                Linux dist/iLEAPP-<v>.AppImage
    python packaging/build.py installer --sign-tool NAME
                                                Windows: Inno Setup signs the installer and the uninstaller
    python packaging/build.py all               both phases, unsigned; refuses --sign-tool and --onefile
    python packaging/build.py verify PATH ...   a signature is present and valid; --subject checks the signer

## One executable, the window or the command line

The spec builds `packaging/entrypoint.py`, not `ileapp.py` or `ileappGUI.py`, which stay the
way to run from source. The result is one executable, `ileapp`, and there is no `ileappGUI`
in a build. Started without arguments, as a double-click, the Start menu or the Finder
start it, it opens the window. Given arguments it is the command line, exactly as before,
so tools that run `ileapp -t fs -i ... -o ...` see no change. Where no window can open
(Linux with no display, as over SSH) it prints the command line's help.

It is a console program. On Windows its manifest asks for no console of its own
(`consoleAllocationPolicy` `detached`, added by `windows_manifest()` in `build.py`), so a
double-click opens only the window; started from a terminal it uses that terminal. Windows
reads that from 11 24H2 (build 26100) on. Older versions open a console, which
`hide_console="hide-early"` hides, except that a Windows Terminal window is at most
minimized. With no console Python sets `sys.stdout` and `sys.stderr` to `None`, so
`entrypoint.py` points them at the null device before anything else is imported. A program
it starts would get a console window of its own, so one that a run starts needs
`CREATE_NO_WINDOW`, as the unified log parser has in `scripts/unifiedlogs.py`. On macOS it
is the bundle's own executable, `iLEAPP.app/Contents/MacOS/ileapp`. `console=True` makes
PyInstaller mark the bundle `LSBackgroundOnly`, which leaves the window without a Dock icon
or menu bar, so the spec sets it back to false.

The bundle identifier is `org.leapps.iLEAPP`. It replaced `4n6.brigs.iLEAPP`, the earlier
GUI bundle's, so macOS treats the two as different apps: permissions granted to the old
one, Full Disk Access included, have to be granted again.

`scripts/lavafuncs.py` records `leapp_mode` from the script name from source and, in a
build, from whether a `*leappGUI` module was loaded, which only the window's path does.
That file is shared across the LEAPPs; the check is written so it holds for all of them.

## What goes into the bundle

Decided in `build.py`, which the spec loads, so it is tested without running PyInstaller
(`admin/test/scripts/test_packaging_build.py`, which also exec's the spec with PyInstaller
stubbed out).

- `scripts/`, `leapp_functions/`, `assets/` and `data/` ship as files, without `__pycache__`.
  The plugin loader reads the artifacts from `scripts/artifacts` as source, the report copies
  `scripts/_elements`, the window loads its images from `assets/`, and `leapp_functions`
  reads `data/leapp_config.json` (name, palette, input types) as soon as it is imported.
- **Every artifact module is also a hidden import.** Shipped as source, the artifacts were
  invisible to PyInstaller's analysis, and everything they imported had to be listed by
  hand; three startup crashes came from that list (google.protobuf, PIL, leapp_functions).
  Now their imports are followed. What it still cannot follow is a module imported by a
  name built at run time, and an artifact whose file name is not a valid module name
  (`kleinanzeigen.de.py`), which ships and loads but is not analysed.
- `google.protobuf` and `PIL` are still collected whole, for the vendored blackboxprotobuf
  and the PIL plugins the hook leaves out.
- `Crypto` (pycryptodome) is collected whole too, without its test suite: version 4 imports the
  module of an elliptic curve by a name built at run time.
- The Unified Log parser, when `admin/scripts/fetch_unifiedlog_iterator.py` has put it in
  `bin/`, as a binary at `bin/` (only binaries keep their execute bit), never without its
  Apache-2.0 licence and its third-party notices. `scripts/unifiedlogs.py` looks for it at
  `sys._MEIPASS/bin`. Without it the build still succeeds.

## Signing goes between the phases

Sign `ileapp.exe` in `dist/iLEAPP/`, or codesign `dist/iLEAPP.app`, after phase 1 and
before phase 2, or the installer ships an unsigned executable inside a signed wrapper.
`all` refuses `--sign-tool` for exactly that reason. PyInstaller signs every macOS build
ad hoc; a Developer ID signature replaces that one. `verify` is the last step before
anything is uploaded.

On Windows, `release.yml` signs with Azure Artifact Signing, not with `--sign-tool`, in a
job of its own: Azure's signing action does not run on Windows on ARM, so one x64 job signs
the executables of both architectures. It waits for `build-windows` only; macOS and Linux are
built in `build`, and the release needs both jobs and `check-windows`. Windows releases ship only the single-file
`dist/ileapp.exe`, so that is the one file signed for each. `bin/unifiedlog_iterator.exe`,
packed inside it, is never signed on its own: it is Mandiant's binary. Signing appends to
the executable and the single file finds its archive by reading from its end, so
`check-windows` runs each signed file on its own architecture: `--version` and
`--selfcheck` have to answer as they did unsigned, and a run over an empty extraction has
to write a report. The whole `smoke` runs before signing only. `build.py installer
--sign-tool` still works on Windows for a local build; releases do not use it.

## What the driver guarantees

The version is read from `data/leapp_config.json` and passed to the spec (the
Windows version resource, the bundle's `Info.plist`) and to Inno Setup; `installer.iss`
refuses to compile without it. Windows and macOS take only numbers there, so
`2026.4.2-dev` becomes `2026.4.2` in those fields. `ONEFILE` reaches the spec through
`ILEAPP_ONEFILE`; the spec is never edited by a build. PyInstaller and dmgbuild are pinned
in `packaging/requirements-build.txt`, which phase 1 installs with `requirements.txt`.
Every artifact is asserted to exist after the step that makes it; an exit code is not
evidence. `--clean` removes `build/` and the driver's own output in `dist/`, never the rest
of `dist/`, where release archives get made by hand.

`dist/ileapp` and `dist/iLEAPP/` are the same path on a case-insensitive file system, the
default on macOS, and PyInstaller's `--noconfirm` deletes whatever is there. The driver
refuses to build one layout over the other; `--clean` is the explicit way.

## What `smoke` checks, and why each

`--version` against `data/leapp_config.json`; a run over an empty extraction, which loads
and runs every artifact and writes a report; a run over the NTFS raw fixture, whose log has
to show the walk; a run over a made-up Find My record, whose artifact has to end `Complete`
with 7 rows, because an artifact that fails leaves the exit code at 0; the bundled parser, run from where the app looks for it, with its
licence and notices beside it (read from the archive inside the executable for
`--onefile`); and `ileapp --selfcheck`, which takes the window's path, starts Tk, loads the
images from `assets/` and every artifact, then exits before drawing a window. The
self-check reports how many artifacts it loaded and `smoke` compares that with the count
from source, which is how a module missing from the build shows up. On Linux it also
starts `ileapp` with no arguments and no display, which must print the command line's
help. On macOS all of it runs against the `.app`, the layout that ships, not the one-folder
build beside it.

On Windows `smoke` also starts the build the way Explorer does, with
`packaging/windows_start.py` run by `pythonw.exe`: the parent has no console, and the build
is given no output handles. Within 180 seconds the build's own window has to open, stay open
and, on build 26100 or later, be alone: no terminal window, and no console for one to show.
Older versions ignore the manifest setting, so there `smoke` prints `SKIP` for the terminal
and checks only the window. The window that is shown transparent for a moment to measure the
screen, and hidden again while the program loads, does not count. `smoke` then closes the
window and ends only what it started: the helper, the build and the build's child are in one
Windows job, which ends with the helper. The other checks capture output, so none of them
can see either failure: without `give_output_somewhere_to_go()` no window opens, and without
the manifest setting the build has a console. That console is the steadier sign of the two:
on GitHub's `windows-latest` a terminal window opened for it, on `windows-11-arm` none was
seen. Terminals opened for other programs are not counted.

Measured on 2026-09-27, macOS arm64, Python 3.14.7, PyInstaller 6.22.3: phase 1 in 42 s,
`smoke` in 9 s, 1,208 artifacts loaded by the build and from source, a 145 MB bundle, a
63 MB disk image, and a 59 MB `--onefile` executable.

## What is and is not wired up

Windows (x64 and ARM64): releases ship only a `--onefile` build, zipped alone as the
portable download so it keeps the name `ileapp.exe` that the docs and calling tools use.
There is no installer since 2026-10-10: it was a second file to sign, as well as the
folder build inside it. The cost is that the single file unpacks itself to `%TEMP%` on
every start, so it is slower to start and blocked where AppLocker or WDAC forbid running
programs from `%TEMP%`; the footer sends those users to the source. Rehearsals dispatched
by hand are signed too; `test_builds.yml` signs nothing. The portable zip used to hold the folder build, whose `_internal`
directory confused users; the releases before 2026-09-28 were single files too. The
Inno Setup script and `build.py installer` remain for local builds.
macOS (Apple silicon and Intel): `.app` and `.dmg`. The `.dmg` is
laid out by dmgbuild from `packaging/dmg_settings.py`: the app and an Applications link
either side of the arrow on `packaging/dmg_background.png`. The settings place the icons
for that 960x540 image, so a new background keeps its size and its arrow where it is.
The background of 2026-10-01 moved the arrow 44 points right (88 pixels on the @2x image),
to a centre at x=479, and the icons with it, from (260, 290) and (610, 290) to (304, 290)
and (654, 290). A test finds the arrow on the background and requires the two icons to
straddle it, so a background that moves it again fails there rather than on a Mac.
`dmg_background@2x.png` beside it, at exactly 1920x1080, is what a Retina screen shows:
dmgbuild finds it by name and joins the two into one TIFF with `tiffutil
-cathidpicheck`, which refuses a pair that is not exactly 1x and 2x. Without it the
background is scaled up and blurred on every Retina Mac. Export both from the source;
upscaling the 1x brings the blur back.
Linux (x64 and ARM64): the folder build and an AppImage, made by appimagetool 1.9.1 with the
type2 runtime 20251108, both pinned by digest in `build.py` and run with
`APPIMAGE_EXTRACT_AND_RUN` so the build machine needs no FUSE. The finished AppImage is run
once and has to report the version. Linux builds are made on Ubuntu 22.04 for its glibc
2.35. `test_builds.yml` builds and smoke-tests all six legs weekly, on dispatch, and on pull
requests that touch packaging.

`release.yml` runs the same steps when a `v*` tag is pushed, refuses a tag that is not
`v` + the `version` in `data/leapp_config.json`, names the assets `iLEAPP-<version>-<platform>-<arch>`
 (portable.zip on Windows, .dmg on macOS, .AppImage on Linux; no Linux .tar.gz), adds
`SHA256SUMS.txt`, and creates a **draft** release; publishing is a click. Dispatched by
hand, it builds the assets without creating a release. `.github/release-footer.md` is
appended to the notes. macOS is signed with a Developer ID, smoke-tested again as signed
(the hardened runtime is what breaks a frozen app), notarised and stapled when the
`MACOS_CERT_P12`, `MACOS_CERT_PASSWORD`, `MACOS_SIGN_IDENTITY`, `MACOS_TEAM_ID`,
`MACOS_NOTARY_KEY`, `MACOS_NOTARY_KEY_ID` and `MACOS_NOTARY_ISSUER_ID` secrets are set.
A tag refuses to publish without them, and the macOS legs check that first, before
building; a dispatched rehearsal builds unsigned. The footer tells users the disk images
are notarised, which holds only because of that refusal.

Windows is signed with the owner's Azure account: signing account `leappsigning`,
certificate profile `leapps-public`, publisher Alexis Brignoni. `sign-windows` signs in with
GitHub's own OpenID Connect token, so there is no stored key. Azure accepts only the subject
`repo:abrignoni/iLEAPP:environment:signing`, so renaming the repository or the environment
stops signing. The `signing` environment admits `main` and `v*` tags, and holds
`AZURE_CLIENT_ID`, `AZURE_TENANT_ID` and `AZURE_SUBSCRIPTION_ID`. `AZURE_SIGNING_ACCOUNT`,
`AZURE_SIGNING_ENDPOINT` and `AZURE_SIGNING_PROFILE` are repository variables, because a
job's `if` is read before its environment. A tag refuses to build without
`AZURE_SIGNING_ACCOUNT`, since the footer says Windows is signed. A rehearsal without it
leaves the zips as `unsigned-*`, and the release takes `assets-*` only. To rehearse from
another branch, add the branch to the environment first and remove it afterwards.

Certificates last three days and Azure renews them by itself, so the timestamp is what
keeps a signature good, and `check-windows` fails a signature without one. The identity
behind them has to be renewed in the Azure portal before 13 December 2027.

Anyone with write access can push a `v*` tag, and so sign. The owner can restrict who
creates those tags with a ruleset, or require a reviewer on the `signing` environment.

These names replaced the per-program downloads (`ileappGUI-v*-Windows_x86_64.zip` and the
like), which leapps.org and the README linked to. Tools such as Autopsy run `ileapp` from a
release, and the footer tells them what changed for them: the Windows zip holds one file
again and there is no Windows installer, the macOS executable needs its folder, and
`ileappGUI` is gone. Keep that note while those names are new.
