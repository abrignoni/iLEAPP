"""The unified log parser must not open a terminal window of its own on Windows.

A build opened from Explorer has no console, so a console program it starts gets a new
one, with a window, unless it is started with CREATE_NO_WINDOW.
"""
import io
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import unifiedlogs  # pylint: disable=wrong-import-position

FLAG = 0x08000000   # subprocess.CREATE_NO_WINDOW, which only Windows defines


class TestNoWindow(unittest.TestCase):

    def test_the_constant_is_windows_own(self):
        self.assertEqual(unifiedlogs.NO_WINDOW, FLAG if sys.platform == 'win32' else 0)

    def test_both_ways_of_starting_the_parser_pass_it(self):
        process = mock.MagicMock()
        process.__enter__.return_value = process
        process.stdout = io.StringIO('')
        process.wait.return_value = 0
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(unifiedlogs, 'NO_WINDOW', FLAG), \
                mock.patch.object(unifiedlogs.subprocess, 'run') as run, \
                mock.patch.object(unifiedlogs.subprocess, 'Popen', return_value=process) as popen:
            run.return_value.stdout = 'unifiedlog_iterator 0.0.0\n'
            unifiedlogs.iterator_version('parser')
            self.assertEqual(list(unifiedlogs.stream_records('parser', folder)), [])
        self.assertEqual(run.call_args.kwargs['creationflags'], FLAG)
        self.assertEqual(popen.call_args.kwargs['creationflags'], FLAG)


if __name__ == '__main__':
    unittest.main()
