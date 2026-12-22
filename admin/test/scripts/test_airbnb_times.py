"""Airbnb message times keep their fraction of a second."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import Airbnb  # pylint: disable=wrong-import-position


class Context:
    """The one part of the artifact context airbnb_messages uses."""

    def __init__(self, path):
        self.path = path

    def get_files_found(self):
        return [self.path]


class AirbnbTimesTest(unittest.TestCase):
    """The three message times, in each unit they could be stored in."""

    def test_message_times(self):
        with tempfile.TemporaryDirectory() as folder:
            path = str(pathlib.Path(folder) / 'user_42_messaging_core.sqlite3')
            db = sqlite3.connect(path)
            db.executescript('''
                CREATE TABLE messages (messages__created_at, messages__updated_at, messages__fetched_at,
                    messages__thread_id, messages__user_id, messages__user_type, messages__type,
                    messages__content, messages__trasnlated_content);
                CREATE TABLE users (users__user_id, users__display_name);
                CREATE TABLE threads (threads__id);''')
            db.execute('INSERT INTO messages VALUES (?,?,?,1,42,?,?,?,NULL)',
                       (1767268800123, 1767268801, None, 'guest', 'text', json.dumps({'body': 'made up'})))
            db.commit()
            db.close()
            _, rows, _ = Airbnb.airbnb_messages.__wrapped__(Context(path))
        self.assertEqual(rows[0][:4], (
            datetime(2026, 1, 1, 12, 0, 0, 123000, timezone.utc), datetime(2026, 1, 1, 12, 0, 1, 0, timezone.utc),
            None, 1))

    def test_units_and_values_that_are_not_times(self):
        convert = Airbnb._utc  # pylint: disable=protected-access
        expected = datetime(2026, 1, 1, 12, 0, 0, 123456, timezone.utc)
        for value in (1767268800123456, 1767268800123456789, '1767268800123.456', 1767268800.123456):
            self.assertEqual(convert(value), expected)
        self.assertEqual(convert('not a time'), 'not a time')
        self.assertEqual(convert(0), 0)
        self.assertEqual(convert(9 * 10**30), 9 * 10**30)


if __name__ == '__main__':
    unittest.main()
