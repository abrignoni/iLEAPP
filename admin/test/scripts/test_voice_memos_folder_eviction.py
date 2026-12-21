"""Voice Memos reports ZEVICTIONDATE and the linked folder name, and still reads stores without them."""
import datetime
import inspect
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from scripts.artifacts import voiceRecordings as module


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def named(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


def build(root, name, statements):
    path = Path(root) / 'Recordings' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        for statement in statements:
            db.execute(statement)
        db.commit()


class VoiceMemosFolderEviction(unittest.TestCase):
    def run_module(self, name, statements):
        with tempfile.TemporaryDirectory() as root:
            build(root, name, statements)
            return named(inspect.unwrap(module.voice_memos)(Context(root)))

    def test_folder_and_eviction_date(self):
        rows = self.run_module('CloudRecordings.db', (
            'CREATE TABLE ZFOLDER (Z_PK INTEGER PRIMARY KEY, ZENCRYPTEDNAME VARCHAR)',
            "INSERT INTO ZFOLDER VALUES (4, 'Folder A')",
            'CREATE TABLE ZCLOUDRECORDING (Z_PK INTEGER PRIMARY KEY, ZFOLDER INTEGER, ZDATE TIMESTAMP, '
            'ZEVICTIONDATE TIMESTAMP, ZDURATION FLOAT, ZCUSTOMLABELFORSORTING VARCHAR, ZPATH VARCHAR)',
            "INSERT INTO ZCLOUDRECORDING VALUES (1, 4, 0.5, 60, 61.9, 'One', NULL)",
            "INSERT INTO ZCLOUDRECORDING VALUES (2, NULL, 100, NULL, 5, 'Two', NULL)"))
        self.assertEqual([row['Folder'] for row in rows], ['Folder A', None])
        self.assertEqual(rows[0]['ZEVICTIONDATE'],
                         datetime.datetime(2001, 1, 1, 0, 1, tzinfo=datetime.timezone.utc))
        self.assertFalse(rows[1]['ZEVICTIONDATE'])
        self.assertEqual([row['Duration'] for row in rows], ['00:01:01', '00:00:05'])

    def test_store_without_a_folder_table(self):
        rows = self.run_module('CloudRecordings.db', (
            'CREATE TABLE ZCLOUDRECORDING (Z_PK INTEGER PRIMARY KEY, ZDATE TIMESTAMP, '
            'ZEVICTIONDATE TIMESTAMP, ZDURATION FLOAT, ZCUSTOMLABEL VARCHAR, ZPATH VARCHAR)',
            "INSERT INTO ZCLOUDRECORDING VALUES (1, 100, 60, 5, 'One', NULL)"))
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]['Folder'])
        self.assertIsNone(rows[0]['Title'])

    def test_recordings_db(self):
        rows = self.run_module('Recordings.db', (
            'CREATE TABLE ZRECORDING (Z_PK INTEGER PRIMARY KEY, ZDATE TIMESTAMP, ZDURATION FLOAT, '
            'ZCUSTOMLABEL VARCHAR, ZPATH VARCHAR)',
            "INSERT INTO ZRECORDING VALUES (1, 100, 5, 'One', NULL)"))
        self.assertEqual(rows[0]['Title'], 'One')
        self.assertIsNone(rows[0]['ZEVICTIONDATE'])
        self.assertIsNone(rows[0]['Folder'])


if __name__ == '__main__':
    unittest.main()
