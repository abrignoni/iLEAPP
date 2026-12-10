__artifacts_v2__ = {
    "keyTransparencyVerifications": {
        "name": "Key Transparency Verifications",
        "description": "Contact key lookups and IDS verifications transparencyd stored in TransparencyModel.sqlite, "
                       "with the handle, the application and the request and response times",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows from two tables of com.apple.transparencyd/TransparencyModel.sqlite: ZKTREQUEST (Key "
                 "lookup, with Request, Response and IDS Response times) and ZIDSKTVERIFICATION (IDS "
                 "verification, Request = ZCREATIONTIME, no Response). Times are Mac absolute time in UTC. "
                 "Handle is ZURI as stored (ids://tel:... or ids://mailto:...). Application was IDS or FT on the "
                 "extractions checked and is reported as stored, as are Verification Result, Type and Error "
                 "Code, their meanings not established. Failure is the domain and code of the NSError archived "
                 "in ZFAILURE. A lookup records that the device asked for the handle's keys, not that a message "
                 "or call followed. Loggable data, account keys and query blobs are not reported. Checked on a "
                 "public iOS 17.3 full file system image (156 lookups, 11 verifications); also seen on a "
                 "private sample.",
        "paths": ('*/Library/Application Support/com.apple.transparencyd/TransparencyModel.sqlite*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | TransparencyModel.sqlite | 167 rows"
        },
        "output_types": "standard",
        "artifact_icon": "key"
    },
    "keyTransparencyPeers": {
        "name": "Key Transparency Peers",
        "description": "Handles transparencyd keeps a contact key verification state for, with the stored "
                       "opt-in flags",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of ZPEERSTATE of com.apple.transparencyd/TransparencyModel.sqlite. Opted In, "
                 "Ever Opted In and Ever Completed Verification are ZOPTEDIN, ZEVEROPTEDIN and "
                 "ZEVERCOMPLETEDVERIFICATION as stored (0 or 1 on the extractions checked). ZSEENDATE was empty "
                 "on every row checked and is not reported. Checked on a public iOS 17.3 full file system image "
                 "(14 rows); also seen on a private sample.",
        "paths": ('*/Library/Application Support/com.apple.transparencyd/TransparencyModel.sqlite*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | TransparencyModel.sqlite | 14 rows"
        },
        "output_types": "standard",
        "artifact_icon": "users"
    },
}

import os
import plistlib
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               sqlite_databases)

MAC_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)
PLIST_ERRORS = (plistlib.InvalidFileException, ValueError, TypeError, IndexError, KeyError, OverflowError,
                RecursionError)


def _cocoa(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return MAC_EPOCH + timedelta(seconds=value)
    except OverflowError:
        return ''


def _class_name(objects, item):
    ref = item.get('$class')
    cls = objects[ref.data] if isinstance(ref, plistlib.UID) and 0 <= ref.data < len(objects) else None
    return cls.get('$classname') if isinstance(cls, dict) else None


def _ns_error(blob):
    """'<domain> <code>' of the NSError an NSKeyedArchiver blob archives: its root object when that is one (an
    underlying error can come before it in $objects), else the first NSError; '' when there is none."""
    if not isinstance(blob, (bytes, bytearray)):
        return ''
    try:
        archive = plistlib.loads(bytes(blob))
    except PLIST_ERRORS:
        return ''
    objects = archive.get('$objects') if isinstance(archive, dict) else None
    objects = objects if isinstance(objects, list) else []
    top = archive.get('$top') if isinstance(archive, dict) else None
    root = top.get('root') if isinstance(top, dict) else None
    first = [objects[root.data]] if isinstance(root, plistlib.UID) and 0 <= root.data < len(objects) else []
    for item in first + objects:
        if isinstance(item, dict) and 'NSCode' in item and _class_name(objects, item) == 'NSError':
            domain = item.get('NSDomain')
            if isinstance(domain, plistlib.UID):
                domain = objects[domain.data] if 0 <= domain.data < len(objects) else None
            domain = domain if isinstance(domain, str) and domain != '$null' else ''
            return f'{domain} {item["NSCode"]}'.strip()
    return ''


def _stores(context, tables):
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) != 'TransparencyModel.sqlite':
            continue
        present = [table for table in tables if does_table_exist_in_db(found, table)]
        if present:
            yield found, present
        else:
            logfunc(f'TransparencyModel.sqlite: none of {", ".join(tables)} in {context.get_relative_path(found)}; not read')


@artifact_processor
def keyTransparencyVerifications(context):
    data_headers = (('Request', 'datetime'), ('Response', 'datetime'), ('IDS Response', 'datetime'), 'Handle',
                    'Record', 'Application (as stored)', 'Verification Result (as stored)', 'Type (as stored)',
                    'Error Code (as stored)', 'Failure', 'Source File')
    data_list, sources = [], []
    for found, tables in _stores(context, ('ZKTREQUEST', 'ZIDSKTVERIFICATION')):
        sources.append(found)
        source = context.get_relative_path(found)
        if 'ZKTREQUEST' in tables:
            for row in get_sqlite_db_records(found, '''
                    SELECT ZREQUESTTIME, ZRESPONSETIME, ZIDSRESPONSETIME, ZURI, ZAPPLICATION, ZVERIFICATIONRESULT,
                           ZTYPE, ZRESPONSEERRORCODE FROM ZKTREQUEST'''):
                data_list.append((_cocoa(row[0]), _cocoa(row[1]), _cocoa(row[2]), row[3], 'Key lookup', row[4],
                                  row[5], row[6], row[7], '', source))
        if 'ZIDSKTVERIFICATION' in tables:
            for row in get_sqlite_db_records(found, '''
                    SELECT ZCREATIONTIME, ZIDSRESPONSETIME, ZURI, ZAPPLICATION, ZVERIFICATIONRESULT, ZTYPE, ZFAILURE
                    FROM ZIDSKTVERIFICATION'''):
                data_list.append((_cocoa(row[0]), '', _cocoa(row[1]), row[2], 'IDS verification', row[3], row[4],
                                  row[5], '', _ns_error(row[6]), source))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def keyTransparencyPeers(context):
    data_headers = ('Handle', 'Application (as stored)', 'Opted In (as stored)', 'Ever Opted In (as stored)',
                    'Ever Completed Verification (as stored)', 'Source File')
    data_list, sources = [], []
    for found, _tables in _stores(context, ('ZPEERSTATE',)):
        sources.append(found)
        source = context.get_relative_path(found)
        for row in get_sqlite_db_records(found, '''
                SELECT ZURI, ZAPPLICATION, ZOPTEDIN, ZEVEROPTEDIN, ZEVERCOMPLETEDVERIFICATION FROM ZPEERSTATE'''):
            data_list.append((*tuple(row), source))
    return data_headers, data_list, '\n'.join(sources)
