"""Biome _DKEvent.* streams that share the DuetKnowledge event wrapper schema.

Every record carries: the event stream name (field 1.1), a start and end
timestamp (fields 2 and 3, Cocoa epoch doubles), the event value (field 4.4),
an event GUID (field 5) and the device UTC offset in seconds (field 10).
Field 7 holds optional metadata entries, each pairing a numeric key with a
string or integer value (for example the audio route name, or the alarm
identifier).
"""
__artifacts_v2__ = {
    "get_biomeDKAudioInputRoute": {
        "name": "Biome - Audio Input Route DKEvent",
        "description": "Parses audio input route events from the "
                       "_DKEvent.Audio.InputRoute biome stream. Metadata entries are "
                       "listed in the Metadata column as key=value.",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Biome",
        "notes": ("Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed; none occurred on the "
                 "tested images). The key is the entry's key string (field 7.N.1) or, when that is "
                 "empty, the CoreDuet key name for its integer index (7.N.3), or the index itself "
                 "where no name is known. Value (string) is the value field's string (4.3) and "
                 "Value (raw) its integer (4.4); on the tested images only the Siri UI records stored a "
                 "string value. Stream Name is field 1.1. The layout and key names "
                 "follow the _DKPREvent and _DKPRMetadataEntry classes of CoreDuet.framework read "
                 "on macOS 27.2.1 (26B131); no iOS copy of the classes was read."),
        "paths": ('*/streams/*/_DKEvent.Audio.InputRoute/local/*',),
        "output_types": "standard",
        "artifact_icon": "mic",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 260 rows",
            "iphone11_ios17": "iOS 17.3 | 360 rows",
        },
    },
    "get_biomeDKAudioOutputRoute": {
        "name": "Biome - Audio Output Route DKEvent",
        "description": "Parses audio output route events from the "
                       "_DKEvent.Audio.OutputRoute biome stream. "
                       "Metadata entries are listed in the Metadata column as key=value.",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Biome",
        "notes": ("Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed; none occurred on the "
                 "tested images). The key is the entry's key string (field 7.N.1) or, when that is "
                 "empty, the CoreDuet key name for its integer index (7.N.3), or the index itself "
                 "where no name is known. Value (string) is the value field's string (4.3) and "
                 "Value (raw) its integer (4.4); on the tested images only the Siri UI records stored a "
                 "string value. Stream Name is field 1.1. The layout and key names "
                 "follow the _DKPREvent and _DKPRMetadataEntry classes of CoreDuet.framework read "
                 "on macOS 27.2.1 (26B131); no iOS copy of the classes was read."),
        "paths": ('*/streams/*/_DKEvent.Audio.OutputRoute/local/*',),
        "output_types": "standard",
        "artifact_icon": "volume-2",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 1475 rows",
            "iphone11_ios17": "iOS 17.3 | 546 rows",
        },
    },
    "get_biomeDKClockAlarm": {
        "name": "Biome - Clock Alarm DKEvent",
        "description": "Parses records from the _DKEvent.Clock.Alarm biome stream. "
                       "Metadata entries are listed as key=value.",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Biome",
        "notes": ("The cited research lists the values 0, 1 and 2 for this stream. Published "
                 "research states this "
                 "stream captures alarm states such as firing and snoozed; exact value "
                 "semantics are not confirmed, so the raw value is reported. Reference: Mattia "
                 "Epifani, '84 Streams Later, Part 2: Inside Apple Biome', "
                 "https://blog.digital-forensics.it/2026/07/84-streams-later-part-2-inside-apple.html"
                 " "
                 "Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed; none occurred on the "
                 "tested images). The key is the entry's key string (field 7.N.1) or, when that is "
                 "empty, the CoreDuet key name for its integer index (7.N.3), or the index itself "
                 "where no name is known. Value (string) is the value field's string (4.3) and "
                 "Value (raw) its integer (4.4); on the tested images only the Siri UI records stored a "
                 "string value. Stream Name is field 1.1. The layout and key names "
                 "follow the _DKPREvent and _DKPRMetadataEntry classes of CoreDuet.framework read "
                 "on macOS 27.2.1 (26B131); no iOS copy of the classes was read. Metadata string values are read as text."),
        "paths": ('*/streams/*/_DKEvent.Clock.Alarm/local/*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 12 rows",
            "iphone11_ios17": "iOS 17.3 | 5 rows",
        },
    },
    "get_biomeDKDeviceIsLockedImputed": {
        "name": "Biome - Screen Lock Imputed DKEvent",
        "description": "Parses records from the _DKEvent.Device.IsLockedImputed biome "
                       "stream. Value reads Locked for 1 and Unlocked for 0, from one known-data "
                       "test on iOS 27.2.1 (see notes). The stored value is in Value (raw).",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-11-24",
        "requirements": "none",
        "category": "Biome",
        "notes": ("No documentation was found for what \"imputed\" means on this stream. Value reads "
                 "Locked for 1 and Unlocked for 0 and is left empty for any other value; the "
                 "stored integer is in Value (raw). That reading comes from one known-data test "
                 "on an iPhone running iOS 27.2.1, in which the phone was locked and unlocked by "
                 "hand at the side button and with Face ID at logged times less than a minute "
                 "apart. The End Timestamp of each record closed by a logged change, stored in "
                 "whole seconds, fell within about one second of the logged time of that change, "
                 "and the value was 1 on the records whose interval the phone "
                 "spent locked and 0 on those it spent unlocked. In that test the value was the "
                 "state from Start Timestamp to End Timestamp: the record ending at a change holds "
                 "the state before it, and the record starting at that change holds the state it "
                 "set. The stream also held records dated before and after the logged changes, "
                 "which were not checked against known data. The reading was "
                 "not checked against known data on any other iOS version."
                 " "
                 "Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed; none occurred on the "
                 "tested images). The key is the entry's key string (field 7.N.1) or, when that is "
                 "empty, the CoreDuet key name for its integer index (7.N.3), or the index itself "
                 "where no name is known. Value (string) is the value field's string (4.3) and "
                 "Value (raw) its integer (4.4); on the tested images only the Siri UI records stored a "
                 "string value. Stream Name is field 1.1. The layout and key names "
                 "follow the _DKPREvent and _DKPRMetadataEntry classes of CoreDuet.framework read "
                 "on macOS 27.2.1 (26B131); no iOS copy of the classes was read. On dexter_ios18 12 written records held only zero bytes; they "
                 "do not decode and give no row."),
        "paths": ('*/streams/*/_DKEvent.Device.IsLockedImputed/local/*',),
        "output_types": "standard",
        "artifact_icon": "lock",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 920 rows",
            "iphone11_ios17": "iOS 17.3 | 700 rows",
        },
    },
    "get_biomeDKDeviceLowPowerMode": {
        "name": "Biome - Low Power Mode DKEvent",
        "description": "Parses Low Power Mode records from the _DKEvent.Device.LowPowerMode "
                       "biome stream. Value reads Off for 0 and On for 1, with the stored "
                       "value in Value (raw). Reference: Mattia Epifani, '84 Streams Later, "
                       "Part 2: Inside Apple Biome', "
                       "https://blog.digital-forensics.it/2026/07/84-streams-later-part-2-inside-apple.html",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Biome",
        "notes": ("Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed; none occurred on the "
                 "tested images). The key is the entry's key string (field 7.N.1) or, when that is "
                 "empty, the CoreDuet key name for its integer index (7.N.3), or the index itself "
                 "where no name is known. Value (string) is the value field's string (4.3) and "
                 "Value (raw) its integer (4.4); on the tested images only the Siri UI records stored a "
                 "string value. Stream Name is field 1.1. The layout and key names "
                 "follow the _DKPREvent and _DKPRMetadataEntry classes of CoreDuet.framework read "
                 "on macOS 27.2.1 (26B131); no iOS copy of the classes was read."),
        "paths": ('*/streams/*/_DKEvent.Device.LowPowerMode/local/*',),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 21 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
        },
    },
    "get_biomeDKDisplayOrientation": {
        "name": "Biome - Display Orientation DKEvent",
        "description": "Parses records from the _DKEvent.Display.Orientation biome stream, with "
                       "the stored value labelled Portrait, Landscape or Unknown.",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-11-21",
        "requirements": "none",
        "category": "Biome",
        "notes": ("The value meanings below were derived independently from Apple's "
                 "KnowledgeMonitor and CoreDuet code on the iOS builds named and from measured "
                 "data. Value is the stored integer labelled from the writer's table: 0 Portrait, "
                 "1 Landscape, 2 Unknown, and Value (raw) keeps the integer. The writer takes the "
                 "interface orientation of a display layout "
                 "(FBSDisplayLayout.interfaceOrientation) and collapses it: portrait and portrait "
                 "upside down become 0, landscape left and right become 1, and any other input "
                 "becomes 2. The value therefore does not say which landscape, whether portrait "
                 "was upside down, or how the device was held, and whether rotation lock or a "
                 "portrait-only app records portrait on a sideways device is not established. The "
                 "writer logic was read on iOS 12.4, 13.3.1, 14.3 and 18.7, where the table is the"
                 " same; iOS 15, 16, 17 and 26 were not read. The "
                 "Device.Display.InterfaceOrientation stream stores the same states with different"
                 " integers. On iOS 18.7 the writer converts 0 to 1, 1 to 2 and 2 to 0. The "
                 "category names 0 Unknown, 1 Portrait and 2 Landscape were read on macOS 27.2.1 "
                 "(26B131). For each record with a positive duration, the category stream's value "
                 "at the record's midpoint was compared. The two tables agreed on 300 of 327 "
                 "across 19 images, and the 27 mismatches are not explained. On iOS 18.7 the "
                 "writer sets the event start from the current time when the layout handler runs. "
                 "Every stored start and end time measured is a whole second. On iOS 18.7 the "
                 "writer sets the previous event's end to the next event's start on a change, but "
                 "stored records do not always follow that, and 173 of 517 written records on 19 "
                 "images have equal start and end times, at one-second resolution. The delay "
                 "between a rotation and Start Timestamp is not established. SEGB Timestamp is the"
                 " time in the SEGB record header, and its meaning is not established. Deleted "
                 "records carry no value. Stream reference: Mattia Epifani, '84 Streams Later, "
                 "Part 2: Inside Apple Biome', "
                 "https://blog.digital-forensics.it/2026/07/84-streams-later-part-2-inside-apple.html"
                 " Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed). No record of this "
                 "stream held a metadata entry on the 19 images measured. The key is the entry's "
                 "key string (field 7.N.1) or, when that is empty, the CoreDuet key name for its "
                 "integer index (7.N.3), or the index itself where no name is known. Value "
                 "(string) is the value field's string (4.3) and Value (raw) its integer (4.4). "
                 "Stream Name is field 1.1. The layout and key names follow the _DKPREvent and "
                 "_DKPRMetadataEntry classes of CoreDuet.framework read on macOS 27.2.1 (26B131)."),
        "paths": ('*/streams/*/_DKEvent.Display.Orientation/local/*',),
        "output_types": "standard",
        "artifact_icon": "smartphone",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | 12 rows",
            "hc_ios18_7": "iOS 18.7.8 | 94 rows",
            "iphone11_ios17": "iOS 17.3 | 85 rows",
            "iphone12_ios18": "iOS 18.7 | 208 rows",
        },
    },
    "get_biomeDKSiriUi": {
        "name": "Biome - Siri UI DKEvent",
        "description": "Parses records from the _DKEvent.Siri.Ui biome stream. "
                       "Start and end timestamps are reported where the record stores them.",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-26",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Biome",
        "notes": ("Each written record on the tested images carries two metadata entries and "
                 "stores a string in the value field (Value (string))."
                 " "
                 "Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed; none occurred on the "
                 "tested images). The key is the entry's key string (field 7.N.1) or, when that is "
                 "empty, the CoreDuet key name for its integer index (7.N.3), or the index itself "
                 "where no name is known. Value (string) is the value field's string (4.3) and "
                 "Value (raw) its integer (4.4); on the tested images only the Siri UI records stored a "
                 "string value. Stream Name is field 1.1. The layout and key names "
                 "follow the _DKPREvent and _DKPRMetadataEntry classes of CoreDuet.framework read "
                 "on macOS 27.2.1 (26B131); no iOS copy of the classes was read."),
        "paths": ('*/streams/*/_DKEvent.Siri.Ui/local/*',),
        "output_types": "standard",
        "artifact_icon": "mic",
        "sample_data": {
            "abe_ios16": "274 rows",
            "dexter_ios18": "11 rows",
            "felix23_ios16": "18 rows",
            "felix_ios17": "6 rows",
            "hc_ios26": "26.5.2 | 2 rows",
            "iphone11_ios17": "26 rows",
            "otto_ios17": "107 rows",
        },
    },
    "get_biomeDKSettingsDoNotDisturb": {
        "name": "Biome - Do Not Disturb DKEvent",
        "description": "Parses records from the _DKEvent.Settings.DoNotDisturb biome "
                       "stream. No source was found for what the stored values mean on "
                       "this stream, so the Value column is left empty and the stored "
                       "value is reported in Value (raw).",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-11-18",
        "requirements": "none",
        "category": "Biome",
        "notes": ("Metadata lists each metadata entry that holds a string or integer value as "
                 "key=value (entries with another value type are not listed; none occurred on the "
                 "tested images). The key is the entry's key string (field 7.N.1) or, when that is "
                 "empty, the CoreDuet key name for its integer index (7.N.3), or the index itself "
                 "where no name is known. Value (string) is the value field's string (4.3) and "
                 "Value (raw) its integer (4.4); on the tested images only the Siri UI records stored a "
                 "string value. Stream Name is field 1.1. The layout and key names "
                 "follow the _DKPREvent and _DKPRMetadataEntry classes of CoreDuet.framework read "
                 "on macOS 27.2.1 (26B131); no iOS copy of the classes was read."),
        "paths": ('*/streams/*/_DKEvent.Settings.DoNotDisturb/local/*',),
        "output_types": "standard",
        "artifact_icon": "moon",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 586 rows",
        },
    },
}


import os
import struct
from datetime import timedelta, timezone

from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, logfunc, webkit_timestampsconv

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError,
                  IndexError)

TYPESS = {
    '1': {
        'type': 'message',
        'message_typedef': {
            '1': {'type': 'str', 'name': ''},
            '2': {
                'type': 'message',
                'message_typedef': {
                    '1': {'type': 'int', 'name': ''},
                    '2': {'type': 'int', 'name': ''},
                },
                'name': '',
            },
        },
        'name': '',
    },
    '2': {'type': 'double', 'name': ''},
    '3': {'type': 'double', 'name': ''},
    '4': {
        'type': 'message',
        'message_typedef': {
            '3': {'type': 'bytes', 'name': ''},
            '4': {'type': 'int', 'name': ''},
        },
        'name': '',
    },
    '5': {'type': 'bytes', 'name': ''},
    # metadata entries (_DKPRMetadataEntry): 1 key, 2 value (_DKPRValue), 3 index
    '7': {
        'type': 'message',
        'message_typedef': {
            '1': {'type': 'bytes', 'name': ''},
            '2': {
                'type': 'message',
                'message_typedef': {
                    '3': {'type': 'bytes', 'name': ''},
                    '4': {'type': 'int', 'name': ''},
                },
                'name': '',
            },
            '3': {'type': 'int', 'name': ''},
        },
        'name': '',
    },
    '10': {'type': 'int', 'name': ''},
}

ON_OFF = {0: 'Off', 1: 'On'}
# _DKEvent.Device.IsLockedImputed, from a known-data test on iOS 27.2.1; see that artifact's notes.
LOCKED = {0: 'Unlocked', 1: 'Locked'}
# The writer's three categories for _DKEvent.Display.Orientation.
DISPLAY_ORIENTATION = {0: 'Portrait', 1: 'Landscape', 2: 'Unknown'}

# Metadata index to key name, for the indexes these streams use. Read from CoreDuet.framework
# on macOS 27.2.1 (26B131) by converting synthetic _DKPREvent records with
# _DKEvent fromPBCodable: and reading the resulting metadata keys.
METADATA_KEYS = {
    8000: 'portType', 8001: 'portName', 8002: 'identifier', 8003: 'channels',
    8004: 'dataSources', 8005: 'selectedDataSource', 8006: 'preferredDataSource',
    8007: 'routeChangeReason',              # _DKAudioMetadataKey
    14000: 'alarmID', 14001: 'isSleep',     # _DKAlarmMetadataKey
}


def _to_str(value):
    if isinstance(value, bytes):
        try:
            return value.decode('utf-8')
        except UnicodeDecodeError:
            return value.decode('latin-1', 'replace')
    if value is None:
        return ''
    return str(value)


def _cocoa(value):
    if not isinstance(value, (int, float)) or not value:
        return None
    try:
        converted = webkit_timestampsconv(value)
    except (OverflowError, OSError, ValueError):
        return None
    return converted if converted != '' else None  # NSDate sentinel: absent, like the rest here


def _metadata(protostuff):
    # Field 7 entries (_DKPRMetadataEntry in CoreDuet) carry a key string (7.N.1) or, when
    # that is empty, an integer index (7.N.3), and a value whose string is 7.N.2.3 and
    # integer is 7.N.2.4.
    entries = protostuff.get('7', [])
    if isinstance(entries, dict):
        entries = [entries]
    parts = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        index = entry.get('3')
        key = _to_str(entry.get('1', b'')) or METADATA_KEYS.get(index, _to_str(index))
        payload = entry.get('2', {})
        if not isinstance(payload, dict):
            continue
        if '3' in payload:
            value = _to_str(payload.get('3'))
        elif '4' in payload:
            value = _to_str(payload.get('4'))
        else:
            continue
        if value:
            parts.append(f'{key}={value}')
    return '; '.join(parts)


def _utc_offset(value):
    if not isinstance(value, int):
        return ''
    try:
        delta = timedelta(seconds=value)
    except OverflowError:
        logfunc(f'DKEvent: device UTC offset {value} is out of range; left empty')
        return ''
    sign = '-' if delta.total_seconds() < 0 else '+'
    hours, remainder = divmod(abs(delta).seconds + abs(delta).days * 86400, 3600)
    minutes = remainder // 60
    return f'UTC{sign}{hours:02d}:{minutes:02d}'


def _parse(context, label, value_map):
    data_headers = (('SEGB Timestamp', 'datetime'), ('Start Timestamp', 'datetime'),
                    ('End Timestamp', 'datetime'), 'SEGB State', 'Value', 'Value (raw)',
                    'Value (string)', 'Metadata', 'Stream Name', 'GUID', 'Device UTC Offset', 'Filename', 'Offset')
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
            ts = record.timestamp1
            ts = ts.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, TYPESS)
                except _DECODE_ERRORS as ex:
                    logfunc(f'{label}: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue

                event = _to_str(protostuff.get('1', {}).get('1', b'')) \
                    if isinstance(protostuff.get('1'), dict) else ''
                raw_value = protostuff.get('4', {}).get('4', '') \
                    if isinstance(protostuff.get('4'), dict) else ''
                value = value_map.get(raw_value, '') if value_map else ''
                string_value = _to_str(protostuff.get('4', {}).get('3', b'')) \
                    if isinstance(protostuff.get('4'), dict) else ''

                data_list.append((ts, _cocoa(protostuff.get('2')), _cocoa(protostuff.get('3')),
                                  record.state.name, value, raw_value, string_value, _metadata(protostuff),
                                  event, _to_str(protostuff.get('5', b'')),
                                  _utc_offset(protostuff.get('10')), filename,
                                  record.data_start_offset))

            elif record.state == EntryState.Deleted:
                data_list.append((ts, None, None, record.state.name, None, None, None, None, None,
                                  None, None, filename, record.data_start_offset))

    return data_headers, data_list, '\n'.join(sorted(source_dirs))


@artifact_processor
def get_biomeDKAudioInputRoute(context):
    return _parse(context, 'Audio Input Route DKEvent', None)


@artifact_processor
def get_biomeDKAudioOutputRoute(context):
    return _parse(context, 'Audio Output Route DKEvent', None)


@artifact_processor
def get_biomeDKClockAlarm(context):
    return _parse(context, 'Clock Alarm DKEvent', None)


@artifact_processor
def get_biomeDKDeviceIsLockedImputed(context):
    return _parse(context, 'Screen Lock Imputed DKEvent', LOCKED)


@artifact_processor
def get_biomeDKDeviceLowPowerMode(context):
    return _parse(context, 'Low Power Mode DKEvent', ON_OFF)


@artifact_processor
def get_biomeDKDisplayOrientation(context):
    return _parse(context, 'Display Orientation DKEvent', DISPLAY_ORIENTATION)


@artifact_processor
def get_biomeDKSettingsDoNotDisturb(context):
    return _parse(context, 'Do Not Disturb DKEvent', None)


@artifact_processor
def get_biomeDKSiriUi(context):
    return _parse(context, 'Siri UI DKEvent', None)
