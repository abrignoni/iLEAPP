"""statusKit reads invitations, invited users and statuses from the StatusKit stores.

The databases are synthetic, written here, so no value comes from an extraction; the handles use
reserved example numbers. The cases are an invitation received, an invited user without a time, a
status whose type comes from the channel of the other store, a statuskit-*.db file that is not a
database and a store without the tables (both listed as sources, no rows), damaged payloads (shown as
hex, the other rows kept), blank zero or negative times, and the path patterns (fnmatch, with a decoy).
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
from unittest.mock import patch

from scripts.artifacts import statusKit as module

MAC = datetime(2001, 1, 1, tzinfo=timezone.utc)
STORE = os.path.join('private', 'var', 'mobile', 'Library', 'StatusKit', 'database')


def at(seconds):
    return MAC + timedelta(seconds=seconds)


class StatusKitTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.folder = os.path.join(self.root, STORE)
        os.makedirs(self.folder)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, name, statements):
        path = os.path.join(self.folder, name)
        db = sqlite3.connect(path)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
        db.close()
        return path

    def _paths(self):
        cloud = self._db('statuskit-cloud.db', [
            ('CREATE TABLE ZCHANNEL (Z_PK INTEGER PRIMARY KEY, ZIDENTIFIER TEXT, ZSTATUSTYPE TEXT)', ()),
            ('INSERT INTO ZCHANNEL VALUES (?, ?, ?)', (1, 'CH1', 'com.example.status')),
            ('CREATE TABLE ZRECEIVEDINVITATION (ZDATEINVITATIONCREATED REAL, ZINVITATIONIDENTIFIER TEXT, '
             'ZINVITEDHANDLE TEXT, ZSENDERHANDLE TEXT, ZSTATUSTYPEIDENTIFIER TEXT, ZINVITATIONPAYLOAD BLOB, '
             'ZCHANNEL INTEGER)', ()),
            ('INSERT INTO ZRECEIVEDINVITATION VALUES (?, ?, ?, ?, ?, ?, ?)',
             (700000000, 'I1', 'tel:+15550101', 'tel:+15550100', None,
              plistlib.dumps({'k': 1}, fmt=plistlib.PlistFormat.FMT_BINARY), 1)),
            ('CREATE TABLE ZINVITEDUSER (ZDATEINVITATIONPAYLOADCREATED REAL, ZINVITEDHANDLE TEXT, '
             'ZSENDERHANDLE TEXT, ZINVITATIONPAYLOAD BLOB, ZCHANNEL INTEGER)', ()),
            ('INSERT INTO ZINVITEDUSER VALUES (?, ?, ?, ?, ?)', (None, 'tel:+15550102', 'tel:+15550100', None, 1)),
        ])
        local = self._db('statuskit-local-v1.db', [
            ('CREATE TABLE ZSTATUS (ZDATECREATED REAL, ZDATEEXPIRED REAL, ZDATEPUBLISHED REAL, ZDATERECEIVED REAL, '
             'ZCHANNELIDENTIFIER TEXT, ZUNIQUEIDENTIFIER TEXT, ZRAWDATA BLOB)', ()),
            ('INSERT INTO ZSTATUS VALUES (?, ?, ?, ?, ?, ?, ?)',
             (700000100, 700000200, 700000110, 700000120, 'CH1', 'S1', b'\x01')),
        ])
        bad = os.path.join(self.folder, 'statuskit-x.db')
        with open(bad, 'wb') as handle:
            handle.write(b'not a database' * 10)
        return cloud, local, [bad, local, cloud, cloud + '-wal']

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel)
        return module.statusKitSharing.__wrapped__(context)

    def test_invitations_users_and_statuses(self):
        cloud, local, paths = self._paths()
        _, rows, source = self._run(paths)
        self.assertEqual(rows, [
            (at(700000000), '', '', '', 'I1', 'CH1', 'tel:+15550100', 'tel:+15550101', 'Invitation received',
             'com.example.status', '{"k": 1}'),
            ('', '', '', '', '', 'CH1', 'tel:+15550100', 'tel:+15550102', 'Invited user', 'com.example.status', ''),
            (at(700000100), at(700000110), at(700000120), at(700000200), 'S1', 'CH1', '', '', 'Status',
             'com.example.status', '01'),
        ])
        self.assertEqual(source, '\n'.join([cloud, local, paths[0]]))

    def test_a_store_without_the_tables_is_listed_with_no_rows(self):
        path = self._db('statuskit-other.db', [('CREATE TABLE ZOTHER (Z_PK INTEGER PRIMARY KEY)', ())])
        _, rows, source = self._run([path])
        self.assertEqual((rows, source), ([], path))

    def test_damaged_payloads_show_as_hex_and_keep_the_other_rows(self):
        good = plistlib.dumps({'k': 1}, fmt=plistlib.PlistFormat.FMT_BINARY)
        cut_short = b'<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict>'
        encoding = b'<?xml version="1.0" encoding="x-unknown-encoding"?><plist version="1.0"><dict></dict></plist>'
        # a binary plist whose second key is the integer 7, which JSON cannot sort beside 'a'
        mixed = plistlib.dumps({'a': 1, 'b': 2}, fmt=plistlib.PlistFormat.FMT_BINARY).replace(b'\x51b', b'\x10\x07')
        path = self._db('statuskit-local-v1.db', [
            ('CREATE TABLE ZSTATUS (ZDATECREATED REAL, ZDATEEXPIRED REAL, ZDATEPUBLISHED REAL, ZDATERECEIVED REAL, '
             'ZCHANNELIDENTIFIER TEXT, ZUNIQUEIDENTIFIER TEXT, ZRAWDATA BLOB)', ()),
            *[('INSERT INTO ZSTATUS VALUES (?, ?, ?, ?, ?, ?, ?)', (700000100, None, None, None, 'CH1', 'S', blob))
              for blob in (cut_short, encoding, mixed, good)],
        ])
        with patch.object(module, 'logfunc') as log:
            _, rows, _ = self._run([path])
        self.assertEqual([row[-1] for row in rows], [cut_short.hex(), encoding.hex(), mixed.hex(), '{"k": 1}'])
        self.assertEqual([call.args[0].split()[-1] for call in log.call_args_list],
                         ['ExpatError', 'LookupError', 'TypeError'])

    def test_zero_and_negative_times_are_blank(self):
        self.assertEqual([module._mac(v) for v in (0, -1, None, 'x')], ['', '', '', ''])  # pylint: disable=protected-access

    def test_channel_type_comes_from_the_rows_own_store_and_a_fallback_only_when_unambiguous(self):
        def store(name, kind, invitation):
            statements = [
                ('CREATE TABLE ZCHANNEL (Z_PK INTEGER PRIMARY KEY, ZIDENTIFIER TEXT, ZSTATUSTYPE TEXT)', ()),
                ('INSERT INTO ZCHANNEL VALUES (?, ?, ?)', (1, 'CH1', kind)),
            ]
            if invitation:
                statements += [
                    ('CREATE TABLE ZRECEIVEDINVITATION (ZDATEINVITATIONCREATED REAL, ZINVITATIONIDENTIFIER TEXT, '
                     'ZINVITEDHANDLE TEXT, ZSENDERHANDLE TEXT, ZSTATUSTYPEIDENTIFIER TEXT, ZINVITATIONPAYLOAD BLOB, '
                     'ZCHANNEL INTEGER)', ()),
                    ('INSERT INTO ZRECEIVEDINVITATION VALUES (?, ?, ?, ?, ?, ?, ?)',
                     (700000000, 'I1', 'tel:+15550101', 'tel:+15550100', None, None, 1)),
                ]
            return self._db(name, statements)
        own = store('statuskit-a.db', 'com.example.own', True)
        sibling = store('statuskit-b.db', 'com.example.sibling', False)
        status = self._db('statuskit-local-v1.db', [
            ('CREATE TABLE ZSTATUS (ZDATECREATED REAL, ZDATEEXPIRED REAL, ZDATEPUBLISHED REAL, ZDATERECEIVED REAL, '
             'ZCHANNELIDENTIFIER TEXT, ZUNIQUEIDENTIFIER TEXT, ZRAWDATA BLOB)', ()),
            ('INSERT INTO ZSTATUS VALUES (?, ?, ?, ?, ?, ?, ?)', (700000100, None, None, None, 'CH1', 'S1', None)),
        ])
        _, rows, _ = self._run([own, sibling, status])
        self.assertEqual([(row[8], row[9]) for row in rows],
                         [('Invitation received', 'com.example.own'), ('Status', '')])

    def test_invitation_without_channel_table(self):
        path = self._db('statuskit-cloud.db', [
            ('CREATE TABLE ZRECEIVEDINVITATION (ZDATEINVITATIONCREATED REAL, ZINVITATIONIDENTIFIER TEXT, '
             'ZINVITEDHANDLE TEXT, ZSENDERHANDLE TEXT, ZSTATUSTYPEIDENTIFIER TEXT, ZINVITATIONPAYLOAD BLOB, '
             'ZCHANNEL INTEGER)', ()),
            ('INSERT INTO ZRECEIVEDINVITATION VALUES (?, ?, ?, ?, ?, ?, ?)',
             (700000000, 'I1', 'tel:+15550101', 'tel:+15550100', 'com.example.own', None, 1)),
        ])
        _, rows, _ = self._run([path])
        self.assertEqual(rows, [(at(700000000), '', '', '', 'I1', None, 'tel:+15550100', 'tel:+15550101',
                                 'Invitation received', 'com.example.own', '')])

    def test_channel_type_is_per_folder(self):
        paths = []
        for folder, kind in (('one', 'com.example.one'), ('two', 'com.example.two')):
            os.makedirs(os.path.join(self.folder, folder))
            paths.append(self._db(os.path.join(folder, 'statuskit-cloud.db'), [
                ('CREATE TABLE ZCHANNEL (Z_PK INTEGER PRIMARY KEY, ZIDENTIFIER TEXT, ZSTATUSTYPE TEXT)', ()),
                ('INSERT INTO ZCHANNEL VALUES (?, ?, ?)', (1, 'CH1', kind)),
                ('CREATE TABLE ZINVITEDUSER (ZDATEINVITATIONPAYLOADCREATED REAL, ZINVITEDHANDLE TEXT, '
                 'ZSENDERHANDLE TEXT, ZINVITATIONPAYLOAD BLOB, ZCHANNEL INTEGER)', ()),
                ('INSERT INTO ZINVITEDUSER VALUES (?, ?, ?, ?, ?)', (None, 'tel:+15550102', 'tel:+15550100', None, 1)),
            ]))
        _, rows, _ = self._run(paths)
        self.assertEqual([row[9] for row in rows], ['com.example.one', 'com.example.two'])

    def test_the_path_patterns(self):
        for name, artifact in module.__artifacts_v2__.items():
            full = '/private/var/mobile/Library/StatusKit/database/statuskit-cloud.db-wal'
            decoy = full.replace('StatusKit', 'StatusKit.decoy')
            self.assertTrue(any(fnmatch.fnmatch(full, p) for p in artifact['paths']), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']), name)


if __name__ == '__main__':
    unittest.main()
