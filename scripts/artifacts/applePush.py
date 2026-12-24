__artifacts_v2__ = {
    "apsIncomingPushes": {
        "name": "Apple Push Incoming Messages",
        "description": "Incoming message records stored by Apple Push Service in aps.db",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("One row per incoming_message record in Library/ApplePushService/aps.db. Message Date is "
                 "the date field, read as seconds since 2001-01-01 UTC. The event it marks is not "
                 "established and it may not be the time the device received the message: on "
                 "hill_iphone15pro_ios26 7 of 19 records are dated earlier than the remaining record with "
                 "the next lower ROWID, by 4 seconds to more than 31 hours. The table is not a full "
                 "history of incoming messages: on iphone11_ios17 it holds 9 records while its row counter"
                 " stands at 45,086. What decides which records remain is not established, and no rows "
                 "does not mean that no messages arrived. Topic is the stored value. A record does not "
                 "establish that a notification appeared or that anyone read it. Push Type is blank when "
                 "the table has no push_type column, as in the ctf2020_ios12 table (iOS 12.4). Payload "
                 "shows the stored plist as JSON. Byte values appear in hexadecimal. If decoding or JSON "
                 "conversion fails, the log names the error and the field shows the original bytes in "
                 "hexadecimal. The report excludes outgoing_message, channel and the incoming_message "
                 "fields ROWID, token, correlation_identifier, last_from_storage, tracing_enabled, "
                 "tracing_uuid and push_flags."),
        "paths": ('*/mobile/Library/ApplePushService/aps.db*',),
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | aps.db | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | aps.db | 0 rows",
            "hickman_ios14": "iOS 14.3 | aps.db | 0 rows",
            "jess_ios15": "iOS 15.0.2 | aps.db | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | aps.db | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | aps.db | 0 rows",
            "belkactf6_tar": "iOS 16.3 | aps.db | 0 rows",
            "abe_ios16": "iOS 16.5 | aps.db | 0 rows",
            "felix23_ios16": "iOS 16.5 | aps.db | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | aps.db | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | aps.db | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | aps.db | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | aps.db | 2 rows",
            "iphone11_ios17": "iOS 17.3 | aps.db | 9 rows",
            "cookbook_ios1751": "iOS 17.5.1 | aps.db | 1 row",
            "otto_ios17": "iOS 17.5.1 | aps.db | 0 rows",
            "felix_ios17": "iOS 17.6.1 | aps.db | 45 rows",
            "iphone14plus_ios18": "iOS 18.0 | aps.db | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | aps.db | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | aps.db | 5 rows",
            "iphone12_ios18": "iOS 18.7 | aps.db | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | aps.db | 0 rows",
            "falken_ios26": "iOS 26.2.1 | aps.db | 4 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | aps.db | 19 rows",
            "hc_ios26": "iOS 26.5.2 | aps.db | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | aps.db | 1 row",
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
    data_headers = (('Message Date', 'datetime'), 'Topic', 'Message ID', 'GUID', 'Priority (as stored)',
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
                message_date = ''
                if isinstance(value, (int, float)) and math.isfinite(value) and value > 0:
                    message_date = convert_cocoa_core_data_ts_to_utc(value)
                data_list.append((message_date, *tuple(row)[1:8], _plist_json(row[8], source)))
        except sqlite3.DatabaseError as error:
            logfunc(f'Apple Push: incomplete read of {source} ({type(error).__name__})')
        if len(data_list) > before:
            sources.append(found)
    return data_headers, data_list, '\n'.join(sources)
