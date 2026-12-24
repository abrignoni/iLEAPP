"""Data Usage reports every row, those with a NULL ZKIND and those with ZKIND 257 included.

The databases are synthetic, written here, so no value comes from an extraction.
"""
import os
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import DataUsage as module

KIND = 'ZKIND (as stored)'
MOBILE_IN = 'Mobile/WWAN In (Bytes)'


class DataUsageNullKindTests(unittest.TestCase):

    def _rows(self, wifi, orphan_kind=None):
        """The report's rows as dictionaries, from a store with or without the Wi-Fi columns.
        orphan_kind adds a usage row of that ZKIND whose process record is missing."""
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, 'DataUsage.sqlite')
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE ZPROCESS (Z_PK INTEGER PRIMARY KEY, ZFIRSTTIMESTAMP TIMESTAMP, '
                       'ZTIMESTAMP TIMESTAMP, ZBUNDLENAME VARCHAR, ZPROCNAME VARCHAR)')
            db.execute('CREATE TABLE ZLIVEUSAGE (Z_PK INTEGER PRIMARY KEY, ZKIND INTEGER, '
                       'ZHASPROCESS INTEGER, ZTIMESTAMP TIMESTAMP, ZWWANIN FLOAT, ZWWANOUT FLOAT'
                       + (', ZWIFIIN FLOAT, ZWIFIOUT FLOAT)' if wifi else ')'))
            db.executemany('INSERT INTO ZPROCESS VALUES (?, ?, ?, ?, ?)', [
                (1, 700000000, 700000100, 'com.example.app', 'example/com.example.app'),
                (2, 700000000, 700000100, None, 'CumulativeUsageTracker'),
                (3, 700000000, 700000100, None, '_personalhotspot_')])
            db.executemany(
                'INSERT INTO ZLIVEUSAGE (ZKIND, ZHASPROCESS, ZTIMESTAMP, ZWWANIN, ZWWANOUT) '
                'VALUES (?, ?, ?, ?, ?)', [
                    (0, 1, 700000050, 10, 1), (None, 1, None, 20, 2),
                    (257, 3, 700000060, 40, 4), (255, 2, 700000070, 33, 0)])
            if orphan_kind is not None:
                db.execute('INSERT INTO ZLIVEUSAGE (ZKIND, ZHASPROCESS, ZTIMESTAMP, ZWWANIN, ZWWANOUT) '
                           'VALUES (?, 99, 700000080, 50, 5)', (orphan_kind,))
            db.commit()
            db.close()
            headers, rows, _ = module.get_DataUsage.__wrapped__(
                SimpleNamespace(get_files_found=lambda: [path]))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.assertEqual('Wifi In (Bytes)' in names, wifi)
        return [dict(zip(names, row)) for row in rows]

    def test_every_kind_is_reported_as_stored(self):
        for wifi in (True, False):
            with self.subTest(wifi=wifi):
                self.assertEqual([(row[KIND], row[MOBILE_IN]) for row in self._rows(wifi)],
                                 [(0, 10), (None, 20), (257, 40), (255, 33)])

    def test_null_kind_row_keeps_its_process_and_has_no_entry_time(self):
        for wifi in (True, False):
            with self.subTest(wifi=wifi):
                row = self._rows(wifi)[1]
                self.assertEqual((row['Bundle Name'], row['Process Name']),
                                 ('com.example.app', 'example'))
                self.assertIsNone(row['Usage Entry Timestamp'])

    def test_hotspot_row_names_its_process(self):
        for wifi in (True, False):
            with self.subTest(wifi=wifi):
                rows = [row for row in self._rows(wifi) if row[KIND] == 257]
                self.assertEqual([(row['Process Name'], row['Bundle Name']) for row in rows],
                                 [('_personalhotspot_', None)])

    def test_a_row_with_no_process_record_does_not_stop_the_report(self):
        for wifi in (True, False):
            with self.subTest(wifi=wifi):
                rows = self._rows(wifi, orphan_kind=257)
                self.assertEqual(rows[:4], self._rows(wifi))
                self.assertEqual((rows[4][KIND], rows[4][MOBILE_IN], rows[4]['Process Name'],
                                  rows[4]['Bundle Name']), (257, 50, '', None))


if __name__ == '__main__':
    unittest.main()
