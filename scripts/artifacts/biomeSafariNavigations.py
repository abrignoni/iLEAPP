__artifacts_v2__ = {
    "get_biomeSafariNavigations": {
        "name": "Biome - Safari Navigations",
        "description": "Parses Safari navigation events from the Safari.Navigations biome stream: "
                       "domain, URL (the URL was not present in the iOS 17 sample tested; "
                       "observed on the iOS 18.7.8 image tested) and a country code (field 5, "
                       "countryCode). Related streams parsed by other modules: App.WebUsage and "
                       "_DKEvent.Safari.History.",
        "author": "@abrignoni, @mattiaepi (Mattia Epifani)",
        "creation_date": "2026-07-25",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Biome",
        "notes": "The rounded timestamp is the record timestamp rounded up to the next 30 minute "
                 "boundary (observed on the iOS 17.3 and iOS 18.7.8 images tested). Privacy Proxy is field 6 (privacyProxy), a true or false value of the BMSafariNavigations class in BiomeLibrary.framework, macOS 27.2.1 (26B131); no iOS copy was read. What sets it is not established here. On the 21 iOS images tested (14 held written records of this stream) it was True on 6 and False on 198 of the 204 written rows. Field 9 (privateRelayVendorName) is not reported: it was empty on the 106 rows that held it. "
                 "Domain is field 1 (domain) of the same class. Country Code is field 5 (countryCode), as stored. On "
                 "the 21 written rows from dexter_ios18, felix_ios17, hc_ios18_7, hc_ios26 and iphone11_ios17 it was "
                 "two upper-case letters. Which country it names is not established. "
                 "Deleted rows show only the SEGB timestamp, state, filename and offset; their payload is not decoded. "
                 "As in most of the other biome modules, files in the stream's local/tombstone folder are not read: on "
                 "felix_ios17 that file held 3 deleted records and 2 records in the written state that do not decode "
                 "as this stream's message, and on hc_ios18_7 9 deleted records, "
                 "and none of them is reported.",
        "paths": ('*/streams/*/Safari.Navigations/local/*',),
        "output_types": "standard",
        "artifact_icon": "compass",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 10 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
        },
    }
}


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

# Pin flat fields so host/URL strings are never eagerly decoded as nested protobuf.
TYPESS = {
    '1': {'type': 'str', 'name': ''},
    '2': {'type': 'double', 'name': ''},
    '3': {'type': 'int', 'name': ''},
    '4': {'type': 'int', 'name': ''},
    '5': {'type': 'str', 'name': ''},
    '6': {'type': 'int', 'name': ''},
    '8': {'type': 'str', 'name': ''},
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


def _unix_double(value):
    # Unix epoch double stored in a fixed64.
    if isinstance(value, int) and value > 10 ** 15:
        value = struct.unpack('<d', struct.pack('<q', value))[0]
    if not isinstance(value, (int, float)) or not value:
        return None
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None


@artifact_processor
def get_biomeSafariNavigations(context):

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
                    logfunc(f'Safari Navigations: could not decode record at offset '
                            f'{record.data_start_offset} in {filename}: {ex}')
                    continue

                rounded_ts = _unix_double(protostuff.get('2'))
                host = _to_str(protostuff.get('1', b''))
                url = _to_str(protostuff.get('8', b''))
                country = _to_str(protostuff.get('5', b''))
                privacy_proxy = {1: 'True', 0: 'False'}.get(protostuff.get('6'), '')

                data_list.append((ts, rounded_ts, record.state.name, host, url, country, privacy_proxy,
                                  filename, record.data_start_offset))

            elif record.state == EntryState.Deleted:
                data_list.append((ts, None, record.state.name, None, None, None, None, filename,
                                  record.data_start_offset))

    data_headers = (('SEGB Timestamp', 'datetime'), ('Rounded Timestamp (30 min)', 'datetime'),
                    'SEGB State', 'Domain', 'URL', 'Country Code', 'Privacy Proxy', 'Filename', 'Offset')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))
