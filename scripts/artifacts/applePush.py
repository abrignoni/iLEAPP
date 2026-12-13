__artifacts_v2__ = {
    "apsIncomingPushes": {
        "name": "Apple Push Incoming Messages",
        "description": "Incoming message records stored by Apple Push Service in aps.db",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per incoming_message record in Library/ApplePushService/aps.db. Received is "
                 "the date field in seconds since 2001-01-01 UTC. Topic is the stored value. A record "
                 "does not establish that a notification appeared or that anyone read it. The six stores "
                 "checked from iOS 12.4 to 26 had a payload column. Push Type is blank when absent, as on "
                 "ctf2020_ios12. Payload shows the stored plist as JSON. Byte values appear in hexadecimal. "
                 "If decoding or JSON conversion fails, the log names the error and the field shows the "
                 "original bytes in hexadecimal. The report excludes outgoing_message, channel and the "
                 "incoming_message fields token, correlation_identifier, last_from_storage, tracing_enabled, "
                 "tracing_uuid and push_flags.",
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
import sqlite3
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc, does_table_exist_in_db,
                              get_sqlite_db_records, logfunc, null_absent_columns, sqlite_databases)


def _plist_json(blob, source='aps.db'):
    if not isinstance(blob, (bytes, bytearray)):
        return '' if blob is None else str(blob)
    try:
        value = plistlib.loads(bytes(blob))
        return json.dumps(value, default=lambda v: v.hex() if isinstance(v, bytes) else str(v),
                          sort_keys=True, allow_nan=False)
    except (plistlib.InvalidFileException, ExpatError, AttributeError, ValueError, TypeError,
            IndexError, KeyError, OverflowError, RecursionError, LookupError) as error:
        logfunc(f'Apple Push: {source} payload shown as hex after {type(error).__name__}')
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
def apsIncomingPushes(context):
    data_headers = (('Received', 'datetime'), 'Topic', 'Message ID', 'GUID', 'Priority (as stored)',
                    'Push Type (as stored)', 'From Storage (as stored)', 'Environment (as stored)', 'Payload')
    data_list, sources = [], []
    query = '''
        SELECT date, topic, message_id, guid, priority, push_type, from_storage, environment, payload
        FROM incoming_message'''
    for found in _stores(context, 'incoming_message'):
        source = context.get_relative_path(found)
        before = len(data_list)
        try:
            for row in get_sqlite_db_records(found, null_absent_columns(found, query)):
                value = row[0]
                received = ''
                if isinstance(value, (int, float)) and math.isfinite(value) and value > 0:
                    received = convert_cocoa_core_data_ts_to_utc(value)
                data_list.append((received, *tuple(row)[1:8], _plist_json(row[8], source)))
        except sqlite3.DatabaseError as error:
            logfunc(f'Apple Push: incomplete read of {source} ({type(error).__name__})')
        if len(data_list) > before:
            sources.append(found)
    return data_headers, data_list, '\n'.join(sources)
