__artifacts_v2__ = {
    "get_biomeTextinputses": {
        "name": "Biome - Text Input Session",
        "description": "Sessions recorded in the Biome Text.InputSession stream, or in the public"
                       " TextInputSession stream, with the app, the start of the session, its "
                       "duration and the session identifier where one is stored",
        "author": "@JohnHyla, Claude",
        "creation_date": "2024-10-17",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Biome",
        "notes": ("Counts here come from 23 images (iOS 15 to 26): 4,173 rows whose SEGB State is Written "
                 "and 7,315 whose state is Deleted. Deleted rows are listed with a blank Time Start, "
                 "Bundle ID, Duration and Session Identifier: their record data was all zeros on these "
                 "images, and what caused the Deleted state is not established.\n\nA Written row is one text"
                 " input session. Duration is in seconds, as stored. The record is written at or shortly "
                 "after the end of the session: SEGB Timestamp was within one second of Time Start plus "
                 "Duration on 4,129 rows and later, by up to about 20 seconds, on the other 44. Time Start"
                 " is a Cocoa timestamp in the public TextInputSession stream and a Unix timestamp in the "
                 "restricted Text.InputSession stream, and is converted accordingly.\n\nSession Identifier "
                 "is blank where the record holds none: on every Written row of 4 images (belkactf6_tar, "
                 "hickman_ios15, jess_ios15 and magnet_ios16) and on the older rows of felix23_ios16, all "
                 "from the public stream. Where present it was different on every row, 3,186 of 3,186. On "
                 "falken_ios26 none of its 218 identifiers was found, as text or as 16 raw bytes, in the "
                 "883 Biome files of that image outside this stream.\n\nThe record's fourth field is not "
                 "reported. In BiomeLibrary.framework on macOS 27.2.1 (26B131) the BMTextInputSession "
                 "class names it sessionInput, with the values 0 Unknown, 1 Keyboard, 2 "
                 "ThirdPartyKeyboard, 3 Pencil and 4 Dictation; no iOS copy was read. It was 0 on all "
                 "1,973 public Written rows and 1 on all 2,200 restricted Written rows. Because the field "
                 "is not reported, a row with another value would look the same as the rest.\n\nNorth Loop "
                 "Consulting reports that these records are written for the appearance of the on-screen "
                 "keyboard, so a session is not by itself evidence that anything was typed, and that the "
                 "stream is absent on Apple devices with physical keyboards. That was not tested here. "
                 "Some sessions are very short: 542 of the 4,173 ran under half a second and 109 under 50 "
                 "milliseconds. Files in the stream's tombstone folder are not read. Reference: North Loop"
                 " Consulting, 'Jot this down....Text.InputSession Biome Entries', 2026-09-06, "
                 "https://northloopconsulting.com/blog/f/jot-this-downtextinputsession-biome-entries\n\n"
                 "Reference: Mattia Epifani, '84 Streams Later, Part 2: Inside Apple Biome', "
                 "https://blog.digital-forensics.it/2026/07/84-streams-later-part-2-inside-apple.html"),
        "paths":
            ('*/Biome/streams/public/TextInputSession/local/*',
             '*/Biome/streams/restricted/Text.InputSession/local/*'),
        "output_types": "standard",
        "artifact_icon": "keyboard",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 1561 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 193 rows",
            "belkactf6_tar": "iOS 16.3 | 164 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 188 rows",
            "dexter_ios18": "iOS 18.3.2 | 683 rows",
            "falken_ios26": "iOS 26.2.1 | 399 rows",
            "felix23_ios16": "iOS 16.5 | 299 rows",
            "felix_ios17": "iOS 17.6.1 | 140 rows",
            "fsfull002_ios17": "iOS 17.1 | 149 rows",
            "hc_ios17_2": "iOS 17.2.1 | 546 rows",
            "hc_ios18_7": "iOS 18.7.8 | 677 rows",
            "hc_ios26": "iOS 26.5.2 | 58 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 389 rows",
            "hickman_ios15": "iOS 15.3.1 | 715 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 518 rows",
            "iphone11_ios17": "iOS 17.3 | 1742 rows",
            "iphone12_ios18": "iOS 18.7 | 489 rows",
            "iphone14plus_ios18": "iOS 18.0 | 103 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 181 rows",
            "jess_ios15": "iOS 15.0.2 | 99 rows",
            "magnet_ios16": "iOS 16.1.1 | 136 rows",
            "otto_ios17": "iOS 17.5.1 | 764 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1295 rows",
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
from scripts.ilapfuncs import artifact_processor, webkit_timestampsconv, convert_ts_int_to_utc, logfunc

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError,
                  IndexError)


@artifact_processor
def get_biomeTextinputses(context):

    typess = {
        '1': {'type': 'double', 'name': ''},
        '2': {'type': 'double', 'name': ''},
        '3': {'type': 'str', 'name': ''},
        '4': {'type': 'int', 'name': ''},
        '5': {'type': 'str', 'name': ''}
    }

    data_list = []
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('.'):
            continue
        if not os.path.isfile(file_found):
            continue
        # Anchor the tombstone skip and the epoch choice on the evidence path, not the
        # staged path, so the examiner's own output folder name cannot flip either.
        relative_path = context.get_relative_path(file_found).replace('\\', '/')
        if 'tombstone' in relative_path:
            continue

        source_dirs.add(os.path.dirname(file_found))
        for record in read_segb_file(file_found):
            ts = record.timestamp1
            ts = ts.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, typess)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Biome Text Input Session: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue

                duration = protostuff['1']
                # The restricted Text.InputSession stream stores Unix time, the public
                # TextInputSession stream Cocoa time; the paths glob matches only these two.
                if '/streams/restricted/' in relative_path:
                    timestart = convert_ts_int_to_utc(protostuff['2'])
                else:
                    # an NSDate sentinel converts to ''; kept as None, as in the Deleted rows
                    timestart = (webkit_timestampsconv(protostuff['2']) or None)

                bundleid = (protostuff.get('3',''))
                # Field 5 holds a per-session identifier. The older stream layout does not carry it.
                session_id = (protostuff.get('5',''))

                data_list.append((ts, timestart, record.state.name, bundleid, duration, session_id, filename,
                                  record.data_start_offset))

            elif record.state == EntryState.Deleted:
                data_list.append((ts, None, record.state.name, None, None, None, filename,
                                  record.data_start_offset))

    data_headers = (('SEGB Timestamp', 'datetime'), ('Time Start', 'datetime'), 'SEGB State', 'Bundle ID', 'Duration',
                    'Session Identifier', 'Filename', 'Offset')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))
