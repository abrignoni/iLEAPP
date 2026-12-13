__artifacts_v2__ = {
    "photosChangeHistory": {
        "name": "Photos.sqlite - Change History",
        "description": "Core Data persistent-history transactions kept in Photos.sqlite of the main photo "
                       "library and of Syndication.photoslibrary, with the context name and the kinds and "
                       "number of records each transaction inserted, updated and deleted.",
        "author": "@tamamfb",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Photos.sqlite",
        "notes": "Shows when the photo library database changed and, where the context name carries one, the "
                 "client identifier stored in it. What the identifier means is not sourced. An Asset under "
                 "Inserted Entities is an asset record added then, including one that has since left the "
                 "library. Many rows carry no client or name one of three Apple identifiers: on dexter_ios18, "
                 "5,133 of the 10,588 Main rows had no client and 4,412 named com.apple.mediaanalysisd, "
                 "com.apple.mediaanalysisd-service or com.apple.photoanalysisd. No row on hickman_ios14 had a "
                 "client. One row per ATRANSACTION row. Timestamp is ZTIMESTAMP as a Core Data date (UTC), cut "
                 "to the whole second. Library is Syndication when the database's path inside the extraction "
                 "ends in Syndication.photoslibrary/database/Photos.sqlite and Main otherwise; it held one "
                 "value, Main, on every hickman_ios14 row. Context Name, Bundle ID and Process are the strings "
                 "the transaction's ZCONTEXTNAMETS, ZBUNDLEIDTS and ZPROCESSIDTS point at in ATRANSACTIONSTRING, "
                 "as stored, and are blank where the transaction has none. Client in Context Name is the text "
                 "after 'PhotoKit changes: ' at the start of the context name, up to the next whitespace or the "
                 "end of the name, and is blank for every other context name. What the other context names do is "
                 "not established. Inserts, Updates and Deletes count the transaction's ACHANGE rows by "
                 "ZCHANGETYPE, read as NSPersistentHistoryChangeType (insert 0, update 1, delete 2, in Apple's "
                 "NSPersistentHistoryChange.h). None of the 29 Asset keys with a delete in the main libraries of "
                 "the images in sample_data was still in ZASSET. Inserted, Updated and Deleted Entities name the "
                 "model entities of those rows (Z_PRIMARYKEY.Z_NAME, on ZENTITY) with the number of rows of "
                 "each. Only an Asset under Deleted Entities is an asset record removed from the database. On "
                 "dexter_ios18, 567 Main rows deleted some record and have Asset in one of the three columns, "
                 "and 3 of them deleted an Asset. A count of 0 means the change table was read and held no row "
                 "of that type for the transaction. The counts and entities are blank when the database has no "
                 "ACHANGE table, no ZTRANSACTIONID or ZCHANGETYPE column in it, or no Z_PK column in "
                 "ATRANSACTION. Client in Context Name is blank where the context name is not stored as text. "
                 "A row says that a change was saved to the database, not what a person did. Core Data can trim history, so the rows are the "
                 "transactions the database still holds, and the absence of a delete does not mean nothing was "
                 "deleted. On the ten images in sample_data every row matched a separate SQL query of the same "
                 "databases. Where an inserted asset was still in ZASSET and both values were present, the "
                 "client equalled ZIMPORTEDBYBUNDLEIDENTIFIER of the asset's ZADDITIONALASSETATTRIBUTES row on "
                 "894 of 896 inserts in the main libraries. hickman_ios14 has no such column. Bundle ID was "
                 "com.apple.assetsd on every row except 6 on iphone11_ios17, which held "
                 "com.apple.mobileslideshow, and Process had one value per Bundle ID. Not reported: the author "
                 "string (ZAUTHORTS), whose meaning is not established, and which asset a change names.",
        "paths": (
            '*/PhotoData/Photos.sqlite*',
            '*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',
        ),
        "output_types": "standard",
        "artifact_icon": "history",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | 1162 rows",
            "jess_ios15": "iOS 15.0.2 | 202 rows",
            "magnet_ios16": "iOS 16.1.1 | 917 rows",
            "iphone11_ios17": "iOS 17.3 | 7059 rows",
            "felix_ios17": "iOS 17.6.1 | 1038 rows",
            "iphone14plus_ios18": "iOS 18.0 | 95 rows",
            "dexter_ios18": "iOS 18.3.2 | 12070 rows",
            "hc_ios18_7": "iOS 18.7.8 | 801 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 5714 rows",
            "hc_ios26": "iOS 26.5.2 | 1089 rows",
        },
    },
}

import os
import re

from scripts.ilapfuncs import (
    artifact_processor,
    convert_cocoa_core_data_ts_to_utc,
    does_column_exist_in_db,
    does_table_exist_in_db,
    get_sqlite_db_records,
    logfunc,
    null_absent_columns,
)

_PHOTOKIT_CLIENT = re.compile(r'PhotoKit changes: (\S+)')
_SYNDICATION_DB = '/Syndication.photoslibrary/database/Photos.sqlite'


def _libraries(context):
    """(library label, path) of every Photos.sqlite found, without its -wal and -shm files."""
    libraries = []
    for path in context.get_files_found():
        path = str(path)
        if os.path.basename(path) != 'Photos.sqlite':
            continue
        # The label comes from the path inside the extraction: the staged path also holds the
        # examiner's own folder names. Only the whole trailing path names the Syndication store, so
        # an ancestor folder whose name merely contains the word does not.
        evidence_path = '/' + context.get_relative_path(path).replace('\\', '/').lstrip('/')
        label = 'Syndication' if evidence_path.endswith(_SYNDICATION_DB) else 'Main'
        libraries.append((label, path))
    return sorted(libraries)


def _rows(path, query):
    """Rows of query, with columns this version of the database lacks read as NULL."""
    return get_sqlite_db_records(path, null_absent_columns(path, query))


def _lookup(path, table, key_column, value_column, evidence_path):
    """{key: value} of one table. Rows without a key are left out and counted in the log, so a missing
    key column leaves every reference unresolved instead of resolving them all to one row."""
    rows = [tuple(row) for row in _rows(path, f'SELECT {key_column}, {value_column} FROM {table}')]
    values = {key: value for key, value in rows if key is not None}
    skipped = sum(key is None for key, _ in rows)
    if skipped:
        logfunc(f'photosChangeHistory: {skipped} row(s) of {table} in {evidence_path} have no '
                f'{key_column}, so what refers to them is not resolved')
    return values


def _changes(path, evidence_path):
    """Rows of each entity inserted, updated and deleted: {transaction: ({name: rows}, x3)}, or None
    when the change table or the columns the counts need are absent, so the counts cannot be read."""
    if not does_table_exist_in_db(path, 'ACHANGE') or not all(
            does_column_exist_in_db(path, 'ACHANGE', column)
            for column in ('ZTRANSACTIONID', 'ZCHANGETYPE')):
        return None
    changes = {}
    names = _lookup(path, 'Z_PRIMARYKEY', 'Z_ENT', 'Z_NAME', evidence_path)
    for transaction, change_type, entity, total in _rows(path, '''
            SELECT ZTRANSACTIONID, ZCHANGETYPE, ZENTITY, COUNT(*)
            FROM ACHANGE
            GROUP BY ZTRANSACTIONID, ZCHANGETYPE, ZENTITY'''):
        if change_type not in (0, 1, 2):
            logfunc(f'photosChangeHistory: {total} change(s) of transaction {transaction} have the '
                    f'unknown type {change_type} and are not counted')
            continue
        # A REAL 1.0 passes the test above but cannot index a tuple.
        by_name = changes.setdefault(transaction, ({}, {}, {}))[int(change_type)]
        name = 'entity not stored' if entity is None else names.get(entity) or f'entity {entity}'
        by_name[name] = by_name.get(name, 0) + total
    return changes


def _entities(by_name):
    return ', '.join(f'{name} ({total})' for name, total in sorted(by_name.items()))


def _client(context_name):
    """The client named in a PhotoKit context name. A value stored as anything but text has none."""
    if not isinstance(context_name, str):
        return ''
    match = _PHOTOKIT_CLIENT.match(context_name)
    return match.group(1) if match else ''


@artifact_processor
def photosChangeHistory(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Library', ('Transaction Row', 'number'), 'Client in Context Name',
        'Inserted Entities', 'Deleted Entities', 'Updated Entities', ('Inserts', 'number'),
        ('Deletes', 'number'), ('Updates', 'number'), 'Context Name (as stored)', 'Bundle ID',
        'Process (as stored)')
    transactions = []
    sources = []
    for label, path in _libraries(context):
        sources.append(path)
        if not does_table_exist_in_db(path, 'ATRANSACTION'):
            continue
        evidence_path = context.get_relative_path(path)
        changes = _changes(path, evidence_path)
        strings = {}
        if does_table_exist_in_db(path, 'ATRANSACTIONSTRING'):
            strings = _lookup(path, 'ATRANSACTIONSTRING', 'Z_PK', 'ZNAME', evidence_path)
        for row_id, stored_time, context_id, bundle_id, process_id in _rows(path, '''
                SELECT Z_PK, ZTIMESTAMP, ZCONTEXTNAMETS, ZBUNDLEIDTS, ZPROCESSIDTS
                FROM ATRANSACTION'''):
            context_name = strings.get(context_id) or ''
            if changes is None or row_id is None:
                # Without the change table, or without the transaction's own key, which changes
                # belong to the transaction cannot be read.
                kinds, tally = ('', '', ''), ('', '', '')
            else:
                inserted, updated, deleted = changes.get(row_id, ({}, {}, {}))
                kinds = [_entities(by_name) for by_name in (inserted, deleted, updated)]
                tally = [sum(by_name.values()) for by_name in (inserted, deleted, updated)]
            transactions.append((stored_time or 0, label, -1 if row_id is None else row_id, (
                convert_cocoa_core_data_ts_to_utc(stored_time) if stored_time is not None else '',
                label, row_id, _client(context_name), *kinds, *tally,
                context_name, strings.get(bundle_id) or '', strings.get(process_id) or '')))
    transactions.sort(key=lambda item: item[:3])
    return data_headers, [item[3] for item in transactions], '\n'.join(sources)
