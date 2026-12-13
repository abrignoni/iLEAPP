__artifacts_v2__ = {
    "get_biomeSafariPageView": {
        "name": "Biome - Safari Page View",
        "description": "Page records from the SafariPageView biome stream (files seen on iOS 16.1.1 to "
                       "16.5.1) and the ProactiveHarvesting.Safari.PageView biome stream (files seen on iOS "
                       "17.1.1 and later; written records seen only on iOS 17.2.1 and 17.5.1): the page URL, "
                       "the page title and the page text each written record stores, with the time the "
                       "record carries. Complements Biome - Safari, which holds the URL and title but not "
                       "the text.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-11",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Biome",
        "notes": "Field names come from the BMProactiveHarvestingPageView class in "
                 "BiomeLibrary.framework on macOS 27.2.1 (26B131), as listed in "
                 "admin/data/biome_framework_reference.json, which gives SafariPageView as "
                 "the older name of the same stream; no iOS copy of the class was read. URL "
                 "is field 7 (url), Title field 4 (title), Page Text field 5 (content), "
                 "Identifier field 1 (uniqueID), all text, and Absolute Timestamp is field 3 "
                 "(absoluteTimestamp), a double read as seconds since 2001-01-01 UTC. What "
                 "writes the records is not established. Field 2 (domainID) is not reported: "
                 "it held the same text value on all 19 written rows; whether it varies on "
                 "other devices is not established. Absolute Timestamp fell 5.8 seconds to "
                 "about 15 days before the SEGB Timestamp on the 19 written rows, 8 of them "
                 "within 60 seconds, and what separates the two times is not established. "
                 "Across the 21 images in sample_data, 18 held records of these streams: 19 "
                 "written rows on 4 images (iOS 16.1.1, 16.5, 17.2.1 and 17.5.1) and 186 "
                 "deleted rows on 17 images, 14 of which held deleted rows only. The data of "
                 "a deleted record is not decoded, so a deleted row carries only the SEGB "
                 "Timestamp, state, file name and offset; on the images run the data of every "
                 "deleted record was all zero bytes. SEGB Timestamp is the time the SEGB file "
                 "stores with the record. What it marks is not established, nor, on a deleted "
                 "row, whether it is the time of writing or of deletion. A record in a state "
                 "other than Written or Deleted gets no row; in a SEGB version 1 file a state "
                 "value the reader does not know stops the read, so that file gets no rows "
                 "and is named in the run log. A written record whose data cannot be decoded "
                 "gets no row and is named in the run log; none of this was seen on the "
                 "images run. Offset is the byte offset the reader gives for the record: the "
                 "start of the record's entry, 8 bytes before its data, in a SEGB version 2 "
                 "file, and the start of its data in a version 1 file. Page Text held 109 to "
                 "124,092 characters on the written rows. Not reported: field 6 "
                 "(contentIsReaderText), which held 0 on 12 and 1 on 7 of the written rows, "
                 "field 8 (contentProtection), which held the same text value on the 10 "
                 "written rows from iOS 17.2.1 and 17.5.1, and field 9 (personaId), which "
                 "held a different text value on each of those 10 rows. What the values mean "
                 "beyond those names is not established. Not parsed: the Safari.PageLoad "
                 "stream (8 fields: six integers, one double and a two-letter text value; no "
                 "URL or title), the Safari.Browsing.Assistant stream (its folder held no "
                 "file on the 8 images where it exists), and the files in the tombstone "
                 "folder of the page view streams. Those files held 18 written records on "
                 "four iOS 16 images, each 34 to 36 bytes long with two short text values and "
                 "three integers, and no URL, title or page text. A written row shows that "
                 "the stream held a record for the page, not that a person viewed or read it. "
                 "A deleted row shows that a record existed, not which page it was for.",
        "paths": ('*/[Bb]iome/streams/*/SafariPageView/local/*',
                  '*/[Bb]iome/streams/*/ProactiveHarvesting.Safari.PageView/local/*'),
        "html_columns": ['Page Text'],
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 27 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 9 rows",
            "belkactf6_tar": "iOS 16.3 | 11 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 16 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 6 rows",
            "felix23_ios16": "iOS 16.5 | 4 rows",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 8 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 6 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 34 rows",
            "iphone11_ios17": "iOS 17.3 | 3 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 6 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 34 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 35 rows",
        },
    }
}


import os
import struct
from datetime import timezone

from scripts import blackboxprotobuf
from google.protobuf.message import DecodeError
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.html_safe import safe_source
from scripts.ilapfuncs import artifact_processor, logfunc, webkit_timestampsconv

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError,
                  IndexError)

# Flat types pinned so that a string whose bytes parse as protobuf stays a string.
TYPESS = {
    '1': {'type': 'bytes', 'name': ''},
    '2': {'type': 'bytes', 'name': ''},
    '3': {'type': 'double', 'name': ''},
    '4': {'type': 'bytes', 'name': ''},
    '5': {'type': 'bytes', 'name': ''},
    '6': {'type': 'int', 'name': ''},
    '7': {'type': 'bytes', 'name': ''},
    '8': {'type': 'bytes', 'name': ''},
    '9': {'type': 'bytes', 'name': ''},
}


def _text(value):
    return value.decode('utf-8', errors='replace') if isinstance(value, bytes) else ''


@artifact_processor
def get_biomeSafariPageView(context):

    data_headers = (('SEGB Timestamp', 'datetime'), ('Absolute Timestamp', 'datetime'), 'SEGB State', 'URL', 'Title',
                    'Page Text', 'Identifier', 'Filename', 'Offset')

    data_list = []
    data_list_html = []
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
        try:
            records = list(read_segb_file(file_found))
        except _DECODE_ERRORS as ex:
            logfunc(f'Biome Safari Page View: could not read {filename}: {ex}')
            continue
        for record in records:
            ts = record.timestamp1.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, TYPESS)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Biome Safari Page View: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue
                stored_time = protostuff.get('3')
                try:
                    page_time = (webkit_timestampsconv(stored_time) or None) if stored_time else None
                except (ValueError, TypeError, OverflowError) as ex:
                    logfunc(f'Biome Safari Page View: date at offset '
                            f'{record.data_start_offset} in {filename} could not be converted: {ex}')
                    page_time = None
                text = _text(protostuff.get('5'))
                row = (ts, page_time, record.state.name, _text(protostuff.get('7')),
                       _text(protostuff.get('4')), text, _text(protostuff.get('1')),
                       filename, record.data_start_offset)
                data_list.append(row)
                data_list_html.append(row[:5] + (safe_source(text),) + row[6:])

            elif record.state == EntryState.Deleted:
                row = (ts, None, record.state.name, None, None, None, None, filename,
                       record.data_start_offset)
                data_list.append(row)
                data_list_html.append(row)

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))
