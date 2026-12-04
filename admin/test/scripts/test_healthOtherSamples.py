"""healthOtherSamples lists the Health samples no artifact of health.py lists.

The databases are synthetic, written here, so no value comes from an extraction. The cases are
samples health.py lists (a weight, steps and flights climbed with quantity and provenance, Watch
sleep, a workout) and samples it does not (steps without a quantity, flights climbed whose
provenance is missing, iPhone sleep, two types health.py does not read), with healthdb.sqlite
attached and without it, no database, a file that is not a database, a database without the
metadata tables, sleep with no origin product, and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import healthOtherSamples as module

SCHEMA = '''
    CREATE TABLE samples (data_id INTEGER, start_date REAL, end_date REAL, data_type INTEGER);
    CREATE TABLE quantity_samples (data_id INTEGER, quantity REAL, original_quantity REAL, original_unit INTEGER);
    CREATE TABLE unit_strings (ROWID INTEGER PRIMARY KEY, unit_string TEXT);
    CREATE TABLE category_samples (data_id INTEGER, value INTEGER);
    CREATE TABLE objects (data_id INTEGER, provenance INTEGER, type INTEGER, creation_date REAL);
    CREATE TABLE data_provenances (ROWID INTEGER PRIMARY KEY, origin_product_type TEXT, source_id INTEGER);
    CREATE TABLE metadata_keys (ROWID INTEGER PRIMARY KEY, key TEXT);
    CREATE TABLE metadata_values (object_id INTEGER, key_id INTEGER, string_value TEXT, numerical_value REAL);
    CREATE TABLE workouts (data_id INTEGER);
    INSERT INTO unit_strings VALUES (1, 'm/s'), (2, 'kcal');
    INSERT INTO data_provenances VALUES (1, 'iPhone15,2', 1), (2, 'Watch6,1', 1);
    INSERT INTO metadata_keys VALUES (1, 'HKMetadataKeyExample');
    INSERT INTO metadata_values VALUES (9, 1, 'stored text', NULL);
    INSERT INTO workouts VALUES (8);
'''
# data_id: (data_type, quantity, unit, category value, provenance); start = 700000000 + 10 * data_id.
SAMPLES = {
    1: (3, 70.0, None, None, 1),     # weight: listed
    2: (7, 100, None, None, 1),      # steps with quantity and provenance: listed
    3: (7, None, None, None, 1),     # steps without a quantity
    4: (12, 2, None, None, 1),       # flights climbed: listed
    5: (12, 3, None, None, 99),      # flights climbed whose provenance row is missing
    6: (63, None, None, 3, 2),       # Watch sleep: listed
    7: (63, None, None, 3, 1),       # iPhone sleep
    8: (79, None, None, None, 2),    # a workout: listed
    9: (187, 1.2, 1, None, 1),       # walking speed: not read by health.py
    10: (9, 50.0, 2, None, 1),       # resting energy: not read by health.py as a sample
}


class HealthOtherSamplesTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.folder = self.root / 'private' / 'var' / 'mobile' / 'Library' / 'Health'
        self.folder.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _secure(self):
        path = self.folder / 'healthdb_secure.sqlite'
        con = sqlite3.connect(path)
        con.executescript(SCHEMA)
        for data_id, (data_type, quantity, unit, value, provenance) in SAMPLES.items():
            start = 700_000_000 + 10 * data_id
            con.execute('INSERT INTO samples VALUES (?, ?, ?, ?)', (data_id, start, start + 5, data_type))
            con.execute('INSERT INTO objects VALUES (?, ?, 1, ?)', (data_id, provenance, start + 1))
            if quantity is not None:
                con.execute('INSERT INTO quantity_samples VALUES (?, ?, ?, ?)', (data_id, quantity, quantity, unit))
            if value is not None:
                con.execute('INSERT INTO category_samples VALUES (?, ?)', (data_id, value))
        con.commit()
        con.close()
        return str(path)

    def _healthdb(self):
        path = self.folder / 'healthdb.sqlite'
        con = sqlite3.connect(path)
        con.executescript("CREATE TABLE sources (ROWID INTEGER PRIMARY KEY, name TEXT);"
                          "INSERT INTO sources VALUES (1, 'Health');")
        con.close()
        return str(path)

    def _run(self, files):
        context = SimpleNamespace(get_source_file_path=files.get, get_relative_path=lambda path: os.path.relpath(path, self.root).replace(os.sep, '/'))
        return module.health_other_samples.__wrapped__(context)

    def test_unlisted_samples_with_reasons_and_source_names(self):
        secure, healthdb = self._secure(), self._healthdb()
        headers, rows, source = self._run({'healthdb_secure.sqlite': secure, 'healthdb.sqlite': healthdb})

        self.assertEqual(headers[0], ('Start Time', 'datetime'))
        self.assertEqual(len(headers), 15)
        self.assertEqual([(r[3], r[5], r[6], r[7]) for r in rows], [
            (10, 9, 'Resting Energy', 'Data type not read by health.py'),
            (9, 187, '', 'Data type not read by health.py'),
            (7, 63, 'Sleep', 'Sleep not from a Watch, or with category value 0, 1 or none'),
            (5, 12, 'Flights Climbed', 'Flights climbed without a quantity, an object or a provenance'),
            (3, 7, 'Steps', 'Steps without a quantity, an object or a provenance')])
        speed = rows[1]
        self.assertEqual(str(speed[0])[:19], '2023-03-08 20:28:10')
        self.assertEqual(str(speed[1])[:19], '2023-03-08 20:28:15')
        self.assertEqual(str(speed[2])[:19], '2023-03-08 20:28:11')
        self.assertEqual(speed[4], 1)
        self.assertEqual(speed[8:], (1.2, 1.2, 'm/s', None, 1, 'Health', 'HKMetadataKeyExample=stored text'))
        self.assertEqual(rows[2][11], 3)
        self.assertEqual(source.split('\n'), [secure, healthdb])

    def test_without_healthdb_the_source_name_is_blank(self):
        secure = self._secure()
        _, rows, source = self._run({'healthdb_secure.sqlite': secure})
        self.assertEqual(len(rows), 5)
        self.assertEqual({r[13] for r in rows}, {None})
        self.assertEqual(source, secure)

    def test_healthdb_without_sources_and_a_null_workout_id(self):
        secure, healthdb = self._secure(), str(self.folder / 'healthdb.sqlite')
        sqlite3.connect(healthdb).close()
        con = sqlite3.connect(secure)
        con.execute('INSERT INTO workouts VALUES (NULL)')
        con.commit()
        con.close()
        _, rows, source = self._run({'healthdb_secure.sqlite': secure, 'healthdb.sqlite': healthdb})
        self.assertEqual(len(rows), 5)
        self.assertEqual({r[13] for r in rows}, {None})
        self.assertEqual(source, secure)

    def test_no_database_and_a_file_that_is_not_a_database(self):
        self.assertEqual(self._run({})[1:], ([], ''))
        bad = self.folder / 'healthdb_secure.sqlite'
        bad.write_bytes(b'not a database at all, just bytes')
        _, rows, _ = self._run({'healthdb_secure.sqlite': str(bad)})
        self.assertEqual(list(rows), [])

    def test_without_metadata_tables_the_samples_stay(self):
        secure = self._secure()
        con = sqlite3.connect(secure)
        con.execute('DROP TABLE metadata_keys')
        con.commit()
        con.close()
        _, rows, _ = self._run({'healthdb_secure.sqlite': secure})
        self.assertEqual(len(rows), 5)
        self.assertEqual({r[14] for r in rows}, {None})

    def test_sleep_with_no_origin_product_says_so(self):
        secure = self._secure()
        con = sqlite3.connect(secure)
        con.execute("INSERT INTO data_provenances VALUES (3, NULL, 1)")
        con.execute('INSERT INTO samples VALUES (11, 700000110, 700000115, 63)')
        con.execute('INSERT INTO objects VALUES (11, 3, 1, 700000111)')
        con.execute('INSERT INTO category_samples VALUES (11, 3)')
        con.commit()
        con.close()
        _, rows, _ = self._run({'healthdb_secure.sqlite': secure})
        self.assertEqual([r[7] for r in rows if r[3] == 11], ['Sleep with no origin product stored'])
        self.assertEqual([r[7] for r in rows if r[3] == 7],
                         ['Sleep not from a Watch, or with category value 0, 1 or none'])

    def test_the_path_patterns(self):
        for name, artifact in module.__artifacts_v2__.items():
            patterns = artifact['paths']
            for store in ('healthdb_secure.sqlite', 'healthdb.sqlite'):
                real = 'x/private/var/mobile/Library/Health/' + store
                decoy = 'x/private/var/mobile/Library/Health.decoy/' + store
                self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), name)
                self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)


if __name__ == '__main__':
    unittest.main()
