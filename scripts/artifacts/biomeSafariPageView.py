__artifacts_v2__ = {
    "get_biomeSafariPageView": {
        "name": "Biome - Safari Page View",
        "description": "Page records from the SafariPageView biome stream (iOS 16) and the "
                       "ProactiveHarvesting.Safari.PageView biome stream (iOS 17 and later): the page URL, "
                       "the page title and the page text each written record stores, with the time the "
                       "record carries. Complements Biome - Safari, which holds the URL and title but not "
                       "the text.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-11",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Biome",
        "notes": 'Columns are named for what the stored field holds: URL is field 7, Title field 4, Page Text field 5, Identifier field 1 and Source field 2, all text, and Page Time is field 3, a double read as seconds since 2001-01-01 UTC. No class definition for these streams was read, so the field names are not sourced and what writes the records is not established; Source held the same string on every written row. Page Time fell 5.8 seconds to about 15 days before the SEGB Timestamp on the 19 written rows, 8 of them within 60 seconds, and what separates the two times is not established. Across the 22 non-private iOS images run, 19 held records of these streams: 19 written rows on 4 images (iOS 16.1.1, 16.5, 17.2.1 and 17.5.1) and 188 deleted rows on 15 images, which carry only the SEGB Timestamp because the content of a deleted record is not recovered. Page Text held 109 to 124,092 characters on the written rows. Not reported: field 6, which held 0 on 12 and 1 on 7 of the written rows, and fields 8 and 9, which held one text value each on the 10 written rows from iOS 17.2.1 and 17.5.1; what they mean is not established. The Safari.PageLoad stream (8 integer fields, no URL or title) and the Safari.Browsing.Assistant stream (no record was read from it) are not parsed. A row shows that the stream held a record for the page, not that a person viewed or read it.',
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
            "hc_ios27": "iOS 27.2 | 2 rows",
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

    data_headers = (('SEGB Timestamp', 'datetime'), ('Page Time', 'datetime'), 'SEGB State', 'URL', 'Title',
                    'Page Text', 'Identifier', 'Source', 'Filename', 'Offset')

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
        for record in read_segb_file(file_found):
            ts = record.timestamp1.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, TYPESS)
                except _DECODE_ERRORS as ex:
                    logfunc(f'Biome Safari Page View: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue
                stored_time = protostuff.get('3')
                page_time = (webkit_timestampsconv(stored_time) or None) if stored_time else None
                text = _text(protostuff.get('5'))
                row = (ts, page_time, record.state.name, _text(protostuff.get('7')),
                       _text(protostuff.get('4')), text, _text(protostuff.get('1')),
                       _text(protostuff.get('2')), filename, record.data_start_offset)
                data_list.append(row)
                data_list_html.append(row[:5] + (safe_source(text),) + row[6:])

            elif record.state == EntryState.Deleted:
                row = (ts, None, record.state.name, None, None, None, None, None, filename,
                       record.data_start_offset)
                data_list.append(row)
                data_list_html.append(row)

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))
