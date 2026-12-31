"""appleMapsTrips: each learned place is joined to its own map item and address. Every value here is synthetic."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import appleMapsTrips as artifact  # pylint: disable=wrong-import-position

SCHEMA = '''
CREATE TABLE ZRTLEARNEDPLACEMO (Z_PK INTEGER PRIMARY KEY, ZDEVICE INTEGER, ZMAPITEM INTEGER, ZCREATIONDATE TIMESTAMP);
CREATE TABLE ZRTMAPITEMMO (Z_PK INTEGER PRIMARY KEY, ZDEVICE INTEGER, ZPLACE INTEGER, ZADDRESS INTEGER,
    ZLATITUDE FLOAT, ZLONGITUDE FLOAT, ZNAME VARCHAR, ZCATEGORY VARCHAR);
CREATE TABLE ZRTADDRESSMO (Z_PK INTEGER PRIMARY KEY, ZDEVICE INTEGER, ZMAPITEM INTEGER, ZSUBTHOROUGHFARE VARCHAR,
    ZTHOROUGHFARE VARCHAR, ZLOCALITY VARCHAR, ZADMINISTRATIVEAREA VARCHAR, ZADMINISTRATIVEAREACODE VARCHAR,
    ZCOUNTRY VARCHAR, ZPOSTALCODE VARCHAR, ZSUBLOCALITY VARCHAR, ZAREASOFINTEREST BLOB);
CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTMO (Z_PK INTEGER PRIMARY KEY, ZLOCATIONLATITUDE FLOAT,
    ZLOCATIONLONGITUDE FLOAT, ZPLACECREATIONDATE TIMESTAMP);
'''


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))


def places(place_rows, items, addresses):
    """The artifact's rows as (created, name, latitude, longitude, address, city), sorted by creation time."""
    with tempfile.TemporaryDirectory() as root:
        path = Path(root) / 'Cloud-V2.sqlite'
        with closing(sqlite3.connect(path)) as db:
            db.executescript(SCHEMA)
            db.executemany('INSERT INTO ZRTLEARNEDPLACEMO VALUES (?,?,?,?)', place_rows)
            db.executemany('INSERT INTO ZRTMAPITEMMO (Z_PK,ZDEVICE,ZPLACE,ZLATITUDE,ZLONGITUDE,ZNAME) '
                           'VALUES (?,?,?,?,?,?)', items)
            db.executemany('INSERT INTO ZRTADDRESSMO (Z_PK,ZDEVICE,ZMAPITEM,ZSUBTHOROUGHFARE,ZTHOROUGHFARE,ZLOCALITY) '
                           'VALUES (?,?,?,?,?,?)', addresses)
            db.commit()
        headers, rows, _ = artifact.appleMapsSignificantLocationsVisits.__wrapped__(Context(root, [str(path)]))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    found = [dict(zip(names, row)) for row in rows]
    return [(row['Created DateTime'], row['Significant Location Name'], row['Latitude'], row['Longitude'],
             row['Address'], row['City']) for row in sorted(found, key=lambda row: row['Created DateTime'])]


class TestLearnedPlaces(unittest.TestCase):
    def test_a_place_gets_its_own_map_item(self):
        # Place 1 holds map item 2 and place 2 holds map item 1, so each map item's ZPLACE
        # equals the Z_PK of the other map item. No place holds map item 3.
        rows = places([(1, 1, 2, 0), (2, 1, 1, 60)],
                      [(1, 1, 2, 10.0, 20.0, 'Name B'), (2, 1, 1, 30.0, 40.0, 'Name A'), (3, 1, None, 5.0, 6.0, 'Name C')],
                      [(1, 1, 1, '2', 'Street B', 'City B'), (2, 1, 2, '1', 'Street A', 'City A'),
                       (3, 1, 3, '3', 'Street C', 'City C')])
        self.assertEqual(rows, [('2001-01-01 00:00:00', 'Name A', 30.0, 40.0, '1 Street A', 'City A'),
                                ('2001-01-01 00:01:00', 'Name B', 10.0, 20.0, '2 Street B', 'City B')])

    def test_a_place_without_a_map_item_is_kept(self):
        self.assertEqual(places([(1, 1, None, 0)], [], []), [('2001-01-01 00:00:00', None, None, None, None, None)])

    def test_a_place_whose_map_item_has_no_address_is_kept(self):
        self.assertEqual(places([(1, 1, 1, 0)], [(1, 1, 1, 10.0, 20.0, 'Name')], []),
                         [('2001-01-01 00:00:00', 'Name', 10.0, 20.0, None, None)])

    def test_a_street_without_a_number_is_kept(self):
        for number, street, shown in ((None, 'Street', 'Street'), ('1', None, '1'), (None, None, None)):
            with self.subTest(number=number, street=street):
                rows = places([(1, 1, 1, 0)], [(1, 1, 1, 10.0, 20.0, 'Name')], [(1, 1, 1, number, street, 'City')])
                self.assertEqual(rows, [('2001-01-01 00:00:00', 'Name', 10.0, 20.0, shown, 'City')])

    def test_the_device_value_does_not_decide_the_match(self):
        for place, item in ((None, None), (1, None), (None, 1)):
            with self.subTest(place=place, item=item):
                rows = places([(1, place, 1, 0)], [(1, item, 1, 10.0, 20.0, 'Name')], [(1, item, 1, '1', 'Street', 'City')])
                self.assertEqual(rows, [('2001-01-01 00:00:00', 'Name', 10.0, 20.0, '1 Street', 'City')])

    def test_the_device_model_is_the_one_the_place_names(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'Cloud-V2.sqlite'
            with closing(sqlite3.connect(path)) as db:
                db.executescript(SCHEMA + '''
                    CREATE TABLE ZRTDEVICEMO (Z_PK INTEGER PRIMARY KEY, ZDEVICEMODEL VARCHAR);
                    INSERT INTO ZRTDEVICEMO VALUES (1, 'MODEL1'), (2, 'MODEL2'), (3, NULL);
                    INSERT INTO ZRTLEARNEDPLACEMO VALUES (1, 2, 1, 0), (2, 1, 2, 60), (3, 1, 3, 120),
                        (4, 3, NULL, 180), (5, 9, NULL, 240), (6, NULL, NULL, 300);
                    INSERT INTO ZRTMAPITEMMO (Z_PK, ZDEVICE, ZNAME) VALUES (1, 1, 'Name');
                    INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTMO VALUES (1, 10.0, 20.0, 360);''')
                db.commit()
            headers, rows, _ = artifact.appleMapsSignificantLocationsVisits.__wrapped__(Context(root, [str(path)]))
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual({len(row) for row in rows}, {len(headers)})
        found = [(row[names.index('Created DateTime')], row[names.index('Device Model (as stored)')]) for row in rows]
        self.assertEqual(sorted(found, key=lambda pair: pair[0]),
                         [('2001-01-01 00:00:00', 'MODEL2'), ('2001-01-01 00:01:00', 'MODEL1'),
                          ('2001-01-01 00:02:00', 'MODEL1'), ('2001-01-01 00:03:00', None),
                          ('2001-01-01 00:04:00', None), ('2001-01-01 00:05:00', None),
                          ('2001-01-01 00:06:00', None)])
        self.assertEqual({row[names.index('Source File')] for row in rows}, {'Cloud-V2.sqlite'})

    def test_a_store_without_a_device_table_keeps_its_places(self):
        # SCHEMA has no ZRTDEVICEMO table.
        self.assertEqual(len(places([(1, 1, None, 0), (2, 2, None, 60)], [], [])), 2)

    def test_a_damaged_device_table_keeps_the_places(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'Cloud-V2.sqlite'
            with closing(sqlite3.connect(path)) as db:
                db.executescript(SCHEMA + '''
                    CREATE TABLE ZRTDEVICEMO (Z_PK INTEGER PRIMARY KEY, ZDEVICEMODEL VARCHAR);
                    INSERT INTO ZRTLEARNEDPLACEMO VALUES (1, 1, NULL, 0), (2, 500, NULL, 60);''')
                db.executemany('INSERT INTO ZRTDEVICEMO VALUES (?, ?)',
                               [(number, f'MODEL{number:0100}') for number in range(1, 501)])
                db.commit()
                size = db.execute('PRAGMA page_size').fetchone()[0]
            with open(path, 'r+b') as file:             # the last page holds the last device rows
                file.seek(-size, 2)
                file.write(b'\xff' * size)
            context = Context(root, [str(path)])
            with mock.patch.object(artifact, 'logfunc') as log:
                headers, rows, _ = artifact.appleMapsSignificantLocationsVisits.__wrapped__(context)
            self.assertEqual([row[headers.index('Device Model (as stored)')] for row in rows], [f'MODEL{1:0100}', None])
            self.assertEqual(log.call_count, 1)

    def test_the_coordinates_of_the_two_location_reports_are_typed(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'Local.sqlite'
            with closing(sqlite3.connect(path)) as db:
                db.executescript(SCHEMA + 'CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTVISITMO (Z_PK INTEGER PRIMARY KEY, '
                                          'ZLOCATIONLATITUDE FLOAT, ZLOCATIONLONGITUDE FLOAT);')
            for report in (artifact.appleMapsSignificantLocations, artifact.appleMapsSignificantLocationsVisits):
                with self.subTest(report=report.__name__):
                    headers, _, _ = report.__wrapped__(Context(root, [str(path)]))
                    self.assertEqual([h for h in headers if h[1] in ('latitude', 'longitude')],
                                     [('Latitude', 'latitude'), ('Longitude', 'longitude')])

    def test_the_two_location_reports_do_not_name_apple_maps(self):
        for key in ('appleMapsSignificantLocations', 'appleMapsSignificantLocationsVisits'):
            self.assertNotIn('Apple Maps', artifact.__artifacts_v2__[key]['name'])


if __name__ == '__main__':
    unittest.main()
