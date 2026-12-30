"""
The link to the artifact catalog on leapps.org, in the window and on the first page of the report.
No window is opened, and nothing here depends on one LEAPP's configuration.
"""

import inspect
import os
import re
import shutil
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from leapp_functions import leapp  # pylint: disable=wrong-import-position
from leapp_functions.app.gui import artifacts, custom_widgets  # pylint: disable=wrong-import-position
from leapp_functions.catalog import (CATALOG_TEXT, CATALOG_WEBSITE,  # pylint: disable=wrong-import-position
                                     catalog_note)
from scripts import report  # pylint: disable=wrong-import-position

# The tools the page knows, by the id it reads from ?tool=
TOOLS = ("ileapp", "aleapp", "rleapp", "vleapp", "dleapp")
# What makes a browser fetch something without a click
LOADED = {"src", "srcset", "poster", "data", "background"}


class Page(HTMLParser):
    """ The links of a page, and the addresses it loads by itself. """

    def __init__(self, text):
        super().__init__()
        self.links, self.loaded = [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        """ Sort the addresses of a tag. """
        for name, value in attrs:
            if name in LOADED or (name == "href" and tag == "link"):
                self.loaded.append(value)
        if tag == "a":
            self.links.append(dict(attrs))


class Address(unittest.TestCase):
    """ The address of the catalog. """

    def test_the_page_knows_the_tool(self):
        """ The name in the address is this LEAPP's, as the page spells it. """
        address, tool = CATALOG_WEBSITE.split("?tool=")
        self.assertEqual(address, "https://leapps.org/artifacts")
        self.assertEqual(tool, leapp.name.lower())
        self.assertIn(tool, TOOLS)


class Window(unittest.TestCase):
    """ The link of the Artifacts screen. """

    def test_only_a_click_or_a_key_opens_the_browser(self):
        """ Building the line opens nothing; a click, Return and Space open the catalog. """
        with mock.patch.object(artifacts.tk.Frame, "__init__", return_value=None), \
                mock.patch.object(artifacts.CatalogLine, "columnconfigure"), \
                mock.patch.object(artifacts.tk, "Label") as label, \
                mock.patch.object(artifacts, "Caption") as caption, \
                mock.patch.object(custom_widgets.webbrowser, "open_new_tab", return_value=True) as opened:
            artifacts.CatalogLine(None, mock.MagicMock())
            opened.assert_not_called()
            self.assertEqual(label.call_args.kwargs["text"], CATALOG_TEXT)
            self.assertIn(catalog_note("this version"), caption.call_args.args)
            bound = dict(call.args for call in label.return_value.bind.call_args_list)
            self.assertEqual(set(bound), {"<Button-1>", "<Return>", "<space>"})
            for action in bound.values():
                opened.reset_mock()
                action(None)
                opened.assert_called_once_with(CATALOG_WEBSITE)

    def test_no_browser_is_said(self):
        """ The address is shown when no browser could be opened. """
        with mock.patch.object(custom_widgets.webbrowser, "open_new_tab", return_value=False), \
                mock.patch.object(custom_widgets.messagebox, "showerror") as shown:
            custom_widgets.open_in_browser(None, CATALOG_WEBSITE)
        self.assertIn(CATALOG_WEBSITE, shown.call_args.args[1])


class Report(unittest.TestCase):
    """ The first page of the report. """

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        logs = Path(self.folder, "_HTML", "_Script_Logs")
        logs.mkdir(parents=True)
        for name in ("DeviceInfo", "Screen_Output", "ProcessedFilesLog", "Lava_only_artifacts_log"):
            (logs / f"{name}.html").write_text("", encoding="utf8")

    def first_page(self, lava_only):
        """ The text of the first page. """
        known = inspect.signature(report.create_index_html).parameters
        extra = {"lava_only": lava_only} if "lava_only" in known else {}
        report.create_index_html(self.folder, 1, "00:00:01", "zip", "/cases/x.zip", "", {}, None, **extra)
        return Path(self.folder, "_HTML", "index.html").read_text(encoding="utf8")

    def test_the_link_is_there_once_with_its_line(self):
        """ With and without the tab of the LAVA only artifacts. """
        for lava_only in (False, True):
            with self.subTest(lava_only=lava_only):
                text = self.first_page(lava_only)
                links = [link for link in Page(text).links if link.get("href") == CATALOG_WEBSITE]
                self.assertEqual(len(links), 1)
                self.assertEqual(links[0]["rel"], "noopener noreferrer")
                # The page's script handles the clicks on .nav-link and adds ?navpos= to the address
                self.assertNotIn("nav-link", links[0].get("class", ""))
                self.assertEqual(text.count(catalog_note("the version that made this report")), 1)

    def test_the_page_loads_nothing_from_the_net(self):
        """ Everything the page loads is in the report's folder. """
        loaded = Page(self.first_page(False)).loaded
        self.assertTrue(loaded)
        self.assertEqual([address for address in loaded if re.match(r"\s*(?:[a-z]+:)?//", address, re.I)], [])
        elements = Path(os.path.dirname(report.__file__), "_elements")
        for address in loaded:
            self.assertTrue((elements.parent / address).exists(), address)


if __name__ == "__main__":
    unittest.main()
