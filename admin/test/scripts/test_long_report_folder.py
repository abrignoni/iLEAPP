"""Finish a report whose files sit past 260 characters on Windows.

The run puts the extended-length prefix in front of the output folder, so its files are
written at any length. Building the report and writing the LAVA project file have to
keep it. The folder here is long enough for the run logs under _HTML and the project
file to pass 260 characters, which an empty extraction is enough to show.

Windows with LongPathsEnabled set in the registry opens such paths without the prefix, so
the workflow turns that setting off first, and the test fails when it is still on.
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
PREFIX = '\\\\?\\'
REPORT_FOLDER_LENGTH = 250


@unittest.skipUnless(sys.platform == 'win32', 'the 260 character limit is a Windows one')
class LongReportFolderTest(unittest.TestCase):
    """One command line run into a long folder."""

    def test_the_report_is_built(self):
        root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, PREFIX + root, True)
        source = os.path.join(root, 'in')
        os.makedirs(os.path.join(source, 'data'))
        output = os.path.join(root, 'o')
        os.makedirs(output)
        name = 'r' * (REPORT_FOLDER_LENGTH - len(output) - 1)
        report = os.path.join(output, name)

        run = subprocess.run(
            [sys.executable, 'ileapp.py', '-t', 'fs', '-i', source, '-o', output,
             '--custom_output_folder', name],
            cwd=REPO_ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=900, check=False)
        self.assertEqual(run.returncode, 0, run.stdout[-3000:] + run.stderr[-3000:])

        for written in (os.path.join('_HTML', '_Script_Logs', 'ProcessedFilesLog.html'),
                        '_lava_data.lava'):
            path = os.path.join(report, written)
            self.assertGreater(len(path), 260, 'the folder is too short to show anything')
            self.assertTrue(os.path.isfile(PREFIX + path), written)
            self.assertFalse(os.path.isfile(path), 'LongPathsEnabled is on, so this shows nothing')
        self.assertIn(f'Report location: {report}', run.stdout)
        with open(PREFIX + os.path.join(report, '_HTML', 'index.html'), encoding='utf-8') as page:
            index = page.read()
        self.assertIn(f'<td>{report}</td>', index)


if __name__ == '__main__':
    unittest.main()
