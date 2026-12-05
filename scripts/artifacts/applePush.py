__artifacts_v2__ = {
    "apsPushChannels": {
        "name": "Apple Push Channels",
        "description": "Push channels apsd keeps subscribed in aps.db: the topic each channel delivers to and its "
                       "checkpoint time",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per row of the channel table of Library/ApplePushService/aps.db. Checkpoint is "
                 "checkpoint, a Unix time; it was in nanoseconds on the extractions checked, and a value above "
                 "the range of seconds is divided by 1000 until it fits, so seconds and milliseconds convert "
                 "too. Topic is the bundle identifier or service topic the channel delivers to. Environment "
                 "(as stored) and Token Name are the stored text. A channel records a subscription, not that "
                 "a push arrived. Checked on a public iOS 17.3 full file system image; also seen on a "
                 "private sample. What moves the checkpoint is not established.",
        "paths": ('*/mobile/Library/ApplePushService/aps.db*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | aps.db | 47 rows"
        },
        "output_types": "standard",
        "artifact_icon": "radio"
    },
    "apsIncomingPushes": {
        "name": "Apple Push Incoming Messages",
        "description": "Push messages apsd received and still keeps in aps.db: when, for which topic, and the "
                       "stored payload",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per row of the incoming_message table of Library/ApplePushService/aps.db, in the "
                 "layout with a payload column (seen on iOS 17 and 18). The older layout, with from_id and "
                 "message_data, is not read: the query fails, is logged, and gives no row. Received is date, "
                 "Mac absolute time in UTC. Topic is the app or service the push was for. Payload is the "
                 "stored plist as JSON (bytes as hex), or the stored bytes as hex when they are not a plist; "
                 "a content-available push can carry no text. Priority, Push Type and From Storage are "
                 "reported as stored, their meanings not established. apsd keeps only some messages, so the "
                 "table is not a history of every push received. Checked on a public iOS 17.3 full file "
                 "system image; also seen on a private sample.",
        "paths": ('*/mobile/Library/ApplePushService/aps.db*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | aps.db | 9 rows"
        },
        "output_types": "standard",
        "artifact_icon": "download"
    },
}

import json
import math
import os
import plistlib
from datetime import datetime, timedelta, timezone
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               sqlite_databases)

MAC_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)
# AttributeError: plistlib's XML date parser on a malformed <date>; TypeError also covers json.dumps sorting
# mixed key types of a malformed binary plist.
PLIST_ERRORS = (plistlib.InvalidFileException, ValueError, TypeError, IndexError, KeyError, OverflowError,
               ExpatError, AttributeError)


def _number(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value) and value > 0


def _unix(value):
    """UTC from a Unix time in seconds, or in milli-, micro- or nanoseconds; '' when there is none."""
    if not _number(value):
        return ''
    while value > 1e11:  # ponytail: scale by digit range, a stored unit column would be exact
        value /= 1000
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _cocoa(value):
    """UTC from a Mac absolute time (seconds since 2001-01-01); '' when there is none."""
    if not _number(value):
        return ''
    try:
        return MAC_EPOCH + timedelta(seconds=value)
    except OverflowError:
        return ''


def _plist_json(blob):
    if not isinstance(blob, (bytes, bytearray)):
        return '' if blob is None else str(blob)
    try:
        value = plistlib.loads(bytes(blob))
        return json.dumps(value, default=lambda v: v.hex() if isinstance(v, bytes) else str(v), sort_keys=True)
    except PLIST_ERRORS:
        return bytes(blob).hex()


def _stores(context, table):
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) != 'aps.db':
            continue
        if does_table_exist_in_db(found, table):
            yield found
        else:
            logfunc(f'aps.db: no {table} table in {context.get_relative_path(found)}; not read')


@artifact_processor
def apsPushChannels(context):
    data_headers = (('Checkpoint', 'datetime'), 'Topic', 'Channel ID', 'Token Name', 'Environment (as stored)')
    data_list, sources = [], []
    for found in _stores(context, 'channel'):
        sources.append(found)
        for row in get_sqlite_db_records(found, '''
                SELECT checkpoint, channel_topic, channel_id, token_name, environment FROM channel'''):
            data_list.append((_unix(row[0]), *tuple(row)[1:]))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def apsIncomingPushes(context):
    data_headers = (('Received', 'datetime'), 'Topic', 'Message ID', 'GUID', 'Priority (as stored)',
                    'Push Type (as stored)', 'From Storage (as stored)', 'Environment (as stored)', 'Payload')
    data_list, sources = [], []
    for found in _stores(context, 'incoming_message'):
        sources.append(found)
        for row in get_sqlite_db_records(found, '''
                SELECT date, topic, message_id, guid, priority, push_type, from_storage, environment, payload
                FROM incoming_message'''):
            data_list.append((_cocoa(row[0]), *tuple(row)[1:8], _plist_json(row[8])))
    return data_headers, data_list, '\n'.join(sources)
