__artifacts_v2__ = {
    "get_biomeDeviceTLS": {
        "name": "Biome - Device TLS",
        "description": "Records from the Device.Networking.TLS Biome stream. Written records give the host name and "
                       "the stored TLS version value with the SEGB record time; deleted records give the time only",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Biome",
        "notes": (
            "Read from the Device.Networking.TLS Biome stream, SEGB files under "
            "streams/restricted/Device.Networking.TLS/local. Field names are those of the BMDeviceTLS class in "
            "BiomeLibrary.framework, read on macOS 27.2.1 (26B131); no iOS copy of the class was read. Hostname is field "
            "1 (hostname) and TLS Version (as stored) is field 2 (tlsVersion). TLS Version held 5 on 101 and 4 on 11 "
            "written rows of hill_iphone15pro_ios26; which TLS version each code stands for is not established. What "
            "causes a record to be written is not established, so a row shows that the host name was stored at that time, "
            "not that a connection completed. SEGB Timestamp is the record time the SEGB reader gives. "
            "hill_iphone15pro_ios26 held 49 distinct host names. Deleted rows are SEGB records the reader marks deleted. "
            "The module does not decode deleted records, so those rows carry only SEGB Timestamp, SEGB State, Filename "
            "and Offset. On the two images that held the stream, every deleted record held only zero bytes. Deleted is a "
            "reader state, not proof of a user deletion. Files under a tombstone folder and dot files are skipped. On "
            "wilkerson_iphone16_ios26 all 851 records were deleted: SEGB State held Deleted on all 851 rows, and Hostname "
            "and TLS Version (as stored) had no value on any of them. Filename held one value on every row of each of the "
            "two images, because each held one stream file. "
            "A file the SEGB reader cannot finish is logged with its name, the rows read from it before the failure are "
            "kept, and the other files are still read."
        ),
        "paths": ('*/streams/*/Device.Networking.TLS/local/*',),
        "output_types": "standard",
        "artifact_icon": "lock",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1029 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 851 rows",
        },
    },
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
_READ_ERRORS = (struct.error, ValueError, IndexError, EOFError, OSError)

# BMDeviceTLS in BiomeLibrary.framework (macOS 27.2.1, 26B131): field 1 hostname, field 2 tlsVersion.
TYPEDEF = {
    '1': {'type': 'bytes', 'name': ''},
    '2': {'type': 'int', 'name': ''},
}


def _text(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return '' if value is None else str(value)


@artifact_processor
def get_biomeDeviceTLS(context):
    data_list = []
    source_dirs = set()
    for file_found in sorted(context.get_files_found()):
        file_found = str(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('.') or not os.path.isfile(file_found):
            continue
        if 'tombstone' in context.get_relative_path(file_found):
            continue
        source_dirs.add(os.path.dirname(file_found))
        try:
            for record in read_segb_file(file_found):
                ts = record.timestamp1.replace(tzinfo=timezone.utc)
                if record.state == EntryState.Written:
                    try:
                        fields, _ = blackboxprotobuf.decode_message(record.data, TYPEDEF)
                    except _DECODE_ERRORS as ex:
                        logfunc(f'Device TLS: could not decode record at offset {record.data_start_offset} '
                                f'in {filename}: {ex}')
                        continue
                    data_list.append((ts, record.state.name, _text(fields.get('1')), fields.get('2'), filename,
                                      record.data_start_offset))
                elif record.state == EntryState.Deleted:
                    data_list.append((ts, record.state.name, None, None, filename, record.data_start_offset))
        except _READ_ERRORS as ex:
            logfunc(f'Device TLS: stopped reading {filename} after a read error; rows read before it are '
                    f'kept: {ex}')

    data_headers = (('SEGB Timestamp', 'datetime'), 'SEGB State', 'Hostname', ('TLS Version (as stored)', 'number'),
                    'Filename', ('Offset', 'number'))
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
