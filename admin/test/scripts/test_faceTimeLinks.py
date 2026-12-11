"""faceTimeLinks on synthetic FaceTime.sqlite3 stores (every value invented for the test).

Covers the Pseudonym and Originator Identifier columns, including a row whose Link URL is
empty and a store without ZORIGINATORIDENTIFIER, and the public columns that must not change, and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import faceTimeLinks as module
from scripts.ilapfuncs import convert_cocoa_core_data_ts_to_utc

STORE = 'private/var/mobile/Library/FaceTime/FaceTime.sqlite3'


class FaceTimeLinksTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _store(self, image, identifier_column=True):
        path = self.root / image / STORE
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        extra = ', ZORIGINATORIDENTIFIER VARCHAR' if identifier_column else ''
        db.executescript(f'''
            CREATE TABLE ZHANDLE (Z_PK INTEGER PRIMARY KEY, ZVALUE VARCHAR,
                ZINVITEDCONVERSATIONLINK INTEGER);
            CREATE TABLE ZCONVERSATIONLINK (Z_PK INTEGER PRIMARY KEY, ZCREATIONDATE TIMESTAMP,
                ZEXPIRATIONDATE TIMESTAMP, ZDELETIONDATE TIMESTAMP, ZNAME VARCHAR, ZPSEUDONYM VARCHAR,
                ZPUBLICKEY BLOB, ZORIGINATORHANDLE INTEGER, ZACTIVATED INTEGER, ZLIFETIMETYPE INTEGER,
                ZDELETEREASON INTEGER, ZORIGINATORREVISION INTEGER{extra});
            INSERT INTO ZHANDLE VALUES (1, 'originator@example.invalid', NULL);
            INSERT INTO ZHANDLE VALUES (2, 'invited@example.invalid', 1);
        ''')
        if identifier_column:
            db.execute('INSERT INTO ZCONVERSATIONLINK VALUES (1, 700000000, 702592000, 701000000, NULL, '
                       "'prefix:abc', ?, 1, 0, 0, 2, 3, 'ORIGINATOR-ID-1')", (b'\x01\x02\x03',))
            db.execute('INSERT INTO ZCONVERSATIONLINK VALUES (2, 700000100, NULL, NULL, NULL, '
                       "'prefix:def', NULL, NULL, 1, 0, NULL, NULL, NULL)")
        else:
            db.execute('INSERT INTO ZCONVERSATIONLINK VALUES (1, 700000000, NULL, NULL, NULL, '
                       "'prefix:abc', ?, 1, 0, 0, NULL, 1)", (b'\x01\x02\x03',))
        db.commit()
        db.close()
        return str(path)

    @staticmethod
    def _run(paths):
        return module.faceTimeLinks.__wrapped__(SimpleNamespace(get_files_found=lambda: paths))

    def test_pseudonym_and_originator_identifier(self):
        path = self._store('a')
        headers, rows, source = self._run([path, path + '-wal'])
        self.assertEqual(headers[-2:], ('Pseudonym', 'Originator Identifier'))
        self.assertEqual(rows, [
            (convert_cocoa_core_data_ts_to_utc(700000000), convert_cocoa_core_data_ts_to_utc(702592000),
             convert_cocoa_core_data_ts_to_utc(701000000), '', 'https://facetime.apple.com/join#v=1&p=abc&k=AQID',
             'originator@example.invalid', 'invited@example.invalid', 0, 0, 2, 3,
             'prefix:abc', 'ORIGINATOR-ID-1'),
            (convert_cocoa_core_data_ts_to_utc(700000100), '', '', '', '', '', '', 1, 0, '', '',
             'prefix:def', ''),
        ])
        self.assertEqual(source, path)

    def test_store_without_originator_identifier_column(self):
        path = self._store('b', identifier_column=False)
        headers, rows, _ = self._run([path])
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][4], 'https://facetime.apple.com/join#v=1&p=abc&k=AQID')
        self.assertEqual(rows[0][-2:], ('prefix:abc', ''))

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/FaceTime/FaceTime.sqlite3'
        decoy = 'x/private/var/mobile/Library/FaceTime/FaceTime.decoy'
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']))


if __name__ == '__main__':
    unittest.main()
