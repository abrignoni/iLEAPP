__artifacts_v2__ = {
    "coverme_ios_numbers": {
        "name": "CoverMe - Numbers",
        "description": "Second phone numbers the CoverMe app holds, with the label, two times and "
                       "three other values stored against each.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of VirtualNumberTable in Documents/miliao.db. The columns are "
                 "named VirtualNumber_fieldN. A column's meaning is taken from the values it held "
                 "on hickman_ios14, and the counts below are from that image. Number is field1, an "
                 "eleven digit number that both call rows also carry in field5. Label is field9, "
                 "which held a short text on the one row. field6 and field8 are reported both as "
                 "stored and as UTC times read from Unix milliseconds. field8 is the same time as "
                 "CallPlan_Rest_endTime, which CallPlanRestTable stores for the same number. The "
                 "unit of field6 is read from its size and from field8 beside it, and was not "
                 "confirmed separately. What field6 marks was not established. field2 equals the "
                 "three digits after the first digit of Number on the one row. The meaning of "
                 "field3 and field35 was not established. The other 34 of the table's 41 columns "
                 "are not reported; six of them held a value other than zero or empty.",
        "paths": ('*/Containers/Data/Application/*/Documents/miliao.db*',),
        "output_types": "standard",
        "artifact_icon": "hash",
        "sample_data": {
                           "hickman_ios14": "iOS 14.3 | com.coverme.covermeAdhoc 3.3.2 | 1 row",
                       },
    },
    "coverme_ios_calls": {
        "name": "CoverMe - Call History",
        "description": "Calls the CoverMe app recorded against a second number, with the other "
                       "number, a name and a duration.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of KVirtualNumberCallHistoryTable in Documents/miliao.db. The "
                 "columns are named VirtualNumberHistory_fieldN or CallHistory_fieldN. A column's "
                 "meaning is taken from the values it held on hickman_ios14, and the counts below "
                 "are from that image. Second Number is field5, which equals the number in "
                 "VirtualNumberTable; Other Number is field6; Name On The Row is field7, which "
                 "held a display name on both rows; Duration is field11, which held a value of the "
                 "form minutes and seconds. Timestamp is field10, Unix seconds stored as text, "
                 "reported in UTC. On hickman_ios14, Timestamp minus Duration fell in the minute "
                 "the activity log that accompanies the image gives for the start of the call on "
                 "both rows, so Timestamp fits the end of the call. No direction is reported. The "
                 "activity log lists one outgoing and one incoming call; field8 held 1 on the "
                 "outgoing one and 0 on the incoming one. One call of each is too few to label the "
                 "column. The columns headed by a field number are left as stored. The other ten "
                 "of the table's 20 columns held only zero or empty text on both rows and are not "
                 "reported.",
        "paths": ('*/Containers/Data/Application/*/Documents/miliao.db*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
                           "hickman_ios14": "iOS 14.3 | com.coverme.covermeAdhoc 3.3.2 | 2 rows",
                       },
    },
    "coverme_ios_messages": {
        "name": "CoverMe - Messages",
        "description": "Message records the CoverMe app holds, with the number on the row and any "
                       "attachment path it names.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the sms table in Documents/miliao.db. The columns are named "
                 "SMS_fieldN. A column's meaning is taken from the values it held on "
                 "hickman_ios14, and the counts below are from that image. Timestamp is field5, "
                 "Unix seconds, reported in UTC. On hickman_ios14 it fell in the minute the "
                 "activity log that accompanies the image gives for each of the twelve messages. "
                 "Whether it is set on sending, receipt or storage was not established. Number On "
                 "The Row is field2. On hickman_ios14 it was the sender's number on all twelve "
                 "rows, compared with the activity log. No direction is reported, because this "
                 "rests on one image. The columns headed by a field number are left as stored. The "
                 "headers call field4 a message body, field3 a number token, and both encrypted. "
                 "None of these readings is established, because nothing was decoded. Both hold "
                 "base64: field4 differs on every row and field3 is constant for each number. "
                 "Attachment Path is field10, filled on three rows, and Attachment Present "
                 "describes that path only. Yes means a file of that name was found in "
                 "Documents/uploadMedia of the same app container, and Attachment Bytes is its "
                 "size. No means the path names that folder and no such file was among the files "
                 "gathered, which does not show it was never on the device. Blank means the row "
                 "has no path, or its path is in a folder this artifact does not gather. One path "
                 "is in such a folder, and the image holds the file it names. Second Attachment "
                 "Path is field20, filled on two rows, and is not checked; one of its values names "
                 "a third file in uploadMedia. The three files in uploadMedia begin with the same "
                 "bytes, which are not a JPEG, PNG, GIF, HEIC or MP4 signature, so no picture is "
                 "shown. The other 19 of the table's 31 columns are not reported; eight of them "
                 "held a value other than zero or empty. 18 other tables hold rows and are not "
                 "read, including message. No key material is reported.",
        "paths": ('*/Containers/Data/Application/*/Documents/miliao.db*',
                  '*/Containers/Data/Application/*/Documents/uploadMedia/*'),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "sample_data": {
                           "hickman_ios14": "iOS 14.3 | com.coverme.covermeAdhoc 3.3.2 | 12 rows",
                       },
    },
    "coverme_ios_login_days": {
        "name": "CoverMe - Login Days",
        "description": "Days the CoverMe app stored in its loginTimesTable, one row per day.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of loginTimesTable in Documents/miliao.db. The columns are named "
                 "LoginTimesData_fieldN. A column's meaning is taken from the values it held on "
                 "hickman_ios14, and the counts below are from that image. Day is field2, a date "
                 "stored as text and reported as stored. The reading of a row as a login day comes "
                 "from the table's name. The row carries no time of day and no time zone, so "
                 "whether the day is local or UTC was not established, and a day that is absent is "
                 "not evidence that no login happened on it. field1 held 1 on all three rows; "
                 "whether it is a count of logins was not established. The other eight of the "
                 "table's ten columns held only zero or empty text and are not reported.",
        "paths": ('*/Containers/Data/Application/*/Documents/miliao.db*',),
        "output_types": "standard",
        "artifact_icon": "log-in",
        "sample_data": {
                           "hickman_ios14": "iOS 14.3 | com.coverme.covermeAdhoc 3.3.2 | 3 rows",
                       },
    },
}

import os
import re
from datetime import datetime, timezone

from scripts.ilapfuncs import (artifact_processor, is_sqlite_sidecar, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc)

_CONTAINER = re.compile(r'(.*/Containers/Data/Application/[^/]+)/', re.I)
_DOCUMENTS = re.compile(r'(?:^|/)(Documents/.*)')
_UPLOADS = 'Documents/uploadMedia/'


def _stores(files_found):
    '''Every miliao.db among the matches, directories and sidecars skipped.'''
    seen = []
    for found in files_found:
        path = str(found)
        if os.path.isdir(path) or is_sqlite_sidecar(path):
            continue
        if os.path.basename(path) == 'miliao.db' and path not in seen:
            seen.append(path)
    return seen


def _container(path):
    '''The app data container a file sits in, or '' when it is not under one.'''
    match = _CONTAINER.match(str(path).replace('\\', '/'))
    return match.group(1) if match else ''


def _in_documents(path):
    '''A path from its first Documents folder on, or '' when it names none.'''
    match = _DOCUMENTS.search(path)
    return match.group(1) if match else ''


def _upload_files(files_found):
    '''{(container, path from Documents on): path} for every file staged from an upload folder.'''
    index = {}
    for found in files_found:
        path = str(found)
        if os.path.isdir(path):
            continue
        container = _container(path)
        inside = _in_documents(path.replace('\\', '/')[len(container):])
        if inside.startswith(_UPLOADS):
            index.setdefault((container, inside), path)
    return index


def _rows(path, table, columns):
    '''Rows of a table, or nothing when the store does not have it.'''
    if not does_table_exist_in_db(path, table):
        return []
    try:
        return list(get_sqlite_db_records(path, f'SELECT {columns} FROM {table}'))
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'CoverMe: could not read {table}: {error}')
        return []


def _text(value):
    '''A stored value as text, with a stored null read as absent.'''
    return '' if value is None else str(value)


def _unix_to_utc(value):
    '''Unix seconds, stored as a number or as text, to an aware UTC datetime, or ''.'''
    if value in (None, '', 0, '0'):
        return ''
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _unix_ms_to_utc(value):
    '''Unix milliseconds to an aware UTC datetime, or ''.'''
    if value in (None, '', 0, '0'):
        return ''
    try:
        return datetime.fromtimestamp(float(value) / 1000, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


@artifact_processor
def coverme_ios_numbers(context):
    data_list = []
    sources = []
    for source_path in _stores(context.get_files_found()):
        sources.append(source_path)
        for (number, area, label, first_time, second_time, plan, state) in _rows(
                source_path, 'VirtualNumberTable',
                'VirtualNumber_field1, VirtualNumber_field2, VirtualNumber_field9, '
                'VirtualNumber_field6, VirtualNumber_field8, VirtualNumber_field35, '
                'VirtualNumber_field3'):
            data_list.append((
                _unix_ms_to_utc(first_time), _unix_ms_to_utc(second_time),
                _text(number), _text(label), _text(area), _text(plan), _text(state),
                _text(first_time), _text(second_time),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('field6 as a Unix millisecond time', 'datetime'),
        ('field8 as a Unix millisecond time', 'datetime'),
        'Number', 'Label (field9)', 'field2 (as stored)', 'field35 (as stored)',
        'field3 (as stored)', 'field6 (as stored)', 'field8 (as stored)',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def coverme_ios_calls(context):
    data_list = []
    sources = []
    for source_path in _stores(context.get_files_found()):
        sources.append(source_path)
        for (stamp, own, other, name, duration, row_id, flag2, flag8,
             flag12, ident) in _rows(
                source_path, 'KVirtualNumberCallHistoryTable',
                'VirtualNumberHistory_field10, VirtualNumberHistory_field5, '
                'VirtualNumberHistory_field6, VirtualNumberHistory_field7, '
                'VirtualNumberHistory_field11, VirtualNumberHistory_field1, '
                'VirtualNumberHistory_field2, VirtualNumberHistory_field8, '
                'CallHistory_field12, CallHistory_field13'):
            data_list.append((
                _unix_to_utc(stamp), _text(own), _text(other), _text(name), _text(duration),
                _text(row_id), _text(flag2), _text(flag8), _text(flag12), _text(ident),
                _text(stamp),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Timestamp', 'datetime'), ('Second Number', 'phonenumber'),
        ('Other Number', 'phonenumber'), 'Name On The Row', 'Duration',
        'field1 (as stored)', 'field2 (as stored)', 'field8 (as stored)',
        'field12 (as stored)', 'field13 (as stored)', 'Timestamp (as stored)',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def coverme_ios_messages(context):
    data_list = []
    sources = []
    files_found = context.get_files_found()
    on_disk = _upload_files(files_found)
    for source_path in _stores(files_found):
        sources.append(source_path)
        container = _container(source_path)
        for (stamp, number, body, token, attachment, second_path, row_id, flag6, flag7,
             flag8, flag22, size) in _rows(
                source_path, 'sms',
                'SMS_field5, SMS_field2, SMS_field4, SMS_field3, SMS_field10, SMS_field20, '
                'SMS_field1, SMS_field6, SMS_field7, SMS_field8, SMS_field22, SMS_field23'):
            present, on_disk_size = ('', '')
            named = _in_documents(_text(attachment))
            if named.startswith(_UPLOADS):
                # Presence is answered only for this folder, the one this artifact gathers.
                path = on_disk.get((container, named))
                present = 'Yes' if path else 'No'
                if path:
                    try:
                        on_disk_size = str(os.path.getsize(path))
                    except OSError:
                        on_disk_size = ''
            data_list.append((
                _unix_to_utc(stamp), _text(number), _text(attachment), present, on_disk_size,
                _text(second_path), _text(body), _text(token), _text(row_id), _text(flag6),
                _text(flag7), _text(flag8), _text(flag22), _text(size), _text(stamp),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Timestamp', 'datetime'), ('Number On The Row', 'phonenumber'), 'Attachment Path',
        'Attachment Present', 'Attachment Bytes', 'Second Attachment Path',
        'Message Body (encrypted, as stored)', 'Number Token (encrypted, as stored)',
        'field1 (as stored)', 'field6 (as stored)', 'field7 (as stored)',
        'field8 (as stored)', 'field22 (as stored)', 'field23 (as stored)',
        'Timestamp (as stored)',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def coverme_ios_login_days(context):
    data_list = []
    sources = []
    for source_path in _stores(context.get_files_found()):
        sources.append(source_path)
        for (day, first) in _rows(
                source_path, 'loginTimesTable',
                'LoginTimesData_field2, LoginTimesData_field1'):
            data_list.append((_text(day), _text(first)))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (('Day', 'date'), 'field1 (as stored)')
    return data_headers, data_list, '\n'.join(sources)
