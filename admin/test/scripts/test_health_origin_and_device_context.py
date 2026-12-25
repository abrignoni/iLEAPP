"""Names and headers of the Health origin product type and device context artifacts (synthetic stores)."""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import ConnectedDeviceInformation as module

COCOA = datetime(2001, 1, 1, tzinfo=timezone.utc).timestamp()
SECURE = '''
CREATE TABLE objects (creation_date REAL, provenance INTEGER);
CREATE TABLE data_provenances (ROWID INTEGER PRIMARY KEY, origin_product_type TEXT, origin_build TEXT, source_id INTEGER);
INSERT INTO data_provenances VALUES (1, 'Watch0,1', '1A1', 7);
INSERT INTO objects VALUES (100, 1), (200, 1);
'''
CONTEXT = '''
CREATE TABLE device_context (date_modified REAL, product_type_name TEXT, currentOS_name TEXT, currentOS_version TEXT);
INSERT INTO device_context VALUES (100, 'iPhone0,1', 'iOS', '18.0');
'''


class TestHealthOriginAndDeviceContext(unittest.TestCase):

    def run_artifact(self, function, filename, schema):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / filename
            with closing(sqlite3.connect(path)) as db:
                db.executescript(schema)
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      lookup_metadata=lambda _table, value: f'model of {value}',
                                      get_apple_os_version=lambda build, _product: f'version of {build}')
            headers, rows, _ = getattr(module, function).__wrapped__(context)
        self.assertEqual(len(rows), 1)
        return module.__artifacts_v2__[function]['name'], dict(
            zip((header[0] if isinstance(header, tuple) else header for header in headers), rows[0]))

    def test_the_origin_reports_name_what_the_provenance_rows_hold(self):
        for function, expected in (
                ('connected_device_info_device_history', 'Health - Origin Product Types and OS Builds'),
                ('connected_device_info_consolidated_connected_device_history', 'Health - Origin Product Types')):
            with self.subTest(function=function):
                name, row = self.run_artifact(function, 'healthdb_secure.sqlite', SECURE)
                self.assertEqual(name, expected)
                self.assertEqual(row['Origin Product Type'], 'Watch0,1')
                self.assertEqual([(name, value.timestamp() - COCOA) for name, value in list(row.items())[:2]],
                                 [('Earliest Record Added or Deleted', 100), ('Latest Record Added or Deleted', 200)])

    def test_a_build_with_one_creation_time_is_reported(self):
        _, row = self.run_artifact('connected_device_info_device_history', 'healthdb_secure.sqlite',
                                   SECURE.replace('(200, 1)', '(100, 1)'))
        self.assertEqual(row['Origin Build'], '1A1')
        self.assertEqual(row['Earliest Record Added or Deleted'], row['Latest Record Added or Deleted'])

    def test_device_context_does_not_call_its_product_type_an_origin(self):
        name, row = self.run_artifact('connected_device_information_current_device_info', 'healthdb.sqlite', CONTEXT)
        self.assertEqual(name, 'Health - Device Context')
        self.assertEqual((row['Product Type'], row['Device Model'], row['OS Version']),
                         ('iPhone0,1', 'model of iPhone0,1', 'iOS 18.0'))
        self.assertNotIn('Origin Product Type', row)


if __name__ == '__main__':
    unittest.main()
