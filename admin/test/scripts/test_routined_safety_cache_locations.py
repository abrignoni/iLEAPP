"""Routined Safety Monitor locations: rows from a made-up SafetyCache.sqlite.

The table uses the CREATE TABLE text iOS writes. Every value is invented.
"""
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import routinedSafetyCacheLocations as mod  # pylint: disable=wrong-import-position

SCHEMA = ("CREATE TABLE ZSMINITIATORLOCATIONMO ( Z_PK INTEGER PRIMARY KEY, Z_ENT INTEGER, "
          "Z_OPT INTEGER, ZALTITUDE FLOAT, ZDATE TIMESTAMP, ZHUNC FLOAT, ZLATITUDE FLOAT, "
          "ZLONGITUDE FLOAT, ZVUNC FLOAT, ZIDENTIFIER BLOB )")


class SafetyCacheLocationsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def make(self, rows, schema=SCHEMA):
        folder = self.root / 'private/var/mobile/Library/Caches/com.apple.routined'
        folder.mkdir(parents=True)
        path = folder / 'SafetyCache.sqlite'
        con = sqlite3.connect(path)
        con.execute(schema)
        if rows:
            con.executemany('INSERT INTO ZSMINITIATORLOCATIONMO (ZDATE, ZLATITUDE, ZLONGITUDE, '
                            'ZALTITUDE, ZHUNC, ZVUNC, ZIDENTIFIER) VALUES (?, ?, ?, ?, ?, ?, ?)',
                            rows)
        con.commit()
        con.close()
        wal = Path(str(path) + '-wal')
        wal.write_bytes(b'')
        return [str(path), str(wal)]

    def run_artifact(self, files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        return mod.routinedSafetyCacheLocations.__wrapped__(context)

    def test_rows_in_time_order_with_cocoa_dates_and_uuid(self):
        ident = bytes(range(16))
        files = self.make([(700000100.0, 1.5, 2.5, 30.0, 5.0, -1.0, b'\xff' * 16),
                           (700000000.0, 3.5, 4.5, 0.0, 9.0, 2.0, ident)])
        _, rows, source = self.run_artifact(files)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][0].year, 2023)
        self.assertEqual(rows[0][0].timestamp(), 978307200 + 700000000)
        self.assertEqual(rows[0][1:6], (3.5, 4.5, 0.0, 9.0, 2.0))
        self.assertEqual(rows[0][6], '00010203-0405-0607-0809-0A0B0C0D0E0F')
        self.assertEqual(source, files[0])

    def test_missing_table_gives_no_rows(self):
        files = self.make([], schema='CREATE TABLE ZSMINITIATORLOCATIONMO (Z_PK INTEGER)')
        con = sqlite3.connect(files[0])
        con.execute('DROP TABLE ZSMINITIATORLOCATIONMO')
        con.commit()
        con.close()
        _, rows, source = self.run_artifact(files)
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
