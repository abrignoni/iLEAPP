"""Incoming message metadata across the iOS 12 and later schemas, using invented rows."""
import fnmatch
import os
import plistlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import applePush as module

MAC = datetime(2001, 1, 1, tzinfo=timezone.utc)
STORE = os.path.join('private', 'var', 'mobile', 'Library', 'ApplePushService')


class ApplePushTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, image, statements):
        folder = os.path.join(self.root, image, STORE)
        os.makedirs(folder)
        path = os.path.join(folder, 'aps.db')
        db = sqlite3.connect(path)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
        db.close()
        return path

    def _current(self):
        payload = plistlib.dumps({'aps': {'content-available': 1}, 'id': b'\x01\x02'},
                                 fmt=plistlib.PlistFormat.FMT_BINARY)
        return self._db('a', [
            ('CREATE TABLE incoming_message (date REAL, topic TEXT, environment TEXT, priority INTEGER, '
             'push_type INTEGER, from_storage INTEGER, message_id INTEGER, payload BLOB, guid TEXT)', ()),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000.0, 'com.example.app', 'production', 5, 1, 0, 42, payload, 'G1')),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (None, 'com.example.other', 'production', 10, 0, 1, 43, b'\xff\x00', 'G2')),
        ])

    def _ios12(self):
        return self._db('b', [
            ('CREATE TABLE incoming_message (date INTEGER, topic TEXT, environment TEXT, priority INTEGER, '
             'from_storage INTEGER, message_id INTEGER, payload BLOB, guid TEXT)', ()),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
             (600000000, 'com.example.app', 'production', 5, 1, 42, None, 'G1')),
        ])

    def _not_a_database(self):
        folder = os.path.join(self.root, 'c', STORE)
        os.makedirs(folder)
        path = os.path.join(folder, 'aps.db')
        with open(path, 'wb') as handle:
            handle.write(b'not a database' * 10)
        return path

    def _run(self, function, paths):
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: os.path.relpath(path, self.root).replace(os.sep, '/'))
        return function.__wrapped__(context)

    def test_incoming_pushes(self):
        current = self._current()
        headers, rows, source = self._run(module.apsIncomingPushes, [current])
        self.assertEqual(headers[0], ('Message Date', 'datetime'))
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000000), 'com.example.app', 42, 'G1', 5, 1, 0, 'production',
             '{"aps": {"content-available": 1}, "id": "0102"}'),
            ('', 'com.example.other', 43, 'G2', 10, 0, 1, 'production', 'ff00'),
        ])
        self.assertEqual(source, current)

    def test_ios12_has_no_push_type(self):
        path = self._ios12()
        _, rows, source = self._run(module.apsIncomingPushes, [path])
        self.assertEqual(rows, [(MAC + timedelta(seconds=600000000), 'com.example.app', 42, 'G1', 5,
                                 None, 1, 'production', '')])
        self.assertEqual(source, path)

    def test_only_files_with_rows_are_sources(self):
        empty = self._db('e', [('CREATE TABLE incoming_message (date INTEGER, topic TEXT, message_id INTEGER, '
                                'guid TEXT, priority INTEGER, push_type INTEGER, from_storage INTEGER, '
                                'environment TEXT, payload BLOB)', ())])
        bad = self._not_a_database()
        current = self._current()
        with patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.apsIncomingPushes, [empty, bad, current])
        self.assertTrue(any('aps.db' in call.args[0] for call in log.call_args_list))
        self.assertEqual(len(rows), 2)
        self.assertEqual(source, current)

    def test_a_decoder_recursion_error_does_not_lose_other_rows(self):
        current = self._current()
        with patch.object(plistlib, 'loads', side_effect=RecursionError):
            _, rows, source = self._run(module.apsIncomingPushes, [current])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][-1], 'ff00')
        self.assertEqual(source, current)

    def test_nonfinite_numbers_keep_the_original_bytes(self):
        for value in (float('inf'), float('-inf'), float('nan')):
            blob = plistlib.dumps({'number': value}, fmt=plistlib.PlistFormat.FMT_BINARY)
            with self.subTest(value=value), patch.object(module, 'logfunc') as log:
                self.assertEqual(module._plist_json(blob), blob.hex())  # pylint: disable=protected-access
                log.assert_called_once()
                self.assertNotIn(blob.hex(), log.call_args.args[0])

    def test_json_recursion_is_logged(self):
        blob = plistlib.dumps({'test': 1})
        with patch.object(module.json, 'dumps', side_effect=RecursionError), patch.object(module, 'logfunc') as log:
            self.assertEqual(module._plist_json(blob), blob.hex())  # pylint: disable=protected-access
            self.assertIn('RecursionError', log.call_args.args[0])

    def test_malformed_plist_keeps_the_rows(self):
        bad = b'<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>a</key></plist>'
        self.assertEqual(module._plist_json(bad), bad.hex())  # pylint: disable=protected-access
        bad_date = b'<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>a</key>' \
                   b'<date>not a date</date></dict></plist>'
        self.assertEqual(module._plist_json(bad_date), bad_date.hex())  # pylint: disable=protected-access
        # a binary plist whose second key is the integer 7 instead of the string 'b'
        mixed = plistlib.dumps({'a': 1, 'b': 2}, fmt=plistlib.PlistFormat.FMT_BINARY).replace(b'\x51b', b'\x10\x07')
        self.assertEqual(plistlib.loads(mixed), {'a': 1, 7: 2})
        self.assertEqual(module._plist_json(mixed), mixed.hex())  # pylint: disable=protected-access

    def test_read_failure_keeps_rows_and_logs_source(self):
        store = self._current()

        def partial():
            yield (700000000, 'example', 1, 'id', 0, None, 0, None, None)
            raise sqlite3.DatabaseError('test failure')

        with patch.object(module, 'get_sqlite_db_records', return_value=partial()), patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.apsIncomingPushes, [store])
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, store)
        self.assertIn('aps.db', log.call_args.args[0])
        self.assertIn('DatabaseError', log.call_args.args[0])

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/ApplePushService/aps.db'
        decoy = 'x/private/var/mobile/Library/ApplePushService/aps.decoy'
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']))

    def test_unknown_encoding_keeps_other_rows(self):
        first = plistlib.dumps({'aps': {'alert': 'first'}}, fmt=plistlib.PlistFormat.FMT_BINARY)
        bad_xml = (
            b'<?xml version="1.0" encoding="x-unknown-encoding"?>'
            b'<plist version="1.0"><dict><key>a</key><integer>1</integer></dict></plist>'
        )
        third = plistlib.dumps({'aps': {'alert': 'third'}}, fmt=plistlib.PlistFormat.FMT_BINARY)
        store = self._db('u', [
            ('CREATE TABLE incoming_message (date REAL, topic TEXT, environment TEXT, priority INTEGER, '
             'push_type INTEGER, from_storage INTEGER, message_id INTEGER, payload BLOB, guid TEXT)', ()),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000.0, 'com.example.first', 'production', 5, 1, 0, 1, first, 'G1')),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000001.0, 'com.example.bad', 'production', 5, 1, 0, 2, bad_xml, 'G2')),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000002.0, 'com.example.third', 'production', 5, 1, 0, 3, third, 'G3')),
        ])
        with patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.apsIncomingPushes, [store])
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][-1], '{"aps": {"alert": "first"}}')
        self.assertEqual(rows[1][-1], bad_xml.hex())
        self.assertEqual(rows[2][-1], '{"aps": {"alert": "third"}}')
        self.assertEqual(source, store)
        log.assert_called_once()
        self.assertIn('aps.db', log.call_args.args[0])
        self.assertIn('LookupError', log.call_args.args[0])
        self.assertNotIn(bad_xml.hex(), log.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
