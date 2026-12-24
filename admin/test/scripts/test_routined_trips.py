"""appleMapsTrips: the link cell holds the two places only, whatever the motion value. Every value here is synthetic."""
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
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        motion, link = names.index('ZZPREDOMINANTMOTIONACTIVITYTYPE'), names.index('Google Maps Link')
        self.assertEqual([(row[motion], row[link]) for row in rows],
                         [(value, 'From 10.0, 20.0 to 30.0, 40.0') for value in (1, 4, 2)])


if __name__ == '__main__':
    unittest.main()
