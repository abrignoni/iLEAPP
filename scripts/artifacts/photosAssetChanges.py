__artifacts_v2__ = {
    "photosAssetChanges": {
        "name": "Photos.sqlite - Asset Changes",
        "description": "Core Data persistent-history changes to Asset rows kept in Photos.sqlite of the main "
                       "photo library and of Syndication.photoslibrary, one row per change.",
        "author": "@DapuntaRatya",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Photos.sqlite",
        "notes": "One row per ACHANGE row whose ZENTITY is the Asset entity (Z_PRIMARYKEY.Z_NAME 'Asset'). "
                 "Timestamp is the ZTIMESTAMP of the change's transaction as a Core Data date (UTC). "
                 "Change Type is ZCHANGETYPE read as NSPersistentHistoryChangeType (insert 0, update 1, "
                 "delete 2); any other value is shown as stored. Asset Row ID is ZENTITYPK, the Z_PK the "
                 "asset row had. File Name, Directory and Asset UUID are ZFILENAME, ZDIRECTORY and ZUUID "
                 "of the ZASSET row that holds that Z_PK now, and Original File Name is "
                 "ZORIGINALFILENAME of its ZADDITIONALASSETATTRIBUTES row; they show the asset as the "
                 "database holds it at extraction, not as it was at the time of the change, and they are "
                 "blank when no ZASSET row holds that key, as after a delete. Context Name is the string "
                 "the transaction's ZCONTEXTNAMETS points at in ATRANSACTIONSTRING, as stored; its "
                 "meaning is not documented by Apple. Client in Context Name is the text between "
                 "'PhotoKit changes: ' and the next space of the context name, and is blank for every "
                 "other context name. Transaction Row is ZTRANSACTIONID and Change Row is the ACHANGE "
                 "Z_PK. Tombstone Values lists ZTOMBSTONE0 to ZTOMBSTONE5 that hold a value, as stored "
                 "(binary values as hexadecimal), as 'position: value' separated by commas; which "
                 "attribute each position holds is set by the store's data model, which is not read "
                 "here. Source File is the database's path inside the extraction. Library is "
                 "Syndication when the database lies inside Syndication.photoslibrary and Main "
                 "otherwise. Not reported: ZCOLUMNS and the author string (ZAUTHORTS), whose formats or "
                 "meanings are not established. A row says that a process saved a change to an asset "
                 "row, not what a person did; many updates come from background analysis processes. "
                 "Core Data can trim history, so the rows are the changes the database still holds, "
                 "and the absence of a delete does not mean no asset was deleted. Checked on one "
                 "extraction (iOS 15.0.2): 154 rows (13 inserts and 141 updates of 13 distinct assets) "
                 "from the main library and none from Syndication, and every row equalled an "
                 "independent SQL query on copies read with their -wal files. On that extraction "
                 "Library was Main and Tombstone Values blank on every row, because it held no asset "
                 "delete, so delete rows and tombstone values are covered only by synthetic test data. "
                 "On that extraction Directory held one value on all rows, and File Name and Original "
                 "File Name were identical on all rows; they are kept because they are separate stored "
                 "fields, read from two tables, and no other library was checked for whether they differ. "
                 "91 of the 154 rows had a Client in Context Name. "
                 "Other iOS versions were not checked.",
        "paths": (
            '*/PhotoData/Photos.sqlite*',
            '*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',
        ),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 154 rows",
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
_CHANGE_TYPES = {0: 'Insert', 1: 'Update', 2: 'Delete'}
_TOMBSTONES = 6


def _libraries(context):
    """(library label, path) of every Photos.sqlite found, without its -wal and -shm files."""
    libraries = []
    for path in context.get_files_found():
        path = str(path)
        if os.path.basename(path) != 'Photos.sqlite':
            continue
        # The label comes from the path inside the extraction, not from the examiner's folders.
        evidence_path = context.get_relative_path(path).replace('\\', '/')
        label = 'Syndication' if 'Syndication.photoslibrary/' in evidence_path else 'Main'
        libraries.append((label, path))
    return sorted(libraries)


def _rows(path, query):
    """Rows of query, with columns this version of the database lacks read as NULL."""
    return get_sqlite_db_records(path, null_absent_columns(path, query))


def _stored(value):
    """A value as stored: text and numbers unchanged, binary as hexadecimal, NULL blank."""
    if value is None:
        return ''
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).hex()
    return value


def _tombstones(values):
    """The tombstone positions that hold a value, as 'position: value' joined by commas."""
    return ', '.join(f'{position}: {_stored(value)}' for position, value in enumerate(values)
                     if value is not None and _stored(value) != '')


def _client(context_name):
    match = _PHOTOKIT_CLIENT.match(context_name or '')
    return match.group(1) if match else ''


def _assets(path):
    """Asset details by Z_PK: (file name, directory, UUID, original file name)."""
    assets = {}
    if not does_table_exist_in_db(path, 'ZASSET'):
        return assets
    for row_id, file_name, directory, uuid in _rows(path, '''
            SELECT Z_PK, ZFILENAME, ZDIRECTORY, ZUUID
            FROM ZASSET'''):
        assets[row_id] = [file_name or '', directory or '', uuid or '', '']
    if does_table_exist_in_db(path, 'ZADDITIONALASSETATTRIBUTES'):
        for asset, original_name in _rows(path, '''
                SELECT ZASSET, ZORIGINALFILENAME
                FROM ZADDITIONALASSETATTRIBUTES'''):
            if asset in assets:
                assets[asset][3] = original_name or ''
    return assets


@artifact_processor
def photosAssetChanges(context):
    data_headers = (
        ('Timestamp', 'datetime'), 'Library', 'Change Type', ('Asset Row ID', 'number'), 'File Name',
        'Directory', 'Original File Name', 'Asset UUID', 'Client in Context Name', 'Context Name (as stored)',
        ('Transaction Row', 'number'), ('Change Row', 'number'), 'Tombstone Values (as stored)', 'Source File')
    changes = []
    sources = []
    for label, path in _libraries(context):
        sources.append(path)
        if not all(does_table_exist_in_db(path, table)
                   for table in ('ACHANGE', 'ATRANSACTION', 'Z_PRIMARYKEY')):
            continue
        asset_entities = [row[0] for row in _rows(
            path, "SELECT Z_ENT FROM Z_PRIMARYKEY WHERE Z_NAME = 'Asset'")]
        if not asset_entities:
            continue
        source_file = context.get_relative_path(path)
        strings = {}
        if does_table_exist_in_db(path, 'ATRANSACTIONSTRING'):
            strings = dict(tuple(row) for row in _rows(path, 'SELECT Z_PK, ZNAME FROM ATRANSACTIONSTRING'))
        assets = _assets(path)
        tombstone_columns = ', '.join(f'x.ZTOMBSTONE{position}' for position in range(_TOMBSTONES))
        for row in _rows(path, f'''
                SELECT x.Z_PK, x.ZTRANSACTIONID, x.ZCHANGETYPE, x.ZENTITY, x.ZENTITYPK,
                       t.ZTIMESTAMP, t.ZCONTEXTNAMETS, {tombstone_columns}
                FROM ACHANGE x
                LEFT JOIN ATRANSACTION t ON t.Z_PK = x.ZTRANSACTIONID'''):
            change_row, transaction, change_type, entity, asset_row, stored_time, context_id = row[:7]
            if entity not in asset_entities:
                continue
            context_name = strings.get(context_id) or ''
            file_name, directory, uuid, original_name = assets.get(asset_row, ('', '', '', ''))
            changes.append((stored_time or 0, label, source_file, change_row, (
                convert_cocoa_core_data_ts_to_utc(stored_time) if stored_time is not None else '',
                label, _CHANGE_TYPES.get(change_type, _stored(change_type)), asset_row, file_name, directory,
                original_name, uuid, _client(context_name), context_name, transaction, change_row,
                _tombstones(row[7:]), source_file)))
    changes.sort(key=lambda item: item[:4])
    return data_headers, [item[4] for item in changes], '\n'.join(sources)
