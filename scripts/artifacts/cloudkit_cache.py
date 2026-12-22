""" cloudkit_cache.py """
__artifacts_v2__ = {
    "cloudkit_snapshots": {
        "name": "iCloud Backup Snapshots",
        "description": "Snapshot records from the Snapshots table of cloudkit_cache.db, with values "
                       "from the plist stored with each snapshot. File Rows and Total File Size are "
                       "computed here from the Files rows linked to the snapshot's manifests, "
                       "including rows flagged deleted.",
        "author": "@JamesHabben, Claude",
        "creation_date": "2023-04-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "File Rows counts Files rows of every stored fileType, so folders are counted "
                 "as well as files. A Files row whose manifest is not in the Manifests table is not in "
                 "File Rows or Total File Size; magnet_ios16 has 2,700 of them. Total File Size is the sum of the stored size of those rows, "
                 "read as bytes and shown in binary units to two decimals. No vendor source for the unit was found; on six images "
                 "(abe_ios16, dexter_ios18, hc_ios17_2, iphone11_ios17, magnet_ios16, "
                 "otto_ios17) 5,606 HomeDomain rows of fileType 0 with a size above 0 had a file "
                 "at the same relative path under the mobile user folder of the image, and on 4,058 "
                 "of them that file had exactly that many bytes. A path can be in more than one "
                 "snapshot, so the rows cover 3,796 paths. That HomeDomain is the mobile user folder "
                 "is assumed for this comparison. Created Timestamp is the created column of "
                 "the Snapshots table read as Unix seconds. Snapshot Created Timestamp and "
                 "Snapshot Modification Timestamp are the SnapshotCreated and "
                 "SnapshotModificationDate dates in the plist. The two created times were the "
                 "same on all 15 snapshots of those images. Device UUID, Device Name, Product "
                 "Version, Backup Type, Backup Reason and Is Backup Allowed On Cellular are "
                 "plist values as stored. The plist holds other keys that are not reported, "
                 "among them BuildVersion, SnapshotCommitted and SnapshotQuotaUsed.",
        "paths": ('*/Library/Caches/Backup/cloudkit_cache.db*',),
        "output_types": "standard",
        "artifact_icon": "cloud",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | 3 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | 3 rows",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 2 rows",
            "abe_ios16": "iOS 16.5 | 3 rows",
            "hc_ios17_2": "iOS 17.2.1 | 3 rows",
            "felix23_ios16": "iOS 16.5 | 3 rows",
            "hickman_ios13": "iOS 13.3.1 | 3 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
        }
    },
    "cloudkit_files": {
        "name": "iCloud Backup Files",
        "description": "File and folder rows from the Files table of cloudkit_cache.db, each with the "
                       "snapshot ID of its manifest when the manifest is in the database, including "
                       "rows flagged deleted",
        "author": "@JamesHabben, @AlexisBrignoni, Claude",
        "creation_date": "2023-04-11",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Lists every row of the Files table. A row whose manifest is not in the Manifests "
                 "table has an empty Snapshot ID and keeps its ManifestID. That was 2,700 of the 4,444 "
                 "rows on magnet_ios16, over 48 manifest IDs. None of the 13 other images in "
                 "sample_data that have file rows had one when read with its write-ahead log. On magnet_ios16 all 2,700 are in the write-ahead log and not in the "
                 "database file, and 2,544 of the 2,548 with a Modified date are later than the "
                 "created time of the one snapshot in the Snapshots table. That log adds no row to the "
                 "Manifests or Snapshots tables. Why their manifests are "
                 "absent, and whether the files reached iCloud, is not established. A manifest "
                 "with no file rows is reported as one row with empty file columns. File and "
                 "Folder are names given here to stored fileType values 0 and 1, without a "
                 "vendor source; other values are reported as stored. Values 2 and 3 also occur on "
                 "six images checked on 2026-12-22 (abe_ios16, dexter_ios18, hc_ios17_2, "
                 "iphone11_ios17, magnet_ios16, otto_ios17); what they mean is not established. On those six images field "
                 "17 of the protobuf in the file column, read as a Unix file mode, was a "
                 "directory on every row with value 1 and a regular file or 0 on every row with "
                 "value 0. Deleted is True for a stored 1 and False for a stored 0, the only "
                 "values on those images. Modified is the modified column read as Unix seconds, "
                 "on the basis of its agreement with field 9 described below; no vendor source "
                 "was found. Field 8 and Field 10 are varint fields 8 and 10 of the same "
                 "protobuf, read as seconds since 2001-01-01 UTC. On the six images Field 8 "
                 "equalled Modified on 39,446 of 50,811 reported values and Field 10 on 40,495 "
                 "of 50,821, which supports that reading. What each one records is not "
                 "established. A negative stored value gives a date before 2001: Field 8 shows "
                 "one on 1,378 rows of five of the six images (none on magnet_ios16) and Field "
                 "10 on none. What those early dates mean is not established. Field 9 of that "
                 "protobuf is not reported. On 13 corpus images with file rows (hc_ios17_2 is "
                 "not one of them), where field 9 was present it equalled Modified less "
                 "978307200 seconds wherever that difference fitted in 32 bits, and held it "
                 "truncated or clamped to 32 bits where it did not; it was absent on most rows "
                 "where Modified was 0, and on the six images on every row where Modified was 0 "
                 "or not stored. Every value seen in fields 8, 9 and 10 on the 13 images fitted "
                 "in 32 bits, so a Field 8 or Field 10 date may come from a larger value cut to "
                 "32 bits. Modified, Field 8 and Field 10 are left empty when the value is "
                 "absent, below 1000 Unix seconds, or cannot be converted to a date, and Field 8 "
                 "and Field 10 also when the protobuf cannot be decoded (not exercised on the "
                 "corpus); the stored value remains in cloudkit_cache.db. On three of the 13 "
                 "images Modified held 9223372036; it is reported as the date it converts to, "
                 "2262-04-11, and its meaning is not established.",
        "paths": ('*/Library/Caches/Backup/cloudkit_cache.db*',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 7176 rows",
            "dexter_ios18": "iOS 18.3.2 | 11216 rows",
            "felix_ios17": "iOS 17.6.1 | 4537 rows",
            "fsfull002_ios17": "iOS 17.1 | 5658 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 11377 rows",
            "iphone12_ios18": "iOS 18.7 | 2970 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3166 rows",
            "otto_ios17": "iOS 17.5.1 | 10037 rows",
            "abe_ios16": "iOS 16.5 | 9037 rows",
            "hc_ios17_2": "iOS 17.2.1 | 6068 rows",
            "felix23_ios16": "iOS 16.5 | 4672 rows",
            "hickman_ios13": "iOS 13.3.1 | 6432 rows",
            "hickman_ios14": "iOS 14.3 | 9004 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 4444 rows",
        }
    }
}

import nska_deserialize as nd
from google.protobuf.message import DecodeError

from scripts import blackboxprotobuf
from scripts.ilapfuncs import (
    artifact_processor,
    get_sqlite_db_records, null_absent_columns,
    open_sqlite_db_readonly,
    convert_unix_ts_to_utc,
    convert_plist_date_to_utc,
    logfunc
)

from datetime import datetime as _dt, timedelta, timezone

_UNIX_EPOCH_UTC = _dt(1970, 1, 1, tzinfo=timezone.utc)
# Seconds between the Unix epoch and 2001-01-01 UTC.
_APPLE_EPOCH_OFFSET = 978307200
# Values below this many Unix seconds are left empty rather than shown as January 1970.
_NEAR_EPOCH_LIMIT = 1000
_FILE_TYPEDEF = {'8': {'type': 'int'}, '10': {'type': 'int'}}
_DECODE_ERRORS = (DecodeError, KeyError, ValueError, TypeError, IndexError)
# One row of the Files table; ManifestID is read from whichever table holds the row.
_FILE_ROW_SELECT = '''
    SELECT
        Manifests.snapshotID,
        Files.modified,
        Files.relativePath,
        Files.fileID,
        Files.domain,
        CASE
            WHEN Files.deleted = 0 THEN 'False'
            WHEN Files.deleted = 1 THEN 'True'
        END AS deleted,
        CASE
            WHEN Files.fileType = 0 THEN 'File'
            WHEN Files.fileType = 1 THEN 'Folder'
            ELSE Files.fileType
        END AS file_type,
        Files.size,
        Files.protectionClass,
        COALESCE(Manifests.manifestID, Files.manifestID) AS manifestID,
        Files.file
'''


def _unix_seconds_to_utc(seconds):
    """A UTC datetime for a Unix seconds value, or '' when absent, near the epoch or invalid.

    The unit is known to be seconds, so the value is added to the epoch here rather than
    passed to convert_unix_ts_to_utc, which reads large values as sub-second units.
    """
    if seconds is None:
        return ''
    try:
        seconds = int(seconds)
        if seconds < _NEAR_EPOCH_LIMIT:
            return ''
        return _UNIX_EPOCH_UTC + timedelta(seconds=seconds)
    except (ValueError, TypeError, OverflowError):
        return ''


def _file_field_times(blob):
    """Fields 8 and 10 of a Files.file protobuf as UTC datetimes; None when it cannot be decoded."""
    if not blob:
        return '', ''
    try:
        message, _ = blackboxprotobuf.decode_message(blob, _FILE_TYPEDEF)
    except _DECODE_ERRORS:
        return None
    times = []
    for field in ('8', '10'):
        value = message.get(field)
        times.append(_unix_seconds_to_utc(value + _APPLE_EPOCH_OFFSET)
                     if isinstance(value, int) else '')
    return tuple(times)

def _safe_plist_date(value):
    """Convert plist <date> objects to UTC; pass strings/None through unchanged."""
    return convert_plist_date_to_utc(value) if isinstance(value, _dt) else value


def format_size(size):
    """
    Formats a byte size into a human-readable string with appropriate units (B, KiB, MiB, etc.).
    """
    if size is None or size == 0:
        return "0 B"
    for unit in ['B', 'KiB', 'MiB', 'GiB', 'TiB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PiB"


@artifact_processor
def cloudkit_snapshots(context):
    """
    Extracts iCloud backup snapshot metadata from the cloudkit_cache.db database.
    """
    files_found = context.get_files_found()
    data_list = []
    source_path = ""

    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('cloudkit_cache.db'):
            continue

        source_path = context.get_relative_path(file_found)
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()

        cursor.execute('''
            SELECT 
                snapshotID, 
                committed, 
                created, 
                snapshot 
            FROM Snapshots
        ''')
        snapshots = cursor.fetchall()

        for snapshot in snapshots:
            snapshot_id = snapshot[0]
            committed = snapshot[1]
            created_ts = convert_unix_ts_to_utc(snapshot[2])

            deserialized_plist = nd.deserialize_plist_from_string(snapshot[3])

            mod_date = _safe_plist_date(deserialized_plist.get('SnapshotModificationDate'))
            device_uuid = deserialized_plist.get('DeviceUUID')
            product_version = deserialized_plist.get('ProductVersion')
            backup_type = deserialized_plist.get('BackupType')
            device_name = deserialized_plist.get('DeviceName')
            backup_reason = deserialized_plist.get('BackupReason')
            snapshot_created = _safe_plist_date(deserialized_plist.get('SnapshotCreated'))
            is_allowed_cellular = deserialized_plist.get('IsBackupAllowedOnCellular')

            # Count the linked Files rows, folders included, and total their size
            cursor.execute('''
                SELECT count(*), sum(Files.size)
                FROM Files
                JOIN Manifests ON Files.manifestID = Manifests.manifestID
                WHERE Manifests.snapshotID = ?
            ''', (snapshot_id,))
            stats = cursor.fetchone()
            file_rows = stats[0] if stats else 0
            total_size = stats[1] if stats else 0
            formatted_size = format_size(total_size)

            data_list.append((
                created_ts,
                mod_date,
                snapshot_created,
                snapshot_id,
                committed,
                device_uuid,
                device_name,
                product_version,
                backup_type,
                backup_reason,
                is_allowed_cellular,
                file_rows,
                formatted_size
            ))

        db.close()

    data_headers = (
        ('Created Timestamp', 'datetime'),
        ('Snapshot Modification Timestamp', 'datetime'),
        ('Snapshot Created Timestamp', 'datetime'),
        'Snapshot ID',
        'Committed',
        'Device UUID',
        'Device Name',
        'Product Version',
        'Backup Type',
        'Backup Reason',
        'Is Backup Allowed On Cellular',
        'File Rows',
        'Total File Size'
    )

    return data_headers, data_list, source_path


@artifact_processor
def cloudkit_files(context):
    """
    Extracts file listings associated with iCloud backup snapshots from the cloudkit_cache.db database.
    """
    files_found = context.get_files_found()
    data_headers = (
        ('Modified', 'datetime'),
        ('Field 8', 'datetime'),
        ('Field 10', 'datetime'),
        'Snapshot ID',
        'Relative Path',
        'File ID',
        'File Domain',
        'Deleted',
        'File Type',
        'Size',
        'Protection Class',
        'ManifestID'
    )
    source_files = [
        str(file_found)
        for file_found in files_found
        if str(file_found).endswith('cloudkit_cache.db')
    ]
    if not source_files:
        return data_headers, [], ''

    source_path = '\n'.join(context.get_relative_path(file_found) for file_found in source_files)

    results = context.create_artifact_result(
        headers=data_headers,
        source_path=source_path,
    )

    for file_found in source_files:

        # The second half adds the Files rows whose manifest is not in Manifests.
        query = f'''
            {_FILE_ROW_SELECT}
            FROM Manifests
            LEFT JOIN Files ON Files.manifestID = Manifests.manifestID
            UNION ALL
            {_FILE_ROW_SELECT}
            FROM Files
            LEFT JOIN Manifests ON Manifests.manifestID = Files.manifestID
            WHERE Manifests.manifestID IS NULL
        '''

        db_records = get_sqlite_db_records(file_found, null_absent_columns(file_found, query))
        undecoded = 0
        without_manifest = 0
        for record in db_records:
            field_times = _file_field_times(record[10])
            if field_times is None:
                undecoded += 1
                field_times = ('', '')

            if record[0] is None:
                without_manifest += 1

            results.add_row((
                _unix_seconds_to_utc(record[1]),  # Modified
                field_times[0],  # Field 8
                field_times[1],  # Field 10
                record[0],    # Snapshot ID
                record[2],    # Relative Path
                record[3],    # File ID
                record[4],    # File Domain
                record[5],    # Deleted
                record[6],    # File Type
                record[7],    # Size
                record[8],    # Protection Class
                record[9]     # ManifestID
            ))
        if without_manifest:
            logfunc(f'iCloud Backup Files: {without_manifest} rows in '
                    f'{context.get_relative_path(file_found)} have no Snapshot ID')
        if undecoded:
            logfunc(f'iCloud Backup Files: {undecoded} file protobufs in '
                    f'{context.get_relative_path(file_found)} could not be decoded; '
                    'Field 8 and Field 10 left empty for those rows')

    return results
