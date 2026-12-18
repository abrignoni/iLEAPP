"""identityServices reads ids-firewall-identityservicesd.db, ids-query.db and ids.db.

The databases are synthetic, written here, so no value comes from an extraction; the handles use
reserved example numbers and domains. The cases are one row per table read, a destinations archive
with a repeated handle, and a file named like a store that is not a database (logged, skipped), and the path patterns (fnmatch, with a decoy).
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
from unittest.mock import patch

from scripts.artifacts import identityServices as module

MAC = datetime(2001, 1, 1, tzinfo=timezone.utc)
STORE = os.path.join('private', 'var', 'mobile', 'Library', 'IdentityServices')


def archive():
    return plistlib.dumps({
        '$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': UID(1)},
        '$objects': ['$null', {'NS.objects': [UID(2), UID(4), UID(6)]},
                     {'prefixedURI': UID(3)}, 'tel:+15550100',
                     {'prefixedURI': UID(5)}, {'NS.string': 'mailto:user@example.com'},
                     {'prefixedURI': UID(3)}],
    }, fmt=plistlib.PlistFormat.FMT_BINARY)


class IdentityServicesTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, image, name, statements):
        folder = os.path.join(self.root, image, STORE)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, name)
        db = sqlite3.connect(path)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
        db.close()
        return path

    def _bad(self, name):
        folder = os.path.join(self.root, 'bad', STORE)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, name)
        with open(path, 'wb') as handle:
            handle.write(b'not a database' * 10)
        return path

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: os.path.relpath(path, self.root).replace(os.sep, '/'))
        return function.__wrapped__(context)

    def test_firewall_handles(self):
        path = self._db('a', 'ids-firewall-identityservicesd.db', [
            ('CREATE TABLE firewall_record (last_seen_date REAL, last_modified_date REAL, handle TEXT, '
             'service TEXT, category INTEGER, is_donated INTEGER, merge_id TEXT)', ()),
            ('INSERT INTO firewall_record VALUES (?, ?, ?, ?, ?, ?, ?)',
             (1700000000, None, 'tel:+15550100', 'com.example.service', 1, 0, 'M1')),
        ])
        _, rows, source = self._run(module.idsFirewallHandles, [path, self._bad('ids-firewall-identityservicesd.db')])
        self.assertEqual(rows, [(datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc), '', 'tel:+15550100',
                                 'com.example.service', 'M1', 1, 0)])
        self.assertEqual(source, path)

    def test_query_handles(self):
        path = self._db('a', 'ids-query.db', [
            ('CREATE TABLE ZIDSQUERYSDPUBLICIDENTITY (ZPERSISTEDDATE REAL, ZURI TEXT, ZSERVICE TEXT)', ()),
            ('INSERT INTO ZIDSQUERYSDPUBLICIDENTITY VALUES (?, ?, ?)',
             (700000000.125, 'mailto:user@example.com', 'com.example.service')),
            ('CREATE TABLE ZIDSQUERYSDSHORTHANDLE (ZPERSISTEDDATE REAL, ZURI TEXT, ZSHORTHANDLE TEXT)', ()),
            ('INSERT INTO ZIDSQUERYSDSHORTHANDLE VALUES (?, ?, ?)', (700000100, 'tel:+15550100', 'S1')),
            ('CREATE TABLE ZIDSOFFGRIDDELIVERYDONATEDHANDLE (ZFROMURI TEXT, ZTOURI TEXT, ZPRIORITY INTEGER)', ()),
            ('INSERT INTO ZIDSOFFGRIDDELIVERYDONATEDHANDLE VALUES (?, ?, ?)',
             ('tel:+15550100', 'tel:+15550101', 2)),
        ])
        _, rows, source = self._run(module.idsQueryHandles, [path, path + '-wal', self._bad('ids-query.db')])
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000000.125), 'Public identity', 'mailto:user@example.com',
             'com.example.service', '', '', ''),
            (MAC + timedelta(seconds=700000100), 'Short handle', 'tel:+15550100', '', '', 'S1', ''),
            ('', 'Off-grid donated handle', 'tel:+15550100', '', 'tel:+15550101', '', 2),
        ])
        self.assertEqual(source, path)

    def test_handle_report_distinguishes_records_from_lookups(self):
        info = module.__artifacts_v2__['idsQueryHandles']
        self.assertEqual(info['name'], 'IDS Handle Records')
        description = info['description'].lower()
        for record in ('public identity', 'short handle', 'off-grid donated handle'):
            self.assertIn(record, description)
        self.assertIn('no service or timestamp', description)
        self.assertIn('Only public identity rows record a service lookup', info['notes'])

    def test_outgoing_queue(self):
        path = self._db('a', 'ids.db', [
            ('CREATE TABLE outgoing_message (date REAL, enqueued_date REAL, expiration_date REAL, '
             'queue_one_identifier TEXT, destinations BLOB, is_sent INTEGER, command INTEGER, '
             'local_destination_device_uuid TEXT, account_guid TEXT, guid TEXT)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000, 700000001, 700086400, 'Q1', archive(), 1, 100, 'D1', 'A1', 'G1')),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000002, None, None, None, b'\x00', 0, 100, None, 'A1', 'G2')),
        ])
        _, rows, source = self._run(module.idsOutgoingQueue, [path, self._bad('ids.db')])
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000000), MAC + timedelta(seconds=700000001),
             MAC + timedelta(seconds=700086400), 'G1', 'A1', 'D1', 'Q1',
             'tel:+15550100, mailto:user@example.com', 1, 100),
            (MAC + timedelta(seconds=700000002), '', '', 'G2', 'A1', None, None, '', 0, 100),
        ])
        self.assertEqual(source, path)

    def test_destinations_follow_referenced_items_in_order(self):
        data = plistlib.loads(archive())
        data['$objects'][1]['NS.objects'] = [UID(4), UID(2), UID(4)]
        data['$objects'].append({'prefixedURI': 'mailto:unreferenced@example.com'})
        blob = plistlib.dumps(data, fmt=plistlib.PlistFormat.FMT_BINARY)
        self.assertEqual(module._destinations(blob),  # pylint: disable=protected-access
                         'mailto:user@example.com, tel:+15550100')

    def test_single_destination_requires_reachable_uri(self):
        data = plistlib.loads(archive())
        data['$objects'][1] = {'kIDSDestinationURIURIObject': UID(2)}
        for root, expected in ((UID(1), 'tel:+15550100'), (UID(0), ''), (UID(99), ''), (None, '')):
            with self.subTest(root=root):
                data['$top'] = {} if root is None else {'root': root}
                blob = plistlib.dumps(data, fmt=plistlib.PlistFormat.FMT_BINARY)
                self.assertEqual(module._destinations(blob), expected)  # pylint: disable=protected-access

    def test_the_path_patterns(self):
        stores = {'idsFirewallHandles': 'ids-firewall-identityservicesd.db',
                  'idsQueryHandles': 'ids-query.db', 'idsOutgoingQueue': 'ids.db'}
        for name, store in stores.items():
            patterns = module.__artifacts_v2__[name]['paths']
            real = 'x/private/var/mobile/Library/IdentityServices/' + store
            decoy = 'x/private/var/mobile/Library/IdentityServices.decoy/' + store
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)

    def test_nested_backup_folder_is_skipped(self):
        real_fw = self._db('a', 'ids-firewall-identityservicesd.db', [
            ('CREATE TABLE firewall_record (last_seen_date REAL, last_modified_date REAL, handle TEXT, '
             'service TEXT, category INTEGER, is_donated INTEGER, merge_id TEXT)', ()),
            ('INSERT INTO firewall_record VALUES (?, ?, ?, ?, ?, ?, ?)',
             (1700000000, None, 'tel:+15550100', 'com.example.service', 1, 0, 'M1')),
        ])
        backup_fw = os.path.join(self.root, 'a', STORE, 'ids-firewall-identityservicesd.db.backup', 'ids-firewall-identityservicesd.db')
        os.makedirs(os.path.dirname(backup_fw), exist_ok=True)
        shutil.copy2(real_fw, backup_fw)
        _, rows_fw, src_fw = self._run(module.idsFirewallHandles, [real_fw, real_fw + '-wal', backup_fw])
        self.assertEqual(len(rows_fw), 1)
        self.assertEqual(src_fw, real_fw)

        real_ids = self._db('a', 'ids.db', [
            ('CREATE TABLE outgoing_message (date REAL, enqueued_date REAL, expiration_date REAL, '
             'queue_one_identifier TEXT, destinations BLOB, is_sent INTEGER, command INTEGER, '
             'local_destination_device_uuid TEXT, account_guid TEXT, guid TEXT)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000, None, None, None, b'\x00', 0, 100, None, 'A1', 'G1')),
        ])
        backup_ids = os.path.join(self.root, 'a', STORE, 'ids.db.backup', 'ids.db')
        os.makedirs(os.path.dirname(backup_ids), exist_ok=True)
        shutil.copy2(real_ids, backup_ids)
        nested_dir = os.path.join(self.root, 'a', STORE, 'ids.db.backup', 'IdentityServices', 'ids.db')
        os.makedirs(os.path.dirname(nested_dir), exist_ok=True)
        shutil.copy2(real_ids, nested_dir)
        nested_lib = os.path.join(self.root, 'a', STORE, 'ids.db.backup', 'Library', 'IdentityServices', 'ids.db')
        os.makedirs(os.path.dirname(nested_lib), exist_ok=True)
        shutil.copy2(real_ids, nested_lib)
        _, rows_ids, src_ids = self._run(
            module.idsOutgoingQueue,
            [real_ids, real_ids + '-shm', backup_ids, nested_dir, nested_lib],
        )
        self.assertEqual(len(rows_ids), 1)
        self.assertEqual(src_ids, real_ids)

        case_named = self._db('IdentityServices', 'ids.db', [
            ('CREATE TABLE outgoing_message (date REAL, guid TEXT, destinations BLOB)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?)', (700000000, 'G-CASE', b'\x00')),
        ])
        _, rows_case, src_case = self._run(module.idsOutgoingQueue, [case_named])
        self.assertEqual(len(rows_case), 1)
        self.assertEqual(src_case, case_named)

    def test_case_insensitive_store_names_and_sidecars(self):
        fw_path = self._db('case', 'IDS-Firewall-IdentityServicesD.DB', [
            ('CREATE TABLE firewall_record (last_seen_date REAL, last_modified_date REAL, handle TEXT, '
             'service TEXT, category INTEGER, is_donated INTEGER, merge_id TEXT)', ()),
            ('INSERT INTO firewall_record VALUES (?, ?, ?, ?, ?, ?, ?)',
             (1700000000, None, 'tel:+15550100', 'com.example.service', 1, 0, 'M1')),
        ])
        q_path = self._db('case', 'IDS-QUERY.DB', [
            ('CREATE TABLE ZIDSQUERYSDPUBLICIDENTITY (ZPERSISTEDDATE REAL, ZURI TEXT, ZSERVICE TEXT)', ()),
            ('INSERT INTO ZIDSQUERYSDPUBLICIDENTITY VALUES (?, ?, ?)',
             (700000000.0, 'mailto:user@example.com', 'com.example.service')),
            ('CREATE TABLE ZIDSQUERYSDSHORTHANDLE (ZPERSISTEDDATE REAL, ZURI TEXT, ZSHORTHANDLE TEXT)', ()),
            ('CREATE TABLE ZIDSOFFGRIDDELIVERYDONATEDHANDLE (ZFROMURI TEXT, ZTOURI TEXT, ZPRIORITY INTEGER)', ()),
        ])
        ids_path = self._db('case', 'IDS.DB', [
            ('CREATE TABLE outgoing_message (date REAL, enqueued_date REAL, expiration_date REAL, '
             'queue_one_identifier TEXT, destinations BLOB, is_sent INTEGER, command INTEGER, '
             'local_destination_device_uuid TEXT, account_guid TEXT, guid TEXT)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000, None, None, None, b'\x00', 0, 100, None, 'A1', 'G1')),
        ])
        _, rows_fw, _ = self._run(module.idsFirewallHandles, [fw_path, fw_path + '-WAL'])
        _, rows_q, _ = self._run(module.idsQueryHandles, [q_path, q_path + '-SHM'])
        _, rows_ids, _ = self._run(module.idsOutgoingQueue, [ids_path, ids_path + '-WAL', ids_path + '-JOURNAL'])
        self.assertEqual(len(rows_fw), 1)
        self.assertEqual(len(rows_q), 1)
        self.assertEqual(len(rows_ids), 1)

    def test_multi_store_adds_source_file_column(self):
        p1 = self._db('img1', 'ids.db', [
            ('CREATE TABLE outgoing_message (date REAL, enqueued_date REAL, expiration_date REAL, '
             'queue_one_identifier TEXT, destinations BLOB, is_sent INTEGER, command INTEGER, '
             'local_destination_device_uuid TEXT, account_guid TEXT, guid TEXT)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000000, None, None, None, b'\x00', 0, 100, None, 'A1', 'G1')),
        ])
        p2 = self._db('img2', 'ids.db', [
            ('CREATE TABLE outgoing_message (date REAL, enqueued_date REAL, expiration_date REAL, '
             'queue_one_identifier TEXT, destinations BLOB, is_sent INTEGER, command INTEGER, '
             'local_destination_device_uuid TEXT, account_guid TEXT, guid TEXT)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
             (700000010, None, None, None, b'\x00', 1, 100, None, 'A2', 'G2')),
        ])
        headers, rows, source = self._run(module.idsOutgoingQueue, [p1, p2])
        self.assertEqual(headers[-1], 'Source File')
        self.assertEqual([r[-1] for r in rows], [
            'img1/private/var/mobile/Library/IdentityServices/ids.db',
            'img2/private/var/mobile/Library/IdentityServices/ids.db',
        ])
        self.assertEqual(source, f'{p1}\n{p2}')

    def test_legacy_outgoing_message_missing_optional_columns(self):
        path = self._db('legacy', 'ids.db', [
            ('CREATE TABLE outgoing_message (date REAL, guid TEXT, account_guid TEXT, '
             'destinations BLOB, is_sent INTEGER, command INTEGER)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?, ?)',
             (700000000, 'G1', 'A1', archive(), 1, 100)),
        ])
        headers, rows, source = self._run(module.idsOutgoingQueue, [path])
        self.assertNotIn('Source File', headers)
        self.assertEqual(rows, [
            (MAC + timedelta(seconds=700000000), '', '', 'G1', 'A1', '', '',
             'tel:+15550100, mailto:user@example.com', 1, 100),
        ])
        self.assertEqual(source, path)

    def test_outgoing_queue_accepts_any_supported_column(self):
        path = self._db('subset', 'ids.db', [
            ('CREATE TABLE outgoing_message (account_guid TEXT, queue_one_identifier TEXT, '
             'local_destination_device_uuid TEXT, is_sent INTEGER, command INTEGER)', ()),
            ('INSERT INTO outgoing_message VALUES (?, ?, ?, ?, ?)',
             ('A1', 'Q1', 'D1', 1, 100)),
        ])
        _, rows, source = self._run(module.idsOutgoingQueue, [path])
        self.assertEqual(rows, [('', '', '', '', 'A1', 'D1', 'Q1', '', 1, 100)])
        self.assertEqual(source, path)

    def test_outgoing_queue_logs_unrecognized_schema(self):
        path = self._db('unknown', 'ids.db', [
            ('CREATE TABLE outgoing_message (unknown_col TEXT)', ()),
            ('INSERT INTO outgoing_message VALUES (?)', ('x',)),
        ])
        with patch.object(module, 'logfunc') as mock_log:
            _, rows, source = self._run(module.idsOutgoingQueue, [path])
        self.assertEqual(rows, [])
        self.assertEqual(source, '')
        mock_log.assert_called_once()
        self.assertIn('outgoing_message', mock_log.call_args[0][0])


if __name__ == '__main__':
    unittest.main()
