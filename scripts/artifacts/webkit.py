__artifacts_v2__ = {
    "webkit_cache_records": {
        "name": "WebKit Cache Records",
        "description": "Extracts detailed information from WebKit Network Cache record files",
        "author": "@JamesHabben, @G33KF, Claude",
        "creation_date": "2024-10-24",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Browsers",
        "notes": "The cache record layout (timestamp, hash, response-code positions) was "
                 "established through reverse engineering and is unverified against WebKit "
                 "source. Timestamp is an 8-byte double read as Unix seconds in UTC and is blank "
                 "when the value is out of range; what event it marks is not established. A "
                 "record the module cannot read to the end is still reported with the fields read "
                 "before that point, so blank cells can mean the read stopped. Undeciphered "
                 "fields (U1 to U8) are decoded only in the module's research mode, which is off "
                 "by default, and are not in the standard report. A number the record gives that "
                 "SQLite cannot store (outside SQLite's signed 64-bit integer range, as a size read from a "
                 "record whose layout differs) is left blank, and the trailing data such a size points to "
                 "is read at most to the end of the file and not at all when it ends before the read position, instead of failing the whole artifact; the log counts the "
                 "records with a blanked cell. Salt is the salt file of the record's own NetworkCache "
                 "Version folder, so records of app groups and extensions get theirs too; it is blank "
                 "when that folder has none.",
        "paths": (
            '*/Library/Caches/WebKit/NetworkCache/Version*/salt',
            '*/Library/Caches/WebKit/NetworkCache/Version*/Records/*/Resource/*',
        ),
        "output_types": "standard",
        "research_mode": False,
        "artifact_icon": "archive",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 12634 rows",
            "dexter_ios18": "iOS 18.3.2 | 4608 rows",
            "felix_ios17": "iOS 17.6.1 | 968 rows",
            "fsfull002_ios17": "iOS 17.1 | com.apple.mobilesafari, Instagram 282.0, Text Me - Phone Call + Texting 3.35.9 | 310 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3286 rows",
            "iphone11_ios17": "iOS 17.3 | 4382 rows",
            "iphone12_ios18": "iOS 18.7 | 1563 rows",
            "iphone14plus_ios18": "iOS 18.0 | 615 rows",
            "otto_ios17": "iOS 17.5.1 | 4631 rows",
            "abe_ios16": "iOS 16.5 | 10059 rows",
            "felix23_ios16": "iOS 16.5 | 822 rows",
            "hickman_ios13": "iOS 13.3.1 | 1647 rows",
            "hickman_ios14": "iOS 14.3 | 1026 rows",
            "jess_ios15": "iOS 15.0.2 | 2114 rows",
            "magnet_ios16": "iOS 16.1.1 | 1189 rows",
        } # Set to True to include all fields
    }
}

import os
import struct
import json
from datetime import datetime, timezone
from collections import OrderedDict
from scripts.ilapfuncs import logfunc, artifact_processor, check_in_media, check_in_embedded_media

def cache_record_timestamp(timestamp):
    """Convert a cache record's double timestamp, tolerating garbage values.

    Corrupt or overwritten records carry doubles far outside the platform's
    time_t range; fromtimestamp() then raises (OverflowError/OSError/ValueError
    depending on platform) and a single bad record used to abort the whole
    artifact. Out-of-range values are reported as no timestamp instead.
    """
    try:
        return datetime.fromtimestamp(timestamp, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None


def read_vf(file):
    """Read a variable-length field from a file"""
    try:
        length_bytes = file.read(4)
        if len(length_bytes) < 4:
            return None, None  # Not enough data to read length
        length = struct.unpack('<I', length_bytes)[0]
        flag = file.read(1)
        if flag == b'\x00':
            # Unicode (UTF-16) encoding
            data = file.read(length * 2).decode('utf-16-le', errors='ignore')
        else:
            # UTF-8 encoding
            data = file.read(length).decode('utf-8', errors='ignore')
        return data, flag.hex()
    except struct.error:
        return None, None

def extract_path_info(file_path):
    """Extract the application and records GUIDs from the file path"""
    parts = file_path.split(os.sep)
    app_guid = ''
    records_guid = ''

    for i, part in enumerate(parts):
        if part == 'Application' and i + 1 < len(parts):
            app_guid = parts[i + 1]
        elif part == 'Records' and i + 1 < len(parts):
            records_guid = parts[i + 1]

    return app_guid, records_guid

def version_dir(record_path):
    """The NetworkCache Version folder of a record (Version*/Records/<id>/Resource/<file>), where its salt file is."""
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.normpath(record_path)))))


RESEARCH_HEADERS = (
    'Application GUID', 'Records GUID', 'File', 'Salt', 'Header', 'Partition',
    'Partition Flag', 'Type', 'Type Flag', 'URI', 'URI Flag',
    'Marker', 'Filename', 'Foldername', ('Timestamp', 'datetime'), 'Meta SHA1',
    'Meta Size', 'Body SHA1', 'Body Size', 'Is Body Inline',
    'Unknown Hash', 'Start of Meta', 'Meta URI', 'Meta URI Flag',
    'Marker Content Type', 'Content Type', 'Content Type Flag',
    'Body Size 2', 'Marker2', 'Encoding Type', 'Encoding Type Flag',
    'Encoding Pad', 'Encoding Pad Flag', 'HTTP Type', 'HTTP Type Flag',
    'HTTP Header Count', 'HTTP Headers', 'Has Cookie', 'Response Code',
    'U1', 'U2', 'U3', 'U4', 'U5', 'U6', 'U7', 'U8', 'Other Trailing Data',
    'Trailing Size', 'Trailing Hash', 'Full File Path', ('Thumbnail', 'media')
)

SALT_MAP = {}
SQLITE_INT_MIN, SQLITE_INT_MAX = -2**63, 2**63 - 1


def sqlite_fit(value):
    """The value, or '' for an int SQLite cannot store as an INTEGER (it would fail the artifact's insert)."""
    if isinstance(value, int) and not SQLITE_INT_MIN <= value <= SQLITE_INT_MAX:
        return ''
    return value


@artifact_processor
def webkit_cache_records(context):
    source_dirs = set()
    blanked = 0
    research_mode = context.get_artifact_info().get("research_mode", False)
    data_headers = (
        'Application GUID', 'Records GUID', 'File', 'Salt', 'URI', ('Timestamp', 'datetime'),
        'Content Type', 'Body Size', 'Is Body Inline', 'HTTP Headers', 'Response Code',
        'Full File Path', ('Thumbnail', 'media')
    )
    if research_mode:
        data_headers = RESEARCH_HEADERS

    results = context.create_artifact_result(
        headers=data_headers,
    )

    # Salt files first, so a record's salt is known whatever order the seeker returned the files in
    for file_found in sorted(context.get_files_found(), key=lambda p: not p.endswith('salt')):
        if file_found.endswith('salt'):
            try:
                with open(file_found, 'rb') as salt_file:
                    salt_value = salt_file.read()
                    # Keyed by its NetworkCache Version folder, which a record finds whatever container holds it
                    SALT_MAP[os.path.dirname(os.path.normpath(file_found))] = salt_value
            except OSError as e:
                logfunc(f"Error reading salt file {file_found}: {str(e)}")
            continue
        if file_found.endswith('-blob'):
            continue
        source_dirs.add(os.path.dirname(file_found))
        if research_mode:
            logfunc(f"Processing {file_found}")
        app_guid, records_guid = extract_path_info(file_found)
        file_data = {
            'Application GUID': app_guid,
            'Records GUID': records_guid,
            'File': os.path.basename(file_found),
            'Full File Path': context.get_relative_path(file_found)
        }
        try:
            with open(file_found, 'rb') as f:
                file_data['Header'] = struct.unpack('<I', f.read(4))[0]
                file_data['Partition'], file_data['Partition Flag'] = read_vf(f)
                file_data['Type'], file_data['Type Flag'] = read_vf(f)
                file_data['URI'], file_data['URI Flag'] = read_vf(f)
                file_data['Salt'] = SALT_MAP.get(version_dir(file_found), b'').hex()
                file_data['Marker'] = struct.unpack('<i', f.read(4))[0]
                file_data['Filename'] = f.read(20).hex()
                file_data['Foldername'] = f.read(20).hex()
                timestamp = struct.unpack('<d', f.read(8))[0]
                file_data['Timestamp'] = cache_record_timestamp(timestamp)
                file_data['Meta SHA1'] = f.read(20).hex()
                file_data['Meta Size'] = struct.unpack('<Q', f.read(8))[0]
                file_data['Body SHA1'] = f.read(20).hex()
                file_data['Body Size'] = struct.unpack('<Q', f.read(8))[0]
                file_data['Is Body Inline'] = "Yes" if f.read(1) == b'\x01' else "No"
                file_data['Unknown Hash'] = f.read(20).hex()

                # Metadata Block
                start_of_meta_pos = f.tell()
                file_data['Start of Meta'] = f.read(1).hex()
                file_data['Meta URI'], file_data['Meta URI Flag'] = read_vf(f)

                file_data['Marker Content Type'] = struct.unpack('<I', f.read(4))[0]
                if file_data['Marker Content Type'] < 0xFFFFFFFF:
                    f.seek(-4, 1)  # Move back 4 bytes
                    file_data['Content Type'], file_data['Content Type Flag'] = read_vf(f)
                else:
                    file_data['Content Type'], file_data['Content Type Flag'] = '', ''

                file_data['Body Size 2'] = struct.unpack('<Q', f.read(8))[0]
                if file_data['Body Size 2'] == 0xFFFFFFFFFFFFFFFF:
                    file_data['Body Size 2'] = -1
                file_data['Marker2'] = struct.unpack('<I', f.read(4))[0]

                if file_data['Marker2'] < 0xFFFFFFFF:
                    f.seek(-4, 1)  # Move back 4 bytes
                    file_data['Encoding Type'], file_data['Encoding Type Flag'] = read_vf(f)
                else:
                    file_data['Encoding Type'], file_data['Encoding Type Flag'] = '', ''

                file_data['Encoding Pad'], file_data['Encoding Pad Flag'] = read_vf(f)
                file_data['HTTP Type'], file_data['HTTP Type Flag'] = read_vf(f)
                file_data['HTTP Header Count'] = struct.unpack('<Q', f.read(8))[0]

                if file_data['HTTP Header Count'] <= 100:
                    http_headers = {}
                    has_cookie = False
                    for _ in range(file_data['HTTP Header Count']):
                        header, _ = read_vf(f)
                        value, _ = read_vf(f)
                        if header is not None and value is not None:
                            http_headers[header] = value
                            if 'cookie' in header.lower():
                                has_cookie = True
                    # Sort the HTTP headers alphabetically
                    sorted_http_headers = OrderedDict(sorted(http_headers.items()))
                    file_data['HTTP Headers'] = json.dumps(sorted_http_headers)
                    file_data['Has Cookie'] = 'Yes' if has_cookie else 'No'
                    headers_read = True
                else:
                    file_data['HTTP Headers'] = 'Skipped due to high header count'
                    file_data['Has Cookie'] = 'Unknown'
                    headers_read = False

                # Read trailing data
                if headers_read:
                    remaining_bytes = file_data['Meta Size'] + start_of_meta_pos - f.tell() - 20
                    # A size from a misread layout can point past the end of the file or before the read
                    # position; read at most to the end of the file, and nothing when it points back
                    other_trailing_data = f.read(max(0, min(remaining_bytes,
                                                            os.fstat(f.fileno()).st_size - f.tell())))
                else:
                    f.seek(start_of_meta_pos + file_data['Meta Size'] - 92)
                    other_trailing_data = f.read(72)

                # Extract response code and unknown bytes from trailing data
                file_data['Response Code'] = struct.unpack('<H', other_trailing_data[:2])[0]
                file_data['U1'] = other_trailing_data[2]
                file_data['U2'] = other_trailing_data[3]
                file_data['U3'] = other_trailing_data[4:11].hex()
                file_data['U4'] = other_trailing_data[11]
                file_data['U5'] = other_trailing_data[12:19].hex()
                file_data['U6'] = other_trailing_data[19]
                file_data['U7'] = other_trailing_data[20:27].hex()
                file_data['U8'] = other_trailing_data[27]
                file_data['Other Trailing Data'] = f'"{other_trailing_data[28:].hex()}"'
                file_data['Trailing Size'] = len(other_trailing_data)

                file_data['Trailing Hash'] = f.read(20).hex()

                if file_data['Content Type'].startswith('image/'):
                    if file_data['Is Body Inline'] == 'Yes':
                        file_data['Thumbnail'] = check_in_embedded_media(file_found,
                                                                         f.read(),
                                                                         name=file_data['URI'].split('/')[-1],
                                                                         force_type=file_data['Content Type'],
                                                                         force_extension=file_data['URI'].split('.')[-1])
                    else:
                        file_data['Thumbnail'] = check_in_media(file_found+"-blob",
                                                               name=file_data['URI'].split('/')[-1],
                                                               force_type=file_data['Content Type'],
                                                               force_extension=file_data['URI'].split('.')[-1])

        except (FileNotFoundError, PermissionError, OSError, struct.error, ValueError, IndexError,
                OverflowError) as e:
            if research_mode:
                logfunc(f"Error processing {file_found}: {str(e)}")
        finally:
            # Append whatever data we have, even if it's incomplete
            # If header is a tuple (e.g., ('Timestamp', 'datetime')), use header[0] for the key
            row = tuple(file_data.get(header[0] if isinstance(header, tuple) else header, '')
                        for header in data_headers)
            fitted = tuple(sqlite_fit(value) for value in row)
            blanked += fitted != row
            results.add_row(fitted)

    if blanked:
        logfunc(f"WebKit Cache Records: {blanked} {'record' if blanked == 1 else 'records'} gave a number outside "
                "SQLite's signed 64-bit integer range (the layout was not read as expected); those cells are left blank.")

    results.set_source_path('\n'.join(sorted(source_dirs)))
    return results
