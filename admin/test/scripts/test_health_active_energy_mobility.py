"""Synthetic SQLite coverage for the Health active energy and walking metric artifacts.

Every value below is invented. No Health data from a device is stored in this file.
"""
import datetime
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts.health import (
    health_active_energy, health_walking_asymmetry, health_walking_double_support,
    health_walking_speed, health_walking_step_length)

ARTIFACTS = {
    10: (health_active_energy, 'Active Energy Burned', 'kcal'),
    182: (health_walking_double_support, 'Walking Double Support Percentage',
          'fraction (0.0 - 1.0)'),
    187: (health_walking_speed, 'Walking Speed', 'm/s'),
    188: (health_walking_step_length, 'Walking Step Length', 'm'),
    194: (health_walking_asymmetry, 'Walking Asymmetry Percentage', 'fraction (0.0 - 1.0)'),
}

# 2001-01-01 plus 700,000,000 seconds is 2023-03-08 20:26:40 UTC.
START = 700000000.75
UTC = datetime.timezone.utc


def build_database(path, with_metadata_tables=True):
    """Create the tables the artifacts read and one invented sample per case below."""
    con = sqlite3.connect(path)
    con.executescript('''
        CREATE TABLE samples (data_id INTEGER PRIMARY KEY, start_date REAL, end_date REAL,
                              data_type INTEGER);
        CREATE TABLE quantity_samples (data_id INTEGER PRIMARY KEY, quantity REAL,
                                       original_quantity REAL, original_unit INTEGER);
        CREATE TABLE objects (data_id INTEGER PRIMARY KEY AUTOINCREMENT, uuid BLOB,
                              provenance INTEGER NOT NULL, type INTEGER, creation_date REAL);
        CREATE TABLE data_provenances (ROWID INTEGER PRIMARY KEY AUTOINCREMENT,
                                       origin_product_type TEXT, source_version TEXT,
                                       tz_name TEXT);
        INSERT INTO data_provenances VALUES (1, 'iPhone99,1', '99.0', 'Etc/Fake');
    ''')
    if with_metadata_tables:
        con.executescript('''
            CREATE TABLE metadata_keys (ROWID INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT);
            CREATE TABLE metadata_values (ROWID INTEGER PRIMARY KEY AUTOINCREMENT, key_id INTEGER,
                object_id INTEGER, value_type INTEGER, string_value TEXT, numerical_value REAL,
                date_value REAL, data_value BLOB);
            INSERT INTO metadata_keys VALUES (1, 'HKMetadataKeyDevicePlacementSide');
            INSERT INTO metadata_keys VALUES (2, 'FakeTextKey');
            INSERT INTO metadata_keys VALUES (3, 'FakeBlobKey');
        ''')

    def sample(data_id, data_type, quantity, offset=0.0, provenance=1, with_quantity=True):
        con.execute('INSERT INTO samples VALUES (?, ?, ?, ?)',
                    (data_id, START + offset, START + offset + 10.9, data_type))
        con.execute('INSERT INTO objects (data_id, provenance, type, creation_date) '
                    'VALUES (?, ?, 1, ?)', (data_id, provenance, START + offset + 60.5))
        if with_quantity:
            con.execute('INSERT INTO quantity_samples VALUES (?, ?, NULL, NULL)',
                        (data_id, quantity))

    sample(1, 10, 1.5)
    sample(2, 182, 0.3, offset=100)
    sample(3, 187, 1.2, offset=200)
    sample(4, 188, 0.7, offset=300)
    sample(5, 194, 0.02, offset=400)
    sample(6, 194, 0.04, offset=500)
    sample(7, 194, 0.06, offset=600)
    sample(8, 194, 0.08, offset=700)
    sample(9, 194, 0.1, offset=800)
    sample(10, 10, 9.9, offset=900, with_quantity=False)   # no quantity_samples row
    sample(11, 10, 2.5, offset=1000, provenance=99)        # no data_provenances record
    sample(12, 7, 33.0, offset=1100)                       # a type these artifacts do not read
    if with_metadata_tables:
        # Samples 5 to 8 hold the four HKDevicePlacementSide values 0 to 3 and sample 9 a
        # value outside that range; sample 6 also holds a text and a blob value.
        for data_id, side in ((5, 0), (6, 1), (7, 2), (8, 3), (9, 7)):
            con.execute('INSERT INTO metadata_values (key_id, object_id, value_type, '
                        'numerical_value) VALUES (1, ?, 1, ?)', (data_id, side))
        con.execute("INSERT INTO metadata_values (key_id, object_id, value_type, string_value) "
                    "VALUES (2, 6, 3, 'fake text')")
        con.execute("INSERT INTO metadata_values (key_id, object_id, value_type, data_value) "
                    "VALUES (3, 6, 6, X'00010203')")
        # A metadata row on a sample of a type no artifact here reads must not leak.
        con.execute('INSERT INTO metadata_values (key_id, object_id, value_type, numerical_value)'
                    ' VALUES (1, 12, 1, 2)')
    con.commit()
    con.close()


class TestHealthActiveEnergyMobility(unittest.TestCase):
    """Check the shared column layout, values, joins and metadata of the five artifacts."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_artifact(self, data_type, with_metadata_tables=True):
        """Run one artifact on a freshly built synthetic database."""
        path = self.root / f'db{data_type}{with_metadata_tables}.sqlite'
        build_database(path, with_metadata_tables)
        context = SimpleNamespace(get_source_file_path=lambda _: str(path),
                                  lookup_metadata=lambda _, key: 'model:' + str(key))
        return ARTIFACTS[data_type][0].__wrapped__(context)

    def test_headers_are_the_agreed_ten_columns_then_metadata(self):
        """The first ten headers are the layout agreed for the new Health parsers."""
        agreed = (('Start Timestamp', 'datetime'), ('End Timestamp', 'datetime'), 'Data Type',
                  'Data Type ID', 'Value', 'Unit', 'Device Model', 'Software Version',
                  'Timezone', ('Timestamp added to Health', 'datetime'))
        for data_type in ARTIFACTS:
            with self.subTest(data_type=data_type):
                headers, rows, _ = self.run_artifact(data_type)
                self.assertEqual(headers[:10], agreed)
                self.assertEqual(headers[10], 'Metadata')
                self.assertTrue(all(len(row) == len(headers) for row in rows))

    def test_each_type_reads_only_its_own_samples(self):
        """Row counts follow data_type; no quantity row is dropped silently or invented."""
        expected = {10: 2, 182: 1, 187: 1, 188: 1, 194: 5}
        for data_type, count in expected.items():
            with self.subTest(data_type=data_type):
                _, rows, source = self.run_artifact(data_type)
                self.assertEqual(len(rows), count)
                self.assertTrue(source.endswith('.sqlite'))
                name, unit = ARTIFACTS[data_type][1:]
                for row in rows:
                    self.assertEqual((row[2], row[3], row[5]), (name, data_type, unit))

    def test_values_times_and_provenance_fields(self):
        """Value is as stored, Cocoa times become UTC whole seconds, provenance fields map."""
        _, rows, _ = self.run_artifact(10)
        row = rows[0]
        self.assertEqual(row[0], datetime.datetime(2023, 3, 8, 20, 26, 40, tzinfo=UTC))
        self.assertEqual(row[1], datetime.datetime(2023, 3, 8, 20, 26, 51, tzinfo=UTC))
        self.assertEqual(row[4], 1.5)
        self.assertEqual(row[6:9], ('model:iPhone99,1', '99.0', 'Etc/Fake'))
        self.assertEqual(row[9], datetime.datetime(2023, 3, 8, 20, 27, 41, tzinfo=UTC))
        self.assertEqual(row[10], '')

    def test_sample_without_provenance_is_kept_with_blank_fields(self):
        """A sample whose provenance record is missing is still reported."""
        _, rows, _ = self.run_artifact(10)
        self.assertEqual([row[4] for row in rows], [1.5, 2.5])
        self.assertEqual(rows[1][6:9], ('model:None', None, None))

    def test_rows_are_in_start_order(self):
        """Rows follow start time, so a later sample never precedes an earlier one."""
        _, rows, _ = self.run_artifact(194)
        starts = [row[0] for row in rows]
        self.assertEqual(starts, sorted(starts))

    def test_device_placement_side_metadata(self):
        """The four HKDevicePlacementSide values are named; others, text and blobs as stored."""
        _, rows, _ = self.run_artifact(194)
        metadata = [row[10] for row in rows]
        self.assertEqual(metadata[0], 'HKMetadataKeyDevicePlacementSide=0 (Unknown)')
        self.assertEqual(metadata[1], 'FakeBlobKey=<blob 4 bytes>; FakeTextKey=fake text; '
                                      'HKMetadataKeyDevicePlacementSide=1 (Left)')
        self.assertEqual(metadata[2], 'HKMetadataKeyDevicePlacementSide=2 (Right)')
        self.assertEqual(metadata[3], 'HKMetadataKeyDevicePlacementSide=3 (Central)')
        self.assertEqual(metadata[4], 'HKMetadataKeyDevicePlacementSide=7')

    def test_metadata_of_other_types_does_not_leak(self):
        """Metadata attached to a type 7 sample appears in none of the five artifacts."""
        for data_type in ARTIFACTS:
            with self.subTest(data_type=data_type):
                _, rows, _ = self.run_artifact(data_type)
                if data_type != 194:
                    self.assertEqual({row[10] for row in rows}, {''})

    def test_database_without_metadata_tables(self):
        """An older database with no metadata tables still gives every sample."""
        _, rows, _ = self.run_artifact(194, with_metadata_tables=False)
        self.assertEqual(len(rows), 5)
        self.assertEqual({row[10] for row in rows}, {''})

    def test_missing_database_gives_no_rows(self):
        """A path that is not a database returns an empty table, not an exception."""
        bad = self.root / 'not_a_database.sqlite'
        bad.write_bytes(b'12345678')
        context = SimpleNamespace(get_source_file_path=lambda _: str(bad),
                                  lookup_metadata=lambda _, key: '')
        _, rows, _ = health_walking_speed.__wrapped__(context)
        self.assertEqual(list(rows), [])


if __name__ == '__main__':
    unittest.main()
