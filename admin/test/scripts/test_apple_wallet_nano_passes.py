"""Apple Watch copy of the Wallet store (nanopasses.sqlite3). Every row and value here is made up."""
import os
import plistlib
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import appleWalletPasses as parser

_COLUMNS = {
    'pass': 'unique_id, organization_name, type_id, localized_description, ingested_date, delete_pending, '
            'encoded_pass, front_field_buckets, back_field_buckets',
    'transactions': 'transaction_id, transaction_date, encoded_transaction, transaction_type, '
                    'transaction_source_identifier, pass_unique_id',
    'transaction_source': 'transaction_source_identifier, pass_unique_id',
}


def _number(mantissa, exponent, negative=False):
    return {'NS.mantissa': mantissa.to_bytes(16, 'little'), 'NS.mantissa.bo': 1, 'NS.exponent': exponent,
            'NS.negative': negative}


class NanoPassesTests(unittest.TestCase):

    def _run(self, artifact, *stores):
        """(headers, rows) of artifact over one store per {table: rows}, each in its own DeviceRegistry folder."""
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for number, tables in enumerate(stores):
                path = os.path.join(folder, 'x', 'DeviceRegistry', f'WATCH{number}', 'NanoPasses', 'nanopasses.sqlite3')
                os.makedirs(os.path.dirname(path))
                paths.append(path)
                if tables is None:
                    with open(path, 'wb') as file:
                        file.write(b'not a database' * 100)
                    continue
                with closing(sqlite3.connect(path)) as db:
                    for table, rows in tables.items():
                        db.execute(f'CREATE TABLE {table} ({_COLUMNS[table]})')
                        for row in rows:
                            db.execute(f"INSERT INTO {table} VALUES ({','.join('?' * len(row))})", row)
                    db.commit()
            context = SimpleNamespace(get_files_found=lambda: paths,
                                      get_relative_path=lambda path: os.path.relpath(path, folder))
            headers, rows, _ = artifact.__wrapped__(context)
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def _pass(self, encoded, front=None, back=None):
        rows = self._run(parser.get_appleWalletNanoPasses,
                         {'pass': [('id', 'org', 'type', 'text', 1, 0, encoded, front, back)]})
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_fields_show_label_and_value(self):
        buckets = plistlib.dumps([[], [{'label': 'CARD', 'value': '1234', 'unformattedValue': '1234', 'key': 'card'},
                                       {'label': 'PHONE', 'value': '', 'unformattedValue': '555', 'key': 'phone'}],
                                  [{'key': 'gate', 'value': 'A1'}, {'key': 'balance', 'value': 0, 'unformattedValue': '9'}]])
        row = self._pass(None, buckets, buckets)
        self.assertEqual(row['Front Fields'], 'CARD: 1234\nPHONE: 555\ngate: A1\nbalance: 0')
        self.assertEqual(row['Back Fields'], row['Front Fields'])

    def test_encoded_pass(self):
        row = self._pass(plistlib.dumps({
            'primaryAccountSuffix': '1234', 'serialNumber': 's1', 'originalProvisioningDate': datetime(2026, 1, 2, 3, 4),
            'devicePrimaryPaymentApplication': {'DPANSuffix': '9876'}, 'empty': '', 'zero': 0, 'raw': b'x',
            'content': {'frontFieldBuckets': [[{'label': 'CARD'}]], 'labelColor': {'red': 1.0}, 'seat': '12A'}}))
        self.assertEqual((row['Card Number Suffix'], row['Device Account Number Suffix'], row['Serial Number']),
                         ('1234', '9876', 's1'))
        self.assertEqual(row['Original Provisioning Date'], datetime(2026, 1, 2, 3, 4, tzinfo=timezone.utc))
        self.assertIn('content.seat: 12A', row['Other Pass Content'])
        for left_out in ('empty', 'zero', 'raw', 'CARD', 'Color'):
            self.assertNotIn(left_out, row['Other Pass Content'])
        self.assertEqual(row['Device Registry ID'], 'WATCH0')

    def test_empty_and_unreadable_plists_give_no_text(self):
        for blob in (None, b'', b'not a plist'):
            with self.subTest(blob=blob):
                row = self._pass(blob, blob, blob)
                self.assertEqual((row['Front Fields'], row['Back Fields'], row['Other Pass Content']), ('', '', ''))

    def test_transaction(self):
        stored = {'transactionDate': datetime(2026, 1, 2), 'locationDate': datetime(2026, 1, 2, 1),
                  'amount': _number(1246, -2), 'currencyCode': 'USD', 'locationLatitude': 1.5, 'locationLongitude': -2.5,
                  'merchant': {'displayName': 'Shop', 'name': 'SHOP 1',
                               'mapsMerchant': {'postalAddress': {'_city': 'Town', '_country': 'Land'}}}}
        tables = {'pass': [('p1', 'Bank', 't', 'Debit', 1, 0, None, None, None)], 'transaction_source': [('src', 'p1')],
                  'transactions': [('t1', 789004800, plistlib.dumps(stored), 0, 'src', None),
                                   ('t2', 789004800, plistlib.dumps({'locationLatitude': 0.0, 'locationLongitude': 0.0,
                                                                     'locationHorizontalAccuracy': 0.0}), 0, 'gone', None)]}
        first, second = self._run(parser.get_appleWatchWalletTransactions, tables)
        self.assertEqual((first['Merchant'], first['Merchant Name'], first['Amount'], first['Card'],
                          first['Maps Merchant Address'], first['Latitude']),
                         ('Shop', 'SHOP 1', '12.46', 'Bank - Debit', 'Town, Land', 1.5))
        self.assertEqual((second['Latitude'], second['Longitude'], second['Horizontal Accuracy (as stored)'],
                          second['Card'], second['Amount']), ('', '', '', '', ''))

    def test_a_store_without_transaction_source(self):
        rows = self._run(parser.get_appleWatchWalletTransactions, {
            'pass': [('p1', 'Bank', 't', None, 1, 0, None, None, None)],
            'transactions': [('t1', 1, None, 0, None, 'p1')]})
        self.assertEqual([row['Card'] for row in rows], ['Bank'])

    def test_an_unreadable_store_does_not_cost_the_other_watch(self):
        tables = {'pass': [], 'transaction_source': [], 'transactions': [('t1', 1, None, 0, None, None)]}
        rows = self._run(parser.get_appleWatchWalletTransactions, None, tables)
        self.assertEqual([row['Device Registry ID'] for row in rows], ['WATCH1'])

    def test_a_store_damaged_part_way_does_not_cost_the_other_watch(self):
        blob = b'x' * 3000
        damaged = {'pass': [], 'transaction_source': [],
                   'transactions': [(f't{number}', 1, blob, 0, None, None) for number in range(40)]}
        whole = {'transactions': [('other', 1, None, 0, None, None)]}
        real_open = parser.open_sqlite_db_readonly

        def damage(path):
            if 'WATCH0' in path:
                with open(path, 'r+b') as file:
                    file.seek(-20 * 4096, os.SEEK_END)
                    file.write(b'\xff' * 4096 * 20)
            return real_open(path)

        with mock.patch.object(parser, 'open_sqlite_db_readonly', side_effect=damage), \
                mock.patch.object(parser, 'logfunc') as log:
            rows = self._run(parser.get_appleWatchWalletTransactions, damaged, whole)
        self.assertEqual(rows[-1]['Transaction ID'], 'other')
        self.assertTrue(1 < len(rows) < 41)
        self.assertIn('could not be read in full', log.call_args.args[0])

    def test_cards_that_cannot_be_read_do_not_cost_the_transactions(self):
        with mock.patch.object(parser, '_cards', side_effect=sqlite3.DatabaseError('malformed')), \
                mock.patch.object(parser, 'logfunc') as log:
            rows = self._run(parser.get_appleWatchWalletTransactions,
                             {'transactions': [('t1', 1, None, 0, 'src', None)]})
        self.assertEqual([(row['Transaction ID'], row['Card']) for row in rows], [('t1', '')])
        self.assertEqual(log.call_count, 1)

    def test_decimal_numbers(self):
        # The keys and values NSKeyedArchiver writes for these amounts on macOS.
        for number, text in ((_number(1995, -2), '19.95'), (_number(35, -1, True), '-3.5'), (_number(1, 3), '1000'),
                             (_number(0, 0), '0'), (_number(123456789, -2), '1234567.89')):
            self.assertEqual(parser._decimal(number), text)  # pylint: disable=protected-access
        self.assertEqual(parser._decimal(''), '')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
