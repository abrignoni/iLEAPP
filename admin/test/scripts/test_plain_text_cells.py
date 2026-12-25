"""The text an artifact stores carries no markup of its own.

Each artifact here once built a cell with <br> or <table>, and the same value went to LAVA and
the TSV. Each is run through the wrapper on a file made for the test, and the value is read back
from the LAVA database, the TSV and the page.
"""
import csv
import html
import importlib
import pathlib
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

import bencoding

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import OutputParameters  # pylint: disable=wrong-import-position

AMPERSAND = 'R&D <plans>'

TORRENT = {
    b'announce': b'http://tracker.example.com/a?x=1&y=2',
    b'creation date': 1700000000,
    b'info': {
        b'files': [{b'length': 10, b'path': [b'Docs', b'Sub', b'a & b.txt']},
                   {b'length': 20, b'path': [b'c.txt']}],
        b'name': AMPERSAND.encode(), b'piece length': 16384, b'pieces': b'\x01' * 20}}


class PlainTextCellsTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.stored = []
        self.logged = []
        Context.clear()
        lavafuncs.initialize_lava(self.tmpdir, self.tmpdir, 'fs')
        self._saved_log_paths = {name: getattr(OutputParameters, name) for name in vars(OutputParameters)
                                 if name.startswith('screen_output_file_path')}
        self.output_params = OutputParameters(self.tmpdir)
        Context.set_output_params(self.output_params)
        patcher = mock.patch('scripts.ilapfuncs.logfunc')
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        for name, value in self._saved_log_paths.items():
            setattr(OutputParameters, name, value)
        lavafuncs.lava_db.close()
        lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        lavafuncs.lava_db_path = None
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def source(self, relative):
        path = pathlib.Path(self.output_params.data_folder, relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def run_artifact(self, module_name, function_name, *paths):
        """The artifact's TSV rows, checked against LAVA, and its page."""
        module = importlib.import_module(f'scripts.artifacts.{module_name}')
        report_folder = pathlib.Path(self.output_params.output_folder_base, '_HTML', 'Probe Category')
        report_folder.mkdir(parents=True, exist_ok=True)
        seeker = types.SimpleNamespace(file_infos={}, directory=self.tmpdir)
        with mock.patch.object(module, 'logfunc', create=True) as log:
            getattr(module, function_name)([str(path) for path in paths], str(report_folder), seeker, True, 'UTC')
        self.logged = [str(call.args[0]) for call in log.call_args_list]
        pages = list(pathlib.Path(self.tmpdir).rglob('*.temphtml'))
        exports = list(pathlib.Path(self.tmpdir).rglob('*.tsv'))
        self.assertEqual((len(pages), len(exports)), (1, 1))
        with open(exports[0], encoding='utf-8-sig', newline='') as handle:
            rows = list(csv.DictReader(handle, delimiter='\t'))
        lavafuncs.lava_db.commit()
        stored = lavafuncs.lava_db.execute(f'SELECT * FROM "{function_name.lower()}"').fetchall()
        self.assertEqual(len(stored), len(rows))
        self.stored = [[str(value) for value in tuple(row)] for row in stored]
        return rows, pages[0].read_text(encoding='utf-8')

    def assert_cell(self, rows, column, expected, page=None):
        """`expected` is in the TSV and in LAVA; the page shows it escaped, one line per <br>."""
        self.assertEqual(rows[0][column], expected)
        self.assertIn(expected, self.stored[0])
        if page is not None:
            self.assertIn(f"<td>{html.escape(expected).replace(chr(10), '<br>')}</td>", page)

    def test_torrent_data(self):
        path = self.source('Download/x.torrent')
        path.write_bytes(bencoding.bencode(TORRENT))
        rows, page = self.run_artifact('torrentData', 'torrent_data', path)
        self.assert_cell(rows, 'Data', '\n'.join((
            'announce: http://tracker.example.com/a?x=1&y=2', 'creation date: 2023-11-14 22:13:20+00:00',
            'Path: Docs/Sub/a & b.txt, Size: 10', 'Path: c.txt, Size: 20', f'Name: {AMPERSAND}',
            'piece length: 16384')), page)

    def test_torrent_info(self):
        path = self.source('Download/x.torrent')
        path.write_bytes(bencoding.bencode(TORRENT))
        rows, page = self.run_artifact('torrentinfo', 'torrent_info', path)
        self.assert_cell(rows, 'Data', '\n'.join((
            'announce: http://tracker.example.com/a?x=1&y=2', 'creation date: 2023-11-14 22:13:20+00:00',
            'File: Docs/Sub/a & b.txt', 'Size: 10 bytes', 'File: c.txt', 'Size: 20 bytes', f'Name: {AMPERSAND}',
            'piece length: 16384')), page)

    def test_torrent_resume_info(self):
        path = self.source('Download/x.resume')
        path.write_bytes(bencoding.bencode({
            b'caption': AMPERSAND.encode(), b'creation date': 1700000000,
            b'info': {b'name': b'n', b'pieces': b'\x01'}, b'pieces': b'\x01'}))
        rows, page = self.run_artifact('torrentResumeinfo', 'torrent_resume_info', path)
        self.assert_cell(rows, 'Data', "caption: b'R&D <plans>'\ncreation date: 2023-11-14 22:13:20+00:00\nname: b'n'",
                         page)

    def test_unreadable_resume_file_does_not_lose_the_others(self):
        paths = [self.source(f'Download/{name}.resume') for name in 'abcde']
        paths[0].write_bytes(b'not bencoded')
        paths[1].write_bytes(bencoding.bencode([1, 2]) + b' ')
        paths[2].write_bytes(b'di1ei2ee ')
        paths[3].write_bytes(bencoding.bencode({b'caption': b'x', b'n': 1}))
        paths[4].write_bytes(b'd4:infod4:nameee ')
        paths = paths[3:] + paths[:3]
        rows, page = self.run_artifact('torrentResumeinfo', 'torrent_resume_info', *paths)
        self.assertEqual([row['Data'] for row in rows], ["caption: b'x'\nn: 1", 'name: '])
        self.assertEqual([line.replace('\\', '/').split(':')[0] for line in self.logged],
                         [f'Could not read Download/{name}.resume' for name in 'abc'])
        self.assertEqual([name for name in 'abcde' if f'{name}.resume' in page.split('<table')[0]], ['d', 'e'])


if __name__ == '__main__':
    unittest.main()
