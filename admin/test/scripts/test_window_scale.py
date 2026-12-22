"""The window on a Windows display with a scale: drawn at that scale, not stretched by Windows."""

import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from PIL import Image

from leapp_functions import leapp  # pylint: disable=wrong-import-position
from leapp_functions.app.gui import images, scale  # pylint: disable=wrong-import-position

GUI = ROOT / "leapp_functions" / "app" / "gui"
# A distance written as a bare number, which would stay small on a scaled display
BARE = re.compile(r"\b(?:padx|pady|ipadx|ipady|padding|minsize|wraplength|highlightthickness|"
                  r"thickness|arrowsize|spacing[123]|lmargin[12])=(?:[1-9]|\((?:[^()]*[(, ])?[1-9]\d*[,) ](?!\*))")
SCALED = re.compile(r"\bpx\(\d+\)")


def windll(dpi=120, refused=False, absent=False, unknown=False):
    """ The Windows libraries, at a number of pixels per inch. """
    libraries = mock.Mock()
    libraries.user32.GetDpiForSystem.return_value = dpi
    if refused:
        libraries.shcore.SetProcessDpiAwareness.side_effect = OSError("access denied")
    if absent:
        libraries.user32 = mock.Mock(spec=[])
        libraries.shcore = mock.Mock(spec=[])
    if unknown:
        libraries.user32 = mock.Mock(spec=[])
    return libraries


class Factor(unittest.TestCase):
    """ The scale of the display, as the window uses it. """

    def factor(self, **how):
        """ The factor on a Windows with these libraries. """
        libraries = windll(**how)
        with mock.patch.object(scale.ctypes, "windll", libraries, create=True):
            return scale.factor("win32"), libraries

    def test_the_scale_is_declared_and_followed(self):
        for dpi, expected in ((96, 1), (120, 1.25), (144, 1.5), (192, 2)):
            found, libraries = self.factor(dpi=dpi)
            self.assertEqual(expected, found)
            libraries.shcore.SetProcessDpiAwareness.assert_called_once_with(scale.SYSTEM_AWARE)

    def test_already_declared_still_follows_the_scale(self):
        self.assertEqual(1.25, self.factor(refused=True)[0])

    def test_a_windows_without_it_keeps_the_sizes(self):
        self.assertEqual(1, self.factor(absent=True)[0])

    def test_a_scale_that_cannot_be_read_is_not_declared(self):
        found, libraries = self.factor(unknown=True)
        self.assertEqual(1, found)
        libraries.shcore.SetProcessDpiAwareness.assert_not_called()

    def test_other_systems_keep_the_sizes(self):
        for platform in ("darwin", "linux"):
            self.assertEqual(1, scale.factor(platform))


class Sizes(unittest.TestCase):
    """ px(), and its use in the window. """

    def test_sizes_grow_with_the_scale(self):
        with mock.patch.object(scale, "FACTOR", 1.25):
            self.assertEqual([0, 1, 20, 1250], [scale.px(size) for size in (0, 1, 16, 1000)])
        with mock.patch.object(scale, "FACTOR", 1):
            self.assertEqual([0, 1, 16, 1000], [scale.px(size) for size in (0, 1, 16, 1000)])

    def test_a_small_logo_grows_with_the_scale_and_a_large_one_fits(self):
        for factor, size, expected in ((1, (32, 32), (32, 32)), (2, (32, 32), (64, 64)),
                                       (2, (300, 100), (400, 133)), (2, (900, 300), (400, 133)),
                                       (1, (900, 300), (400, 133))):
            with mock.patch.object(images, "FACTOR", factor):
                self.assertEqual(expected, images.fitted(Image.new("RGB", size), 400, 240).size)

    def test_the_large_logo_is_shipped(self):
        with Image.open(images.ELEMENTS / f"{leapp.name}_banner.png") as banner, \
                Image.open(images.ASSETS / f"{leapp.name}_logo.png") as logo:
            self.assertGreaterEqual(banner.height, 2 * logo.height)
            self.assertAlmostEqual(logo.width / logo.height, banner.width / banner.height, delta=0.05)

    def test_no_distance_is_a_bare_number(self):
        for text in ("padx=8", "pady=(8, 0)", "pady=(0, 8)", "pady=(4 if row else 0, 0)", "padding=(18, 7)"):
            self.assertRegex(text, BARE)
        for path in [*GUI.glob("*.py"), *ROOT.glob("*leappGUI.py")]:
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                self.assertNotRegex(SCALED.sub("scaled", line), BARE, f"{path.name}:{number} needs px()")


if __name__ == "__main__":
    unittest.main()
