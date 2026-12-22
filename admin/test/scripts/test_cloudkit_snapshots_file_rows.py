"""File Rows in cloudkit_cache.cloudkit_snapshots, on a synthetic cloudkit_cache.db.

The column counts every Files row linked to the snapshot, so folders and rows flagged
deleted are in it, and its header says rows and not files.
"""
import os
import plistlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import cloudkit_cache  # pylint: disable=wrong-import-position


class SnapshotFileRowsTest(unittest.TestCase):
    def test_file_rows_counts_files_folders_and_deleted_rows(self):
        archive = plistlib.dumps({
            '$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': plistlib.UID(1)},
            '$objects': ['$null',
                         {'NS.keys': [plistlib.UID(3)], 'NS.objects': [plistlib.UID(4)],
                          '$class': plistlib.UID(2)},
                         {'$classname': 'NSDictionary', '$classes': ['NSDictionary', 'NSObject']},
                         'BackupType', 1]}, fmt=plistlib.FMT_BINARY)  # pylint: disable=no-member
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'cloudkit_cache.db')
            db = sqlite3.connect(path)
            db.executescript('''
                CREATE TABLE Snapshots (snapshotID TEXT, committed INTEGER, created INTEGER,
                    snapshot BLOB);
                CREATE TABLE Manifests (manifestID TEXT, snapshotID TEXT);
                CREATE TABLE Files (manifestID TEXT, fileType INTEGER, deleted INTEGER,
                    size INTEGER);
                INSERT INTO Manifests VALUES ('M1', 'S1'), ('M2', 'S2');
                INSERT INTO Files VALUES ('M1', 0, 0, 1024), ('M1', 1, 0, 0), ('M1', 0, 1, 0),
                    ('M2', 0, 0, 5);
            ''')
            db.execute("INSERT INTO Snapshots VALUES ('S1', 1, 1700000000, ?)", (archive,))
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [path],
                                      get_relative_path=os.path.basename)
            headers, rows, _ = cloudkit_cache.cloudkit_snapshots.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertNotIn('File Count', names)
        self.assertEqual([row[names.index('File Rows')] for row in rows], [3])
        self.assertEqual(rows[0][names.index('Total File Size')], '1.00 KiB')


if __name__ == '__main__':
    unittest.main()
