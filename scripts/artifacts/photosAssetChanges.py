__artifacts_v2__ = {
    "photosAssetChanges": {
        "name": "Photos.sqlite - Asset Changes",
        "description": "Asset rows inserted into or deleted from Photos.sqlite of the main photo library, of "
                       "Syndication.photoslibrary and of the com.apple.GenerativePlayground library, from the Core Data persistent history, with the stored "
                       "deletion reason and trashed date where a delete kept them.",
        "author": "@DapuntaRatya",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Photos.sqlite",
        "notes": "One row per ACHANGE row that inserted or deleted an Asset (Z_PRIMARYKEY.Z_NAME, on ZENTITY). "
                 "Updates are left out: on dexter_ios18 they were 56,096 of the 57,416 Asset rows in ACHANGE. On "
                 "the images in sample_data ZCOLUMNS held a value on every Asset update and on no insert or "
                 "delete, and its format is not established here. Timestamp is the ZTIMESTAMP of the change's "
                 "transaction as a Core Data date (UTC), cut to the whole second. Change Type is ZCHANGETYPE "
                 "read as NSPersistentHistoryChangeType (insert 0, delete 2); any other value is shown as "
                 "stored. Asset Row ID is ZENTITYPK, the Z_PK the asset row has or had. File Name, Directory "
                 "and, for an asset still in the library, Asset UUID are ZFILENAME, ZDIRECTORY and ZUUID of that "
                 "ZASSET row, and Original File Name is ZORIGINALFILENAME of its ZADDITIONALASSETATTRIBUTES row. "
                 "They show the asset at extraction, not at the time of the change, and are blank when no ZASSET "
                 "row holds that key. For a delete, Asset UUID, Deletion Reason and Trashed Date are the uuid, "
                 "deleteReason and trashedDate the database kept in ZTOMBSTONE0 and up, with Trashed Date cut to "
                 "the whole second. Core Data keeps the attributes the data model marks for it, in alphabetical "
                 "order: seen in a made-up store written by Core Data on macOS 27. The sets of three, four and "
                 "seven marked attributes were read from the Photos models on that Mac. No model there has the "
                 "set of six. It is read as the set of seven without savedAssetType. No model was read for that, "
                 "so on those rows Deletion Reason and Trashed Date are named by position. The layout with six kept "
                 "attributes (iOS 17, 18 and 26) was seen on the images in sample_data, where every delete gave a "
                 "UUID. The layouts with three, four and seven were seen on none of them. Deletion Reason is as "
                 "stored. On the 29 deletes with a Trashed Date on the images in sample_data, the delete came "
                 "from about 2 seconds to just under 61 days after it. Tombstone Values lists every kept value "
                 "that is not empty as 'position: value', text and numbers as stored and binary as hexadecimal. "
                 "Transaction Row is ZTRANSACTIONID and Change Row is the Z_PK of the ACHANGE row. Context Name "
                 "is the string the transaction's ZCONTEXTNAMETS points at in ATRANSACTIONSTRING, as stored. "
                 "Client in Context Name is the text after 'PhotoKit changes: ' at the start of the context "
                 "name, up to the next whitespace or the end of the name, and is blank for every other context "
                 "name. What the identifier means is not sourced. Library is Syndication or "
                 "GenerativePlayground when the database's path ends in that library's folder and database name, "
                 "and Main otherwise. The GenerativePlayground library gave 27 rows on dexter_ios18 and 7 on "
                 "wilkerson_iphone16_ios26, all inserts. A row says that a change was saved to the "
                 "database, not what a person did. On the Main library of dexter_ios18, 1,167 of 1,180 inserts "
                 "still had their asset row, and the Timestamp of 768 of them was more than a day from the "
                 "asset's ZADDEDDATE. Core Data can trim history, so the absence of a delete does not mean no "
                 "asset was deleted. On the images in sample_data every row matched a separate SQL query of "
                 "the same databases. On jess_ios15 every row was an insert in the Main library, so Library, "
                 "Change Type and Directory held one value, File Name and Original File Name were identical, and "
                 "Trashed Date, Deletion Reason and Tombstone Values were blank on all 13 rows. Not reported: "
                 "the author, bundle ID and process ID strings (ZAUTHORTS, ZBUNDLEIDTS, ZPROCESSIDTS).",
        "paths": (
            '*/PhotoData/Photos.sqlite*',
            '*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',
            '*/mobile/Library/Photos/Libraries/Application/com.apple.GenerativePlayground/*.photoslibrary/'
            'database/Photos.sqlite*',
        ),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "jess_ios15": "iOS 15.0.2 | 13 rows",
            "magnet_ios16": "iOS 16.1.1 | 101 rows",
            "iphone11_ios17": "iOS 17.3 | 611 rows",
            "felix_ios17": "iOS 17.6.1 | 72 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | 1320 rows",
            "hc_ios18_7": "iOS 18.7.8 | 50 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 283 rows",
            "hc_ios26": "iOS 26.5.2 | 67 rows",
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
    null_absent_columns,
)
from scripts.photos_library import library_label

_PHOTOKIT_CLIENT = re.compile(r'PhotoKit changes: (\S+)')
_MAX_TOMBSTONES = 20
_CHANGE_TYPES = {0: 'Insert', 2: 'Delete'}
_UUID = re.compile(r'[0-9A-Fa-f]{8}(-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}')
# A delete keeps the Asset attributes that Apple's data model marks to be kept in history, one per
# tombstone column in alphabetical order, so uuid comes last and its position tells which model
# wrote the row. Position of uuid: {position: attribute}.
_KEPT_ATTRIBUTES = {
    2: {},
    3: {2: 'deleteReason'},
    5: {2: 'deleteReason', 3: 'trashedDate'},
    6: {2: 'deleteReason', 4: 'trashedDate'},
}


def _libraries(context):
    """(library label, path) of every Photos.sqlite found, without its -wal and -shm files."""
    libraries = []
    for path in context.get_files_found():
        path = str(path)
        if os.path.basename(path) != 'Photos.sqlite':
            continue
        # The label comes from the path inside the extraction, not from the examiner's folders.
        evidence_path = context.get_relative_path(path)
        libraries.append((library_label(evidence_path), path))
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
    return ', '.join(f'{position}: {_stored(value)}' for position, value in values
                     if value is not None and _stored(value) != '')


def _kept(values):
    """(asset UUID, deletion reason, trashed date) a delete kept in its tombstone values."""
    last = max((position for position, value in values if value is not None), default=None)
    uuid = dict(values).get(last)
    if last not in _KEPT_ATTRIBUTES or not isinstance(uuid, str) or not _UUID.fullmatch(uuid):
        return '', '', ''
    kept = {name: dict(values).get(position) for position, name in _KEPT_ATTRIBUTES[last].items()}
    trashed = kept.get('trashedDate')
    return (uuid, kept.get('deleteReason') or '',
            convert_cocoa_core_data_ts_to_utc(trashed) if isinstance(trashed, (int, float)) else '')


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
        ('Timestamp', 'datetime'), ('Trashed Date', 'datetime'), 'Library', 'Change Type', 'File Name',
        'Original File Name', 'Directory', 'Asset UUID', 'Deletion Reason (as stored)',
        'Client in Context Name', 'Context Name (as stored)', ('Asset Row ID', 'number'),
        ('Transaction Row', 'number'), ('Change Row', 'number'), 'Tombstone Values (as stored)')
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
        strings = {}
        if does_table_exist_in_db(path, 'ATRANSACTIONSTRING'):
            strings = dict(tuple(row) for row in _rows(path, 'SELECT Z_PK, ZNAME FROM ATRANSACTIONSTRING'))
        assets = _assets(path)
        positions = [position for position in range(_MAX_TOMBSTONES)
                     if does_column_exist_in_db(path, 'ACHANGE', f'ZTOMBSTONE{position}')]
        tombstone_columns = ''.join(f', x.ZTOMBSTONE{position}' for position in positions)
        for row in _rows(path, f'''
                SELECT x.Z_PK, x.ZTRANSACTIONID, x.ZCHANGETYPE, x.ZENTITY, x.ZENTITYPK,
                       t.ZTIMESTAMP, t.ZCONTEXTNAMETS{tombstone_columns}
                FROM ACHANGE x
                LEFT JOIN ATRANSACTION t ON t.Z_PK = x.ZTRANSACTIONID
                WHERE x.ZCHANGETYPE IS NOT 1'''):
            change_row, transaction, change_type, entity, asset_row, stored_time, context_id = row[:7]
            if entity not in asset_entities:
                continue
            context_name = strings.get(context_id) or ''
            file_name, directory, uuid, original_name = assets.get(asset_row, ('', '', '', ''))
            tombstones = list(zip(positions, row[7:]))
            kept_uuid, reason, trashed = _kept(tombstones)
            changes.append((stored_time or 0, label, change_row, (
                convert_cocoa_core_data_ts_to_utc(stored_time) if stored_time is not None else '', trashed,
                label, _CHANGE_TYPES.get(change_type, _stored(change_type)), file_name, original_name,
                directory, kept_uuid or uuid, reason, _client(context_name), context_name, asset_row,
                transaction, change_row, _tombstones(tombstones))))
    changes.sort(key=lambda item: item[:3])
    return data_headers, [item[3] for item in changes], '\n'.join(sources)
