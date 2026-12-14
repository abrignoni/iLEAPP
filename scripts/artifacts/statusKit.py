__artifacts_v2__ = {
    "statusKitSharing": {
        "name": "StatusKit Status Sharing",
        "description": "Invitations received, invited users and statuses stored by StatusKit",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Reads the statuskit-*.db stores of Library/StatusKit/database (statuskit-cloud.db and "
                 "statuskit-local-v1.db on iphone11_ios17), every channel type. Rows: ZRECEIVEDINVITATION "
                 "(Invitation received, Time = ZDATEINVITATIONCREATED, when the invitation was created, not "
                 "when it was received), ZINVITEDUSER (Invited user, Time = ZDATEINVITATIONPAYLOADCREATED, "
                 "which can be empty) and ZSTATUS (Status, Time = ZDATECREATED, with Published "
                 "ZDATEPUBLISHED, Received ZDATERECEIVED and Expired ZDATEEXPIRED). Times are read as Mac "
                 "absolute time and shown in UTC; a zero or negative time is left blank. Sender and invited "
                 "handles are reported as stored; the artifact does not determine which handle is the "
                 "device's user. Status Type is stored only on invitations (ZSTATUSTYPEIDENTIFIER); for invited "
                 "users and statuses, and for an invitation without one, it is the ZSTATUSTYPE of the ZCHANNEL "
                 "row with the same identifier in the row's own store, else in the other stores of its folder "
                 "when they all give the same type (blank when they differ). Raw Payload is the stored plist as "
                 "JSON (bytes as hex), not interpreted; a stored BLOB that is not a plist, or that fails decoding "
                 "or JSON conversion, shows as hex and the log gives the error type, not the row. Not reported: "
                 "ZSUBSCRIPTIONASSERTION, which holds an application, a channel and a status type identifier and no "
                 "handle or time (1 row on iphone11_ios17), and ZPUBLISHEDLOCALSTATUS, which on iphone11_ios17 "
                 "held 2 key-value records of other system domains and no handle, so it does not tell which "
                 "handle is the device's user either. Checked on iphone11_ios17 (11 invitations, 3 invited "
                 "users, 3 statuses); also seen on a private sample.",
        "paths": ('*/mobile/Library/StatusKit/database/statuskit-*.db*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | statuskit db | 17 rows"
        },
        "output_types": "standard",
        "artifact_icon": "moon"
    },
}

import json
import os
import plistlib
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc, sqlite_databases)

TABLES = ('ZCHANNEL', 'ZRECEIVEDINVITATION', 'ZINVITEDUSER', 'ZSTATUS')


def _mac(value):
    """A Mac absolute time in UTC; blank where none, zero or negative is stored."""
    if not isinstance(value, (int, float)) or value <= 0:
        return ''
    return convert_cocoa_core_data_ts_to_utc(value)


def _plist_json(blob):
    if not isinstance(blob, (bytes, bytearray)):
        return '' if blob is None else str(blob)
    try:
        value = plistlib.loads(bytes(blob))
        return json.dumps(value, default=lambda v: v.hex() if isinstance(v, bytes) else str(v), sort_keys=True)
    except (plistlib.InvalidFileException, ExpatError, AttributeError, ValueError, TypeError,
            IndexError, KeyError, OverflowError, RecursionError, LookupError) as error:
        logfunc(f'StatusKit: payload shown as hex after {type(error).__name__}')
        return bytes(blob).hex()


def _stores(context):
    """(path, tables present) for every StatusKit store found; one without TABLES is logged."""
    stores = []
    for found in sorted(sqlite_databases(context.get_files_found())):
        name = os.path.basename(found)
        if not (name.startswith('statuskit-') and name.endswith('.db')):
            continue
        present = {table for table in TABLES if does_table_exist_in_db(found, table)}
        if not present:
            logfunc(f'StatusKit: none of {", ".join(TABLES)} in {context.get_relative_path(found)}; not read')
        stores.append((found, present))
    return stores


@artifact_processor
def statusKitSharing(context):
    data_headers = (('Time', 'datetime'), ('Published', 'datetime'), ('Received', 'datetime'),
                    ('Expired', 'datetime'), 'Identifier', 'Channel', 'Sender Handle', 'Invited Handle', 'Event',
                    'Status Type', 'Raw Payload')
    stores = _stores(context)
    own_type, folder_types = {}, {}
    for found, present in stores:
        if 'ZCHANNEL' in present:
            for row in get_sqlite_db_records(found, '''
                    SELECT ZIDENTIFIER, ZSTATUSTYPE FROM ZCHANNEL
                    WHERE ZIDENTIFIER IS NOT NULL AND ZSTATUSTYPE IS NOT NULL'''):
                own_type[(found, row[0])] = row[1]
                folder_types.setdefault((os.path.dirname(found), row[0]), set()).add(row[1])

    def channel_type(found, identifier):
        """The channel's type in the row's own store, else the one type its sibling stores agree on."""
        if (found, identifier) in own_type:
            return own_type[(found, identifier)]
        types = folder_types.get((os.path.dirname(found), identifier), ())
        return next(iter(types)) if len(types) == 1 else ''

    data_list, sources = [], []
    for found, present in stores:
        sources.append(found)
        channel, join = (('c.ZIDENTIFIER', 'LEFT JOIN ZCHANNEL c ON c.Z_PK = {}.ZCHANNEL') if 'ZCHANNEL' in present
                         else ('NULL', ''))
        if 'ZRECEIVEDINVITATION' in present:
            for row in get_sqlite_db_records(found, f'''
                    SELECT i.ZDATEINVITATIONCREATED, i.ZINVITATIONIDENTIFIER, {channel}, i.ZSENDERHANDLE,
                           i.ZINVITEDHANDLE, i.ZSTATUSTYPEIDENTIFIER, i.ZINVITATIONPAYLOAD
                    FROM ZRECEIVEDINVITATION i {join.format('i')}'''):
                data_list.append((_mac(row[0]), '', '', '', row[1], row[2], row[3], row[4], 'Invitation received',
                                  row[5] or channel_type(found, row[2]), _plist_json(row[6])))
        if 'ZINVITEDUSER' in present:
            for row in get_sqlite_db_records(found, f'''
                    SELECT u.ZDATEINVITATIONPAYLOADCREATED, {channel}, u.ZSENDERHANDLE, u.ZINVITEDHANDLE,
                           u.ZINVITATIONPAYLOAD
                    FROM ZINVITEDUSER u {join.format('u')}'''):
                data_list.append((_mac(row[0]), '', '', '', '', row[1], row[2], row[3], 'Invited user',
                                  channel_type(found, row[1]), _plist_json(row[4])))
        if 'ZSTATUS' in present:
            for row in get_sqlite_db_records(found, '''
                    SELECT ZDATECREATED, ZDATEPUBLISHED, ZDATERECEIVED, ZDATEEXPIRED, ZUNIQUEIDENTIFIER,
                           ZCHANNELIDENTIFIER, ZRAWDATA FROM ZSTATUS'''):
                data_list.append((_mac(row[0]), _mac(row[1]), _mac(row[2]), _mac(row[3]), row[4], row[5],
                                  '', '', 'Status', channel_type(found, row[5]), _plist_json(row[6])))
    return data_headers, data_list, '\n'.join(sources)
