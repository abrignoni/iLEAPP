__artifacts_v2__ = {
    "get_biomeSiriUI": {
        "name": "Biome - Siri UI",
        "description": ("Lists the records of the Siri.UI biome stream (SiriUI on the tested iOS 15 and 16 "
                 "images), one row per written or deleted SEGB record. On the tested images written "
                 "records come in pairs that share a UUID: one with state 1 and no dismissal reason, then "
                 "one with state 0 and a dismissal reason (e.g. HardwareButton), consistent with the Siri "
                 "interface appearing and being dismissed."),
        "author": "@abrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-07-26",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": ("A row is one SEGB record, not one Siri session. The stream is Siri.UI, or SiriUI, which "
                 "BiomeLibrary.framework on macOS 27.2.1 (26B131) lists as its legacy name; the rows of "
                 "hickman_ios15, abe_ios16 and felix23_ios16 come from SiriUI. Field names are those of "
                 "the BMSiriUI class in that framework; no iOS copy of the class was read. SEGB Timestamp "
                 "is the time the SEGB file stores with the record, in seconds since 2001-01-01, shown as "
                 "UTC. Absolute Timestamp is the record's absoluteTimestamp field, which the class exposes"
                 " as a date, read here as seconds since 2001-01-01 UTC. Which moment of the Siri "
                 "interaction either time marks is not established. Rows with SEGB State Deleted are "
                 "records in the state the SEGB reader (ccl_segb) names Deleted, stored value 3. They show"
                 " only SEGB Timestamp, SEGB State, Filename and Offset; every byte of their data on the "
                 "tested images is zero, and why a record was marked is not established. dexter_ios18 and "
                 "felix_ios17 gave only Deleted rows. A record in another state gives no row. A written "
                 "record that cannot be decoded gives no row and is logged. Files in the stream's "
                 "tombstone folder are not read; the written records they hold on the tested images do not"
                 " decode as this stream's records. The counts that follow are of the 156 written records "
                 "on ten images: abe_ios16 (70), falken_ios26 (38), cookbook_ios1751 (14), "
                 "wilkerson_iphone16_ios26 (10), hill_iphone15pro_ios26 (6), otto_ios17 (6), felix23_ios16"
                 " (4), iphone11_ios17 (4), hc_ios26 (2) and hickman_ios15 (2). They form 78 pairs that "
                 "share a UUID. In each pair the earlier record has State (raw) 1, a View Mode and no "
                 "Dismissal Reason, and the later one has State (raw) 0, a Dismissal Reason and no View "
                 "Mode. The framework names the State (raw) field starting, a boolean; the Interface State"
                 " labels Presented and Dismissed follow the pattern above. There are nine distinct "
                 "dismissal reasons, among them HardwareButton, Timeout and TapOutsideOfContent. Turn ID "
                 "is set on 55 records, all on the four iOS 26 images. SEGB Timestamp is later than "
                 "Absolute Timestamp on every record, by 0.004 to 1.74 seconds. That the time between the "
                 "two records of a pair equals the time the interface was shown was not tested. The "
                 "sessionID field is on none of the 156 records and carplayPPID is on six, all on "
                 "wilkerson_iphone16_ios26; neither is reported. On jess_ios15 the SiriUI folder is "
                 "present and holds no stream file."),
        "paths": ('*/streams/*/Siri.UI/local/*', '*/streams/*/SiriUI/local/*'),
        "output_types": "standard",
        "artifact_icon": "mic",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 294 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 22 rows",
            "dexter_ios18": "iOS 18.3.2 | 11 rows",
            "falken_ios26": "iOS 26.2.1 | 50 rows",
            "felix23_ios16": "iOS 16.5 | 18 rows",
            "felix_ios17": "iOS 17.6.1 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 30 rows",
            "iphone11_ios17": "iOS 17.3 | 30 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 111 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 54 rows",
        },
    }
}


import os
import struct
from datetime import datetime, timedelta, timezone

from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, logfunc

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError,
                  IndexError)

SESSION_STATE = {0: 'Dismissed', 1: 'Presented'}

# Pin the string fields so a short string is never decoded as a nested message.
TYPESS = {
    '1': {'type': 'str', 'name': ''},
    '2': {'type': 'str', 'name': ''},
    '3': {'type': 'str', 'name': ''},
    '4': {'type': 'str', 'name': ''},
    '6': {'type': 'double', 'name': ''},
    '7': {'type': 'str', 'name': ''},
    '8': {'type': 'str', 'name': ''},
}


def _to_str(value):
    """Absent submessages decode as an empty dict, which is not a value."""
    if isinstance(value, bytes):
        try:
            return value.decode('utf-8')
        except UnicodeDecodeError:
            return value.decode('latin-1', 'replace')
    if value is None or isinstance(value, (dict, list)):
        return ''
    return str(value)


_COCOA_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)


def _cocoa_date(value):
    """absoluteTimestamp (field 6): an NSDate stored as seconds since 2001-01-01 UTC."""
    if not isinstance(value, float) or value == 0:
        return None
    try:
        return _COCOA_EPOCH + timedelta(seconds=value)
    except (OverflowError, ValueError):
        return None


@artifact_processor
def get_biomeSiriUI(context):

    data_list = []
    source_dirs = set()
    for file_found in sorted(context.get_files_found()):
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
            ts = record.timestamp1.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, TYPESS)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Siri UI: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue

                raw_state = protostuff.get('5', '')

                data_list.append((ts, _cocoa_date(protostuff.get('6')), record.state.name,
                                  SESSION_STATE.get(raw_state, ''), raw_state,
                                  _to_str(protostuff.get('4')),
                                  _to_str(protostuff.get('2')),
                                  _to_str(protostuff.get('7')),
                                  _to_str(protostuff.get('3')),
                                  filename, record.data_start_offset))

            elif record.state == EntryState.Deleted:
                data_list.append((ts, None, record.state.name, None, None, None, None, None,
                                  None, filename, record.data_start_offset))

    data_headers = (('SEGB Timestamp', 'datetime'), ('Absolute Timestamp', 'datetime'),
                    'SEGB State', 'Interface State',
                    'State (raw)', 'Dismissal Reason', 'UUID', 'Turn ID',
                    'View Mode', 'Filename', 'Offset')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))
