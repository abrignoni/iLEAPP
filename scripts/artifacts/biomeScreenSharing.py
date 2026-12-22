__artifacts_v2__ = {
    "biomeScreenSharing": {
        "name": "Biome - Screen Sharing",
        "description": "Records of the Screen.Sharing biome stream: an Is Start value and the "
                       "sharing type.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "One row per written record that decodes. A record that does not decode is "
                 "named in the run log and not listed. No image in sample_data gave a record: on "
                 "20 of the 21 the stream folder exists and holds no file, and iphone12_ios18 "
                 "has no stream folder. SEGB Timestamp is the time the SEGB file stores with the "
                 "record. Version 1 files store two times per record and this is the first. What "
                 "the time marks is not established. Field and type names are those of the "
                 "BMScreenSharing class as admin/data/biome_framework_reference.json lists it "
                 "for macOS 27.2.1 (26B131). It gives ScreenSharing as the older name of the "
                 "stream; no iOS copy of the class was read. Is Start is field 1 (isStart) and "
                 "Type is field 2 (type: 0 Unknown, 1 Unspecified, 2 AirPlayMirroring), each "
                 "with the stored number. The reference gives no values for field 1: True for 1 "
                 "and False for 0 are this module's reading of the field name. A number the "
                 "reference does not name is shown as Unknown value with the number, which is "
                 "different from type 0, named Unknown. A field absent from the record is blank. "
                 "An iOS version could number the types differently. What the system counts as "
                 "screen sharing is not established, and a row does not say who or what the "
                 "screen was shared with. CRC Passed says whether the record's data matched the "
                 "checksum the SEGB file stores for it. A record that fails the check but still "
                 "decodes is listed and shows False: its data may have been overwritten, so its "
                 "values may not be what was written. Entries whose state is not Written are "
                 "counted in the run log and not listed. The tombstone folder is not read. "
                 "Offset is the reader's record offset: the start of the data in SEGB version 1 "
                 "files and of the 8-byte entry header in version 2 files.",
        "paths": ('*/streams/*/Screen.Sharing/local/*', '*/streams/*/ScreenSharing/local/*'),
        "output_types": "standard",
        "artifact_icon": "device-tv",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    }
}


import os
import struct
from datetime import timezone

from google.protobuf.message import DecodeError
from scripts import blackboxprotobuf
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, logfunc

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError, IndexError)
_TYPEDEF = {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}
# type names of BMScreenSharing for macOS 27.2.1 (26B131), admin/data/biome_framework_reference.json.
_TYPE = {0: 'Unknown', 1: 'Unspecified', 2: 'AirPlayMirroring'}
_IS_START = {0: 'False', 1: 'True'}


def _named(names, value):
    '''The name with the stored number, or '' when the field is absent.'''
    if value is None:
        return ''
    return f'{names.get(value, "Unknown value")} ({value})'


def _row(record, filename):
    try:
        message, _ = blackboxprotobuf.decode_message(record.data, _TYPEDEF)
        # A field stored twice decodes to a list, which has no name: TypeError, logged like the rest.
        is_start, sharing_type = _named(_IS_START, message.get('1')), _named(_TYPE, message.get('2'))
    except _DECODE_ERRORS as error:
        logfunc(f'Screen Sharing: could not decode record at offset {record.data_start_offset} '
                f'in {filename}: {error}')
        return None
    return (record.timestamp1.replace(tzinfo=timezone.utc), is_start, sharing_type,
            str(record.crc_passed), filename, record.data_start_offset)


@artifact_processor
def biomeScreenSharing(context):
    data_list, source_dirs = [], set()
    not_written = 0
    for found in sorted(str(found) for found in context.get_files_found()):
        filename = os.path.basename(found)
        if (filename.startswith('.') or not os.path.isfile(found)
                or 'tombstone' in context.get_relative_path(found)):
            continue
        source_dirs.add(os.path.dirname(found))
        try:
            for record in read_segb_file(found):
                if record.state != EntryState.Written:
                    not_written += 1
                    continue
                row = _row(record, filename)
                if row:
                    data_list.append(row)
        except (OSError, ValueError, OverflowError, struct.error) as error:
            logfunc(f'Screen Sharing: could not finish reading {filename}: {error}')
    if not_written:
        logfunc(f'Screen Sharing: {not_written} record(s) in a state other than Written are not listed')
    data_headers = (('SEGB Timestamp', 'datetime'), 'Is Start', 'Type', 'CRC Passed', 'Filename', 'Offset')
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
