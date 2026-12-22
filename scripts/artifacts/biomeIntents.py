__artifacts_v2__ = {
    "get_biomeIntents": {
        "name": "Biome - Intents",
        "description": "App intent records from the Biome AppIntent and App.Intent streams: the app, intent "
                       "class and action, "
                       "direction, handling status and, for some apps, the intent's data",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2024-10-17",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "A record whose protobuf or plist cannot be decoded is logged with its file and offset "
                 "and skipped, and the records after it are still read. That does not cover a file whose "
                 "SEGB structure itself is damaged, which can stop the artifact. Action is outer field 5 "
                 "of the record, shown as text. In the records examined the inner shape of the intent "
                 "payload differed between apps, so an app branch that cannot read its own payload still "
                 "emits the record metadata. The Data column is filled only for Instagram, Snapchat, Siri "
                 "assistant service, Notes, Telegram, InCallService, WhatsApp, Signal, Messages and Maps "
                 "records; for other apps, and for a Messages record with no payload field 5, it is empty "
                 "and the HTML report shows the text 'Unsupported intent' there. When a listed app's "
                 "payload cannot be read it is empty too, and the HTML report shows 'Intent data could "
                 "not be parsed.' For Instagram, Snapchat, Siri assistant service and Telegram Data is "
                 "the whole payload, not decoded fields: bytes that form valid UTF-8 are shown as that "
                 "text, and every other byte as one Latin-1 character. Characters that are not readable "
                 "text come from the payload's protobuf tags, lengths and numeric values. The TSV and "
                 "LAVA output writes tabs and line breaks as \\t, \\r and \\n and leaves NUL bytes out; the "
                 "HTML report keeps them. On abe_ios16, dexter_ios18, hickman_ios14 and iphone11_ios17 "
                 "only Snapchat and Telegram records took the whole-payload path. For Maps, Data starts "
                 "with payload field 3 and payload field 1.16, then lists every entry of payload "
                 "field 4 as name: value, in stored order, separated by semicolons in the TSV and "
                 "LAVA output and by line breaks in the HTML report. Names and text values are shown "
                 "as stored. A number is stored as an 8-byte double, so a whole number ends in .0. A "
                 "value in neither shape reads '(value not read)'; none did on the tested images. "
                 "This module does not establish what each name or value means, and a navigation "
                 "entry does not establish that a trip was made. For Maps Data 24 images were read, "
                 "and 15 held Maps records, 190 rows in all. Before the 2026-12-22 update Data on "
                 "those 190 rows was empty on 21, showed only the first three entries on 23 and "
                 "printed values in the decoder's raw form on 107. In SEGB version 2 files Protobuf "
                 "data Offset points at the 8-byte entry header before the record's data. Records whose "
                 "plist cannot be read, or whose intent holds no payload, are "
                 "logged and skipped, and records in the Deleted SEGB state are not reported. direction "
                 "(as stored) reports the direction key of the record's INInteraction plist as decoded. "
                 "INInteraction.h in Intents.framework (macOS 27.2 SDK) defines INInteractionDirection as "
                 "0 = Unspecified, 1 = Outgoing, 2 = Incoming, and a synthetic INInteraction archived on "
                 "macOS 27.2.1 stored that value under the direction key. Direction is that name, given "
                 "only when the stored value is the integer 0, 1 or 2, and blank otherwise. On the tested "
                 "images the 3,257 rows held 2 (Incoming) on 2,283, 1 (Outgoing) on 697 and 0 "
                 "(Unspecified) on 277. The BMAppIntent class (BiomeLibrary.framework, macOS 27.2.1, "
                 "26B131) names its own field 11, interactionDirection, with 1 = Incoming, 2 = Outgoing, "
                 "3 = Bidirectional, in data versions 11 and 12 alike. Those names are not applied: on "
                 "every written record that stores it on the tested images field 11 was the plist value "
                 "plus one (no hickman_ios14 record stores field 11), so its 3 sits on records whose "
                 "plist says 2 (Incoming), and its 1 on records whose plist says 0 (Unspecified). A "
                 "missing direction key remains None in the native row. direction is a settable property "
                 "of INInteraction (INInteraction.h). The value does not establish communication "
                 "direction or participant ownership. Handling Status and Handling Status (raw) are field "
                 "7 (handlingStatus) of BMAppIntent, read from BiomeLibrary.framework on macOS 27.2.1 "
                 "(26B131); no iOS copy of the class was read. "
                 "The numbering of the stored value differs between SEGB record data versions 11 and 12. On macOS 27.2.1 (26B131), eventWithData:dataVersion: on synthetic records read stored 0 to 6 as the stored value plus one and stored 7 as 0 for version 11, and read stored 0 to 7 as stored for version 12. It returned no event for versions 10 and 13. The name follows that reading for stored 0 to 7. Raw is the number as stored. A stored value above 7, a missing field 7, or any other version gets a blank name. On the 21 tested images, each holding written records, the 3,257 rows "
                 "read Unspecified on 2,403 (raw 0 on 1,393 at version 11, raw 1 on 1,010 at version 12) and Success on 854 (raw 3 on 507 at version 11, "
                 "raw 4 on 347 at version 12). On each of the 3,257 rows the name agreed with the intentHandlingStatus key of the same record's INInteraction plist (INInteraction.h: 0 Unspecified, 3 Success). The other six names were not seen on the tested images. The hickman_ios14 sample_data key was not part of this measurement. "
                 "Donated by Siri reads True or False from the truth value of the _donatedBySiri key "
                 "and is blank when the record has no such key. Labels "
                 "inside the Data column (thread, sender, number) are inferred from observed record "
                 "content; the underlying protobuf fields are not documented. Original parser "
                 "credits: @JohnHyla and @mattiaepi (Mattia Epifani).",
        "paths": (
            '*/AppIntent/local/*',
            '*/streams/*/App.Intent/local/*',
        ),
        "html_columns": ["Data"],
        "output_types": "standard",
        "artifact_icon": "bolt",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 460 rows",
            "felix23_ios16": "iOS 16.5 | 31 rows",
            "hickman_ios14": "iOS 14.3 | 277 rows",
            "jess_ios15": "iOS 15.0.2 | 30 rows",
            "magnet_ios16": "iOS 16.1.1 | 38 rows",
            "hc_ios18_7": "iOS 18.7.8 | 17 rows",
            "iphone11_ios17": "iOS 17.3 | 90 rows",
            "dexter_ios18": "iOS 18.3.2 | 320 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 334 rows",
        },
    }
}

import os
import struct
from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import convert_time_obj_to_utc, get_plist_content, logfunc, artifact_processor
from scripts.html_safe import esc, safe_source

from datetime import datetime as _dt

_RECORD_ERRORS = (DecodeError, struct.error, AttributeError, KeyError, ValueError,
                  TypeError, IndexError, UnicodeDecodeError)


# INInteractionDirection, INInteraction.h in Intents.framework (macOS 27.2 SDK).
DIRECTIONS = {0: 'Unspecified', 1: 'Outgoing', 2: 'Incoming'}

# BMAppIntent.handlingStatus names, read from BiomeLibrary.framework on macOS 27.2.1 (26B131).
HANDLING_STATUSES = {0: 'Unknown', 1: 'Unspecified', 2: 'Ready', 3: 'InProgress', 4: 'Success',
                     5: 'Failure', 6: 'DeferredToApplication', 7: 'UserConfirmationRequired'}

_CONTROL_MAP = str.maketrans({'\t': '\\t', '\r': '\\r', '\n': '\\n', '\x00': ''})


def _bytes_text(raw):
    """Text of raw bytes: valid UTF-8 as written, every other byte as one Latin-1 character.

    An intent payload is a protobuf, so its strings sit between tag and length bytes that are
    not valid UTF-8, and a strict decode of the whole payload fails.
    """
    return ''.join(chr(ord(c) - 0xDC00) if '\udc80' <= c <= '\udcff' else c
                   for c in raw.decode('utf-8', 'surrogateescape'))


def _safe_time_obj(value):
    """Set UTC tzinfo on datetime objects; pass strings/None through unchanged."""
    return convert_time_obj_to_utc(value) if isinstance(value, _dt) else value


def _delimited_safe(value):
    """Keep intent payloads on one line and free of NULs.

    Intent data is an app-authored blob, so it can carry tabs, line breaks and
    NUL bytes. Those are legal in the HTML report but break or disfigure the TSV
    export, and a writer configured without quoting rejects them outright.
    Tabs and line breaks become their printable escapes so no content is lost.
    """
    return value.translate(_CONTROL_MAP) if isinstance(value, str) else value


def _handling_status(value, data_version):
    """Name field 7 the way BMAppIntent reads it for the record's data version.

    eventWithData:dataVersion: returns stored + 1 for version 11 (stored 7 reads as 0) and the
    stored value for version 12. It returns no event for versions 10 and 13, so any version
    other than 11 or 12 keeps the raw value with a blank name.
    """
    if type(value) is not int:
        return '', None
    if data_version == 11:
        return HANDLING_STATUSES.get(value + 1 if value != 7 else 0, ''), value
    if data_version == 12:
        return HANDLING_STATUSES.get(value, ''), value
    return '', value


def _intent_payload(deserialized_plist):
    """Return the raw inner intent protobuf bytes, or None when absent."""
    intent = deserialized_plist.get('intent')
    backing_store = intent.get('backingStore') if isinstance(intent, dict) else None
    raw = backing_store.get('bytes') if isinstance(backing_store, dict) else None
    return raw if isinstance(raw, bytes) else None


def _notes_data(protostuffinner):
    """Notes intents carry field 2 either as a submessage or as raw bytes."""
    first = protostuffinner.get('1')
    action = first.get('16') if isinstance(first, dict) else None
    action = action.decode() if isinstance(action, bytes) else ('' if action is None else action)
    second = protostuffinner.get('2')
    if isinstance(second, dict):
        field_one, field_two = second.get('1'), second.get('2')
    else:
        field_one = _bytes_text(second) if isinstance(second, bytes) else second
        field_two = ''
    return f'Action: {action}, Data Field 1: {field_one}, Data Field 2: {field_two}'


# Apple Maps payload: 1.16 and 3 are text, 4 repeats a name (4.1) and a value message (4.2). The
# value is kept as bytes here and decoded on its own, so one entry cannot change how another is read.
_BYTES = {'type': 'bytes', 'name': ''}
_MAPS_TYPES = {
    '1': {'type': 'message', 'name': '', 'message_typedef': {'16': _BYTES}},
    '3': _BYTES,
    '4': {'type': 'message', 'name': '', 'message_typedef': {'1': _BYTES, '2': _BYTES}},
}
_MAPS_VALUE_TYPES = {
    '1': {'type': 'int', 'name': ''},
    '2': {'type': 'message', 'name': '', 'message_typedef': {'2': _BYTES}},
    '3': {'type': 'message', 'name': '', 'message_typedef': {'2': {'type': 'double', 'name': ''}}},
}


def _maps_value(raw):
    """Text (2.2) or number (3.2) of one entry's value message."""
    try:
        value, _ = blackboxprotobuf.decode_message(raw, _MAPS_VALUE_TYPES)
        if '2' in value:
            return _bytes_text(value['2']['2'])
        return str(value['3']['2'])
    except _RECORD_ERRORS:
        return '(value not read)'


def _maps_entries(raw_intent):
    """Field 3 with field 1.16, then the name and value of every field 4 entry, in order."""
    payload, _ = blackboxprotobuf.decode_message(raw_intent, _MAPS_TYPES)
    entries = payload.get('4', [])
    return [(_bytes_text(payload['3']), _bytes_text(payload['1']['16']))] + [
        (_bytes_text(entry['1']), _maps_value(entry.get('2', b'')))
        for entry in (entries if isinstance(entries, list) else [entries])]


def _parse_record(protostuff, filename, offset, data_version=None):
    """Build the plain and HTML rows for one intent record, or None to skip it."""
    typeofintent = protostuff.get('2', '')
    try:
        typeofintent = typeofintent.decode()
    except (AttributeError, UnicodeDecodeError):
        logfunc(f'Biome Intents: record at offset {offset} in {filename} skipped, '
                'app id is not a decodable string')
        return None
    appid = typeofintent

    classname = (protostuff.get('4', ''))
    try:
        classname = classname.decode()
    except (AttributeError, UnicodeDecodeError):
        pass

    action = protostuff.get('5')
    if isinstance(action, bytes):
        action = _bytes_text(action)

    deserialized_plist = get_plist_content(protostuff.get('8'))
    if not deserialized_plist or not isinstance(deserialized_plist, dict):
        logfunc(f'Biome Intents: record at offset {offset} in {filename} skipped, '
                'intent plist could not be deserialized')
        return None

    date_interval = deserialized_plist.get('dateInterval')
    if not isinstance(date_interval, dict):
        date_interval = {}
    startdate = _safe_time_obj(date_interval.get('NS.startDate'))
    enddate = _safe_time_obj(date_interval.get('NS.endDate'))
    durationinterval = date_interval.get('NS.duration')

    if '_donatedBySiri' in deserialized_plist:
        donatedbysiri = 'True' if deserialized_plist['_donatedBySiri'] else 'False'
    else:
        donatedbysiri = ''
    groupid = deserialized_plist.get('groupIdentifier', '')

    direction = deserialized_plist.get('direction')
    # Named only for a plist integer; a bool, real or string is equal to 0, 1 or 2 in Python
    # but is not an INInteractionDirection value, so it gets no name.
    direction_name = DIRECTIONS.get(direction, '') if type(direction) is int else ''

    handling_name, handling_raw = _handling_status(protostuff.get('7'), data_version)

    raw_intent = _intent_payload(deserialized_plist)
    if raw_intent is None:
        logfunc(f'Biome Intents: record at offset {offset} in {filename} skipped, '
                'intent backing store holds no bytes')
        return None
    protostuffinner, _ = blackboxprotobuf.decode_message(raw_intent)

    # Defaults, so an app branch that cannot read its own payload still returns a row
    # carrying the record metadata instead of raising.
    datos = ''
    datoshtml = 'Unsupported intent.'

    try:
        #Instagram
        if typeofintent == 'com.burbn.instagram':
            datos = _bytes_text(raw_intent)
            datoshtml = safe_source(datos)

        #snapchat
        elif typeofintent == 'com.toyopagroup.picaboo':
            datos = _bytes_text(raw_intent)
            datoshtml = safe_source(datos)

        #notes
        elif typeofintent == 'com.apple.assistant_service':
            datos = _bytes_text(raw_intent)
            datoshtml = safe_source(datos)

        #notes
        elif typeofintent == 'com.apple.mobilenotes':
            datos = _notes_data(protostuffinner)
            datoshtml = (esc(datos).replace(',', '<br>'))

        #telegraph
        elif typeofintent == 'ph.telegra.Telegraph':
            datos = _bytes_text(raw_intent)
            datoshtml = safe_source(datos)

        #calls
        elif typeofintent == 'com.apple.InCallService':
            a = ''
            try:
                a = (protostuffinner['5']['1']['4'].decode()) #content number
            except (KeyError, TypeError, AttributeError, UnicodeDecodeError):
                pass

            datos = f'Number: {a}'
            datoshtml = (esc(datos).replace(',', '<br>'))

        #whatsapp
        elif typeofintent == 'net.whatsapp.WhatsApp':
            datos = str(protostuffinner)
            datoshtml = safe_source(datos)

        elif typeofintent == 'org.whispersystems.signal':
            datos = str(protostuffinner)
            datoshtml = safe_source(datos)

        #sms
        elif typeofintent == 'com.apple.MobileSMS':
            if protostuffinner.get('5', '') != '':
                if type(protostuffinner['5']['1']['2']) is not dict:
                    a = protostuffinner['5']['1']['2'].decode()
                else:
                    a = protostuffinner['5']['1']['2']

                b = (protostuffinner.get('8', ''))#threadid

                c = (protostuffinner.get('15', ''))#senderid if not binary show dict

                datos = f'Thread ID: {b}, Sender ID: {c}, Content:, {a}'
                datoshtml = (esc(datos).replace(',', '<br>'))

        #maps
        elif typeofintent == 'com.apple.Maps':
            pairs = [f'{name}: {value}' for name, value in _maps_entries(raw_intent)]
            datos = '; '.join(pairs)
            datoshtml = '<br>'.join(esc(pair) for pair in pairs)
    except _RECORD_ERRORS as ex:
        logfunc(f'Biome Intents: record at offset {offset} in {filename} kept without intent '
                f'data, {appid} payload could not be read, {type(ex).__name__}: {ex}')
        datos = ''
        datoshtml = 'Intent data could not be parsed.'

    row = (startdate, enddate, durationinterval, donatedbysiri, appid, classname, action,
           direction_name, direction, handling_name, handling_raw, groupid, _delimited_safe(datos), filename, offset)
    row_html = (startdate, enddate, durationinterval, donatedbysiri, appid, classname, action,
                direction_name, direction, handling_name, handling_raw, groupid, datoshtml, filename, offset)
    return row, row_html


@artifact_processor
def get_biomeIntents(context):
    data_headers = (('Timestamp', 'datetime'), ('End Date', 'datetime'), 'Duration Interval', 'Donated by Siri',
                         'App ID', 'Classname', 'Action', 'Direction', 'direction (as stored)',
                         'Handling Status', 'Handling Status (raw)', 'Group ID', 'Data', 'Filename',
                         'Protobuf data Offset')
    files_found = context.get_files_found()
    files_found = sorted(files_found)

    data_list_html = []
    data_list = []
    source_dirs = set()
    for file_found in files_found:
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
            if record.state != EntryState.Written:
                continue
            offset = record.data_start_offset
            try:
                protostuff, _ = blackboxprotobuf.decode_message(record.data)
                parsed = _parse_record(protostuff, filename, offset,
                                       getattr(record, '_unknown_value', None))
            except _RECORD_ERRORS as ex:
                logfunc(f'Biome Intents: record at offset {offset} in {filename} skipped, '
                        f'{type(ex).__name__}: {ex}')
                continue
            if parsed is None:
                continue
            row, row_html = parsed
            data_list.append(row)
            data_list_html.append(row_html)

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))
