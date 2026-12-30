"""Clock timers and alarms: the plist and the iOS 26 database (SYNTHETIC records)."""
import plistlib
import sqlite3
import tempfile
import unittest
import uuid
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import appleAlarms, appleTimers

COCOA = 700000000  # 2023-03-08 20:26:40 UTC in seconds since 2001-01-01
WHEN = datetime(2023, 3, 8, 20, 26, 40, tzinfo=timezone.utc)
ID = uuid.UUID('00000000-0000-4000-8000-0000000000AB')

SOUNDS = 'CREATE TABLE ZMTCDSOUND (Z_PK INTEGER PRIMARY KEY, ZMEDIAITEMIDENTIFIER INTEGER, ZTONEIDENTIFIER VARCHAR)'
TIMERS = '''CREATE TABLE ZMTCDTIMER (Z_PK INTEGER PRIMARY KEY, ZSTATE INTEGER, ZSOUND INTEGER,
    ZDISMISSEDDATE TIMESTAMP, ZDURATION FLOAT, ZFIREDDATE TIMESTAMP, ZLASTMODIFIEDDATE TIMESTAMP, ZTITLE VARCHAR,
    ZMTID BLOB, ZFIRETIME BLOB)'''
DURATIONS = '''CREATE TABLE ZMTCDTIMERDURATION (Z_PK INTEGER PRIMARY KEY, ZISFAVORITE INTEGER, ZLATEST INTEGER,
    ZVALIDRECENT INTEGER, ZSOUND INTEGER, ZDURATION FLOAT, ZLASTMODIFIED TIMESTAMP, ZTITLE VARCHAR)'''
ALARMS = '''CREATE TABLE ZMTCDALARM (Z_PK INTEGER PRIMARY KEY, ZENABLED INTEGER, ZHOUR INTEGER, ZMINUTE INTEGER,
    ZREPEATSCHEDULE INTEGER, ZSLEEPALARM INTEGER, ZSOUND INTEGER, ZDISMISSEDDATE TIMESTAMP, ZFIREDDATE TIMESTAMP,
    ZKEEPOFFUNTILDATE TIMESTAMP, ZLASTMODIFIEDDATE TIMESTAMP, ZSNOOZEFIREDATE TIMESTAMP, ZTITLE VARCHAR, ZMTID BLOB)'''


def archive(name, values, *extra):
    """A keyed archive of one MobileTimer fire time object."""
    objects = ['$null', {'$class': plistlib.UID(2), **values},
               {'$classname': name, '$classes': [name, 'NSObject']}, *extra]
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver',
                           '$top': {'root': plistlib.UID(1)}, '$objects': objects}, fmt=plistlib.FMT_BINARY)  # pylint: disable=no-member


def saved_durations(*entries, one=False):
    """A keyed archive of MTTimerDuration records: a list, or the one record alone."""
    objects = ['$null']

    def add(value):
        objects.append(value)
        return plistlib.UID(len(objects) - 1)

    def kind(name):
        return add({'$classname': name, '$classes': [name, 'NSObject']})

    def keyed(name, **values):
        """The record with each value in its own slot. A value of None points at the null in slot 0."""
        return add({key: plistlib.UID(0) if value is None else value if isinstance(value, plistlib.UID) else add(value)
                    for key, value in values.items()} | {'$class': kind(name)})

    uids = [keyed('MTTimerDuration', kMTTimerDurationInterval=length, kMTTimerDurationTitle=title,
                  kMTTimerDurationLastModified=add({'$class': kind('NSDate'), 'NS.time': saved}),
                  kMTTimerDurationSound=keyed('MTSound', MTSoundType=2, MTSoundToneID=tone, MTSoundMediaItemID=item))
            for length, title, saved, tone, item in entries]
    root = uids[0] if one else add({'$class': kind('NSMutableArray'), 'NS.objects': uids})
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': root},
                           '$objects': objects}, fmt=plistlib.FMT_BINARY)  # pylint: disable=no-member


RUNNING = archive('MTTimerDate', {'MTTimerTimeDate': plistlib.UID(3)}, {'$class': plistlib.UID(4), 'NS.time': COCOA},
                  {'$classname': 'NSDate', '$classes': ['NSDate', 'NSObject']})
STOPPED = archive('MTTimerTimeInterval', {'MTTimerTimeInterval': 60.0})


class ClockTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def store(self, name, *statements):
        path = self.root / name / 'Library' / 'local.sqlite'
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        for sql, *rows in statements:
            db.execute(sql)
            table = sql.split()[2]
            for row in rows:
                db.execute(f'INSERT INTO {table} ({",".join(row)}) VALUES ({",".join("?" * len(row))})',
                           list(row.values()))
        db.commit()
        db.close()
        return str(path)

    def read(self, artifact, *files):
        context = SimpleNamespace(get_files_found=lambda: list(files),
                                  get_relative_path=lambda value: Path(value).relative_to(self.root).as_posix())
        headers, rows, source = artifact.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row, strict=True)) for row in rows], source


class TimerPlist(ClockTest):
    def timer_row(self, timer=None, **top):
        timer = {'MTTimerTitle': 'Synthetic', 'MTTimerState': 1, 'MTTimerDuration': 60.0,
                 'MTTimerFireTime': {'$MTTimerTimeInterval': {'MTTimerTimeInterval': 60.0}},
                 'MTTimerSound': {'$MTSound': {'MTSoundToneID': 'system:Synthetic'}}, **(timer or {})}
        path = self.root / 'com.apple.mobiletimerd.plist'
        path.write_bytes(plistlib.dumps({'MTTimers': {'MTTimers': [{'$MTTimer': timer}]}, **top}))
        rows, _ = self.read(appleTimers.timer, str(path))
        return rows[0]

    def test_each_stored_date_is_under_its_own_header(self):
        days = [datetime(2026, 1, day, 10, 20, 30, 400000) for day in range(1, 6)]
        row = self.timer_row({'MTTimerFireTime': {'$MTTimerDate': {'MTTimerTimeDate': days[0]}},
                              'MTTimerFiredDate': days[1], 'MTTimerDismissedDate': days[2],
                              'MTTimerLastModifiedDate': days[4]}, MTTimerLastTriggerDate=days[3])
        self.assertEqual([row[name] for name in ('Fire Time Date', 'Fired Date', 'Dismissed Date',
                                                 'Last Trigger Date (any timer)', 'Last Modified')],
                         [day.replace(microsecond=0, tzinfo=timezone.utc) for day in days])
        self.assertEqual(row['Timer Duration'], '0:01:00')

    def test_dates_not_stored_are_blank(self):
        row = self.timer_row()
        self.assertEqual({value for name, value in row.items() if 'Date' in name}, {''})


class TimerDurationsPlist(ClockTest):
    def durations(self, **keys):
        path = self.root / 'com.apple.mobiletimerd.plist'
        path.write_bytes(plistlib.dumps({'MTTimers': {}, **keys}, fmt=plistlib.FMT_BINARY))  # pylint: disable=no-member
        rows, source = self.read(appleTimers.timerDurations, str(path))
        self.assertEqual(source, str(path))
        return [tuple(row.values()) for row in rows]

    def test_each_row_names_the_key_it_was_saved_under(self):
        rows = self.durations(
            kMTTimerDurationLatest=saved_durations((120.0, 'Synthetic B', COCOA, None, 42), one=True),
            kMTTimerDurationRecents=saved_durations((60.0, 'Synthetic A', COCOA - 60, 'system:Synthetic', None),
                                                    (120.0, 'Synthetic B', COCOA, None, 42)),
            kMTTimerDurationFavorites=saved_durations((5400.0, 'Synthetic C', COCOA, 'system:Synthetic', None)))
        self.assertEqual(rows, [
            (datetime(2023, 3, 8, 20, 25, 40, tzinfo=timezone.utc), 'Synthetic A', '0:01:00', 'system:Synthetic',
             'Recents'),
            (WHEN, 'Synthetic B', '0:02:00', 'media item: 42', 'Recents'),
            (WHEN, 'Synthetic B', '0:02:00', 'media item: 42', 'Latest (can be saved by the system)'),
            (WHEN, 'Synthetic C', '1:30:00', 'system:Synthetic', 'Favorites')])

    def test_a_title_and_a_sound_that_are_not_stored_are_blank(self):
        rows = self.durations(kMTTimerDurationLatest=saved_durations((900.0, None, COCOA, None, None), one=True))
        self.assertEqual(rows, [(WHEN, '', '0:15:00', '', 'Latest (can be saved by the system)')])

    def test_a_plist_without_saved_durations_or_with_an_empty_list_has_no_rows(self):
        self.assertEqual(self.durations(), [])
        self.assertEqual(self.durations(kMTTimerDurationRecents=saved_durations()), [])

    def test_a_key_that_cannot_be_read_is_logged_and_does_not_lose_the_other(self):
        with mock.patch.object(appleTimers, 'logfunc') as log:
            rows = self.durations(
                kMTTimerDurationRecents=b'synthetic damage',
                kMTTimerDurationLatest=saved_durations((60.0, 'Synthetic', COCOA, None, None), one=True))
        self.assertEqual([row[-1] for row in rows], ['Latest (can be saved by the system)'])
        self.assertIn('kMTTimerDurationRecents', log.call_args.args[0])


class ClockDatabase(ClockTest):
    def test_a_running_timer_has_a_fire_time_date_and_a_stopped_one_does_not(self):
        path = self.store('clock', [SOUNDS, {'Z_PK': 1, 'ZTONEIDENTIFIER': 'system:Synthetic'}],
                          [TIMERS, {'ZSTATE': 3, 'ZTITLE': 'Running', 'ZDURATION': 60.0, 'ZFIRETIME': RUNNING,
                                    'ZLASTMODIFIEDDATE': COCOA - 60, 'ZMTID': ID.bytes, 'ZSOUND': 1},
                           {'ZSTATE': 1, 'ZTITLE': 'Stopped', 'ZDURATION': 60.0, 'ZFIRETIME': STOPPED,
                            'ZFIREDDATE': COCOA, 'ZDISMISSEDDATE': COCOA}])
        (running, stopped), source = self.read(appleTimers.timerDatabase, path, path + '-wal')
        self.assertEqual((running['Fire Time Date'], running['Fired Date'], running['Timer Duration'],
                          running['Timer Sound'], running['Timer ID']),
                         (WHEN, None, '0:01:00', 'system:Synthetic', str(ID).upper()))
        self.assertEqual((stopped['Fire Time Date'], stopped['Fired Date'], stopped['Dismissed Date'],
                          stopped['Timer Sound']), (None, WHEN, WHEN, None))
        self.assertEqual(source, path)

    def test_timer_durations_are_their_own_report(self):
        path = self.store('clock', [SOUNDS], [DURATIONS, {'ZTITLE': 'Synthetic', 'ZDURATION': 120.0, 'ZLATEST': 1,
                                                          'ZVALIDRECENT': 1, 'ZISFAVORITE': 0, 'ZLASTMODIFIED': COCOA}])
        (row,), _ = self.read(appleTimers.timerDurationsDatabase, path)
        self.assertEqual(list(row.values()), [WHEN, 'Synthetic', '0:02:00', None, 1, 1, 0])

    def test_alarms_with_a_tone_or_a_media_item(self):
        path = self.store('clock', [SOUNDS, {'Z_PK': 1, 'ZTONEIDENTIFIER': 'system:Synthetic', 'ZMEDIAITEMIDENTIFIER': 0},
                                    {'Z_PK': 2, 'ZMEDIAITEMIDENTIFIER': 42}, {'Z_PK': 3, 'ZMEDIAITEMIDENTIFIER': 0}],
                          [ALARMS, *({'ZHOUR': 6, 'ZMINUTE': 5, 'ZENABLED': 1, 'ZSLEEPALARM': 0, 'ZREPEATSCHEDULE': 31,
                                      'ZFIREDDATE': COCOA, 'ZMTID': ID.bytes, 'ZSOUND': sound} for sound in (1, 2, 3))])
        rows, _ = self.read(appleAlarms.alarmsDatabase, path)
        self.assertEqual([row['Alarm Sound'] for row in rows], ['system:Synthetic', 'media item: 42', None])
        row = rows[0]
        self.assertEqual((row['Fired Date'], row['Dismissed Date'], row['Alarm Time'], row['Alarm ID']),
                         (WHEN, None, '06:05', str(ID).upper()))
        self.assertIs(row['Alarm Enabled'], True)
        self.assertIs(row['Is Sleep Alarm'], False)
        self.assertEqual(row['Repeat Schedule'], 'Monday, Tuesday, Wednesday, Thursday, Friday')

    def test_an_identifier_that_is_not_16_bytes_is_shown_as_hex_and_keeps_the_other_rows(self):
        records = ({'ZTITLE': 'Short', 'ZMTID': ID.bytes[-3:]}, {'ZTITLE': 'None'},
                   {'ZTITLE': 'Whole', 'ZMTID': ID.bytes})
        for name, table, artifact, column in (('timer', TIMERS, appleTimers.timerDatabase, 'Timer ID'),
                                              ('alarm', ALARMS, appleAlarms.alarmsDatabase, 'Alarm ID')):
            with self.subTest(name):
                rows, _ = self.read(artifact, self.store(name, [SOUNDS], [table, *records]))
                self.assertEqual([row[column] for row in rows], ['0000AB', '', str(ID).upper()])

    def test_another_local_sqlite_is_not_a_source(self):
        other = self.store('other', ['CREATE TABLE ZOTHER (Z_PK INTEGER PRIMARY KEY)'])
        for artifact in (appleTimers.timerDatabase, appleTimers.timerDurationsDatabase, appleAlarms.alarmsDatabase):
            self.assertEqual(self.read(artifact, other), ([], ''))

    def test_a_store_that_cannot_be_read_to_the_end_does_not_lose_the_other(self):
        first = self.store('first', [SOUNDS], [ALARMS, {'ZTITLE': 'First'}])
        second = self.store('second', [SOUNDS], [ALARMS, {'ZTITLE': 'Second'}])
        real = appleAlarms.get_sqlite_db_records

        def cut(path, query):
            yield from real(path, query)
            if path == first:
                raise sqlite3.DatabaseError('synthetic damage')

        with mock.patch.object(appleAlarms, 'get_sqlite_db_records', cut), \
                mock.patch.object(appleAlarms, 'logfunc') as log:
            rows, _ = self.read(appleAlarms.alarmsDatabase, first, second)
        self.assertEqual([row['Alarm Title'] for row in rows], ['First', 'Second'])
        self.assertIn('first/Library/local.sqlite', log.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
