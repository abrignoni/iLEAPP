# PyInstaller spec for iLEAPP. Driven by packaging/build.py:
#
#   python packaging/build.py exe              one folder -> dist/iLEAPP/, and dist/iLEAPP.app on macOS
#   python packaging/build.py exe --onefile    one executable -> dist/ileapp, or dist/ileapp.exe
#
# One spec for every platform, building one executable, ileapp, from packaging/entrypoint.py:
# the window when it is started without arguments, the command line when it is given some.
# It replaced six specs, one per program and platform, each with its own copy of the
# hidden imports and its own copy of the version.
#
# ONEFILE comes from the ILEAPP_ONEFILE environment variable, which build.py sets, so a
# build never edits this file. What goes into the bundle, the version included, is decided
# in build.py, which this file loads; what is left here is the PyInstaller wiring.

import importlib.util
import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

ONEFILE = os.environ.get("ILEAPP_ONEFILE", "") == "1"   # set by build.py, never by editing

# Loaded under its own name: "build" is also the name of a PyPI package.
_driver_spec = importlib.util.spec_from_file_location("ileapp_build_driver",
                                                      Path(SPECPATH) / "build.py")
driver = importlib.util.module_from_spec(_driver_spec)
_driver_spec.loader.exec_module(driver)

VERSION = driver.read_version()
NUMERIC = driver.numeric_version(VERSION)

hiddenimports = driver.hidden_imports() + [
    # The vendored scripts/blackboxprotobuf imports google.protobuf internals, and the
    # artifacts reach PIL submodules its hook leaves out. A frozen build crashed on
    # startup without each of them.
    *collect_submodules("google.protobuf"),
    *collect_submodules("PIL"),
    # pycryptodome 4 imports an elliptic curve's module by name when the curve is first
    # used, which the analysis cannot follow. Its own test suite stays out.
    *collect_submodules("Crypto", filter=driver.ships_from_crypto),
]

a = Analysis(
    [str(driver.ENTRYPOINT)],
    pathex=[str(driver.ROOT)],
    binaries=driver.bundle_binaries() + driver.licenses.heicreader_binaries(),
    datas=driver.bundle_datas(),
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=driver.licenses.EXCLUDES,
    noarchive=False,
)
# Windows 10 and later always load the Universal C Runtime from the system, never a
# bundled copy (packaging/licenses.py).
a.binaries = driver.licenses.without_ucrt(a.binaries)
# The licence files of everything the bundle holds, written to build/licences/ and
# shipped in LICENSES/bundled/ (packaging/licenses.py).
a.datas += driver.licenses.collect_bundled((a.pure, a.scripts, a.binaries, a.datas),
                                           driver.APP, VERSION)
pyz = PYZ(a.pure)

exe_kwargs = dict(
    name=driver.EXE,
    # A console program, so the command line prints and returns its exit code. Started from
    # a terminal it keeps that terminal. Started without one, as from Explorer or the Start
    # menu, Windows 11 24H2 and later give it no console at all, because of the manifest
    # below. Older versions ignore that and open one, which hide-early hides. hide-early
    # alone is not enough: it can at most minimize a Windows Terminal window, the default on
    # current Windows 11 (PyInstaller's feature notes, and pyinstaller/pyinstaller#8022).
    console=True,
    hide_console="hide-early" if sys.platform == "win32" else None,
    strip=False,
    upx=False,
)

if sys.platform == "win32":
    from PyInstaller.utils.win32 import versioninfo as vi, winmanifest

    fields = driver.windows_version_fields(VERSION)
    exe_kwargs["icon"] = str(driver.ICO)
    exe_kwargs["manifest"] = driver.windows_manifest(winmanifest.create_application_manifest())
    exe_kwargs["version"] = vi.VSVersionInfo(
        ffi=vi.FixedFileInfo(filevers=fields["numbers"], prodvers=fields["numbers"],
                             mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0,
                             date=(0, 0)),
        kids=[
            vi.StringFileInfo([vi.StringTable("040904b0", [
                vi.StringStruct(key, value) for key, value in fields["strings"].items()])]),
            vi.VarFileInfo([vi.VarStruct("Translation", [1033, 1200])]),
        ])

if ONEFILE:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], runtime_tmpdir=None, **exe_kwargs)
else:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True,
              contents_directory=driver.CONTENTS, **exe_kwargs)
    coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name=driver.APP)

    if sys.platform == "darwin":
        # A .app around the one-folder build. PyInstaller signs it ad hoc while it builds,
        # so a Developer ID signature goes on after this, on the finished bundle.
        app = BUNDLE(
            coll,
            name=driver.macos_app().name,
            icon=str(driver.ICNS),
            bundle_identifier=driver.BUNDLE_ID,
            version=NUMERIC,
            info_plist={
                "CFBundleShortVersionString": NUMERIC,
                "CFBundleVersion": NUMERIC,
                "NSHighResolutionCapable": True,
                # console=True, which the command line needs, makes PyInstaller mark the
                # bundle background-only, and a background-only app has no Dock icon and
                # no menu bar while its window is open.
                "LSBackgroundOnly": False,
            },
        )
