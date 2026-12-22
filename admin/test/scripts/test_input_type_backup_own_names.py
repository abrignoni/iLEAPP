"""A folder with a backup's Manifest.db whose files are under their own names is a folder.

Some tools write the files of an iPhone or iPad backup under their own names and leave
Manifest.db beside them. Read as an iTunes backup, none of those files can be opened.
"""
import os
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from leapp_functions.app import input_type  # pylint: disable=wrong-import-position

WITH_BACKUPS = frozenset(('fs', 'itunes'))


class TestBackupUnderOwnNames(unittest.TestCase):

    def _detect(self, *folders, supported=WITH_BACKUPS, manifest='Manifest.db'):
        root = tempfile.mkdtemp(prefix='leapp_backup_names_')
        self.addCleanup(shutil.rmtree, root, True)
        with closing(sqlite3.connect(os.path.join(root, manifest))) as database:
            database.execute('CREATE TABLE Files (fileID TEXT)')
            database.commit()
        for folder in folders:
            os.makedirs(os.path.join(root, *folder.split('/')))
        return input_type.detect([root], supported)

    def test_files_under_their_own_names_are_read_as_a_folder(self):
        detected = self._detect('HomeDomain/Library/SMS')
        self.assertEqual((detected.kind, detected.problem), ('fs', ''))
        self.assertIn('Manifest.db', detected.note)

    def test_a_backup_is_still_a_backup(self):
        self.assertEqual(self._detect('00', '3d', 'ff').kind, 'itunes')

    def test_a_backup_with_another_folder_in_it_is_still_a_backup(self):
        self.assertEqual(self._detect('3d', 'Notes from the examiner').kind, 'itunes')

    def test_a_manifest_alone_is_still_a_backup(self):
        self.assertEqual(self._detect().kind, 'itunes')

    def test_an_older_backup_is_not_judged_by_its_folders(self):
        self.assertEqual(self._detect('Anything', manifest='Manifest.mbdb').kind, 'itunes')

    def test_a_leapp_that_reads_no_backups_still_says_so(self):
        detected = self._detect('HomeDomain/Library/SMS', supported=frozenset(('fs',)))
        self.assertEqual(detected.kind, '')
        self.assertIn('iLEAPP reads iPhone and iPad backups', detected.problem)


if __name__ == '__main__':
    unittest.main()
