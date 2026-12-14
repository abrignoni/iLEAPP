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
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from plistlib import UID
from types import SimpleNamespace

from scripts.artifacts import keyTransparency as module

MAC = datetime(2001, 1, 1, tzinfo=timezone.utc)
STORE = os.path.join('private', 'var', 'mobile', 'Library', 'Application Support', 'com.apple.transparencyd')


def ns_error(code=-7):
    return plistlib.dumps({
        '$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': UID(1)},
        '$objects': ['$null', {'NSCode': code, 'NSDomain': UID(2), '$class': UID(3)}, 'TransparencyErrorVerify',
                     {'$classname': 'NSError'}],
    }, fmt=plistlib.PlistFormat.FMT_BINARY)


class KeyTransparencyTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, image, filename='TransparencyModel.sqlite'):
        folder = os.path.join(self.root, image, STORE)
        os.makedirs(folder)
        return os.path.join(folder, filename)

    def _db(self, image, statements, filename='TransparencyModel.sqlite'):
        path = self._path(image, filename=filename)
        db = sqlite3.connect(path)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
        db.close()
        return path

    def _full(self, image='a', filename='TransparencyModel.sqlite'):
        return self._db(image, [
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
        rel_full = self._rel(full)
        _, rows, source = self._run(module.keyTransparencyVerifications, [full, full + '-wal', self._not_a_database()])
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000000), MAC + timedelta(seconds=700000001),
             MAC + timedelta(seconds=700000002), 'ids://tel:+15550100', 'Key lookup', 'IDS', 1, 0, 0, '',
             rel_full),
            (MAC + timedelta(seconds=700000100), '', '', 'ids://mailto:user@example.com', 'IDS verification', 'FT',
             2, 1, '', 'TransparencyErrorVerify -7', rel_full),
        ])
        self.assertEqual(source, full)

    def test_lookup_without_ids_response_time(self):
        old = self._db('old', [
            ('CREATE TABLE ZKTREQUEST (ZREQUESTTIME REAL, ZRESPONSETIME REAL, ZAPPLICATION TEXT, '
             'ZURI TEXT, ZVERIFICATIONRESULT INTEGER, ZTYPE INTEGER, ZRESPONSEERRORCODE INTEGER)', ()),
            ('INSERT INTO ZKTREQUEST VALUES (?, ?, ?, ?, ?, ?, ?)',
             (700000000.125, 700000001, 'IDS', 'ids://mailto:old@example.com', 1, 0, 0)),
        ])
        full = self._full()
        _, rows, _ = self._run(module.keyTransparencyVerifications, [old, full])
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[-1], (MAC + timedelta(seconds=700000000.125), MAC + timedelta(seconds=700000001),
                                    '', 'ids://mailto:old@example.com', 'Key lookup', 'IDS', 1, 0, 0, '',
                                    self._rel(old)))
        self.assertEqual(rows[0][2], MAC + timedelta(seconds=700000002))

    def test_undated_peers_stay_out_of_the_timeline(self):
        outputs = module.__artifacts_v2__['keyTransparencyPeers']['output_types']
        self.assertCountEqual(outputs, ['html', 'tsv', 'lava'])

    def test_failure_requires_an_integer_code(self):
        for code in (False, True, '9', {'value': 9}, 9.0):
            with self.subTest(code=code):
                self.assertEqual(module._ns_error(ns_error(code)), '')  # pylint: disable=protected-access
        self.assertEqual(module._ns_error(ns_error(0)), 'TransparencyErrorVerify 0')  # pylint: disable=protected-access

    def test_ns_error_is_the_archive_root_when_an_underlying_one_comes_first(self):
        blob = plistlib.dumps({
            '$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': UID(3)},
            '$objects': ['$null', {'NSCode': 5, 'NSDomain': UID(2), '$class': UID(5)}, 'Underlying',
                         {'NSCode': -7, 'NSDomain': UID(4), '$class': UID(5)}, 'TransparencyErrorVerify',
                         {'$classname': 'NSError'}],
        }, fmt=plistlib.PlistFormat.FMT_BINARY)
        self.assertEqual(module._ns_error(blob), 'TransparencyErrorVerify -7')  # pylint: disable=protected-access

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

    def test_case_variant_stores_keep_sidecars_out_and_attribute_rows(self):
        lower = self._full(image='low', filename='transparencymodel.sqlite')
        upper = self._db('up', [
            ('CREATE TABLE ZKTREQUEST (ZREQUESTTIME REAL, ZRESPONSETIME REAL, ZIDSRESPONSETIME REAL, '
             'ZAPPLICATION TEXT, ZURI TEXT, ZVERIFICATIONRESULT INTEGER, ZTYPE INTEGER, ZRESPONSEERRORCODE INTEGER)',
             ()),
            ('INSERT INTO ZKTREQUEST VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
             (700000200, None, None, 'IDS', 'ids://tel:+15550101', 1, 0, 0)),
            ('CREATE TABLE ZPEERSTATE (ZURI TEXT, ZAPPLICATION TEXT, ZOPTEDIN INTEGER, ZEVEROPTEDIN INTEGER, '
             'ZEVERCOMPLETEDVERIFICATION INTEGER)', ()),
            ('INSERT INTO ZPEERSTATE VALUES (?, ?, ?, ?, ?)', ('ids://tel:+15550101', 'FT', 0, 1, 1)),
        ], filename='TransparencyModel.SQLITE')
        decoy = self._db('decoy', [
            ('CREATE TABLE ZPEERSTATE (ZURI TEXT, ZAPPLICATION TEXT, ZOPTEDIN INTEGER, ZEVEROPTEDIN INTEGER, '
             'ZEVERCOMPLETEDVERIFICATION INTEGER)', ()),
            ('INSERT INTO ZPEERSTATE VALUES (?, ?, ?, ?, ?)', ('ids://tel:+15550199', 'IDS', 1, 0, 0)),
        ], filename='OtherModel.sqlite')
        sidecars = [lower + '-wal', upper + '-shm', upper + '-journal']

        _, ver_rows, ver_source = self._run(module.keyTransparencyVerifications, [*sidecars, upper, decoy, lower])
        self.assertEqual(ver_source, '\n'.join(sorted([lower, upper])))
        self.assertEqual({r[-1] for r in ver_rows}, {self._rel(lower), self._rel(upper)})

        _, peer_rows, peer_source = self._run(module.keyTransparencyPeers, [*sidecars, upper, decoy, lower])
        self.assertEqual(peer_source, '\n'.join(sorted([lower, upper])))
        self.assertEqual(len(peer_rows), 2)
        self.assertEqual({r[-1] for r in peer_rows}, {self._rel(lower), self._rel(upper)})

    def test_truncated_xml_plist_in_failure_keeps_verification_row(self):
        truncated = b'<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict>'
        self.assertEqual(module._ns_error(truncated), '')  # pylint: disable=protected-access
        db_path = self._db('xmlerr', [
            ('CREATE TABLE ZIDSKTVERIFICATION (ZCREATIONTIME REAL, ZIDSRESPONSETIME REAL, ZAPPLICATION TEXT, '
             'ZURI TEXT, ZVERIFICATIONRESULT INTEGER, ZTYPE INTEGER, ZFAILURE BLOB)', ()),
            ('INSERT INTO ZIDSKTVERIFICATION VALUES (?, ?, ?, ?, ?, ?, ?)',
             (700000100, None, 'IDS', 'ids://tel:+15550102', 2, 1, truncated)),
        ])
        _, rows, source = self._run(module.keyTransparencyVerifications, [db_path])
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000100), '', '', 'ids://tel:+15550102', 'IDS verification', 'IDS',
             2, 1, '', '', self._rel(db_path)),
        ])
        self.assertEqual(source, db_path)

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/Application Support/com.apple.transparencyd/TransparencyModel.sqlite'
        lower = real.replace('TransparencyModel.sqlite', 'transparencymodel.sqlite')
        upper = real.replace('TransparencyModel.sqlite', 'TransparencyModel.SQLITE')
        wal = lower + '-wal'
        decoy = real.replace('com.apple.transparencyd', 'com.apple.transparencyd.decoy')
        for name, artifact in module.__artifacts_v2__.items():
            patterns = artifact['paths']
            for candidate in (real, lower, upper, wal):
                self.assertTrue(any(fnmatch.fnmatchcase(candidate, p) for p in patterns), (name, candidate))
            self.assertFalse(any(fnmatch.fnmatchcase(decoy, p) for p in patterns), name)


if __name__ == '__main__':
    unittest.main()
