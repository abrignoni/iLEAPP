__artifacts_v2__ = {
    "get_biomeDKMicroLocationVisit": {
        "name": "Biome - Micro Location Visit DKEvent",
        "description": "Records from the _DKEvent.Inferred.MicroLocationVisit Biome stream: the micro-location "
                       "identifier recorded at each time, its probability, whether it was marked stable, and the "
                       "stored Wi-Fi, BLE and UWB device counts",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Biome",
        "notes": (
            "Read from the _DKEvent.Inferred.MicroLocationVisit Biome stream, SEGB files under "
            "streams/restricted/_DKEvent.Inferred.MicroLocationVisit/local. Each written record is a _DKPREvent, decoded "
            "as biomeDKEventStreams.py decodes that wrapper. Micro-Location Identifier is the event value (field 4.3) and "
            "Start Timestamp is field 2, a Cocoa time; field 3, the end time, equalled it on every written row and is not "
            "reported. The metadata keys were named by converting records from this stream with CoreDuet's _DKEvent "
            "fromPBCodable: on macOS 27.2.1 (26B131); no iOS copy of CoreDuet was read. Index 3001 is "
            "_DKMicroLocationMetadataKey-probabilityVector, 3004 _DKMicroLocationMetadataKey-microLocationIsStable and "
            "3000 _DKMicroLocationMetadataKey-domain, and the named entry _DKMicroLocationNumberOfDevices holds "
            "numberOfWifiDevices, numberOfBleDevices and numberOfUwbDevices, reported as Wi-Fi Devices, BLE Devices and "
            "UWB Devices. Probability Vector lists each identifier in the stored vector with its probability, one per "
            "line; Probability is the vector's value for the row's identifier and was present on every written row. What "
            "a micro-location is and what makes one stable are not established. The identifiers are UUID-shaped and this "
            "artifact does not resolve them to a place; a row shows only that the device recorded that identifier at that "
            "time. The all-zero identifier 00000000-0000-0000-0000-000000000000 was the value on 250 written rows across "
            "the corpora, and its meaning is not established. Is Stable held 1 on every written row of abe_ios16, "
            "dexter_ios18 and iphone11_ios17, and 0 on every written row of hc_ios26, iphone14plus_ios18, "
            "iphone14plus_ios18_mvs2025, otto_ios17 and wilkerson_iphone16_ios26. BLE Devices and UWB Devices held 0 on "
            "every written row except on iphone11_ios17 (up to 9 and 1). Wi-Fi Devices ranged from 0 to 54, and was 0 on "
            "the one written row of hc_ios26. On wilkerson_iphone16_ios26 Is Stable, Wi-Fi Devices, BLE Devices and UWB "
            "Devices held 0 on all 750 written rows and were blank on all 552 deleted rows. Device UTC Offset is field "
            "10, stored in seconds; CoreDuet reads it as the event's time zone offset from GMT. Not reported: the domain "
            "(com.apple.magicalmoments on every written row). Deleted rows are SEGB records the reader marks deleted. The "
            "module does not decode deleted records, so those rows carry only SEGB Timestamp, SEGB State, Filename and "
            "Offset. On the corpora every deleted record held only zero bytes. Deleted is a reader state, not proof of a "
            "user deletion. Files under a tombstone folder and dot files are skipped. hc_ios18_7 held only deleted "
            "records. "
            "A file the SEGB reader cannot finish is logged with its name, the rows read from it before the failure are "
            "kept, and the other files are still read."
        ),
        "paths": ('*/streams/*/_DKEvent.Inferred.MicroLocationVisit/local/*',),
        "output_types": "standard",
        "multiline_columns": ('Probability Vector',),
        "artifact_icon": "home-signal",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 917 rows",
            "dexter_ios18": "iOS 18.3.2 | 1527 rows",
            "hc_ios18_7": "iOS 18.7.8 | 142 rows",
            "hc_ios26": "iOS 26.5.2 | 1 rows",
            "iphone11_ios17": "iOS 17.3 | 881 rows",
            "iphone14plus_ios18": "iOS 18.0 | 11 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 34 rows",
            "otto_ios17": "iOS 17.5.1 | 509 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1302 rows",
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
from scripts.ilapfuncs import artifact_processor, get_plist_content, logfunc, webkit_timestampsconv

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError, IndexError)
_READ_ERRORS = (struct.error, ValueError, IndexError, EOFError, OSError)

# The _DKPREvent wrapper, as read by biomeDKEventStreams.py, with the archived value (7.N.2.6) added.
TYPEDEF = {
    '1': {'type': 'message', 'name': '', 'message_typedef': {
        '1': {'type': 'str', 'name': ''},
        '2': {'type': 'message', 'name': '', 'message_typedef': {
            '1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}}}},
    '2': {'type': 'double', 'name': ''},
    '3': {'type': 'double', 'name': ''},
    '4': {'type': 'message', 'name': '', 'message_typedef': {
        '3': {'type': 'bytes', 'name': ''}, '4': {'type': 'int', 'name': ''}}},
    '5': {'type': 'bytes', 'name': ''},
    '7': {'type': 'message', 'name': '', 'message_typedef': {
        '1': {'type': 'bytes', 'name': ''},
        '2': {'type': 'message', 'name': '', 'message_typedef': {
            '3': {'type': 'bytes', 'name': ''}, '4': {'type': 'int', 'name': ''},
            '6': {'type': 'bytes', 'name': ''}}},
        '3': {'type': 'int', 'name': ''}}},
    '10': {'type': 'int', 'name': ''},
}

# Metadata index to key, read from CoreDuet.framework on macOS 27.2.1 (26B131) by converting records
# from this stream with _DKEvent fromPBCodable: and reading the resulting metadata keys.
PROBABILITY_VECTOR, IS_STABLE = 3001, 3004
NUMBER_OF_DEVICES = '_DKMicroLocationNumberOfDevices'


def _text(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return '' if value is None else str(value)


def _cocoa(value):
    if not isinstance(value, (int, float)) or not value:
        return None
    try:
        converted = webkit_timestampsconv(value)
    except (OverflowError, OSError, ValueError):
        return None
    return converted if converted != '' else None


def _utc_offset(value):
    if not isinstance(value, int):
        return ''
    sign = '-' if value < 0 else '+'
    hours, remainder = divmod(abs(value), 3600)
    return f'UTC{sign}{hours:02d}:{remainder // 60:02d}'


def _metadata(fields):
    entries = fields.get('7', [])
    if isinstance(entries, dict):
        entries = [entries]
    found = {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get('2'), dict):
            continue
        key = _text(entry.get('1', b'')) or entry.get('3')
        payload = entry['2']
        if '6' in payload:
            found[key] = get_plist_content(payload['6'])
        elif '3' in payload:
            found[key] = _text(payload['3'])
        elif '4' in payload:
            found[key] = payload['4']
    return found


@artifact_processor
def get_biomeDKMicroLocationVisit(context):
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
                if record.state == EntryState.Deleted:
                    data_list.append((ts, None, record.state.name) + (None,) * 8
                                     + (filename, record.data_start_offset))
                    continue
                if record.state != EntryState.Written:
                    continue
                try:
                    fields, _ = blackboxprotobuf.decode_message(record.data, TYPEDEF)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Micro Location Visit DKEvent: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue
                value = fields.get('4') if isinstance(fields.get('4'), dict) else {}
                identifier = _text(value.get('3'))
                meta = _metadata(fields)
                vector = meta.get(PROBABILITY_VECTOR)
                vector = vector if isinstance(vector, dict) else {}
                devices = meta.get(NUMBER_OF_DEVICES)
                devices = devices if isinstance(devices, dict) else {}
                start = _cocoa(fields.get('2'))
                if start is None and fields.get('2'):
                    logfunc(f'Micro Location Visit DKEvent: start time {fields.get("2")!r} at offset '
                            f'{record.data_start_offset} in {filename} could not be converted')
                data_list.append((
                    ts, start, record.state.name, identifier,
                    vector.get(identifier), '\n'.join(f'{k}: {v}' for k, v in vector.items()),
                    meta.get(IS_STABLE), devices.get('numberOfWifiDevices'),
                    devices.get('numberOfBleDevices'), devices.get('numberOfUwbDevices'),
                    _utc_offset(fields.get('10')), filename, record.data_start_offset))
        except _READ_ERRORS as ex:
            logfunc(f'Micro Location Visit DKEvent: stopped reading {filename} after a read error; rows read before it are '
                    f'kept: {ex}')

    data_headers = (
        ('SEGB Timestamp', 'datetime'), ('Start Timestamp', 'datetime'),
        'SEGB State', 'Micro-Location Identifier', ('Probability', 'number'), 'Probability Vector',
        ('Is Stable', 'number'), ('Wi-Fi Devices', 'number'), ('BLE Devices', 'number'),
        ('UWB Devices', 'number'), 'Device UTC Offset', 'Filename', ('Offset', 'number'))
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
