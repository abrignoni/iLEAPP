__artifacts_v2__ = {
    "mobilebackupplist": {
        "name": "Mobile Backup Plist Settings com-apple-MobileBackup-plist",
        "description": ("Selected keys from the BackupStateInfo, RestoreInfo, DeviceTransferInfo and FSEventState"
                 " sections of com.apple.MobileBackup.plist. On the sample images the file was in the "
                 "Library/Preferences folder of the mobile or the root user."),
        "author": "Other Unknown contributors and Scott Koenig, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2024-06-11",
        "last_update_date": "2026-12-24",
        "requirements": "Acquisition that contains com.apple.MobileBackup.plist",
        "category": "Device Information",
        "notes": "Only a fixed list of keys from the four sections is read, matched by exact spelling. "
                 "The Key column names the stored key; Section identifies its selected parent block. A "
                 "date held directly in a section is written as UTC text to the whole second, and a "
                 "binary value as hexadecimal. Dictionary and list values are written as JSON text, "
                 "where dates keep their fraction of a second. BackupStateInfo can also hold state, "
                 "progress, isBackground, estimatedTimeRemaining, backupAttemptCount and error, which "
                 "are not reported; read them in the source plist. Only the first matching plist in the "
                 "extraction is read. What each section records is not sourced here.",
        "paths": ('*/Library/Preferences/com.apple.MobileBackup.plist',
                  '*/Preferences/com.apple.MobileBackup.plist'),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "device-floppy",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | 6 rows",
            "felix_ios17": "iOS 17.6.1 | 10 rows",
            "fsfull002_ios17": "iOS 17.1 | 10 rows",
            "hc_ios18_7": "iOS 18.7.8 | 6 rows",
            "iphone11_ios17": "iOS 17.3 | 6 rows",
            "iphone12_ios18": "iOS 18.7 | 6 rows",
            "iphone14plus_ios18": "iOS 18.0 | 6 rows",
            "otto_ios17": "iOS 17.5.1 | 23 rows",
            "abe_ios16": "iOS 16.5 | 10 rows",
            "felix23_ios16": "iOS 16.5 | 6 rows",
            "hickman_ios13": "iOS 13.3.1 | 3 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 3 rows",
            "magnet_ios16": "iOS 16.1.1 | 6 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 6 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 6 rows",
            "falken_ios26": "iOS 26.2.1 | 6 rows",
            "hc_ios17_2": "iOS 17.2.1 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 23 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 3 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 6 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 3 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 6 rows",
        }
    }
}

import json
import plistlib
from datetime import datetime

from scripts.ilapfuncs import artifact_processor

# Two sample images (otto_ios17, hc_ios26) have DeviceTransferInfo. Both store PreflightDuration and
# PreflightStartDate, and neither stores the PreFlight form.
_SECTIONS = {
    'BackupStateInfo': ('isCloud', 'date', 'errors'),
    'RestoreInfo': ('BackupBuildVersion', 'DeviceBuildVersion', 'WasCloudRestore', 'RestoreDate'),
    'DeviceTransferInfo': ('BytesTransferred', 'RestoreDuration', 'FileTransferDuration',
                           'PreFlightDuration', 'PreflightDuration',
                           'SourceDeviceProtocolVersion', 'BuildVersion',
                           'FileTransferStartDate', 'ConnectionType', 'RestoreStartDate',
                           'SourceDeviceBuildVersion', 'FilesTransferred', 'PreFlightStartDate',
                           'PreflightStartDate', 'SourceDeviceUDID'),
    'FSEventState': ('eventId', 'eventDatabaseUUID', 'eventDatabaseUUIDForVolumeUUID', 'dateCreated'),
}


@artifact_processor
def mobilebackupplist(context):
    data_headers = ('Key', 'Value', 'Section')
    data_list = []

    source_path = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('com.apple.MobileBackup.plist'):
            source_path = file_found
            break
    if not source_path:
        return data_headers, data_list, ''

    with open(source_path, 'rb') as fp:
        pl = plistlib.load(fp)

    for section, keys in _SECTIONS.items():
        block = pl.get(section)
        if isinstance(block, dict):
            for key in keys:
                if key in block:
                    value = block[key]
                    if isinstance(value, datetime):
                        # plist <date> values are UTC; store as a UTC string (the generic
                        # 'Value' column is not datetime-typed, so a datetime would not
                        # be JSON-serializable for LAVA).
                        value = value.strftime('%Y-%m-%d %H:%M:%S')
                    elif isinstance(value, bytes):
                        value = value.hex()
                    elif isinstance(value, (dict, list)):
                        # default=str handles nested datetimes/bytes that LAVA's json.dumps cannot.
                        value = json.dumps(value, default=str)
                    data_list.append((key, value, section))

    return data_headers, data_list, context.get_relative_path(source_path)
