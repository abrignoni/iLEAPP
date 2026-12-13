__artifacts_v2__ = {
    "photosChangeHistory": {
        "name": "Photos.sqlite - Change History",
        "description": "Core Data persistent-history transactions kept in Photos.sqlite of the main photo "
                       "library and of Syndication.photoslibrary, with the context name and the number of "
                       "rows each transaction inserted, updated and deleted.",
        "author": "@tamamfb",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Photos.sqlite",
        "notes": "One row per ATRANSACTION row. Timestamp is ZTIMESTAMP as a Core Data date (UTC). Library "
                 "is Syndication when the database lies inside Syndication.photoslibrary and Main "
                 "otherwise. Context Name, Bundle ID and Process are the strings the transaction's "
                 "ZCONTEXTNAMETS, ZBUNDLEIDTS and ZPROCESSIDTS point at in ATRANSACTIONSTRING, as "
                 "stored, and are blank where the transaction has none. Client in Context Name is the "
                 "text between 'PhotoKit changes: ' and the next space of the context name, and is blank "
                 "for every other context name. What the operation a context name mentions does is not "
                 "established. Inserts, Updates and Deletes count the transaction's ACHANGE rows by "
                 "ZCHANGETYPE, read as NSPersistentHistoryChangeType (insert 0, update 1, delete 2). "
                 "Entities lists the model entity names (Z_PRIMARYKEY.Z_NAME, on ZENTITY) those rows "
                 "name. A row says that the named process saved a change to the database, not what a "
                 "person did. Core Data can trim history, so the rows are the transactions the database "
                 "still holds, and the absence of a delete does not mean nothing was deleted. "
                 "Checked on one extraction (iOS 15.0.2): 155 Main and 47 Syndication transactions, "
                 "whose counts add up to all 638 and 124 ACHANGE rows, and every row equalled an "
                 "independent SQL query on copies read with their -wal files. On that extraction Bundle "
                 "ID and Process held one value each on every row (com.apple.assetsd and assetsd), and "
                 "39 Main rows had a Client in Context Name. Other iOS versions were not checked. Not "
                 "reported: the author string (ZAUTHORTS), whose meaning is not established, and which "
                 "asset a change names.",
        "paths": (
            '*/PhotoData/Photos.sqlite*',
            '*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',
        ),
        "output_types": "standard",
        "artifact_icon": "history",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 202 rows",
        },
    },
}

import os
import re

from scripts.ilapfuncs import (
    artifact_processor,
    convert_cocoa_core_data_ts_to_utc,
    does_table_exist_in_db,
    get_sqlite_db_records,
    null_absent_columns,
)

_PHOTOKIT_CLIENT = re.compile(r'PhotoKit changes: (\S+)')


def _libraries(context):
    """(library label, path) of every Photos.sqlite found, without its -wal and -shm files."""
    libraries = []
    for path in context.get_files_found():
        path = str(path)
        if os.path.basename(path) != 'Photos.sqlite':
            continue
        # The label comes from the path inside the extraction: the staged path also holds the
        # examiner's own folder names.
        evidence_path = context.get_relative_path(path).replace('\\', '/')
        label = 'Syndication' if 'Syndication.photoslibrary/' in evidence_path else 'Main'
        libraries.append((label, path))
    return sorted(libraries)


def _rows(path, query):
    """Rows of query, with columns this version of the database lacks read as NULL."""
    return get_sqlite_db_records(path, null_absent_columns(path, query))


def _changes(path):
    """(inserts, updates, deletes by transaction, entity names by transaction)."""
    counts, entities = {}, {}
    if not does_table_exist_in_db(path, 'ACHANGE'):
        return counts, entities
    names = dict(tuple(row) for row in _rows(path, 'SELECT Z_ENT, Z_NAME FROM Z_PRIMARYKEY'))
    for transaction, change_type, entity, total in _rows(path, '''
            SELECT ZTRANSACTIONID, ZCHANGETYPE, ZENTITY, COUNT(*)
            FROM ACHANGE
            GROUP BY ZTRANSACTIONID, ZCHANGETYPE, ZENTITY'''):
        if change_type in (0, 1, 2):
            counts.setdefault(transaction, [0, 0, 0])[change_type] += total
        entities.setdefault(transaction, set()).add(names.get(entity) or f'entity {entity}')
    return counts, entities


def _client(context_name):
    match = _PHOTOKIT_CLIENT.match(context_name or '')
    return match.group(1) if match else ''


@artifact_processor
def photosChangeHistory(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Library', ('Transaction Row', 'number'), 'Client in Context Name',
        'Context Name (as stored)', 'Bundle ID', 'Process (as stored)', ('Inserts', 'number'),
        ('Updates', 'number'), ('Deletes', 'number'), 'Entities')
    transactions = []
    sources = []
    for label, path in _libraries(context):
        sources.append(path)
        if not does_table_exist_in_db(path, 'ATRANSACTION'):
            continue
        counts, entities = _changes(path)
        strings = {}
        if does_table_exist_in_db(path, 'ATRANSACTIONSTRING'):
            strings = dict(tuple(row) for row in _rows(path, 'SELECT Z_PK, ZNAME FROM ATRANSACTIONSTRING'))
        for row_id, stored_time, context_id, bundle_id, process_id in _rows(path, '''
                SELECT Z_PK, ZTIMESTAMP, ZCONTEXTNAMETS, ZBUNDLEIDTS, ZPROCESSIDTS
                FROM ATRANSACTION'''):
            context_name = strings.get(context_id) or ''
            transactions.append((stored_time or 0, label, row_id, (
                convert_cocoa_core_data_ts_to_utc(stored_time) if stored_time is not None else '',
                label, row_id, _client(context_name), context_name, strings.get(bundle_id) or '',
                strings.get(process_id) or '', *counts.get(row_id, (0, 0, 0)),
                ', '.join(sorted(entities.get(row_id, ()))))))
    transactions.sort(key=lambda item: item[:3])
    return data_headers, [item[3] for item in transactions], '\n'.join(sources)
