__artifacts_v2__ = {
    "idsFirewallHandles": {
        "name": "IDS Firewall Handles",
        "description": "Handles (phone numbers, e-mail addresses) that identityservicesd's firewall records for "
                       "an Apple service, with when each was last seen",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the firewall_record table of "
                 "Library/IdentityServices/ids-firewall-identityservicesd.db. Last Seen and Last Modified are "
                 "last_seen_date and last_modified_date, Unix times in UTC. Service is the IDS service name as "
                 "stored (for example com.apple.madrid or a com.apple.private.alloy name). Category and Donated "
                 "are reported as stored, their meanings not established. A handle here records that the "
                 "device's IDS kept it for that service, not that a call or message took place. Checked on a "
                 "public iOS 17.3 full file system image (26 rows); also seen on a "
                 "private sample.",
        "paths": ('*/mobile/Library/IdentityServices/ids-firewall-identityservicesd.db*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | ids-firewall-identityservicesd.db | 26 rows"
        },
        "output_types": "standard",
        "artifact_icon": "shield"
    },
    "idsQueryHandles": {
        "name": "IDS Queried Handles",
        "description": "Handles whose public identity identityservicesd looked up and stored in ids-query.db, "
                       "with the service and when the answer was stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows from three tables of Library/IdentityServices/ids-query.db: ZIDSQUERYSDPUBLICIDENTITY "
                 "(Public identity: a handle and a service), ZIDSQUERYSDSHORTHANDLE (Short handle) and "
                 "ZIDSOFFGRIDDELIVERYDONATEDHANDLE (Off-grid donated handle: a from and a to handle, no time). "
                 "Persisted is ZPERSISTEDDATE, Mac absolute time in UTC. Priority is reported as stored. The "
                 "keys and tokens of a public identity are not reported. A stored identity records a lookup "
                 "of that handle for that service, not a message. Seen on a private sample; "
                 "the public iOS 17.3 image checked has no ids-query.db.",
        "paths": ('*/mobile/Library/IdentityServices/ids-query.db*',),
        "output_types": "standard",
        "artifact_icon": "search"
    },
    "idsOutgoingQueue": {
        "name": "IDS Outgoing Queue",
        "description": "Messages identityservicesd queued in ids.db for delivery through an Apple service: when, "
                       "on which queue, to which destinations, and the stored sent flag",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per row of the outgoing_message table of Library/IdentityServices/ids.db. Created, "
                 "Enqueued and Expires are date, enqueued_date and expiration_date, Mac absolute time in UTC. "
                 "Queue is queue_one_identifier as stored; it was empty on most rows of the image checked. "
                 "Destinations are the distinct prefixedURI values of the destinations archive (tel:, mailto:, "
                 "token: or a device), in archive order. Sent and Command are is_sent and command as stored, "
                 "their meanings not established. The message payload is not decoded. A queued row records "
                 "that the device prepared a delivery to those destinations, not that it reached them. "
                 "Checked on a public iOS 17.3 full file system image (127 rows); also seen on a "
                 "private sample.",
        "paths": ('*/mobile/Library/IdentityServices/ids.db*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | ids.db | 127 rows"
        },
        "output_types": "standard",
        "artifact_icon": "send"
    },
}

import math
import os
import plistlib
from datetime import datetime, timedelta, timezone
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               sqlite_databases)

MAC_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)
PLIST_ERRORS = (plistlib.InvalidFileException, ValueError, TypeError, IndexError, KeyError, OverflowError,
                ExpatError)


def _number(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and 0 < value < math.inf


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
    if not _number(value):
        return ''
    try:
        return MAC_EPOCH + timedelta(seconds=value)
    except OverflowError:
        return ''


def _deref(objects, value):
    if isinstance(value, plistlib.UID):
        value = objects[value.data] if 0 <= value.data < len(objects) else None
    return None if value == '$null' else value


def _destinations(blob):
    """The distinct prefixedURI strings of an NSKeyedArchiver blob, joined with ', '."""
    if not isinstance(blob, (bytes, bytearray)):
        return ''
    try:
        archive = plistlib.loads(bytes(blob))
    except PLIST_ERRORS:
        return ''
    objects = archive.get('$objects') if isinstance(archive, dict) else None
    if not isinstance(objects, list):
        return ''
    found = []
    for item in objects:
        if isinstance(item, dict) and 'prefixedURI' in item:
            value = _deref(objects, item['prefixedURI'])
            if isinstance(value, dict):
                value = _deref(objects, value.get('NS.string'))
            if isinstance(value, str) and value:
                found.append(value)
    return ', '.join(dict.fromkeys(found))


def _store(context, name, table):
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) != name:
            continue
        if does_table_exist_in_db(found, table):
            yield found
        else:
            logfunc(f'{name}: no {table} table in {context.get_relative_path(found)}; not read')


@artifact_processor
def idsFirewallHandles(context):
    data_headers = (('Last Seen', 'datetime'), ('Last Modified', 'datetime'), 'Handle', 'Service', 'Merge ID',
                    'Category (as stored)', 'Donated (as stored)')
    data_list, sources = [], []
    for found in _store(context, 'ids-firewall-identityservicesd.db', 'firewall_record'):
        sources.append(found)
        for row in get_sqlite_db_records(found, '''
                SELECT last_seen_date, last_modified_date, handle, service, merge_id, category, is_donated
                FROM firewall_record'''):
            data_list.append((_unix(row[0]), _unix(row[1]), *tuple(row)[2:]))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def idsQueryHandles(context):
    data_headers = (('Persisted', 'datetime'), 'Record', 'Handle', 'Service', 'To Handle', 'Short Handle',
                    'Priority (as stored)')
    queries = (
        ('ZIDSQUERYSDPUBLICIDENTITY', 'Public identity',
         'SELECT ZPERSISTEDDATE, ZURI, ZSERVICE, NULL, NULL, NULL FROM ZIDSQUERYSDPUBLICIDENTITY'),
        ('ZIDSQUERYSDSHORTHANDLE', 'Short handle',
         'SELECT ZPERSISTEDDATE, ZURI, NULL, NULL, ZSHORTHANDLE, NULL FROM ZIDSQUERYSDSHORTHANDLE'),
        ('ZIDSOFFGRIDDELIVERYDONATEDHANDLE', 'Off-grid donated handle',
         'SELECT NULL, ZFROMURI, NULL, ZTOURI, NULL, ZPRIORITY FROM ZIDSOFFGRIDDELIVERYDONATEDHANDLE'),
    )
    data_list, sources = [], []
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) != 'ids-query.db':
            continue
        read = False
        for table, record, query in queries:
            if not does_table_exist_in_db(found, table):
                continue
            read = True
            for row in get_sqlite_db_records(found, query):
                data_list.append((_cocoa(row[0]), record, *('' if v is None else v for v in tuple(row)[1:])))
        if read:
            sources.append(found)
        else:
            logfunc(f'ids-query.db: none of the tables read is in {context.get_relative_path(found)}')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def idsOutgoingQueue(context):
    data_headers = (('Created', 'datetime'), ('Enqueued', 'datetime'), ('Expires', 'datetime'), 'Message GUID',
                    'Account', 'Local Destination Device', 'Queue', 'Destinations', 'Sent (as stored)',
                    'Command (as stored)')
    data_list, sources = [], []
    for found in _store(context, 'ids.db', 'outgoing_message'):
        sources.append(found)
        for row in get_sqlite_db_records(found, '''
                SELECT date, enqueued_date, expiration_date, guid, account_guid, local_destination_device_uuid,
                       queue_one_identifier, destinations, is_sent, command
                FROM outgoing_message'''):
            data_list.append((_cocoa(row[0]), _cocoa(row[1]), _cocoa(row[2]), row[3], row[4], row[5], row[6],
                              _destinations(row[7]), row[8], row[9]))
    return data_headers, data_list, '\n'.join(sources)
