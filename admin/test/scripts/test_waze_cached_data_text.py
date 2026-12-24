"""Waze text fields in cached_data are read as text, and a stored 0 time is left empty.

Every name, address, number and time here is made up for the test.
"""
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from fnmatch import fnmatchcase
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import waze

APP = '00000000-0000-4000-8000-000000000001'
# Each text is also a valid protobuf message, so a decoder that guesses takes it for one.
FIXED32_SHAPE = '5TEST'         # field 6, fixed 32 bits
FIXED64_SHAPE = '9TESTTEST'     # field 7, fixed 64 bits
TIME = 1577934245               # 2020-01-02 03:04:05 UTC


def _varint(number):
    out = bytearray()
    while number > 127:
        out.append(number & 127 | 128)
        number >>= 7
    return bytes(out + bytes([number]))


def _field(number, value):
    if isinstance(value, int):
        return _varint(number << 3) + _varint(value)
    value = value.encode() if isinstance(value, str) else value
    return _varint(number << 3 | 2) + _varint(len(value)) + value


def _message(*fields):
    return b''.join(_field(number, value) for number, value in fields)


def _run(function, files, html=False):
    """Rows of one artifact as dicts, from {path in the container: bytes or SQL script}."""
    waze.WAZE_CACHED_DATA.update(data=None, path=None)
    with tempfile.TemporaryDirectory() as folder:
        staged = []
        files = {'Library/Preferences/com.waze.iphone.plist': b'', **files}
        for name, content in files.items():
            path = os.path.join(folder, 'Containers', 'Data', 'Application', APP, *name.split('/'))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if isinstance(content, str):
                database = sqlite3.connect(path)
                database.executescript(content)
                database.close()
            else:
                with open(path, 'wb') as file:
                    file.write(content)
            staged.append(path)

        def search(pattern, return_on_first_hit=False):
            hits = [path for path in staged if fnmatchcase(path.replace(os.sep, '/'), pattern)]
            if return_on_first_hit:
                return hits[0] if hits else None
            return hits

        seeker = SimpleNamespace(search=search, data_folder=folder)
        headers, rows, _ = function.__wrapped__(SimpleNamespace(
            get_seeker=lambda: seeker, get_artifact_name=lambda: 'synthetic',
            get_source_file_path=lambda name: staged[0],
            get_relative_path=lambda path: os.path.relpath(path, folder)))
    if isinstance(rows, tuple):
        rows = rows[1 if html else 0]
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows]


class CachedDataTextTest(unittest.TestCase):
    def test_account_text_that_parses_as_a_message_stays_text(self):
        for text in (FIXED32_SHAPE, FIXED64_SHAPE):
            provider = _message((1, text), (4, text), (10, text), (11, text), (12, text))
            root = _message((1, _message((1, text), (2, text), (4, text), (10, TIME), (13, text))),
                            (2, _message((3, text), (4, provider))), (11, text), (13, text))
            rows = _run(waze.waze_account, {'Documents/cached_data': _field(1, root)})
            self.assertEqual(len(rows), 1)
            for column in ('First Name', 'Last Name', 'User Name', 'Email', 'Waze User ID',
                           'Profile Picture URL', 'Provider First Name', 'Provider Last Name',
                           'Provider Name', 'Provider User ID'):
                with self.subTest(text=text, column=column):
                    self.assertEqual(rows[0][column], text)

    def test_an_absent_or_empty_surname_is_blank(self):
        for profile in (_message((1, 'Synthetic')), _message((1, 'Synthetic'), (2, ''))):
            rows = _run(waze.waze_account,
                        {'Documents/cached_data': _field(1, _field(1, profile))})
            self.assertEqual([row['Last Name'] for row in rows], [''])

    def test_a_number_in_place_of_a_name_is_logged_and_the_row_kept(self):
        root = _field(1, _message((1, 'Synthetic'), (13, 7)))
        with mock.patch.object(waze, 'logfunc') as log:
            rows = _run(waze.waze_account, {'Documents/cached_data': _field(1, root)})
        self.assertEqual([row['First Name'] for row in rows], ['Synthetic'])
        self.assertIn('Field 1.1 of cached_data', log.call_args_list[0].args[0])

    def test_the_cached_data_time_is_not_shown_as_first_use(self):
        url = 'https://example.invalid/?a=1&b=2'
        root = _message((1, _message((1, 'Synthetic'), (10, TIME))), (2, _field(3, url)))
        files = {'Documents/cached_data': _field(1, root),
                 'Documents/user': f'General.First use: {TIME - 60}\n'.encode()}
        moment = datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
        for html in (False, True):
            with self.subTest(html=html):
                user, cached = _run(waze.waze_account, files, html)
                self.assertEqual(user['First Use'], moment - timedelta(seconds=60))
                self.assertIsNone(user['Unidentified Time (cached_data)'])
                self.assertIsNone(cached['First Use'])
                self.assertEqual(cached['Unidentified Time (cached_data)'], moment)
                self.assertEqual(cached['First Name'], 'Synthetic')
                self.assertIn('example.invalid', cached['Profile Picture URL'])
                self.assertEqual('&amp;' in cached['Profile Picture URL'], html)

    def test_a_stored_0_in_the_cached_data_time_is_left_empty(self):
        root = _field(1, _message((1, 'Synthetic'), (10, 0)))
        rows = _run(waze.waze_account, {'Documents/cached_data': _field(1, root)})
        self.assertEqual([row['Unidentified Time (cached_data)'] for row in rows], [None])


class SharedPlacesTest(unittest.TestCase):
    def test_the_owner_is_not_headed_as_the_account(self):
        rows = _run(waze.waze_shared_locations, {'Documents/user.db': PLACES + """
            CREATE TABLE SHARED_PLACES (id INTEGER, place_id INTEGER, name TEXT, owner_id TEXT,
                share_time INTEGER, created_time INTEGER, modified_time INTEGER,
                access_time INTEGER);
            INSERT INTO SHARED_PLACES (id, owner_id) VALUES (1, 'made|up|SYNTHETIC');
            """})
        self.assertEqual([row['Owner ID'] for row in rows], ['SYNTHETIC'])
        self.assertNotIn('Waze User ID', rows[0])


class SavedPlacesTest(unittest.TestCase):
    """Each saved place is one row, whichever field holds it and however many there are."""

    @staticmethod
    def place(server_id):
        details = _message((1, server_id), (2, _message((101, 2000000), (102, 1000000))),
                           *((number, FIXED32_SHAPE) for number in range(3, 10)), (10, 0))
        return _message((1, details), (2, FIXED32_SHAPE), (3, 1))

    def run_on(self, *fields):
        """Rows and log lines from a saved places message with these (field, bytes) entries."""
        root = _message((1, _field(1, 'Synthetic')), (5, _message(*fields, (3, len(fields)))))
        files = {'Documents/cached_data': _field(1, root)}
        with mock.patch.object(waze, 'logfunc') as log:
            rows = _run(waze.waze_favorite_locations, files)
            self.assertEqual(len(_run(waze.waze_account, files)), 1)
        return rows, [call.args[0] for call in log.call_args_list]

    def test_one_and_several_places_under_each_field(self):
        for fields in ((1,), (2,), (1, 1), (2, 2), (1, 1, 1), (2, 2, 2), (1, 2), (1, 1, 2),
                       (1, 2, 2), (1, 1, 2, 2)):
            with self.subTest(fields=fields):
                rows, log = self.run_on(*((number, self.place(11 + at))
                                          for at, number in enumerate(fields)))
                self.assertEqual([row['Server ID'] for row in rows],
                                 [str(11 + at) for at in range(len(fields))])
                self.assertEqual([row['Location'] for row in rows],
                                 [f'Tag: 1.5.{number} (place {at + 1})'
                                  for at, number in enumerate(fields)])
                self.assertEqual(log, [])
                for row in rows:
                    for column in ('Name', 'Place Name', 'House Number', 'Street', 'City',
                                   'State', 'Country', 'Venue ID'):
                        self.assertEqual(row[column], FIXED32_SHAPE)
                    self.assertEqual((row['Latitude'], row['Longitude'], row['Modified']),
                                     (1.0, 2.0, None))

    def test_a_bad_place_is_logged_and_the_others_are_kept(self):
        wrong_type = _message((1, _message((1, 7), (2, _message((101, 'x'), (102, 'x'))))))
        for name, bad in (('not a message', b'\xff\xff\xff'), ('empty', b''),
                          ('cut inside a number', b'\x35\x00'),
                          ('no place in it', _message((2, 'Synthetic'))),
                          ('coordinates are text', wrong_type)):
            for number in (1, 2):
                with self.subTest(bad=name, field=number):
                    rows, log = self.run_on((number, self.place(11)), (number, bad),
                                            (number, self.place(13)))
                    self.assertEqual([row['Server ID'] for row in rows], ['11', '13'])
                    self.assertEqual(len(log), 1)
                    self.assertIn(f'Saved place 2 (field 1.5.{number})', log[0])

    def test_a_file_cut_inside_a_number_is_logged_and_user_db_is_still_read(self):
        with mock.patch.object(waze, 'logfunc') as log:
            rows = _run(waze.waze_favorite_locations, {
                'Documents/cached_data': _field(1, self.place(11)) + b'\x35\x00',
                'Documents/user.db': PLACES + FAVORITES + 'INSERT INTO FAVORITES (id) VALUES (1);'})
        self.assertEqual(len(rows), 1)
        self.assertEqual(log.call_count, 1)
        self.assertIn('Failed to parse cached_data', log.call_args.args[0])

    def test_a_number_among_the_places_is_logged(self):
        rows, log = self.run_on((1, self.place(11)), (1, 7))
        self.assertEqual(rows, [])
        self.assertTrue(any('The saved places in' in line for line in log))

    def test_two_saved_places_messages_are_logged(self):
        root = _message((1, _field(1, 'Synthetic')), (5, _field(1, self.place(11))),
                        (5, _field(1, self.place(12))))
        with mock.patch.object(waze, 'logfunc') as log:
            _run(waze.waze_favorite_locations, {'Documents/cached_data': _field(1, root)})
        self.assertEqual(log.call_count, 1)


PLACES = """
    CREATE TABLE PLACES (id INTEGER, name TEXT, house TEXT, street TEXT, city TEXT, state TEXT,
        country TEXT, latitude INTEGER, longitude INTEGER, created_time INTEGER,
        updated_time INTEGER, venue_id TEXT);"""
FAVORITES = """
    CREATE TABLE FAVORITES (id INTEGER, place_id INTEGER, name TEXT, type INTEGER,
        access_time INTEGER, created_time INTEGER, modified_time INTEGER,
        waypoint_access_time INTEGER, rank INTEGER, server_id TEXT);"""


class StoredZeroTimeTest(unittest.TestCase):
    """Each table holds one row whose times are all 0 and one row whose times are all TIME."""

    def check(self, function, file, script, *columns):
        rows = _run(function, {file: script})
        moment = datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
        found = [[row[column] for column in columns] for row in rows]
        self.assertEqual(len(found), 2)
        self.assertIn([None] * len(columns), found)
        self.assertIn([moment] * len(columns), found)

    def test_places(self):
        self.check(waze.waze_search_history, 'Documents/user.db', PLACES + f"""
            INSERT INTO PLACES (id, created_time, updated_time) VALUES (1, 0, 0), (2, {TIME}, {TIME});
            """, 'Updated', 'Created')

    def test_recents(self):
        self.check(waze.waze_recent_locations, 'Documents/user.db', PLACES + f"""
            CREATE TABLE RECENTS (id INTEGER, place_id INTEGER, name TEXT, type INTEGER,
                access_time INTEGER, created_time INTEGER, waypoint_access_time INTEGER,
                image_id TEXT);
            INSERT INTO RECENTS (id, access_time, created_time, waypoint_access_time)
                VALUES (1, 0, 0, 0), (2, {TIME}, {TIME}, {TIME});
            """, 'Last Access', 'Created', 'Last Waypoint Access')

    def test_favorites(self):
        self.check(waze.waze_favorite_locations, 'Documents/user.db', PLACES + FAVORITES + f"""
            INSERT INTO FAVORITES (id, access_time, created_time, modified_time,
                waypoint_access_time) VALUES (1, 0, 0, 0, 0), (2, {TIME}, {TIME}, {TIME}, {TIME});
            """, 'Last Access', 'Created', 'Modified', 'Last Waypoint Access')

    def test_shared_places(self):
        self.check(waze.waze_shared_locations, 'Documents/user.db', PLACES + f"""
            CREATE TABLE SHARED_PLACES (id INTEGER, place_id INTEGER, name TEXT, owner_id TEXT,
                share_time INTEGER, created_time INTEGER, modified_time INTEGER,
                access_time INTEGER);
            INSERT INTO SHARED_PLACES (id, share_time, created_time, modified_time, access_time)
                VALUES (1, 0, 0, 0, 0), (2, {TIME}, {TIME}, {TIME}, {TIME});
            """, 'Shared', 'Created', 'Modified', 'Last Access')

    def test_planned_events(self):
        self.check(waze.waze_planned_events, 'Documents/user.db', PLACES + f"""
            CREATE TABLE EVENTS_PLACES (id INTEGER, place_id INTEGER, name TEXT, type INTEGER,
                created_time INTEGER, start_time INTEGER, end_time INTEGER, all_day INTEGER,
                image_url TEXT, event_id TEXT);
            INSERT INTO EVENTS_PLACES (id, created_time, start_time, end_time)
                VALUES (1, 0, 0, 0), (2, {TIME}, {TIME}, {TIME});
            """, 'Created Time', 'Start Time', 'End Time')

    def test_text_to_speech(self):
        self.check(waze.waze_tts, 'Library/Caches/tts/tts.db', f"""
            CREATE TABLE synthetic (text TEXT, text_type INTEGER, update_time INTEGER);
            INSERT INTO synthetic VALUES ('made up', 0, 0), ('made up', 0, {TIME});
            """, 'Timestamp')


if __name__ == '__main__':
    unittest.main()
