__artifacts_v2__ = {
    "get_biomeBacklight": {
        "name": "Biome - Backlight",
        "description": ("Records of the Biome Device.Display.Backlight stream, or of the public Backlight stream,"
                 " with the time and the backlight level where the record still holds them"),
        "author": "@JohnHyla, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2024-10-17",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Biome",
        "notes": "Counts here come from 22 images (iOS 15 to 26): 22,503 rows whose SEGB State is"
                 " Written and 36,945 whose state is Deleted. Deleted rows are listed with a "
                 "blank Timestamp and Backlight Level: their record data was all zeros on these "
                 "images, and what caused the Deleted state is not established. SEGB Timestamp is"
                 " the time in the file's entry for the record. Timestamp is field 1 of the "
                 "record, seconds since 2001-01-01 UTC. The SEGB time was never the earlier one "
                 "and was within 2 seconds of it on all but 6 Written rows; on 3 of those, on "
                 "dexter_ios18, it was more than a day later. Backlight Level is the integer in "
                 "field 2, as stored: 0 on 11,380 rows and 1 on 11,123. In BiomeLibrary.framework"
                 " on macOS 27.2.1 (26B131) the BMDeviceBacklight class names the two fields "
                 "absoluteTimestamp and backlightLevel and gives the level's values no names; no "
                 "iOS copy was read. Files in the stream's tombstone folder hold a different "
                 "message and are not read.",
        "paths": (
            '*/Biome/streams/public/Backlight/local/*',
            '*/streams/*/Device.Display.Backlight/local/*',
        ),
        "output_types": "standard",
        "artifact_icon": "sun",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 14254 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 834 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 1092 rows",
            "dexter_ios18": "iOS 18.3.2 | 3339 rows",
            "falken_ios26": "iOS 26.2.1 | 1433 rows",
            "felix23_ios16": "iOS 16.5 | 3738 rows",
            "felix_ios17": "iOS 17.6.1 | 688 rows",
            "fsfull002_ios17": "iOS 17.1 | 1029 rows",
            "hc_ios17_2": "iOS 17.2.1 | 2186 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3455 rows",
            "hc_ios26": "iOS 26.5.2 | 285 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 1158 rows",
            "hickman_ios15": "iOS 15.3.1 | 1524 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 4136 rows",
            "iphone11_ios17": "iOS 17.3 | 8107 rows",
            "iphone12_ios18": "iOS 18.7 | 1407 rows",
            "iphone14plus_ios18": "iOS 18.0 | 287 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1268 rows",
            "jess_ios15": "iOS 15.0.2 | 607 rows",
            "magnet_ios16": "iOS 16.1.1 | 659 rows",
            "otto_ios17": "iOS 17.5.1 | 4019 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 3943 rows",
        }
    }
}


import os
import struct
from datetime import timezone
from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, webkit_timestampsconv, logfunc

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError,
                  IndexError)


@artifact_processor
def get_biomeBacklight(context):

    typess = {'1': {'type': 'double', 'name': ''}, '2': {'type': 'int', 'name': ''}}

    data_list = []
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('.'):
            continue
        if os.path.isfile(file_found):
            if 'tombstone' in context.get_relative_path(file_found):
                continue
        else:
            continue

        source_dirs.add(os.path.dirname(file_found))
        for record in read_segb_file(file_found):
            ts = record.timestamp1
            ts = ts.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, typess)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Biome Backlight: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue

                # an NSDate sentinel converts to ''; kept as None, as in the Deleted rows
                timestart = (webkit_timestampsconv(protostuff['1']) or None)
                backlight_level = protostuff['2']

                data_list.append((ts, timestart, record.state.name, backlight_level, filename, record.data_start_offset))
            elif record.state == EntryState.Deleted:
                data_list.append((ts, None, record.state.name, None, filename, record.data_start_offset))

    data_headers = (('SEGB Timestamp', 'datetime'), ('Timestamp', 'datetime'), 'SEGB State', 'Backlight Level', 'Filename',
                    'Offset')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))
