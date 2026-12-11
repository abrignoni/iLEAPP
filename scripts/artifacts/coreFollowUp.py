__artifacts_v2__ = {
    "coreFollowUps": {
        "name": "System Follow-Ups",
        "description": "Follow-up items the system raised for the user in CoreFollowUp's items.db, with the "
                       "notification records stored for them and their creation times",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per item of the items table of Library/CoreFollowUp/items.db and notification joined "
                 "to it by item_id; an item without a notification is one row with no Notification Created "
                 "and no Relevant time. Notification Created and Relevant are the notification record's "
                 "creationDate and relevance_date, Unix times in UTC; a creation time does not show that the "
                 "notification was delivered, and the item itself stores no time. Source File is the items.db a "
                 "row comes from. Client is the client_identifier of the "
                 "component that raised the item (com.apple.authkit on the Apple Account items seen). Title "
                 "and Body are the notification's when it has them, otherwise the item's; a store with no "
                 "notifications table gives the items alone. A follow-up records "
                 "that the system asked the user to act, not that the user did. Checked on a public iOS 17.3 "
                 "full file system image; also seen on a private sample.",
        "paths": ('*/mobile/Library/CoreFollowUp/items.db*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | items.db | 2 rows"
        },
        "output_types": "standard",
        "artifact_icon": "bell"
    },
}

import math
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               sqlite_databases)


def _unix(value):
    """UTC from a Unix time in seconds, or in milli-, micro- or nanoseconds; '' when there is none."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        return ''
    while value > 1e11:  # ponytail: scale by digit range, a stored unit column would be exact
        value /= 1000
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


@artifact_processor
def coreFollowUps(context):
    data_headers = (('Notification Created', 'datetime'), ('Relevant', 'datetime'), 'Item ID', 'Client',
                    'Group Identifier', 'Category', 'Target App', 'Title', 'Body', 'Source File')
    data_list, sources = [], []
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) != 'items.db':
            continue
        if not does_table_exist_in_db(found, 'items'):
            logfunc(f'items.db: no items table in {context.get_relative_path(found)}; not read')
            continue
        sources.append(found)
        if does_table_exist_in_db(found, 'notifications'):
            query = '''
                SELECT n.creationDate, n.relevance_date, i.uuid, i.client_identifier, i.group_identifier,
                       i.category_identifier, i.target_bundle_identifier, COALESCE(n.title, i.title),
                       COALESCE(n.body, i.body)
                FROM items i LEFT JOIN notifications n ON n.item_id = i.id'''
        else:
            query = '''
                SELECT NULL, NULL, i.uuid, i.client_identifier, i.group_identifier, i.category_identifier,
                       i.target_bundle_identifier, i.title, i.body
                FROM items i'''
        relative = context.get_relative_path(found)
        for row in get_sqlite_db_records(found, query):
            data_list.append((_unix(row[0]), _unix(row[1]), *tuple(row)[2:], relative))
    return data_headers, data_list, '\n'.join(sources)
