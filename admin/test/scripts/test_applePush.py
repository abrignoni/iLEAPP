"""applePush reads the channel and incoming_message tables of aps.db.

The databases are synthetic, written here, so no value comes from an extraction. The cases are a
store holding both tables, a store in the older incoming_message layout (logged, no row) and a file
named aps.db that is not a database (logged, skipped), payloads that do not convert (kept as hex),
and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import plistlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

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
            ('CREATE TABLE channel (checkpoint INTEGER, channel_topic TEXT, channel_id TEXT, environment TEXT, '
             'token_name TEXT)', ()),
            ('INSERT INTO channel VALUES (?, ?, ?, ?, ?)',
             (1700000000123456789, 'com.example.app', 'CH1', 'production', 'token-a')),
            ('CREATE TABLE incoming_message (date REAL, topic TEXT, environment TEXT, priority INTEGER, '
             'push_type INTEGER, from_storage INTEGER, message_id INTEGER, payload BLOB, guid TEXT)', ()),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000.0, 'com.example.app', 'production', 5, 1, 0, 42, payload, 'G1')),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (None, 'com.example.other', 'production', 10, 0, 1, 43, b'\xff\x00', 'G2')),
        ])

    def _old_layout(self):
        return self._db('b', [
            ('CREATE TABLE incoming_message (date REAL, topic TEXT, from_id TEXT, message_data BLOB)', ()),
            ('INSERT INTO incoming_message VALUES (?, ?, ?, ?)', (700000000.0, 'com.example.app', 'x', b'')),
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

    def test_channels(self):
        current = self._current()
        headers, rows, source = self._run(module.apsPushChannels, [current, current + '-wal'])
        self.assertEqual(headers[0], ('Checkpoint', 'datetime'))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0].replace(microsecond=0), datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc))
        self.assertEqual(rows[0][1:], ('com.example.app', 'CH1', 'token-a', 'production'))
        self.assertEqual(source, current)

    def test_incoming_pushes(self):
        current = self._current()
        _, rows, source = self._run(module.apsIncomingPushes, [current])
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000000), 'com.example.app', 42, 'G1', 5, 1, 0, 'production',
             '{"aps": {"content-available": 1}, "id": "0102"}'),
            ('', 'com.example.other', 43, 'G2', 10, 0, 1, 'production', 'ff00'),
        ])
        self.assertEqual(source, current)

    def test_old_layout_and_bad_file_give_no_rows(self):
        old, bad = self._old_layout(), self._not_a_database()
        _, rows, source = self._run(module.apsIncomingPushes, [old, bad])
        self.assertEqual((rows, source), ([], old))
        _, rows, source = self._run(module.apsPushChannels, [old, bad])
        self.assertEqual((rows, source), ([], ''))

    def test_infinite_time_and_malformed_plist_keep_the_rows(self):
        self.assertEqual(module._unix(float('inf')), '')  # pylint: disable=protected-access
        self.assertEqual(module._cocoa(float('inf')), '')  # pylint: disable=protected-access
        bad = b'<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>a</key></plist>'
        self.assertEqual(module._plist_json(bad), bad.hex())  # pylint: disable=protected-access
        bad_date = b'<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>a</key>' \
                   b'<date>not a date</date></dict></plist>'
        self.assertEqual(module._plist_json(bad_date), bad_date.hex())  # pylint: disable=protected-access
        # a binary plist whose second key is the integer 7 instead of the string 'b'
        mixed = plistlib.dumps({'a': 1, 'b': 2}, fmt=plistlib.PlistFormat.FMT_BINARY).replace(b'\x51b', b'\x10\x07')
        self.assertEqual(plistlib.loads(mixed), {'a': 1, 7: 2})
        self.assertEqual(module._plist_json(mixed), mixed.hex())  # pylint: disable=protected-access

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/ApplePushService/aps.db'
        decoy = 'x/private/var/mobile/Library/ApplePushService/aps.decoy'
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']))


if __name__ == '__main__':
    unittest.main()
