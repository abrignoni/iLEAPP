"""The long form of a Windows path, which has no limit of 260 characters.

It is \\\\?\\C:\\... on a drive and \\\\?\\UNC\\server\\share\\... on a network share. Without the second
one, a report on a share missed every evidence file whose full path passed 260 characters
(https://github.com/abrignoni/iLEAPP/issues/3619). What is shown never has the prefix.
"""
import pathlib
import sys
import types
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from leapp_functions.app import run_worker  # pylint: disable=wrong-import-position
from leapp_functions.app.platform import long_path, short_path  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

SHARE = r'\\server\share\case'
LONG_SHARE = r'\\?\UNC\server\share\case'


class LongPathTests(unittest.TestCase):
    """The text of the paths, on every system."""

    def test_a_full_path_gets_the_prefix_and_loses_it(self):
        for path, long in ((r'C:\case', r'\\?\C:\case'), (SHARE, LONG_SHARE),
                           ('C:\\', '\\\\?\\C:\\'), (r'\\localhost\C$\a b', r'\\?\UNC\localhost\C$\a b')):
            with self.subTest(path=path):
                self.assertEqual(long_path(path), long)
                self.assertEqual(long_path(path.replace('\\', '/')), long)
                self.assertEqual(long_path(long), long)
                self.assertEqual(long_path(long.replace('\\', '/')), long)
                self.assertEqual(short_path(long), path)
                self.assertEqual(short_path(path), path)

    def test_what_windows_would_not_resolve_after_the_prefix_is_resolved_before(self):
        self.assertEqual(long_path(r'\\server\share\\a\..\case' + '\\'), LONG_SHARE)
        self.assertEqual(long_path(r'C:\\a\.\case'), r'\\?\C:\a\case')

    def test_another_path_stays_as_it_is(self):
        for path in ('', 'x', r'in\case', 'in/case', '/Volumes/case', r'C:case', r'\\.\PhysicalDrive1',
                     r'\\?\Volume{0}\case'):
            with self.subTest(path=path):
                self.assertEqual(long_path(path), path)
                self.assertEqual(short_path(path), path)

    def test_the_window_gives_both_folders_the_prefix(self):
        worker = object.__new__(run_worker.RunWorker)
        for kind, source in (('fs', LONG_SHARE), ('zip', SHARE)):
            worker.request = types.SimpleNamespace(
                folder_name='report', output='//server/share/case', input_path=SHARE,
                detected=types.SimpleNamespace(kind=kind))
            with mock.patch.object(run_worker, 'is_platform_windows', return_value=True):
                worker.prepare()
            self.assertEqual((worker.request.output, worker.request.input_path), (LONG_SHARE, source))

    def test_a_staged_file_is_reported_without_the_share_in_every_spelling(self):
        info = types.SimpleNamespace(source_path='app/a:b.db')
        staged = LONG_SHARE + r'\data\app\a_b.db'
        with mock.patch.object(Context, '_data_folder', LONG_SHARE + r'\data'), \
                mock.patch.object(Context, '_output_folder_base', LONG_SHARE), \
                mock.patch.object(Context, '_seeker', types.SimpleNamespace(file_infos={staged: info})):
            for path in (staged, short_path(staged)):
                for spelling in (path, path.replace('\\', '/')):
                    with self.subTest(path=spelling):
                        self.assertEqual(Context.get_relative_path(spelling).replace('\\', '/'), 'app/a:b.db')


if __name__ == '__main__':
    unittest.main()
