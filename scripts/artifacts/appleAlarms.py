__artifacts_v2__ = {
    "alarms": {
        "name": "Clock - Alarms",
        "description": "Alarms in com.apple.mobiletimerd.plist, disabled and sleep alarms included",
        "author": "Anna-Mariya Mateyna, Claude",
        "creation_date": "2021-01-17",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Rows come from the MTAlarms list and, for sleep alarms, the MTSleepAlarms list. Alarm Title is "
                 "blank when no MTAlarmTitle is stored; no sleep alarm in the checked images stored one. Alarm Time "
                 "and Bedtime are HH:MM text built from MTAlarmHour and MTAlarmMinute, and from MTAlarmBedtimeHour "
                 "and MTAlarmBedtimeMinute. The stored values are integers; the module zero-pads them and joins them "
                 "with a colon, and attaches no date or time zone. Fire Date, Dismiss Date and Last Modified are "
                 "MTAlarmFireDate, MTAlarmDismissDate and MTAlarmLastModifiedDate. On the eight images checked "
                 "(ctf2020_ios12, hickman_ios13, hickman_ios14, hickman_ios15, abe_ios16, iphone11_ios17, otto_ios17 "
                 "and hc_ios18_7) every Fire Date is at or before Last Modified, on an enabled repeating alarm too, "
                 "so do not assume it is the next time the alarm will sound; whether the key can hold a future time "
                 "was not tested. On the 16 rows there holding both, Dismiss Date is 3 minutes or less after Fire "
                 "Date on 14 and days after it on 2 sleep alarms, so the two dates of a row cannot be assumed to "
                 "belong to the same event. What sets either date on a device was not tested. The notes of Clock - "
                 "Alarms (Database) give what iOS 26.1 code stores as the fire date. Dates are cut to the whole "
                 "second, not rounded; the stored Dismiss Date and Last Modified values, and one Fire Date on "
                 "hc_ios26, also hold a fraction of a second. Keys not read by this module include MTAlarmDay, "
                 "MTAlarmMonth and MTAlarmYear, carried by some sleep alarms; MTAlarmID, MTAlarmAllowsSnooze and "
                 "MTAlarmDismissAction; the bedtime keys of regular alarms, which held 0 and 0 on those images; and "
                 "the plist's own MTAlarmLastTriggerDate and MTAlarmModifiedDate. Keep Off Until, Snooze Fire Date, "
                 "Bedtime Fire Date, Bedtime Snooze Fire Date and Bedtime Dismiss Date are read from "
                 "MTAlarmKeepOffUntilDate, MTAlarmSnoozeFireDate, MTAlarmBedtimeFireDate, "
                 "MTAlarmBedtimeSnoozeFireDate and MTAlarmBedtimeDismissDate. These key names come from Apple's "
                 "MobileTimer framework on macOS 27.0.1, whose alarm serializer wrote each key once the matching "
                 "date was set on an alarm. The column names follow the key names; what sets each date on a device "
                 "was not tested. Keep Off Until is filled on rows from MTSleepAlarms in abe_ios16, otto_ios17, "
                 "iphone11_ios17 and hickman_ios14, and is empty on every row in the other images listed in "
                 "sample_data. The sleep alarm on cookbook_ios1751 stores 0001-01-01 there, Apple's far past "
                 "placeholder, and the column is blank. A blank date means the plist holds none, or holds one "
                 "outside the range this tool can read. The run log then gives the file and the number of such "
                 "dates, not which date it was. Snooze Fire Date, Bedtime Fire Date, Bedtime Snooze Fire Date and "
                 "Bedtime Dismiss Date are empty in every image listed in sample_data. Bedtime is filled only for "
                 "rows from MTSleepAlarms, and its meaning is taken from the key names, not compared with the "
                 "device's display. Sleep alarm sounds in the checked images held a sound type and volume but no "
                 "tone or media item ID, so Alarm Sound is blank for them. The Repeat Schedule labels (1 Monday, 2 "
                 "Tuesday, 4 Wednesday, 8 Thursday, 16 Friday, 32 Saturday, 64 Sunday, 127 Every Day, 0 Never) are "
                 "assigned by this module; no vendor documentation for them was found. The stored number is not "
                 "shown; days are combined as a comma-separated list. Those eight images held only 0, 31, 64 and "
                 "127, and a number above 127 would not be labeled reliably. The comparison they were derived from "
                 "is not recorded here. Three of the four iOS 26 test images hold local.sqlite of the "
                 "systemgroup.com.apple.mobiletimerd container. Its table ZMTCDALARM holds alarms too, and Clock - "
                 "Alarms (Database) reads it. On the two with alarms (hc_ios26 with 5 and wilkerson_iphone16_ios26 "
                 "with 1) both stores hold the same alarms."),
        "paths": ('*/mobile/Library/Preferences/com.apple.mobiletimerd.plist',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 6 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 5 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 3 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 5 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
        }
    },
    "alarmsDatabase": {
        "name": "Clock - Alarms (Database)",
        "description": (
            "Alarms from the Clock database (local.sqlite) that iOS 26 keeps in the "
            "com.apple.mobiletimerd system group container, disabled alarms included"),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Rows come from table ZMTCDALARM of local.sqlite in the "
                 "systemgroup.com.apple.mobiletimerd container. Three of the four iOS 26 test images hold "
                 "that database; the falken_ios26 archive holds no such database. These rows can repeat "
                 "Clock - Alarms, so do not add the two counts together. All 6 alarms on the test images "
                 "(5 on hc_ios26, 1 on wilkerson_iphone16_ios26) are in com.apple.mobiletimerd.plist too, "
                 "with the same identifier, time, title, state, repeat days and dates. "
                 "hill_iphone15pro_ios26 holds no alarm in either. No alarm differed on the test images. "
                 "On hc_ios26 a timer in the same database is missing from the plist, so compare both. In "
                 "a third-party decompilation of iOS 26.1 (23B85), the alarm service loads its alarms from"
                 " this database once the plist holds MTAlarmStorageMigratedToCoreData set to true "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTAlarmStorage.mm#L1017-L1054"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTAlarmStorage.mm#L1074-L1092)."
                 " In that code Fired Date is the time the alarm was due, stored when it fired, not when "
                 "it will next sound "
                 "(https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTAlarmScheduler.mm#L861-L876,"
                 " "
                 "https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTAlarmScheduler.mm#L1080-L1122"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone18-3_26.1_23B85_Restore/blob/90aa0cfe59d9682b4265e1354c8b19ec3c7823ab/System/Library/PrivateFrameworks/MobileTimer.framework/MobileTimer/MTAlarmScheduler.mm#L800-L812)."
                 " After a snooze it is the time the snooze ended, so it can differ from Alarm Time. It "
                 "does not by itself show that the alarm sounded. It is the date Clock - Alarms shows as "
                 "Fire Date. Dismissed Date is that report's Dismiss Date. A blank date means the database"
                 " holds none, or holds Apple's far past or far future placeholder. Keep Off Until and "
                 "Snooze Fire Date are ZKEEPOFFUNTILDATE and ZSNOOZEFIREDATE. They are blank on all 6 "
                 "rows, and what sets them was not tested. Dates are stored as seconds since 2001-01-01 "
                 "UTC, which gives the plist's date on every date of the 6 alarms. Alarm Enabled is "
                 "ZENABLED, False on all 6 rows. Alarm Time is HH:MM built from the stored hour and "
                 "minute, with no date or time zone attached. The Repeat Schedule labels are assigned by "
                 "this module, as the notes of Clock - Alarms explain. Alarm Sound is the tone identifier,"
                 " or the media library item number when no tone is stored. Alarm ID is the stored "
                 "identifier, shown as hex when it is not 16 bytes. Is Sleep Alarm is ZSLEEPALARM,"
                 " False on all 6 rows, so how a sleep alarm looks here was not seen. This table has no "
                 "bedtime columns. Not reported: a stored day, month and year, which held the largest "
                 "integer in place of a date on all 6 rows, the snooze, silent mode, sleep schedule and "
                 "coordination settings, the dismiss action, the Siri context (empty on all 6 rows), and "
                 "the type, vibration and volume of the sound. Tables ZAKCDALARM, ZAKCDATTRIBUTES and "
                 "ZAKCDAUTHORIZATION of this database are not read by any Clock report. They held no rows "
                 "on the three images, so check them on others."),
        "paths": ('*/Shared/SystemGroup/*/Library/local.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "hc_ios26": "iOS 26.5.2 | 5 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 0 rows (database not in the archive)",
        }
    }
}

import sqlite3
import uuid
from datetime import datetime as _dt

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc, convert_plist_date_to_utc,
                               does_table_exist_in_db, get_file_path, get_plist_file_content, get_sqlite_db_records,
                               logfunc, null_absent_columns, sqlite_databases)

# A media library item number of 0 is no item.
_DATABASE_ALARMS = """
    SELECT a.ZFIREDDATE, a.ZDISMISSEDDATE, a.ZLASTMODIFIEDDATE, a.ZKEEPOFFUNTILDATE, a.ZSNOOZEFIREDATE,
           a.ZHOUR, a.ZMINUTE, a.ZTITLE, a.ZENABLED, a.ZREPEATSCHEDULE, a.ZSLEEPALARM, a.ZMTID,
           CASE WHEN s.ZTONEIDENTIFIER IS NOT NULL THEN s.ZTONEIDENTIFIER
                WHEN s.ZMEDIAITEMIDENTIFIER <> 0 THEN 'media item: ' || s.ZMEDIAITEMIDENTIFIER END AS SOUND
    FROM ZMTCDALARM a LEFT JOIN ZMTCDSOUND s ON s.Z_PK = a.ZSOUND
    ORDER BY a.Z_PK"""


def _safe_plist_date(value):
    """Convert plist <date> objects to UTC; pass anything else, None included, through unchanged."""
    return convert_plist_date_to_utc(value) if isinstance(value, _dt) else value


def decode_alarm_sound(alarm_dict):
    """Describe the alarm sound.

    A tone carries MTSoundToneID, a song from the media library carries
    MTSoundMediaItemID instead, so neither key is guaranteed to be present.
    """
    sound = alarm_dict.get('MTAlarmSound', {}).get('$MTSound', {})
    if 'MTSoundToneID' in sound:
        return sound['MTSoundToneID']
    if 'MTSoundMediaItemID' in sound:
        return f"media item: {sound['MTSoundMediaItemID']}"
    return ''


def decode_repeat_schedule(repeat_schedule_value):
    days_list = {
        64: 'Sunday', 
        32: 'Saturday', 
        16: 'Friday', 
        8: 'Thursday', 
        4: 'Wednesday', 
        2: 'Tuesday', 
        1: 'Monday'
        }
    schedule = []

    if repeat_schedule_value == 127:
        schedule.append('Every Day')
        return schedule
    elif repeat_schedule_value == 0:
        schedule.append('Never')
        return schedule

    for day in days_list:
        if repeat_schedule_value > 0 and repeat_schedule_value >= day:
            repeat_schedule_value -= day
            schedule.append(days_list[day])
    return reversed(schedule)


def _hour_minute(hour, minute):
    """Format a stored hour and minute as HH:MM, or '' when either is missing."""
    if hour is None or minute is None:
        return ''
    return str(hour).zfill(2) + ':' + str(minute).zfill(2)


def _repeat_text(value):
    return ', '.join(decode_repeat_schedule(value)) if isinstance(value, int) else ''


def _alarm_row(alarm, is_sleep_list):
    alarms_dict = alarm.get('$MTAlarm', {}) if isinstance(alarm, dict) else {}
    repeat_schedule = _repeat_text(alarms_dict.get('MTAlarmRepeatSchedule'))

    # Sleep alarms carry their bedtime in MTAlarmBedtimeHour/Minute. Regular alarms
    # carry those keys too, so the column is only filled for the sleep list.
    bedtime = _hour_minute(alarms_dict.get('MTAlarmBedtimeHour'),
                           alarms_dict.get('MTAlarmBedtimeMinute')) if is_sleep_list else ''

    return (_safe_plist_date(alarms_dict.get('MTAlarmFireDate')),
            _safe_plist_date(alarms_dict.get('MTAlarmDismissDate')),
            _safe_plist_date(alarms_dict.get('MTAlarmLastModifiedDate')),
            _safe_plist_date(alarms_dict.get('MTAlarmKeepOffUntilDate')),
            _safe_plist_date(alarms_dict.get('MTAlarmSnoozeFireDate')),
            _safe_plist_date(alarms_dict.get('MTAlarmBedtimeFireDate')),
            _safe_plist_date(alarms_dict.get('MTAlarmBedtimeSnoozeFireDate')),
            _safe_plist_date(alarms_dict.get('MTAlarmBedtimeDismissDate')),
            _hour_minute(alarms_dict.get('MTAlarmHour'), alarms_dict.get('MTAlarmMinute')),
            alarms_dict.get('MTAlarmTitle', ''),
            alarms_dict.get('MTAlarmEnabled', ''),
            repeat_schedule,
            decode_alarm_sound(alarms_dict),
            alarms_dict.get('MTAlarmIsSleep', ''),
            alarms_dict.get('MTAlarmBedtimeDoNotDisturb', ''),
            bedtime)


@artifact_processor
def alarms(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.apple.mobiletimerd.plist")
    data_list = []

    pl = get_plist_file_content(source_path)

    # Check if plist is valid before processing
    if not pl or not isinstance(pl, dict):
        return (), [], source_path

    alarms_root = pl.get('MTAlarms', {})
    if isinstance(alarms_root, dict):
        for list_key, is_sleep_list in (('MTAlarms', False), ('MTSleepAlarms', True)):
            alarm_list = alarms_root.get(list_key, [])
            if not isinstance(alarm_list, list):
                logfunc(f'Alarms: {list_key} is a {type(alarm_list).__name__}, not a list; skipped')
                continue
            for alarm in alarm_list:
                data_list.append(_alarm_row(alarm, is_sleep_list))

    data_headers = (
        ('Fire Date', 'datetime'),
        ('Dismiss Date', 'datetime'),
        ('Last Modified', 'datetime'),
        ('Keep Off Until', 'datetime'),
        ('Snooze Fire Date', 'datetime'),
        ('Bedtime Fire Date', 'datetime'),
        ('Bedtime Snooze Fire Date', 'datetime'),
        ('Bedtime Dismiss Date', 'datetime'),
        'Alarm Time',
        'Alarm Title',
        'Alarm Enabled',
        'Repeat Schedule',
        'Alarm Sound',
        'Is Sleep Alarm',
        'Bedtime Do Not Disturb',
        'Bedtime'
        )
    return data_headers, data_list, source_path


def _flag(value):
    """A stored 0 or 1 as False or True, the way the plist report shows the same flag."""
    return bool(value) if value in (0, 1) else value


def _identifier(value):
    """A stored 16 byte identifier as a UUID, and any other length as hex."""
    if not value:
        return ''
    return str(uuid.UUID(bytes=value)).upper() if len(value) == 16 else value.hex().upper()


def _database_row(record):
    return (*(convert_cocoa_core_data_ts_to_utc(record[column]) for column in (
                'ZFIREDDATE', 'ZDISMISSEDDATE', 'ZLASTMODIFIEDDATE', 'ZKEEPOFFUNTILDATE', 'ZSNOOZEFIREDATE')),
            _hour_minute(record['ZHOUR'], record['ZMINUTE']), record['ZTITLE'], _flag(record['ZENABLED']),
            _repeat_text(record['ZREPEATSCHEDULE']), record['SOUND'], _flag(record['ZSLEEPALARM']),
            _identifier(record['ZMTID']))


@artifact_processor
def alarmsDatabase(context):
    data_headers = (('Fired Date', 'datetime'), ('Dismissed Date', 'datetime'), ('Last Modified', 'datetime'),
                    ('Keep Off Until', 'datetime'), ('Snooze Fire Date', 'datetime'), 'Alarm Time', 'Alarm Title',
                    'Alarm Enabled', 'Repeat Schedule', 'Alarm Sound', 'Is Sleep Alarm', 'Alarm ID')
    data_list = []
    sources = []
    for database in sqlite_databases(context.get_files_found()):
        # local.sqlite is a common name, so the store is known by its table.
        if not does_table_exist_in_db(database, 'ZMTCDALARM'):
            continue
        sources.append(database)
        try:
            for record in get_sqlite_db_records(database, null_absent_columns(database, _DATABASE_ALARMS)):
                data_list.append(_database_row(record))
        except sqlite3.Error as ex:
            logfunc(f'Clock database: {context.get_relative_path(database)}: ZMTCDALARM not fully read: {ex}')
    return data_headers, data_list, '\n'.join(sources)
