__artifacts_v2__ = {
    "idsFirewallHandles": {
        "name": "IDS Firewall Handles",
        "description": "Handles (phone numbers, e-mail addresses) that identityservicesd's firewall records for "
                       "an Apple service, with when each was last seen",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per row of the firewall_record table of "
                 "Library/IdentityServices/ids-firewall-identityservicesd.db. Last Seen and Last Modified are "
                 "last_seen_date and last_modified_date, Unix seconds in UTC. Service is the IDS service name as "
                 "stored (for example com.apple.madrid or a com.apple.private.alloy name). Category and Donated "
                 "are reported as stored, their meanings not established. A handle here records that the "
                 "device's IDS kept it for that service, not that a call or message took place. Checked on a "
                 "public iOS 17.3 full file system image (26 rows); also seen on a private sample.",
        "paths": ('*/mobile/Library/IdentityServices/ids-firewall-identityservicesd.db*',),
        "sample_data": {
            "falken_ios26": "iOS 26 | 9 rows",
            "abe_ios16": "iOS 16 | 17 rows",
            "dexter_ios18": "iOS 18 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | ids-firewall-identityservicesd.db | 26 rows"
        },
        "output_types": "standard",
        "artifact_icon": "shield"
    },
    "idsQueryHandles": {
        "name": "IDS Handle Records",
        "description": "Public identity records list a handle and service. Short handle records pair a handle "
                       "with its short form. Off-grid donated handle pairs have no service or timestamp.",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "Rows from three tables of Library/IdentityServices/ids-query.db: ZIDSQUERYSDPUBLICIDENTITY "
                 "(Public identity: a handle and a service), ZIDSQUERYSDSHORTHANDLE (Short handle) and "
                 "ZIDSOFFGRIDDELIVERYDONATEDHANDLE (Off-grid donated handle: a from and a to handle, no time). "
                 "Persisted is ZPERSISTEDDATE, Mac absolute time in UTC. Priority is reported as stored. The "
                 "keys and tokens of a public identity are not reported. Only public identity rows record "
                 "a service lookup. No row establishes that a message was sent. Checked on dexter_ios18. "
                 "Other tables outside this report include ZIDSQUERYSDADDRESSABLE, ZIDSQUERYSDDEVICE, "
                 "ZIDSQUERYSDSENDERKEYDISTRIBUTION, ZIDSQUERYSDSESSION and ZIDSQUERYSDSTATUS.",
        "paths": ('*/mobile/Library/IdentityServices/ids-query.db*',),
        "output_types": "standard",
        "sample_data": {
            "falken_ios26": "iOS 26 | 92 rows",
            "dexter_ios18": "iOS 18 | 105 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows"
        },
        "artifact_icon": "search"
    },
    "idsOutgoingQueue": {
        "name": "IDS Outgoing Queue",
        "description": "Messages identityservicesd queued in ids.db for delivery through an Apple service: when, "
                       "on which queue, to which destinations, and the stored sent flag",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per row of the outgoing_message table of Library/IdentityServices/ids.db. Created, "
                 "Enqueued and Expires are date, enqueued_date and expiration_date, Mac absolute time in UTC. "
                 "Queue is queue_one_identifier as stored; it was empty on most rows of the image checked. "
                 "Destinations are the distinct prefixedURI values linked from the archive root (tel:, mailto:, "
                 "token: or a device), in collection order. Sent and Command are is_sent and command as stored, "
                 "their meanings not established. The report skips incoming_message and "
                 "outgoing_messages_to_delete. The message payload is not decoded. A queued row records "
                 "that the device prepared a delivery to those destinations, not that it reached them. "
                 "Checked on a public iOS 17.3 full file system image (127 rows); also seen on a private sample.",
        "paths": ('*/mobile/Library/IdentityServices/ids.db*',),
        "sample_data": {
            "falken_ios26": "iOS 26 | 0 rows",
            "hickman_ios13": "iOS 13 | 0 rows",
            "hickman_ios14": "iOS 14 | 126 rows",
            "ctf2020_ios12": "iOS 12 | 5 rows",
            "abe_ios16": "iOS 16 | 3 rows",
            "dexter_ios18": "iOS 18 | 8 rows",
            "iphone11_ios17": "iOS 17.3 | ids.db | 127 rows"
        },
        "output_types": "standard",
        "artifact_icon": "send"
    },
}

import os
from datetime import timedelta

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc, convert_unix_ts_to_utc,
                               get_plist_content, get_sqlite_db_records, logfunc, sqlite_databases)


def _timestamp(value, convert):
    # The IDS fields store seconds. Do not reinterpret longer numbers as smaller units.
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 10**10:
        return ''
    # Both shared converters return whole seconds. Core Data also stores fractional seconds.
    seconds = int(value)
    timestamp = convert(seconds)
    if not timestamp:
        return ''
    return timestamp + timedelta(seconds=value - seconds)


def _destinations(blob):
    """The distinct prefixedURI strings of an NSKeyedArchiver blob, joined with ', '."""
    if not isinstance(blob, (bytes, bytearray)):
        return ''
    root = get_plist_content(bytes(blob))
    if isinstance(root, dict):
        items = root.get('NS.objects', [root])
    else:
        items = root
    if not isinstance(items, list):
        return ''
    found = []
    for item in items:
        if isinstance(item, dict):
            item = item.get('kIDSDestinationURIURIObject', item)
        if not isinstance(item, dict):
            continue
        value = item.get('prefixedURI')
        if isinstance(value, dict):
            value = value.get('NS.string')
        if isinstance(value, str) and value:
            found.append(value)
    return ', '.join(dict.fromkeys(found))


_OUTGOING_COLUMNS = (
    'date', 'enqueued_date', 'expiration_date', 'guid', 'account_guid',
    'local_destination_device_uuid', 'queue_one_identifier', 'destinations',
    'is_sent', 'command',
)
_OUTGOING_COLUMNS_SET = frozenset(_OUTGOING_COLUMNS)


def _stores(context, name):
    target_name = name.lower()
    for found in sorted(sqlite_databases(context.get_files_found())):
        parts = [part.lower() for part in os.path.normpath(found).replace('\\', '/').split('/') if part]
        if (
            len(parts) >= 3
            and parts[-1] == target_name
            and parts[-3:-1] == ['library', 'identityservices']
            and not any(
                parts[i:i + 2] == ['library', 'identityservices']
                for i in range(len(parts) - 3)
            )
        ):
            yield found


def _with_source_file(context, headers, rows, row_sources, sources):
    if len(sources) > 1:
        headers = (*headers, 'Source File')
        rows = [(*row, context.get_relative_path(path)) for row, path in zip(rows, row_sources)]
    return headers, rows, '\n'.join(sources)


@artifact_processor
def idsFirewallHandles(context):
    data_headers = (('Last Seen', 'datetime'), ('Last Modified', 'datetime'), 'Handle', 'Service', 'Merge ID',
                    'Category (as stored)', 'Donated (as stored)')
    data_list, row_sources, sources = [], [], []
    for found in _stores(context, 'ids-firewall-identityservicesd.db'):
        before = len(data_list)
        for row in get_sqlite_db_records(found, '''
                SELECT last_seen_date, last_modified_date, handle, service, merge_id, category, is_donated
                FROM firewall_record'''):
            data_list.append((_timestamp(row[0], convert_unix_ts_to_utc),
                              _timestamp(row[1], convert_unix_ts_to_utc), *tuple(row)[2:]))
            row_sources.append(found)
        if len(data_list) > before:
            sources.append(found)
    return _with_source_file(context, data_headers, data_list, row_sources, sources)


@artifact_processor
def idsQueryHandles(context):
    data_headers = (('Persisted', 'datetime'), 'Record', 'Handle', 'Service', 'To Handle', 'Short Handle',
                    'Priority (as stored)')
    queries = (
        ('Public identity',
         'SELECT ZPERSISTEDDATE, ZURI, ZSERVICE, NULL, NULL, NULL FROM ZIDSQUERYSDPUBLICIDENTITY'),
        ('Short handle',
         'SELECT ZPERSISTEDDATE, ZURI, NULL, NULL, ZSHORTHANDLE, NULL FROM ZIDSQUERYSDSHORTHANDLE'),
        ('Off-grid donated handle',
         'SELECT NULL, ZFROMURI, NULL, ZTOURI, NULL, ZPRIORITY FROM ZIDSOFFGRIDDELIVERYDONATEDHANDLE'),
    )
    data_list, row_sources, sources = [], [], []
    for found in _stores(context, 'ids-query.db'):
        before = len(data_list)
        for record, query in queries:
            for row in get_sqlite_db_records(found, query):
                data_list.append((_timestamp(row[0], convert_cocoa_core_data_ts_to_utc), record,
                                  *('' if v is None else v for v in tuple(row)[1:])))
                row_sources.append(found)
        if len(data_list) > before:
            sources.append(found)
    return _with_source_file(context, data_headers, data_list, row_sources, sources)


@artifact_processor
def idsOutgoingQueue(context):
    data_headers = (('Created', 'datetime'), ('Enqueued', 'datetime'), ('Expires', 'datetime'), 'Message GUID',
                    'Account', 'Local Destination Device', 'Queue', 'Destinations', 'Sent (as stored)',
                    'Command (as stored)')
    data_list, row_sources, sources = [], [], []
    for found in _stores(context, 'ids.db'):
        cols = {
            str(col[1]).lower()
            for col in get_sqlite_db_records(found, 'PRAGMA table_info(outgoing_message)')
            if len(col) > 1 and col[1]
        }
        if not cols:
            continue
        if not (cols & _OUTGOING_COLUMNS_SET):
            logfunc(
                f'IDS Outgoing Queue: skipping {context.get_relative_path(found)} '
                '(outgoing_message has no recognized columns)'
            )
            continue
        select_exprs = [col if col in cols else 'NULL' for col in _OUTGOING_COLUMNS]
        before = len(data_list)
        for row in get_sqlite_db_records(found, f'SELECT {", ".join(select_exprs)} FROM outgoing_message'):
            data_list.append((
                *(_timestamp(v, convert_cocoa_core_data_ts_to_utc) for v in row[:3]),
                row[3] if 'guid' in cols else '',
                row[4] if 'account_guid' in cols else '',
                row[5] if 'local_destination_device_uuid' in cols else '',
                row[6] if 'queue_one_identifier' in cols else '',
                _destinations(row[7]),
                row[8] if 'is_sent' in cols else '',
                row[9] if 'command' in cols else '',
            ))
            row_sources.append(found)
        if len(data_list) > before:
            sources.append(found)
    return _with_source_file(context, data_headers, data_list, row_sources, sources)
