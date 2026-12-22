"""Files rows whose manifest is not in Manifests, in cloudkit_cache.cloudkit_files.

They are listed with an empty Snapshot ID and the manifestID the Files row stores. The
rows of a manifest that is present, and a manifest with no file rows, stay as they were.
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import cloudkit_cache  # pylint: disable=wrong-import-position


def _run(columns):
    """(snapshot ID, relative path, deleted, manifest ID) of each row, and the log lines."""
    rows = []
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, 'cloudkit_cache.db')
        db = sqlite3.connect(path)
        db.executescript(f'''
            CREATE TABLE Manifests (manifestID TEXT PRIMARY KEY, snapshotID TEXT);
            CREATE TABLE Files (manifestID TEXT, relativePath TEXT, deleted INTEGER{columns});
            INSERT INTO Manifests VALUES ('M1', 'S1'), ('M2', 'S1');
            INSERT INTO Files (manifestID, relativePath, deleted) VALUES
                ('M1', 'a', 0), ('M9', 'b', 0), ('M9', 'c', 1), ('M1', 'd', 1);
        ''')
        db.close()
        context = SimpleNamespace(
            get_files_found=lambda: [path], get_relative_path=os.path.basename,
            create_artifact_result=lambda **_: SimpleNamespace(add_row=rows.append))
        with mock.patch.object(cloudkit_cache, 'logfunc') as log:
            cloudkit_cache.cloudkit_files.__wrapped__(context)
    return ([(row[3], row[4], row[7], row[11]) for row in rows],
            [call.args[0] for call in log.call_args_list])


class MissingManifestTest(unittest.TestCase):
    expected = [('S1', 'a', 'False', 'M1'), ('S1', 'd', 'True', 'M1'), ('S1', None, None, 'M2'),
                (None, 'b', 'False', 'M9'), (None, 'c', 'True', 'M9')]

    def test_rows_without_a_manifest_are_listed_once(self):
        rows, log = _run(', modified INTEGER, fileID TEXT, domain TEXT, fileType INTEGER, '
                         'size INTEGER, protectionClass INTEGER, file BLOB')
        self.assertCountEqual(rows, self.expected)
        self.assertEqual(log, ['iCloud Backup Files: 2 rows in cloudkit_cache.db have no '
                               'Snapshot ID'])

    def test_columns_absent_from_an_older_store_do_not_lose_them(self):
        self.assertCountEqual(_run('')[0], self.expected)


if __name__ == '__main__':
    unittest.main()
