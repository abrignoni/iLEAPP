__artifacts_v2__ = {
    "get_biomeSiriRemembersInteractionHistory": {
        "name": "Biome - Siri Remembers Interaction History",
        "description": "Parses app interaction intents from the "
                       "Siri.Remembers.InteractionHistory biome stream: note creation, calendar "
                       "event creation, alarm create and update, media playback and similar "
                       "intents, with the app bundle ID (field 1.4) reported for written records. A "
                       "deleted record is listed with its SEGB time, state, Sync Origin, file and "
                       "offset only.",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Biome",
        "notes": ("Field names are those of BMSiriInteractionHistory and its field 1 class "
                 "BMSiriRemembersInteraction, read from BiomeLibrary.framework on macOS 27.2.1 (26B131); no iOS copy of the class was read. "
                 "Fields 1.2, 1.4, 1.8, 1.13 and the field 2 entities are read at the same "
                 "numbers as in the Siri.Remembers.MessageHistory and Siri.Remembers.CallHistory "
                 "modules. On that macOS build the three streams have separate classes, and each "
                 "holds a BMSiriRemembersInteraction as field 1 and an entities list as field 2. Intent classes observed include "
                 "INCreateNoteIntent, EKUICreateEventIntent, MTCreateAlarmIntent, "
                 "MTUpdateAlarmIntent and INPlayMediaIntent. App Intent Interaction ID is field "
                 "1.13 (appIntentInteractionIdentifier), reported before as Item GUID; it held a "
                 "UUID-format string on 13 of the 14 written records on felix_ios17, hc_ios18_7 and "
                 "iphone11_ios17. Intent UUID is field 1.1, "
                 "which the class names identifier. Intent Class is field 1.2, which the class "
                 "names type; it held a name ending in Intent on the 14 written records. Each parameter (field 2) holds a repeated list "
                 "of entities, and Parameters now lists every entity; before, a parameter with "
                 "more than one entity was left out. That case was checked with a synthetic record "
                 "only: the one parameter on those images, on iphone11_ios17, held one entity. "
                 "Parameters shows the parameter key (field 2.1), each entity's field 1 "
                 "(identifier) and the name from its field 4 (fields) JSON when it differs. An entity "
                 "with neither is not shown. Other entity fields are not reported. Domain is field 1.3. Fields 1.5, 1.6, 1.7, "
                 "1.9, 1.11, 1.12, 1.14 and 1.15 occur in all 14 written records and field 1.16 in 7 "
                 "of them. None is reported. SEGB Timestamp is the record time in the SEGB file. Intent Timestamp is "
                 "field 1.8 read as a double of Unix seconds. The class names it startDate; "
                 "which event it marks is not established: it was within 2 seconds before the SEGB Timestamp on the 13 written "
                 "records of felix_ios17 and iphone11_ios17, and about 8 days before it on the "
                 "hc_ios18_7 record. Sync Origin is taken from the file path: Local for a file "
                 "under local, Remote with the folder name for a file under remote. That a remote "
                 "folder holds records synced from another device is not established. Of the eight images run, "
                 "Remote rows were seen only on otto_ios17, 7 deleted records. Files in a tombstone folder are "
                 "not read. A written record that cannot be decoded, or whose field 1 is not a "
                 "message, gets no row, and so does a record in any other state. None occurred on "
                 "the images run."),
        "paths": (
            '*/streams/*/Siri.Remembers.InteractionHistory/local/*',
            '*/streams/*/Siri.Remembers.InteractionHistory/remote/*',
        ),
        "output_types": "standard",
        "artifact_icon": "zap",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | 10 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 27 rows",
            "otto_ios17": "iOS 17.5.1 | 42 rows",
        },
    }
}


import json
import os
import struct
from datetime import datetime, timezone

from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, logfunc

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError,
                  IndexError)

# The text fields read below, including the parameter key and entity fields, are pinned as
# bytes, as in the MessageHistory module, so that a string whose bytes happen to parse as
# protobuf stays a string. Unlisted fields decode schema-less.
_STR = {'type': 'bytes', 'name': ''}
TYPES = {
    '1': {'type': 'message', 'name': '', 'message_typedef': {
        '1': _STR, '2': _STR, '3': _STR, '4': _STR, '13': _STR}},
    '2': {'type': 'message', 'name': '', 'message_typedef': {   # entities[]
        '1': _STR,
        '2': {'type': 'message', 'name': '', 'message_typedef': {   # entities[].entities[]
            '1': _STR, '2': _STR, '4': _STR}}}},
}


def _to_str(value):
    if isinstance(value, bytes):
        try:
            return value.decode('utf-8')
        except UnicodeDecodeError:
            return value.decode('latin-1', 'replace')
    if value is None or isinstance(value, (dict, list)):
        return ''
    return str(value)


def _intent_timestamp(value):
    # Field 8 holds the intent date as a Unix epoch double stored in a fixed64.
    if not isinstance(value, int) or value == 0:
        return None
    seconds = struct.unpack('<d', struct.pack('<q', value))[0] if value > 10 ** 15 else value
    try:
        return datetime.fromtimestamp(seconds, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None


def _entity_display(entity):
    value = _to_str(entity.get('1', b''))
    name = ''
    attrs = _to_str(entity.get('4', b''))
    if attrs:
        try:
            name = json.loads(attrs).get('name', '')
        except (json.JSONDecodeError, AttributeError, TypeError):
            name = ''
    if name and name != value:
        return f'{value} ({name})' if value else name
    return value


def _parameters(protostuff):
    entities = protostuff.get('2', [])
    if isinstance(entities, dict):
        entities = [entities]
    parts = []
    for item in entities:
        if not isinstance(item, dict):
            continue
        param = _to_str(item.get('1', b''))
        inner = item.get('2', [])
        # entities[].entities[] is repeated in BMSiriRemembersEntities; keep every entry.
        for entity in inner if isinstance(inner, list) else [inner]:
            if not isinstance(entity, dict):
                continue
            display = _entity_display(entity)
            if display:
                parts.append(f'{param}: {display}' if param else display)
    return '; '.join(parts)


def _sync_origin(file_found):
    normalized = file_found.replace('\\', '/')
    if '/remote/' in normalized:
        trailer = normalized.split('/remote/', 1)[1]
        if '/' in trailer:
            return f"Remote ({trailer.split('/', 1)[0]})"
        return 'Remote'
    return 'Local'


@artifact_processor
def get_biomeSiriRemembersInteractionHistory(context):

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
        origin = _sync_origin(context.get_relative_path(file_found))

        source_dirs.add(os.path.dirname(file_found))
        for record in read_segb_file(file_found):
            ts = record.timestamp1.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, TYPES)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Siri Remembers Interaction History: could not decode record at '
                            f'offset {record.data_start_offset} in {filename}: {ex}')
                    continue

                metadata = protostuff.get('1', {})
                if not isinstance(metadata, dict):
                    continue

                data_list.append((ts, _intent_timestamp(metadata.get('8')), record.state.name,
                                  _to_str(metadata.get('4', b'')),
                                  _to_str(metadata.get('2', b'')),
                                  _to_str(metadata.get('3', b'')),
                                  _parameters(protostuff),
                                  _to_str(metadata.get('1', b'')),
                                  _to_str(metadata.get('13', b'')), origin, filename,
                                  record.data_start_offset))

            elif record.state == EntryState.Deleted:
                data_list.append((ts, None, record.state.name, None, None, None, None, None,
                                  None, origin, filename, record.data_start_offset))

    data_headers = (('SEGB Timestamp', 'datetime'), ('Intent Timestamp', 'datetime'),
                    'SEGB State', 'Bundle ID', 'Intent Class', 'Domain', 'Parameters',
                    'Intent UUID', 'App Intent Interaction ID', 'Sync Origin', 'Filename', 'Offset')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))
