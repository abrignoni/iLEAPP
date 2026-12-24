"""Behaviors names the stored gap for what it counts from: the previous event of the same type and identifier.

The database is synthetic: the table and columns the module reads, with made-up values.
"""
import os
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import intelligencePlatformBehaviors as module  # pylint: disable=wrong-import-position


class MatchingEventGap(unittest.TestCase):
    def test_the_gap_is_named_for_the_matching_event_and_not_the_row_above(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'behaviors.db')
            db = sqlite3.connect(path)
            db.executescript('''
                CREATE TABLE histogramKey_Synthetic (id INTEGER PRIMARY KEY);
                CREATE TABLE behaviorEventsExtended (behaviorType INTEGER, behaviorIdentifier TEXT,
                    timestamp REAL, timeSincePreviousEvent REAL);
                INSERT INTO behaviorEventsExtended VALUES
                    (1, 'one', 599529600, NULL), (1, 'two', 599529610, NULL), (1, 'one', 599529630, 30.0);
            ''')
            db.close()
            headers, rows, _ = module.intelligencePlatformBehaviors.__wrapped__(SimpleNamespace(
                get_files_found=lambda: [path], get_relative_path=os.path.basename))
        self.assertEqual(len(rows), 3)
        gap = headers.index('Seconds Since Previous Matching Event')
        self.assertEqual([row[gap] for row in rows], ['', '', 30.0])


if __name__ == '__main__':
    unittest.main()
