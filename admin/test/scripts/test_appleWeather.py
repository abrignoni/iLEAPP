"""appleWeather.weatherDataLocations reads the locationInfo and currentWeather tables of weather-data.db.

The database is synthetic, written here, so no value comes from an extraction. The cases are a row of
each table, an id that does not start with two numbers, zero and negative times (blank), and a store
with neither table and a file named weather-data.db that is not a database (both listed as sources,
no rows).
"""
import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from scripts.artifacts import appleWeather as module

STORE = os.path.join('private', 'var', 'mobile', 'Library', 'Weather')


class WeatherDataLocationsTests(unittest.TestCase):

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

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: os.path.relpath(p, self.root))
        return module.weatherDataLocations.__wrapped__(context)

    def test_language_location_ids_supply_coordinates_and_keep_the_stored_id(self):
        store = self._db('legacy', ['CREATE TABLE currentWeather (id TEXT, modified REAL, expires REAL)'])
        ids = (
            'ID#languageLocationID:12.125:-34.25-en-US',
            'ID#languageLocationID:-23.75:45.125-fr',
            'ID#unrelated:12.125:-34.25-en-US',
            'ID#languageLocationID:12.125:unknown-en-US',
        )
        with sqlite3.connect(store) as db:
            db.executemany('INSERT INTO currentWeather VALUES (?, 0, 0)', [(item,) for item in ids])
        _, rows, _ = self._run([store])
        self.assertEqual({row[5]: row[3:5] for row in rows},
                         {ids[0]: (12.125, -34.25), ids[1]: (-23.75, 45.125),
                          ids[2]: ('', ''), ids[3]: ('', '')})

    def test_cached_locations(self):
        store = self._db('a', [
            'CREATE TABLE locationInfo (id TEXT, modified REAL, expires REAL)',
            "INSERT INTO locationInfo VALUES ('12.345,67.89,en', 1700000000, 1700003600)",
            "INSERT INTO locationInfo VALUES ('not-a-place', 1700000000, NULL)",
            'CREATE TABLE currentWeather (id TEXT, modified REAL, expires REAL)',
            "INSERT INTO currentWeather VALUES ('-10.5,100.25', 0, -86400)",
        ])
        empty = self._db('b', ['CREATE TABLE lastFetch (id TEXT, timestamp REAL, products TEXT)'])
        bad = self._path('c')
        with open(bad, 'wb') as handle:
            handle.write(b'not a database' * 10)
        _, rows, source = self._run([store, store + '-wal', empty, bad])
        self.assertEqual(rows, [
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc),
             datetime(2023, 11, 14, 23, 13, 20, tzinfo=timezone.utc), 'locationInfo', 12.345, 67.89,
             '12.345,67.89,en'),
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc), '', 'locationInfo', '', '', 'not-a-place'),
            ('', '', 'currentWeather', -10.5, 100.25, '-10.5,100.25'),
        ])
        self.assertEqual(source, '\n'.join([store, empty, bad]))

    def test_last_fetch_with_and_without_coordinate_columns(self):
        old = self._db('ios18', [
            'CREATE TABLE lastFetch (id TEXT, timestamp REAL, products TEXT)',
            "INSERT INTO lastFetch VALUES ('12.345,-67.891', 1700000000, 'a,b')",
            "INSERT INTO lastFetch VALUES ('not-a-place', 1700003600, 'a')"])
        new = self._db('ios26', [
            'CREATE TABLE lastFetch (latitude REAL, longitude REAL, id TEXT, timestamp REAL, products TEXT)',
            "INSERT INTO lastFetch VALUES (-10.5, 100.25, '-10.5,100.25', 1700000000, 'c')"])
        context = SimpleNamespace(get_files_found=lambda: [old, new],
                                  get_relative_path=lambda p: os.path.relpath(p, self.root))
        _, rows, source = module.weatherFetchHistory.__wrapped__(context)
        first = datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc)
        self.assertEqual(rows, [(first, 12.345, -67.891, 'a,b'), (first.replace(hour=23), '', '', 'a'),
                                (first, -10.5, 100.25, 'c')])
        self.assertEqual(source, '\n'.join([old, new]))


if __name__ == '__main__':
    unittest.main()
