__artifacts_v2__ = {
    "coreFollowUps": {
        "name": "System Follow-Ups",
        "description": "System follow-up items, their expiration dates and related notification records",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Each row records a CoreFollowUp item and a matching notification, if present. "
                 "Client is the stored client_identifier. Item Title and Item Body come from items. "
                 "Notification Title and Notification Body come from notifications. Notification Created "
                 "and Relevant come from "
                 "notifications.creationDate and relevance_date. Item Expiration comes from "
                 "items.expiration_date. The dates are Unix seconds shown in UTC. Missing fields are blank. "
                 "These records do not establish delivery or a response from the user.",
        "paths": ('*/mobile/Library/CoreFollowUp/items.db*',),
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | items.db | 1 row",
            "iphone11_ios17": "iOS 17.3 | items.db | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | items.db | 1 row"
        },
        "output_types": "standard",
        "artifact_icon": "bell"
    },
}

import math
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns, sqlite_databases)


def _unix(value):
    """Read Unix seconds in UTC. Leave missing or invalid values blank."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        return ''
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


@artifact_processor
def coreFollowUps(context):
    data_headers = (('Notification Created', 'datetime'), ('Relevant', 'datetime'), ('Item Expiration', 'datetime'),
                    'Item ID', 'Client', 'Group Identifier', 'Category', 'Target App',
                    'Item Title', 'Item Body', 'Notification Title', 'Notification Body')
    data_list, sources = [], []
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) != 'items.db':
            continue
        # A file given on its own is staged without its folders, so the parent
        # folder test applies only when a folder path is available.
        if context.get_relative_path(found) != 'items.db' and \
                os.path.basename(os.path.dirname(found)) != 'CoreFollowUp':
            logfunc(f'items.db: not directly under a CoreFollowUp folder, skipped: '
                    f'{context.get_relative_path(found)}')
            continue
        if not does_table_exist_in_db(found, 'items'):
            logfunc(f'items.db: no items table in {context.get_relative_path(found)}. File skipped.')
            continue
        join = ('LEFT JOIN notifications n ON n.item_id = i.id'
                if does_table_exist_in_db(found, 'notifications') else '')
        query = f'''
            SELECT n.creationDate, n.relevance_date, i.expiration_date, i.uuid, i.client_identifier,
                   i.group_identifier, i.category_identifier, i.target_bundle_identifier,
                   i.title, i.body, n.title, n.body
            FROM items i {join}'''
        before = len(data_list)
        for row in get_sqlite_db_records(found, null_absent_columns(found, query)):
            data_list.append((_unix(row[0]), _unix(row[1]), _unix(row[2]), *tuple(row)[3:]))
        if len(data_list) > before:
            sources.append(found)
    return data_headers, data_list, '\n'.join(sources)
