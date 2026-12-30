"""The HTML report has a copy of every media file, in _HTML/media.

On Windows the entry points put \\\\?\\ before the output folder. With that prefix Windows does not
take / for a separator, so a path that is joined with one is not found. The first test uses the
prefix on Windows, and can fail for that reason only there.
"""
import os
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import ilapfuncs, lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir  # pylint: disable=wrong-import-position

CONTENT = b'%PDF-1.4 made up for this test'


class HtmlMediaCopyTests(unittest.TestCase):

    def setUp(self):
        self.tmpdir = os.path.realpath(tempfile.mkdtemp())
        prefix = '\\\\?\\' if os.name == 'nt' else ''
        self.report = prefix + os.path.join(self.tmpdir, 'report')
        self.input = os.path.join(self.tmpdir, 'input')
        folders = {'data_folder': os.path.join(self.report, 'data'),
                   'media_folder': os.path.join(self.report, 'media'),
                   'html_media_folder': os.path.join(self.report, '_HTML', 'media')}
        for folder in (self.input, *folders.values()):
            os.makedirs(folder)
        lavafuncs.initialize_lava(self.report, self.report, 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(output_folder_base=self.report, **folders))
        Context.set_module_name('test_module')
        Context.set_artifact_name('Test Artifact')
        self.html_media_folder = folders['html_media_folder']

    def tearDown(self):
        if lavafuncs.lava_db is not None:
            try:
                lavafuncs.lava_db.close()
            except sqlite3.ProgrammingError:
                pass
            lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        Context.clear()
        Context.set_output_params(None)
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_a_media_file_is_copied_for_the_html_report(self):
        with open(os.path.join(self.input, 'made.pdf'), 'wb') as made:
            made.write(CONTENT)
        seeker = FileSeekerDir(self.input, os.path.join(self.report, 'data'))
        Context.set_seeker(seeker)
        found = seeker.search('*/made.pdf')
        Context.set_files_found(found)

        self.assertIsNotNone(ilapfuncs.check_in_media(found[0]))

        copies = os.listdir(self.html_media_folder)
        self.assertEqual(len(copies), 1)
        with open(os.path.join(self.html_media_folder, copies[0]), 'rb') as copy:
            self.assertEqual(copy.read(), CONTENT)

    def test_a_media_file_that_is_not_there_is_logged_once(self):
        with mock.patch.object(ilapfuncs, 'logfunc') as log:
            for _ in range(2):
                ilapfuncs._html_media_copy('media/gone.jpg')  # pylint: disable=protected-access

        self.assertEqual(log.call_count, 1)
        self.assertIn('media/gone.jpg', log.call_args.args[0])
        self.assertEqual(os.listdir(self.html_media_folder), [])


if __name__ == '__main__':
    unittest.main()
