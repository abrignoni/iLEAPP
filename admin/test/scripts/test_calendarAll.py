"""calendarAll reads Calendar.sqlitedb stores that lack columns a newer store has.

The stores are synthetic, written here. The older layout has no CalendarItem.calendar_scale,
CalendarItem.conference_url, Location.address or Calendar.notes: before this change each
artifact failed on it with "no such column"; now those columns are reported empty and the run
log names them. The newer layout keeps the public behaviour. The path patterns are checked with
fnmatch, with a decoy.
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

from scripts.artifacts import calendarAll as module

EPOCH_2001 = datetime(2001, 1, 1, tzinfo=timezone.utc)


def _store(path, new_layout):
    scale = ', calendar_scale TEXT, conference_url TEXT' if new_layout else ''
    address = ', address TEXT' if new_layout else ''
    notes = ', notes TEXT' if new_layout else ''
    db = sqlite3.connect(path)
    db.executescript(f'''
        CREATE TABLE Store (name TEXT);
        CREATE TABLE Calendar (title TEXT, color TEXT, store_id INTEGER, self_identity_email TEXT,
            owner_identity_email TEXT, owner_identity_id INTEGER, sharing_status INTEGER{notes});
        CREATE TABLE Location (title TEXT, latitude REAL, longitude REAL{address});
        CREATE TABLE Identity (display_name TEXT, address TEXT);
        CREATE TABLE Participant (owner_id INTEGER, identity_id INTEGER, email TEXT, status INTEGER,
            entity_type INTEGER);
        CREATE TABLE Attachment (owner_id INTEGER, filename TEXT, file_size INTEGER);
        CREATE TABLE Sharee (owner_id INTEGER, identity_id INTEGER, access_level INTEGER);
        CREATE TABLE CalendarItem (start_date REAL, end_date REAL, start_tz TEXT, calendar_id INTEGER,
            summary TEXT, location_id INTEGER, organizer_id INTEGER, has_attendees INTEGER,
            description TEXT, creation_date REAL, last_modified REAL{scale});
        INSERT INTO Store VALUES ('Local');
        INSERT INTO Calendar (title, color, store_id, owner_identity_email, sharing_status)
            VALUES ('Home', '#FF0000', 1, 'owner@example.invalid', 0);
    ''')
    if new_layout:
        db.execute("INSERT INTO Location VALUES ('Office', 1.5, 2.5, '1 Example Street')")
        db.execute("INSERT INTO CalendarItem VALUES (0, 3600, 'UTC', 1, 'Meeting', 1, NULL, 0, 'n', 0, 0, "
                   "NULL, 'https://meet.example.invalid/x')")
        db.execute("INSERT INTO CalendarItem VALUES (0, 0, '_float', 1, 'Person A', NULL, NULL, 0, NULL, 0, 0, "
                   "'gregorian', NULL)")
        db.execute("UPDATE Calendar SET notes = 'calendar note'")
    else:
        db.execute("INSERT INTO Location VALUES ('Office', 1.5, 2.5)")
        db.execute("INSERT INTO CalendarItem VALUES (0, 3600, 'UTC', 1, 'Meeting', 1, NULL, 0, 'n', 0, 0)")
        db.execute("INSERT INTO CalendarItem VALUES (0, 0, '_float', 1, 'Person A', NULL, NULL, 0, NULL, 0, 0)")
    db.commit()
    db.close()


class CalendarAllTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, name, new_layout):
        folder = os.path.join(self.root, name, 'Library', 'Calendar')
        os.makedirs(folder)
        path = os.path.join(folder, 'Calendar.sqlitedb')
        _store(path, new_layout)
        return path

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, artifact, path):
        context = SimpleNamespace(get_files_found=lambda: [path], get_relative_path=self._rel)
        with mock.patch('scripts.ilapfuncs.logfunc') as log:
            headers, (rows, rows_html), source = getattr(module, artifact).__wrapped__(context)
        self.assertEqual(len(rows), len(rows_html))
        logged = ' '.join(str(call) for call in log.call_args_list)
        return headers, rows, source, logged

    def test_older_store_reports_absent_columns_empty(self):
        path = self._path('old', new_layout=False)

        headers, rows, source, logged = self._run('calendarEvents', path)
        self.assertEqual(len(headers), 17)
        self.assertEqual(source, path)
        by_summary = {row[5]: row for row in rows}  # the events query has no ORDER BY
        self.assertEqual(sorted(by_summary), ['Meeting', 'Person A'])
        meeting = by_summary['Meeting']
        self.assertEqual(meeting[0], EPOCH_2001)
        self.assertEqual(meeting[6], 'Office')
        self.assertIsNone(meeting[7])                 # Location Address absent
        self.assertEqual(meeting[8], '1.5, 2.5')
        self.assertIsNone(meeting[11])                # Conference URL absent
        self.assertEqual(meeting[16], self._rel(path))
        for column in ('calendar_scale', 'conference_url', 'address'):
            self.assertIn(column, logged)

        _, rows, _, _ = self._run('calendarBirthdays', path)
        self.assertEqual(rows, [])

        _, rows, _, logged = self._run('calendarList', path)
        self.assertEqual(rows, [('Home', 'Local', 'owner@example.invalid', None, '', 'Not shared', None, None, self._rel(path))])
        self.assertIn('notes', logged)

    def test_newer_store_keeps_the_public_behaviour(self):
        path = self._path('new', new_layout=True)

        _, rows, _, logged = self._run('calendarEvents', path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][5], 'Meeting')
        self.assertEqual(rows[0][7], '1 Example Street')
        self.assertEqual(rows[0][11], 'https://meet.example.invalid/x')
        self.assertNotIn('absent from this version', logged)

        _, rows, _, _ = self._run('calendarBirthdays', path)
        self.assertEqual(rows, [('01 January 2001', 'Person A', 'Home', 'Local', self._rel(path))])

        _, rows, _, _ = self._run('calendarList', path)
        self.assertEqual(rows[0][7], 'calendar note')

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/Calendar/Calendar.sqlitedb'
        decoy = 'x/private/var/mobile/Library/Calendar/Calendar.decoy'
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in artifact['paths']))


if __name__ == '__main__':
    unittest.main()
