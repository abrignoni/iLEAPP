"""Trips and visits of the routined stores: link cell, headers, uncertainty column. Every value here is synthetic."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import appleMapsTrips as artifact  # pylint: disable=wrong-import-position

SCHEMA = '''
CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO (Z_PK INTEGER PRIMARY KEY, ZSTARTDATE TIMESTAMP,
    ZSTOPDATE TIMESTAMP, ZPREDOMINANTMOTIONACTIVITYTYPE INTEGER, ZVISITIDENTIFIERORIGIN BLOB,
    ZVISITIDENTIFIERDESTINATION BLOB);
CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTVISITMO (Z_PK INTEGER PRIMARY KEY, ZIDENTIFIER BLOB,
    ZLOCATIONLATITUDE FLOAT, ZLOCATIONLONGITUDE FLOAT, ZLOCATIONHORIZONTALUNCERTAINTY FLOAT);
INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTVISITMO VALUES (1, X'01', 10.0, 20.0, 5.0), (2, X'02', 30.0, 40.0, 6.0);
'''


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))


class TestTrips(unittest.TestCase):
    def test_the_link_cell_names_no_travel_mode(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'Local.sqlite'
            with closing(sqlite3.connect(path)) as db:
                db.executescript(SCHEMA)
                db.executemany("INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO VALUES (?, 0, 60, ?, X'01', X'02')",
                               [(1, 1), (2, 4), (3, 2)])
                db.commit()
            headers, rows, _ = artifact.appleMapsTrips.__wrapped__(Context(root, [str(path)]))
        self.assertEqual([h for h in headers if h[1] in ('latitude', 'longitude')],
                         [('Origin Latitude', 'latitude'), ('Origin Longitude', 'longitude'),
                          ('Destination Latitude', 'latitude'), ('Destination Longitude', 'longitude')])
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        motion, link = names.index('ZPREDOMINANTMOTIONACTIVITYTYPE'), names.index('Google Maps Link')
        self.assertEqual([(row[motion], row[link]) for row in rows],
                         [(value, 'From 10.0, 20.0 to 30.0, 40.0') for value in (1, 4, 2)])

    def test_uncertainty_is_read_under_either_column_name(self):
        for column in ('ZLOCATIONHORIZONTALUNCERTAINTY', 'ZLOCATIONUNCERTAINTY'):
            with self.subTest(column=column), tempfile.TemporaryDirectory() as root:
                path = Path(root) / 'Local.sqlite'
                with closing(sqlite3.connect(path)) as db:
                    db.executescript(SCHEMA.replace('ZLOCATIONHORIZONTALUNCERTAINTY', column) + '''
                        ALTER TABLE ZRTLEARNEDLOCATIONOFINTERESTVISITMO ADD COLUMN ZENTRYDATE TIMESTAMP;
                        ALTER TABLE ZRTLEARNEDLOCATIONOFINTERESTVISITMO ADD COLUMN ZEXITDATE TIMESTAMP;
                        UPDATE ZRTLEARNEDLOCATIONOFINTERESTVISITMO SET ZENTRYDATE = 0, ZEXITDATE = 60;
                        INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO VALUES (1, 0, 60, 4, X'01', X'02');''')
                    db.commit()
                context = Context(root, [str(path)])
                headers, rows, _ = artifact.appleMapsTrips.__wrapped__(context)
                names = [h[0] if isinstance(h, tuple) else h for h in headers]
                self.assertEqual([(row[names.index('Origin Uncertainty')], row[names.index('Destination Uncertainty')])
                                  for row in rows], [(5.0, 6.0)])
                headers, rows, _ = artifact.appleMapsSignificantLocations.__wrapped__(context)
                names = [h[0] if isinstance(h, tuple) else h for h in headers]
                self.assertEqual([row[names.index('Uncertainty')] for row in rows], [5.0, 6.0])
                self.assertEqual({(row[names.index('Entry DateTime')], row[names.index('Exit DateTime')])
                                  for row in rows}, {('2001-01-01 00:00:00', '2001-01-01 00:01:00')})


if __name__ == '__main__':
    unittest.main()
