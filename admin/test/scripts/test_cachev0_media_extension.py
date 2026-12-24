"""An image exported from cacheV0.db gets the extension of its type, not its cache ID.

Every blob here is made up for the test.
"""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import types
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts.artifacts import cachev0  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir  # pylint: disable=wrong-import-position

DATABASE = 'mobile/Containers/Data/Application/A/Library/Caches/com.example/cacheV0.db'
PNG = b'\x89PNG\r\n\x1a\n' + b'synthetic png'
JPG = b'\xff\xd8\xff\xe0' + b'synthetic jpg'
UNKNOWN = b'synthetic data of no known type'


class CacheV0MediaExtensionTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        root = pathlib.Path(self.tmpdir)
        self.report = root / 'report'
        data_folder = self.report / 'data'
        html_media = self.report / '_HTML' / 'media'
        database = root / 'input' / DATABASE
        for folder in (database.parent, data_folder, self.report / 'media', html_media):
            folder.mkdir(parents=True)
        db = sqlite3.connect(database)
        db.execute('CREATE TABLE cache (id INTEGER PRIMARY KEY, data BLOB)')
        db.executemany('INSERT INTO cache VALUES (?, ?)',
                       [(1, PNG), (2, JPG), (3, UNKNOWN), (4, None), (12345, PNG)])
        db.commit()
        db.close()
        lavafuncs.initialize_lava(str(self.report), str(self.report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(self.report / 'media'), html_media_folder=str(html_media),
            data_folder=str(data_folder), output_folder_base=str(self.report)))
        Context.set_module_name('cachev0')
        Context.set_artifact_name('Image cacheV0')
        seeker = FileSeekerDir(str(root / 'input'), str(data_folder))
        Context.set_seeker(seeker)
        Context.set_files_found(seeker.search('*/cacheV0.db*'))

    def tearDown(self):
        lavafuncs.lava_db.close()
        lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        Context.clear()
        Context.set_output_params(None)
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_exported_file_has_the_extension_of_its_type(self):
        _, rows, _ = cachev0.cachev0.__wrapped__(Context)  # pylint: disable=no-member
        self.assertEqual([row[0] for row in rows], [1, 2, 3, 12345])
        exported = {path.read_bytes(): path.suffix for path in (self.report / 'media').iterdir()}
        self.assertEqual(exported, {PNG: '.png', JPG: '.jpg', UNKNOWN: '.bin'})


if __name__ == '__main__':
    unittest.main()
