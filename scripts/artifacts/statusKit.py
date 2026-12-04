__artifacts_v2__ = {
    "statusKitSharing": {
        "name": "Focus Status Sharing",
        "description": "Invitations received, invited users and statuses stored by StatusKit, the service that "
                       "shares a status such as the Focus status with contacts",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Reads the statuskit-*.db stores of Library/StatusKit/database (statuskit-cloud.db and "
                 "statuskit-local-v1.db on the extractions checked). Rows: ZRECEIVEDINVITATION (Invitation "
                 "received, Time = ZDATEINVITATIONCREATED), ZINVITEDUSER (Invited user, Time = "
                 "ZDATEINVITATIONPAYLOADCREATED, which can be empty) and ZSTATUS (Status, Time = ZDATECREATED, "
                 "with the published, received and expiry times). Times are Mac absolute time in UTC. Sender "
                 "and invited handles are reported as stored; the store does not say which of them is the "
                 "device's user. Status Type is the row's own when it has one, otherwise the ZSTATUSTYPE of the "
                 "ZCHANNEL row with the same identifier in the row's own store, else in the other stores of its "
                 "folder when they all give the same type (blank when they differ). Raw Payload is the stored plist as "
                 "JSON (bytes as hex), not interpreted. Not reported: ZSUBSCRIPTIONASSERTION and "
                 "ZPUBLISHEDLOCALSTATUS. Checked on a public iOS 17.3 full file system image (11 invitations, 3 "
                 "invited users, 3 statuses); also seen on a private sample.",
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
from datetime import datetime, timedelta, timezone
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               sqlite_databases)

MAC_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)
PLIST_ERRORS = (plistlib.InvalidFileException, ValueError, TypeError, IndexError, KeyError, OverflowError,
                ExpatError)
TABLES = ('ZCHANNEL', 'ZRECEIVEDINVITATION', 'ZINVITEDUSER', 'ZSTATUS')


def _cocoa(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return MAC_EPOCH + timedelta(seconds=value)
    except OverflowError:
        return ''


def _plist_json(blob):
    if not isinstance(blob, (bytes, bytearray)):
        return '' if blob is None else str(blob)
    try:
        # Serialized here too: a damaged plist can give a dict with mixed key types, which sort_keys rejects
        return json.dumps(plistlib.loads(bytes(blob)), default=lambda v: v.hex() if isinstance(v, bytes) else str(v),
                          sort_keys=True)
    except PLIST_ERRORS:
        return bytes(blob).hex()


def _stores(context):
    """(path, tables present) for each StatusKit store that holds at least one of TABLES."""
    stores = []
    for found in sorted(sqlite_databases(context.get_files_found())):
        name = os.path.basename(found)
        if not (name.startswith('statuskit-') and name.endswith('.db')):
            continue
        present = {table for table in TABLES if does_table_exist_in_db(found, table)}
        if present:
            stores.append((found, present))
        else:
            logfunc(f'StatusKit: none of {", ".join(TABLES)} in {context.get_relative_path(found)}; not read')
    return stores


@artifact_processor
def statusKitSharing(context):
    data_headers = (('Time', 'datetime'), ('Published', 'datetime'), ('Received', 'datetime'),
                    ('Expires', 'datetime'), 'Identifier', 'Channel', 'Sender Handle', 'Invited Handle', 'Event',
                    'Status Type', 'Raw Payload', 'Source File')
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
        source = context.get_relative_path(found)
        channel, join = ('c.ZIDENTIFIER', 'LEFT JOIN ZCHANNEL c ON c.Z_PK = {}.ZCHANNEL') if 'ZCHANNEL' in present             else ('NULL', '')
        if 'ZRECEIVEDINVITATION' in present:
            for row in get_sqlite_db_records(found, f'''
                    SELECT i.ZDATEINVITATIONCREATED, i.ZINVITATIONIDENTIFIER, {channel}, i.ZSENDERHANDLE,
                           i.ZINVITEDHANDLE, i.ZSTATUSTYPEIDENTIFIER, i.ZINVITATIONPAYLOAD
                    FROM ZRECEIVEDINVITATION i {join.format('i')}'''):
                data_list.append((_cocoa(row[0]), '', '', '', row[1], row[2], row[3], row[4], 'Invitation received',
                                  row[5] or channel_type(found, row[2]), _plist_json(row[6]), source))
        if 'ZINVITEDUSER' in present:
            for row in get_sqlite_db_records(found, f'''
                    SELECT u.ZDATEINVITATIONPAYLOADCREATED, {channel}, u.ZSENDERHANDLE, u.ZINVITEDHANDLE,
                           u.ZINVITATIONPAYLOAD
                    FROM ZINVITEDUSER u {join.format('u')}'''):
                data_list.append((_cocoa(row[0]), '', '', '', '', row[1], row[2], row[3], 'Invited user',
                                  channel_type(found, row[1]), _plist_json(row[4]), source))
        if 'ZSTATUS' in present:
            for row in get_sqlite_db_records(found, '''
                    SELECT ZDATECREATED, ZDATEPUBLISHED, ZDATERECEIVED, ZDATEEXPIRED, ZUNIQUEIDENTIFIER,
                           ZCHANNELIDENTIFIER, ZRAWDATA FROM ZSTATUS'''):
                data_list.append((_cocoa(row[0]), _cocoa(row[1]), _cocoa(row[2]), _cocoa(row[3]), row[4], row[5],
                                  '', '', 'Status', channel_type(found, row[5]), _plist_json(row[6]), source))
    return data_headers, data_list, '\n'.join(sources)
