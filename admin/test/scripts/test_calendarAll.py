"""calendarAll reads Calendar.sqlitedb stores that lack columns a newer store has.

The stores are synthetic. One layout has no CalendarItem.calendar_scale,
CalendarItem.conference_url, Location.address or Calendar.notes: before this change each
artifact failed on it with "no such column"; now those columns are reported empty and the run
log names them. It has no CalendarItem.all_day either. The layout with those columns keeps the
public behaviour.
"""
import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import calendarAll as module

EPOCH_2001 = datetime(2001, 1, 1, tzinfo=timezone.utc)


def _store(path, new_layout):
    scale = ', calendar_scale TEXT, conference_url TEXT, all_day INTEGER' if new_layout else ''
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
                   "NULL, 'https://meet.example.invalid/x', 0)")
        db.execute("INSERT INTO CalendarItem VALUES (0, 0, '_float', 1, 'Person A', NULL, NULL, 0, NULL, 0, 0, "
                   "'gregorian', NULL, 1)")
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

    def test_store_reports_absent_columns_empty(self):
        path = self._path('old', new_layout=False)

        headers, rows, source, logged = self._run('calendarEvents', path)
        self.assertEqual(len(headers), 19)
        self.assertEqual(source, path)
        by_summary = {row[7]: row for row in rows}  # the events query has no ORDER BY
        self.assertEqual(sorted(by_summary), ['Meeting', 'Person A'])
        description = module.__artifacts_v2__['calendarEvents']['description']
        self.assertIn('without a scale filter', description)
        self.assertIn('without calendar_scale', description.lower())
        meeting = by_summary['Meeting']
        self.assertEqual(meeting[0], EPOCH_2001)
        self.assertEqual(meeting[8], 'Office')
        self.assertIsNone(meeting[9])                 # Location Address absent
        self.assertEqual(meeting[10], '1.5, 2.5')
        self.assertIsNone(meeting[13])                # Conference URL absent
        self.assertEqual(meeting[18], self._rel(path))
        # without all_day the store does not say which items are all-day, so no date is given
        self.assertEqual({row[2:4] for row in rows}, {('', '')})
        for column in ('calendar_scale', 'conference_url', 'address', 'all_day'):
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
        self.assertEqual(rows[0][7], 'Meeting')
        self.assertEqual(rows[0][9], '1 Example Street')
        self.assertEqual(rows[0][13], 'https://meet.example.invalid/x')
        self.assertNotIn('absent from this version', logged)

        _, rows, _, _ = self._run('calendarBirthdays', path)
        self.assertEqual(rows, [('01 January 2001', 'Person A', 'Home', 'Local', self._rel(path))])

        _, rows, _, _ = self._run('calendarList', path)
        self.assertEqual(rows[0][7], 'calendar note')

    def test_dates_only_on_all_day_items_with_no_time_zone(self):
        path = self._path('dates', new_layout=True)
        day = 86400
        db = sqlite3.connect(path)
        db.executemany(
            'INSERT INTO CalendarItem (start_date, end_date, start_tz, calendar_id, summary, all_day) '
            'VALUES (?, ?, ?, 1, ?, ?)',
            [(day, 3 * day - 1, '_float', 'two days', 1), (day, 2 * day - 1, 'Europe/Madrid', 'zoned', 1),
             (day, 2 * day - 1, None, 'no zone stored', 1), (day, day + 60, '_float', 'timed', 0),
             (-63114076800, 2 * day - 1, '_float', 'year zero', 1)])
        db.commit()
        db.close()

        headers, rows, _, _ = self._run('calendarEvents', path)
        self.assertEqual(headers[:4], (('Start Time', 'datetime'), ('End Time', 'datetime'),
                                       ('Start Date', 'date'), ('End Date', 'date')))
        dates = {row[7]: row[2:4] for row in rows}
        self.assertEqual(dates, {
            'Meeting': ('', ''), 'zoned': ('', ''), 'no zone stored': ('', ''), 'timed': ('', ''),
            'two days': (date(2001, 1, 2), date(2001, 1, 3)), 'year zero': ('', date(2001, 1, 2))})

    def test_header_names(self):
        path = self._path('names', new_layout=True)
        events, _, _, _ = self._run('calendarEvents', path)
        self.assertIn('Organizer', events)
        self.assertNotIn('Invitation From', events)
        calendars, _, _, _ = self._run('calendarList', path)
        self.assertIn('Calendar Identity Email', calendars)
        self.assertNotIn('Account Email', calendars)


class CalendarColorTests(unittest.TestCase):
    """The calendar's color is part of a style in the HTML report."""

    def test_a_color_is_used(self):
        for color in ('#FF0000', '#1badf8ff', '#abc'):
            self.assertEqual(module.get_calendar_name('A & B', color),
                             f'<span style="color: {color};">&#9673; </span>A &amp; B')

    def test_anything_else_is_not(self):
        for color in ('red;background:url(https://example.invalid/x)', '#FF0000;x:y', '#FF0000\n',
                      '"><script>', '#12345', None, ''):
            self.assertEqual(module.get_calendar_name('A & B', color), '&#9711; A &amp; B')


if __name__ == '__main__':
    unittest.main()
