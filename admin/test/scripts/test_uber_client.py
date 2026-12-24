"""Synthetic checks for the Uber artifacts. All values are invented."""
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from scripts.artifacts import uberClient  # pylint: disable=wrong-import-position

CLIENT = {
    'firstName': 'First', 'mobileCountryIso2': 'XX', 'lastSelectedPaymentProfileUUID': 'pay-1',
    'uuid': 'user-1', 'totalCompletedRidersTripsCount': 0,
    'meta': {'lastModifiedTimeMs': 1700000000000},
}
PROFILES = [
    {'uuid': 'pay-1', 'updatedAt': '2023-11-15T00:13:20+02:00', 'tokenType': 'token_a',
     'displayable': {'displayName': 'Display A'}, 'cardNumber': 'WORD', 'useCase': 'personal',
     'billingCountryIso2': 'XX'},
    {'uuid': 'pay-2', 'updatedAt': 'not a time', 'tokenType': 'token_b'},
    {'uuid': 'pay-3', 'tokenType': 'token_c', 'cardExpirationEpoch': 1700000000000},
]
MESSAGES = [
    {'meta': {'time_ms': 1700000005000,
              'location': {'gps_time_ms': 1700000001000, 'city': 'city-a', 'latitude': 1.5,
                           'longitude': 2.5}},
     'data': {'name': 'event-a',
              'ui_state': {'timestamp_ms': 1700000003000, 'metadata': {'mode': 'm'},
                           'scene': ['s']}}},
    {'meta': {'time_ms': 1700000006000},
     'data': {'value_map': {'targetLocation.latitude': '3.5', 'targetLocation.longitude': '4.5'}}},
]


def utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc)


class UberClientTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def write_json(self, name, content):
        path = os.path.join(self.folder, name)
        with open(path, 'w', encoding='utf-8') as handle:
            json.dump(content, handle)
        return path

    def rows(self, function, path):
        context = SimpleNamespace(get_files_found=lambda: [path],
                                  get_relative_path=os.path.basename)
        headers, data_list, _ = function.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in data_list:
            self.assertEqual(len(row), len(names))
        return names, [dict(zip(names, row)) for row in data_list]

    def test_account_has_client_file_time_and_trip_count(self):
        self.write_json('clientStatus', {'meta': {'lastModifiedTimeMs': 1700000009000}})
        self.write_json('targetLocationSynced', {'latitude': 1.5, 'longitude': 2.5})
        names, rows = self.rows(uberClient.uber_account, self.write_json('client', CLIENT))
        self.assertEqual(names[:2], ['Client Status Last Modified', 'Client File Last Modified'])
        row = rows[0]
        self.assertEqual(row['Client Status Last Modified'], utc(1700000009))
        self.assertEqual(row['Client File Last Modified'], utc(1700000000))
        self.assertEqual(row['Completed Trips Count'], 0)
        self.assertEqual((row['First name'], row['Mobile Country Code (ISO)']), ('First', 'XX'))
        self.assertEqual((row['Latitude'], row['Longitude']), (1.5, 2.5))
        self.assertEqual((row['Last Selected Payment Profile ID'], row['User ID']),
                         ('pay-1', 'user-1'))

    def test_payment_profiles_show_update_time_and_kind(self):
        with mock.patch.object(uberClient, 'logfunc') as log:
            names, rows = self.rows(uberClient.uber_payment_profiles,
                                    self.write_json('profiles', PROFILES))
        self.assertEqual(names[:2], ['Updated At', 'Expires'])
        self.assertEqual([r['ID'] for r in rows], ['pay-1', 'pay-2', 'pay-3'])
        self.assertEqual([r['Updated At'] for r in rows], [utc(1700000000), '', ''])
        self.assertEqual([r['Expires'] for r in rows], ['', '', utc(1700000000)])
        self.assertEqual([r['Display Name'] for r in rows], ['Display A', None, None])
        self.assertEqual([r['Token Type'] for r in rows], ['token_a', 'token_b', 'token_c'])
        self.assertEqual((rows[0]['cardNumber (as stored)'], rows[0]['Use Case'],
                          rows[0]['Billing Country Code (ISO)']), ('WORD', 'personal', 'XX'))
        log.assert_called_once()

    def check_unreadable_update_time(self, value):
        profiles = [{'uuid': 'pay-1', 'updatedAt': value}, PROFILES[0]]
        with mock.patch.object(uberClient, 'logfunc') as log:
            _, rows = self.rows(uberClient.uber_payment_profiles,
                                self.write_json('profiles', profiles))
        self.assertEqual([r['Updated At'] for r in rows], ['', utc(1700000000)])
        log.assert_called_once()

    def test_update_time_without_an_offset_is_blank(self):
        self.check_unreadable_update_time('2023-11-15T00:13:20')

    def test_update_time_out_of_range_is_blank(self):
        self.check_unreadable_update_time('0001-01-01T00:00:00+05:00')

    def test_messages_keep_every_row_with_the_times_together(self):
        path = os.path.join(self.folder, 'ur_message.db')
        connection = sqlite3.connect(path)
        connection.execute('CREATE TABLE message (auto_row_id INTEGER PRIMARY KEY, '
                           'message_type TEXT, content TEXT)')
        connection.executemany('INSERT INTO message (message_type, content) VALUES (?, ?)',
                               [('type-a', json.dumps({'jsonConformingObject': m}))
                                for m in MESSAGES])
        connection.commit()
        connection.close()
        names, rows = self.rows(uberClient.uber_ur_locations, path)
        self.assertEqual(names[:4], ['Timestamp', 'GPS timestamp', 'UI Timestamp', 'Type'])
        self.assertEqual(len(rows), 2)
        first, second = rows
        self.assertEqual([first[n] for n in names[:4]],
                         [utc(1700000005), utc(1700000001), utc(1700000003), 'type-a'])
        self.assertEqual((first['City'], first['Latitude'], first['Longitude'],
                          first['Data Name']), ('city-a', 1.5, 2.5, 'event-a'))
        self.assertEqual((first['UI State Metadata'], first['UI State Scene']),
                         ('{"mode":"m"}', '["s"]'))
        self.assertIsNone(second['Latitude'])


if __name__ == '__main__':
    unittest.main()
