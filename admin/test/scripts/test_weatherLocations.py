"""weatherLocations reads the locationInfo and currentWeather tables of Weather's weather-data.db.

The database is synthetic, written here, so no value comes from an extraction. The cases are a row
of each table, an id that does not start with coordinates, a store with neither table and a file
named weather-data.db that is not a database (both logged, skipped), and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import weatherLocations as module

STORE = os.path.join('private', 'var', 'mobile', 'Library', 'Weather')


class WeatherLocationsTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, image):
        folder = os.path.join(self.root, image, STORE)
        os.makedirs(folder)
        return os.path.join(folder, 'weather-data.db')

    def _db(self, image, statements):
        path = self._path(image)
        db = sqlite3.connect(path)
        for statement in statements:
            db.execute(statement)
        db.commit()
        db.close()
        return path

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel)
        return module.weatherDataLocations.__wrapped__(context)

    def test_cached_locations(self):
        store = self._db('a', [
            'CREATE TABLE locationInfo (id TEXT, modified REAL, expires REAL)',
            "INSERT INTO locationInfo VALUES ('12.345,67.89,en', 1700000000, 1700003600)",
            "INSERT INTO locationInfo VALUES ('not-a-place', 1700000000, NULL)",
            'CREATE TABLE currentWeather (id TEXT, modified REAL, expires REAL)',
            "INSERT INTO currentWeather VALUES ('-10.5,100.25', 1700000600, 1700001200)",
        ])
        empty = self._db('b', ['CREATE TABLE lastFetch (id TEXT, timestamp REAL, products TEXT)'])
        bad = self._path('c')
        with open(bad, 'wb') as handle:
            handle.write(b'not a database' * 10)
        _, rows, source = self._run([store, store + '-wal', empty, bad])
        self.assertEqual(rows, [
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc),
             datetime(2023, 11, 14, 23, 13, 20, tzinfo=timezone.utc), 12.345, 67.89, 'locationInfo',
             '12.345,67.89,en'),
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc), '', '', '', 'locationInfo', 'not-a-place'),
            (datetime(2023, 11, 14, 22, 23, 20, tzinfo=timezone.utc),
             datetime(2023, 11, 14, 22, 33, 20, tzinfo=timezone.utc), -10.5, 100.25, 'currentWeather',
             '-10.5,100.25'),
        ])
        self.assertEqual(source, store)

    def test_out_of_range_coordinates_are_blank(self):
        for row_id in ('91,10', '10,181', 'inf,10', 'nan,nan'):
            self.assertEqual(module._lat_lon(row_id), ('', ''), row_id)  # pylint: disable=protected-access
        self.assertEqual(module._lat_lon('-90,180'), (-90.0, 180.0))  # pylint: disable=protected-access

    def test_zero_and_negative_times_are_dates(self):
        store = self._db('a', [
            'CREATE TABLE locationInfo (id TEXT, modified REAL, expires REAL)',
            "INSERT INTO locationInfo VALUES ('1,2', 0, -86400)",
        ])
        _, rows, _ = self._run([store])
        self.assertEqual(rows[0][:2], (datetime(1970, 1, 1, tzinfo=timezone.utc),
                                       datetime(1969, 12, 31, tzinfo=timezone.utc)))

    def test_a_store_name_in_other_case_is_read_where_the_file_search_folds_case(self):
        store = self._db('a', [
            'CREATE TABLE locationInfo (id TEXT, modified REAL, expires REAL)',
            "INSERT INTO locationInfo VALUES ('1,2', 1700000000, 1700003600)",
        ])
        upper = os.path.join(os.path.dirname(store), 'Weather-Data.db')
        os.rename(store, upper)
        with mock.patch.object(module.os.path, 'normcase', str.lower):  # as on Windows
            _, rows, source = self._run([upper, upper + '-wal'])
        self.assertEqual(([row[-1] for row in rows], source), (['1,2'], upper))

    def test_no_store_gives_no_rows(self):
        empty = self._db('b', ['CREATE TABLE lastFetch (id TEXT, timestamp REAL, products TEXT)'])
        _, rows, source = self._run([empty])
        self.assertEqual((rows, source), ([], ''))

    def test_the_path_patterns(self):
        for name, artifact in module.__artifacts_v2__.items():
            full = '/private/var/mobile/Library/Weather/weather-data.db-wal'
            decoy = full.replace('weather-data.db', 'weather-data.decoy')
            self.assertTrue(any(fnmatch.fnmatch(full, p) for p in artifact['paths']), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']), name)


if __name__ == '__main__':
    unittest.main()
