"""Capture average and product per location series, on synthetic Health stores."""
import inspect
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.artifacts import FitnessWorkoutsLocationData as parser

LINKS = {'child_id': 'parent_id', 'source_object_id': 'destination_object_id'}


def build(path, child):
    """One 100.5 s workout with a shorter stored duration, and series of 4, 1 and 0 counted points."""
    db = sqlite3.connect(path)
    db.executescript(f'''
        CREATE TABLE location_series_data (series_identifier INTEGER, timestamp REAL);
        CREATE TABLE data_series (data_id INTEGER, count INTEGER, hfd_key INTEGER);
        CREATE TABLE associations ({LINKS[child]} INTEGER, {child} INTEGER);
        CREATE TABLE workout_activities (owner_id INTEGER, activity_type INTEGER,
                                         start_date REAL, end_date REAL, duration REAL);
        INSERT INTO workout_activities VALUES (50, 37, 1000, 1100.5, 60);
        INSERT INTO data_series VALUES (10, 4, 1), (11, 1, 2), (12, 0, 3);
        INSERT INTO associations VALUES (50, 10), (50, 11), (50, 12);
        INSERT INTO location_series_data VALUES (1, 1000), (1, 1001), (1, 1002), (1, 1010), (2, 1005),
                                                (3, 1006), (3, 1007);
        ''')
    db.commit()
    db.close()


class CaptureAverageTest(unittest.TestCase):
    """The average is per interval, uncut, and the product uses the same average."""

    def test_both_association_layouts(self):
        for child in LINKS:
            with self.subTest(child=child), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'healthdb_secure.sqlite'
                build(path, child)
                context = mock.Mock()
                context.get_files_found.return_value = [str(path)]
                headers, rows, _ = inspect.unwrap(parser.fitnessWorkoutsAnalysis)(context)
                names = [h[0] if isinstance(h, tuple) else h for h in headers]
                rows = {row[4]: dict(zip(names, row)) for row in rows}
                self.assertEqual(len(rows), 3)
                average = 'Location Data Capture Average (in Seconds)'
                product = 'Duration x Avg Interval (computed)'
                self.assertEqual(rows[4][average], 10 / 3)
                self.assertEqual(rows[4]['Elapsed Time (seconds)'], 100.5)
                self.assertEqual(rows[4]['duration (as stored)'], 60)
                self.assertEqual(rows[4][product], round(100.5 * 10 / 3))
                for count in (0, 1):
                    self.assertIsNone(rows[count][average])
                    self.assertIsNone(rows[count][product])


if __name__ == '__main__':
    unittest.main()
