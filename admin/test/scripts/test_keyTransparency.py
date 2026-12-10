"""keyTransparency reads ZKTREQUEST, ZIDSKTVERIFICATION and ZPEERSTATE of TransparencyModel.sqlite.

The database is synthetic, written here, so no value comes from an extraction; the handles use
reserved example numbers and domains. The cases are a key lookup, an IDS verification with an
archived NSError, a peer, a store holding only ZPEERSTATE and a file named TransparencyModel.sqlite
that is not a database (logged, skipped), and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import plistlib
import shutil
import sqlite3
import struct
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from plistlib import UID
from types import SimpleNamespace

from scripts.artifacts import keyTransparency as module

MAC = datetime(2001, 1, 1, tzinfo=timezone.utc)
STORE = os.path.join('private', 'var', 'mobile', 'Library', 'Application Support', 'com.apple.transparencyd')


def ns_error():
    return plistlib.dumps({
        '$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': UID(1)},
        '$objects': ['$null', {'NSCode': -7, 'NSDomain': UID(2), '$class': UID(3)}, 'TransparencyErrorVerify',
                     {'$classname': 'NSError'}],
    }, fmt=plistlib.PlistFormat.FMT_BINARY)


def ns_error_after_decoy():
    return plistlib.dumps({
        '$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': UID(2)},
        '$objects': ['$null', {'NSCode': 99, '$class': UID(5)}, {'NSCode': -7, 'NSDomain': UID(3), '$class': UID(4)},
                     'TransparencyErrorVerify', {'$classname': 'NSError'}, {'$classname': 'Other'}],
    }, fmt=plistlib.PlistFormat.FMT_BINARY)


class KeyTransparencyTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, image):
        folder = os.path.join(self.root, image, STORE)
        os.makedirs(folder)
        return os.path.join(folder, 'TransparencyModel.sqlite')

    def _db(self, image, statements):
        path = self._path(image)
        db = sqlite3.connect(path)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
        db.close()
        return path

    def _full(self):
        return self._db('a', [
            ('CREATE TABLE ZKTREQUEST (ZREQUESTTIME REAL, ZRESPONSETIME REAL, ZIDSRESPONSETIME REAL, '
             'ZAPPLICATION TEXT, ZURI TEXT, ZVERIFICATIONRESULT INTEGER, ZTYPE INTEGER, ZRESPONSEERRORCODE INTEGER)',
             ()),
            ('INSERT INTO ZKTREQUEST VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000, 700000001, 700000002, 'IDS', 'ids://tel:+15550100', 1, 0, 0)),
            ('CREATE TABLE ZIDSKTVERIFICATION (ZCREATIONTIME REAL, ZIDSRESPONSETIME REAL, ZAPPLICATION TEXT, '
             'ZURI TEXT, ZVERIFICATIONRESULT INTEGER, ZTYPE INTEGER, ZFAILURE BLOB)', ()),
            ('INSERT INTO ZIDSKTVERIFICATION VALUES (?, ?, ?, ?, ?, ?, ?)',
             (700000100, None, 'FT', 'ids://mailto:user@example.com', 2, 1, ns_error())),
            ('CREATE TABLE ZPEERSTATE (ZURI TEXT, ZAPPLICATION TEXT, ZOPTEDIN INTEGER, ZEVEROPTEDIN INTEGER, '
             'ZEVERCOMPLETEDVERIFICATION INTEGER)', ()),
            ('INSERT INTO ZPEERSTATE VALUES (?, ?, ?, ?, ?)', ('ids://tel:+15550100', 'IDS', 1, 1, 0)),
        ])

    def _not_a_database(self):
        path = self._path('c')
        with open(path, 'wb') as handle:
            handle.write(b'not a database' * 10)
        return path

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel)
        return function.__wrapped__(context)

    def test_verifications(self):
        full = self._full()
        _, rows, source = self._run(module.keyTransparencyVerifications, [full, full + '-wal', self._not_a_database()])
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000000), MAC + timedelta(seconds=700000001),
             MAC + timedelta(seconds=700000002), 'ids://tel:+15550100', 'Key lookup', 'IDS', 1, 0, 0, '', self._rel(full)),
            (MAC + timedelta(seconds=700000100), '', '', 'ids://mailto:user@example.com', 'IDS verification', 'FT',
             2, 1, '', 'TransparencyErrorVerify -7', self._rel(full)),
        ])
        self.assertEqual(source, full)

    def test_ns_error_ignores_other_classes(self):
        self.assertEqual(module._ns_error(ns_error_after_decoy()), 'TransparencyErrorVerify -7')  # pylint: disable=protected-access

    def test_ns_error_is_the_archive_root_when_an_underlying_one_comes_first(self):
        blob = plistlib.dumps({
            '$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': UID(3)},
            '$objects': ['$null', {'NSCode': 5, 'NSDomain': UID(2), '$class': UID(5)}, 'Underlying',
                         {'NSCode': -7, 'NSDomain': UID(4), '$class': UID(5)}, 'TransparencyErrorVerify',
                         {'$classname': 'NSError'}],
        }, fmt=plistlib.PlistFormat.FMT_BINARY)
        self.assertEqual(module._ns_error(blob), 'TransparencyErrorVerify -7')  # pylint: disable=protected-access

    def test_a_failure_plist_nested_too_deeply_gives_a_blank_failure(self):
        # 5000 binary-plist arrays, each holding the next: deeper than Python's recursion limit
        count, blob, offsets = 5000, b'bplist00', []
        for index in range(count):
            offsets.append(len(blob))
            blob += b'\xa1' + struct.pack('>H', index + 1) if index < count - 1 else b'\xa0'
        table = len(blob)
        blob += b''.join(struct.pack('>I', offset) for offset in offsets)
        blob += struct.pack('>6xBBQQQ', 4, 2, count, 0, table)
        self.assertEqual(module._ns_error(blob), '')  # pylint: disable=protected-access

    def test_peers_and_store_without_requests(self):
        full = self._full()
        peers_only = self._db('b', [
            ('CREATE TABLE ZPEERSTATE (ZURI TEXT, ZAPPLICATION TEXT, ZOPTEDIN INTEGER, ZEVEROPTEDIN INTEGER, '
             'ZEVERCOMPLETEDVERIFICATION INTEGER)', ()),
        ])
        _, rows, source = self._run(module.keyTransparencyPeers, [full, peers_only])
        self.assertEqual(rows, [('ids://tel:+15550100', 'IDS', 1, 1, 0, self._rel(full))])
        self.assertEqual(source, '\n'.join([full, peers_only]))
        _, rows, source = self._run(module.keyTransparencyVerifications, [peers_only])
        self.assertEqual((rows, source), ([], ''))

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/Application Support/com.apple.transparencyd/TransparencyModel.sqlite'
        decoy = real.replace('com.apple.transparencyd', 'com.apple.transparencyd.decoy')
        for name, artifact in module.__artifacts_v2__.items():
            patterns = artifact['paths']
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)


if __name__ == '__main__':
    unittest.main()
