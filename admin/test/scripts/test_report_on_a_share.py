"""Write a report on a network share whose evidence files pass 260 characters on Windows.

The share is the administrative one of the drive (\\\\localhost\\C$). An artifact made by the test
reads a text file, a database and a picture that sit deep in the extraction. Without the
extended-length prefix for a share (\\\\?\\UNC\\) none of them was written, and the run ended with
exit code 0 (https://github.com/abrignoni/iLEAPP/issues/3619).

Windows with LongPathsEnabled set in the registry opens such paths without the prefix, so
the workflow turns that setting off first, and the test fails when it is still on.
"""
import json
import os
import pathlib
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import zipfile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from leapp_functions import leapp  # pylint: disable=wrong-import-position

PREFIX = '\\\\?\\'
DEEP = '/'.join(['long_path_test', 'a' * 120, 'b' * 120])
PICTURE = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489'
                        '0000000d49444154789c6360f8cfc0f01f0005000201f3e0a5a50000000049454e44ae426082')
ARTIFACT = '''
__artifacts_v2__ = {
    'long_path_test': {
        'name': 'Long Path Test', 'description': '', 'author': '', 'creation_date': '2026-12-28',
        'last_update_date': '2026-12-28', 'requirements': 'none', 'category': 'Long Path Test',
        'notes': '', 'paths': ('*/long_path_test/*',), 'output_types': 'standard'}}
from scripts.ilapfuncs import artifact_processor, check_in_media, get_sqlite_db_records

@artifact_processor
def long_path_test(context):
    found = {str(path)[-3:]: str(path) for path in context.get_files_found()}
    with open(found['txt'], encoding='utf-8') as file:
        text = file.read()
    row, = get_sqlite_db_records(found['.db'], 'SELECT word FROM words')
    return ('Text', 'Word', ('Picture', 'media')), [(text, row[0], check_in_media(found['png']))], found['txt']
'''


def strings(value):
    """Every string in a value read from JSON."""
    if isinstance(value, dict):
        value = [*value, *value.values()]
    if isinstance(value, list):
        return [text for one in value for text in strings(one)]
    return [value] if isinstance(value, str) else []


@unittest.skipUnless(sys.platform == 'win32', 'the 260 character limit is a Windows one')
class ReportOnAShareTest(unittest.TestCase):
    """One command line run from a folder and one from a zip."""

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, PREFIX + self.root, True)
        self.share = f'\\\\localhost\\{self.root[0]}${self.root[2:]}'
        words = os.path.join(self.root, 'words.db')
        db = sqlite3.connect(words)
        db.executescript("CREATE TABLE words (word TEXT); INSERT INTO words VALUES ('from the database')")
        db.close()
        self.files = {'note.txt': b'from the text file', 'words.db': pathlib.Path(words).read_bytes(),
                      'picture.png': PICTURE}
        os.mkdir(os.path.join(self.root, 'modules'))
        pathlib.Path(self.root, 'modules', 'longPathTest.py').write_text(ARTIFACT, encoding='utf-8')
        os.mkdir(os.path.join(self.root, 'out'))

    def run_from(self, kind, source):
        """Run, and check everything that the report has of the three files."""
        run = subprocess.run(
            [sys.executable, f'{leapp.name.lower()}.py', '-t', kind, '-i', source,
             '-o', f'{self.share}\\out', '--custom_output_folder', kind,
             '--custom_artifacts_path', os.path.join(self.root, 'modules')],
            cwd=REPO_ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=900, check=False)
        self.assertEqual(run.returncode, 0, run.stdout[-3000:] + run.stderr[-3000:])
        self.assertNotIn('Could not write file', run.stdout)
        report = os.path.join(self.root, 'out', kind)
        shown = f'{self.share}\\out\\{kind}'
        self.assertIn(f'Report location: {shown}', run.stdout)

        for name, content in self.files.items():
            staged = os.path.join(report, 'data', *DEEP.split('/'), name)
            self.assertGreater(len(staged), 260)
            self.assertFalse(os.path.isfile(staged), 'LongPathsEnabled is on, so this shows nothing')
            self.assertEqual(pathlib.Path(PREFIX + staged).read_bytes(), content, name)
        db = sqlite3.connect(os.path.join(report, '_lava_artifacts.db'))
        rows = db.execute('SELECT text, word FROM long_path_test').fetchall()
        db.close()
        self.assertEqual(rows, [('from the text file', 'from the database')])
        pictures = [path.read_bytes() for path in pathlib.Path(report, '_HTML', 'media').iterdir()]
        self.assertEqual(pictures, [PICTURE])

        with open(os.path.join(report, '_lava_data.lava'), encoding='utf-8') as file:
            lava = json.load(file)
        self.assertEqual((lava['param_input'], lava['param_output']), (source.replace('/', '\\'), shown))
        texts = {'the log': run.stdout, 'the LAVA project': '\n'.join(strings(lava))}
        for page in pathlib.Path(report, '_HTML').rglob('*.html'):
            texts[page.name] = page.read_text(encoding='utf-8')
        self.assertIn(f'<td>{shown}</td>', texts['index.html'])
        for name, text in texts.items():
            for part in (PREFIX, '//?/', 'UNC\\', 'UNC/'):
                self.assertNotIn(part, text, name)

    def test_from_a_folder_on_the_share(self):
        folder = os.path.join(PREFIX + self.root, 'in', *DEEP.split('/'))
        os.makedirs(folder)
        for name, content in self.files.items():
            pathlib.Path(folder, name).write_bytes(content)
        self.run_from('fs', f'{self.share}\\in'.replace('\\', '/'))

    def test_from_a_zip_on_the_share(self):
        with zipfile.ZipFile(os.path.join(self.root, 'in.zip'), 'w') as archive:
            for name, content in self.files.items():
                archive.writestr(f'{DEEP}/{name}', content)
        self.run_from('zip', f'{self.share}\\in.zip')


if __name__ == '__main__':
    unittest.main()
