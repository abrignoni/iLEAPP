__artifacts_v2__ = {
    "webkit_cache_records": {
        "name": "WebKit Cache Records",
        "description": "WebKit Network Cache records of type Resource: address, partition, content type, size, "
                       "response headers and code, and the cached image when the record holds one",
        "author": "@JamesHabben, @G33KF, Claude",
        "creation_date": "2024-10-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per file in a Resource folder, except -blob body files and files whose name starts with "
                 "a dot. Other record types are not read. A row shows a cached resource, not that the user opened "
                 "it. Timestamp is an 8-byte double read as Unix seconds in UTC and is blank when the value is out"
                 " of range; what event it marks is not established. Apart from Partition, the record layout was "
                 "established through reverse engineering and is unverified against WebKit source. Data Container "
                 "GUID is the folder name after Containers/Data/Application in the record's path, and is blank for"
                 " a record elsewhere, such as in an app group. Records Folder is the name of the folder under "
                 "Records that holds the record. Partition (as stored) is the cache partition in the record's key."
                 " In WebKit source (commits 10a8519f of 2018, f2bb3952 of 2023 and 484500b2 of 2024) it is the "
                 "registrable domain of the top-level page's origin when WebKit partitions the cache, which "
                 "depends on the storage blocking policy, and empty otherwise. It is also blank when the record's "
                 "type does not read as Resource. The URI can be on another site. The partition does not show that"
                 " the user chose to visit that site. HTTP Headers is JSON sorted by header name, not in the "
                 "stored order. If a name repeats, only its last value is shown. Above 100 headers they are not "
                 "read and the cell says so. Thumbnail is the cached body itself (HEIC is "
                 "converted for display when it can be; otherwise the body is attached as stored), "
                 "filled only when Content Type starts with image/. Its type comes from the first bytes of the "
                 "body; SVG has no signature and is accepted when Content Type says SVG, the first 8,192 bytes "
                 "hold an svg tag and the body does not start as an HTML page. It is blank when the body is empty,"
                 " missing, not reached or not a recognized image; the log counts these. On ctf2020_ios12 every "
                 "separate body file holds the same 8 bytes, which are not an image, so those rows have no "
                 "thumbnail. A record the module cannot read to the end is still reported with the fields read "
                 "before that point, so blank cells can mean the read stopped. When the metadata size points past "
                 "the end of the file, Response Code and the remaining metadata fields stay blank. A number "
                 "outside SQLite's signed 64-bit integer range is left blank and the log counts these records. "
                 "Salt is shown as hex. It comes from the record's own NetworkCache Version folder and is blank "
                 "when that folder has none. Undeciphered fields (U1 to U8) are shown only in the module's "
                 "research mode, which is off by default.",
        "paths": (
            '*/Library/Caches/WebKit/NetworkCache/Version*/salt',
            '*/Library/Caches/WebKit/NetworkCache/Version*/Records/*/Resource/*',
        ),
        "output_types": "standard",
        "research_mode": False,  # Set to True to include all fields
        "artifact_icon": "archive",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 12548 rows",
            "dexter_ios18": "iOS 18.3.2 | 4564 rows",
            "felix_ios17": "iOS 17.6.1 | 948 rows",
            "fsfull002_ios17": "iOS 17.1 | com.apple.mobilesafari, Instagram 282.0, Text Me - Phone Call + Texting 3.35.9 | 304 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3245 rows",
            "iphone11_ios17": "iOS 17.3 | 4320 rows",
            "iphone12_ios18": "iOS 18.7 | 1544 rows",
            "iphone14plus_ios18": "iOS 18.0 | 603 rows",
            "otto_ios17": "iOS 17.5.1 | 4579 rows",
            "abe_ios16": "iOS 16.5 | 9966 rows",
            "felix23_ios16": "iOS 16.5 | 810 rows",
            "hickman_ios13": "iOS 13.3.1 | 1647 rows",
            "hickman_ios14": "iOS 14.3 | 1026 rows",
            "jess_ios15": "iOS 15.0.2 | 2096 rows",
            "magnet_ios16": "iOS 16.1.1 | 1171 rows",
        }
    }
}

# Partition: WebKit commits 10a8519fbf8422f0a818a34e2f7d0d9c9ef16b5a (2018-07-14, cache version 13),
# f2bb39526249c3f49179957c0f39eb9bf0219d82 (2023-07-14, version 16) and
# 484500b2c078b29f80e12b8130c3f95ca698e2d3 (2024-05-30, version 17). Under Source/WebCore: page/SecurityOrigin.cpp and
# dom/ScriptExecutionContext.cpp (domainForCachePartition), platform/network/ResourceRequestBase.cpp (partitionName).
# Under Source/WebKit/NetworkProcess/cache: NetworkCache.cpp (makeCacheKey) and NetworkCacheKey.cpp, where the Records
# folder name is SHA-1 of the salt and the partition, followed by a NUL byte before version 17.

import os
import struct
import json
from datetime import datetime, timezone
from collections import Counter, OrderedDict
from scripts.filetype import get_signature_bytes, guess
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
    """The data container GUID and the Records folder name from a record's evidence path"""
    parts = file_path.replace('\\', '/').split('/')
    container_guid = ''
    records_folder = ''

    for i, part in enumerate(parts):
        if part == 'Application' and i + 1 < len(parts):
            container_guid = parts[i + 1]
        elif part == 'Records' and i + 1 < len(parts):
            records_folder = parts[i + 1]

    return container_guid, records_folder

def version_dir(record_path):
    """The NetworkCache Version folder of a record (Version*/Records/<id>/Resource/<file>), where its salt file is."""
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.normpath(record_path)))))


RESEARCH_HEADERS = (
    ('Timestamp', 'datetime'),
    'Data Container GUID', 'Records Folder', 'File', 'Salt', 'Header', 'Partition (as stored)',
    'Partition Flag', 'Type', 'Type Flag', 'URI', 'URI Flag', 
    'Marker', 'Filename', 'Foldername', 'Meta SHA1',
    'Meta Size', 'Body SHA1', 'Body Size', 'Is Body Inline', 
    'Unknown Hash', 'Start of Meta', 'Meta URI', 'Meta URI Flag', 
    'Marker Content Type', 'Content Type', 'Content Type Flag', 
    'Body Size 2', 'Marker2', 'Encoding Type', 'Encoding Type Flag', 
    'Encoding Pad', 'Encoding Pad Flag', 'HTTP Type', 'HTTP Type Flag', 
    'HTTP Header Count', 'HTTP Headers', 'Has Cookie', 'Response Code', 
    'U1', 'U2', 'U3', 'U4', 'U5', 'U6', 'U7', 'U8', 'Other Trailing Data', 
    'Trailing Size', 'Trailing Hash', 'Full File Path', ('Thumbnail', 'media')
)

SQLITE_INT_MIN, SQLITE_INT_MAX = -2**63, 2**63 - 1


def sqlite_fit(value):
    """The value, or '' for an int SQLite cannot store as an INTEGER (it would fail the artifact's insert)."""
    if isinstance(value, int) and not SQLITE_INT_MIN <= value <= SQLITE_INT_MAX:
        return ''
    return value


def read_trailing_fields(f, file_data, metadata_end, headers_read):
    """Read the trailing fields and leave the stream at the inline body."""
    if headers_read:
        remaining_bytes = metadata_end - f.tell() - 20
        other_trailing_data = f.read(remaining_bytes)
    else:
        f.seek(metadata_end - 92)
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


def image_type(head, content_type):
    """The MIME type and extension of an image from its first bytes, or None when they are not a known image.

    The declared content type decides only SVG, which is text and has no signature.
    """
    kind = guess(head)
    if kind and kind.mime.startswith('image/'):
        return kind.mime, kind.extension
    if head[:4] == b'\x00\x00\x02\x00' and head[4:6] != b'\x00\x00':  # Windows cursor: type 2, image count
        return 'image/vnd.microsoft.icon', 'cur'
    text = bytes(head).lstrip().lower()
    if (content_type.startswith('image/svg+xml') and b'<svg' in text
            and not text.startswith((b'<!doctype html', b'<html'))):
        return 'image/svg+xml', 'svg'
    return None


def check_in_image(record_path, file_data, body):
    """Check in a record's image: (media reference, None), or ('', why the record has none).

    body is None when the body is not inline or could not be reached.
    """
    blob = record_path + '-blob'
    if file_data['Is Body Inline'] == 'No':
        if not os.path.isfile(blob):
            return '', 'body file missing'
        head = get_signature_bytes(blob)
    elif body is None:
        return '', 'body not reached'
    else:
        head = body[:8192]
    if not head:
        return '', 'empty body'
    found = image_type(head, file_data['Content Type'])
    if not found:
        return '', 'body not a recognized image'
    options = {'name': file_data['URI'].split('/')[-1], 'force_type': found[0], 'force_extension': found[1]}
    if body is None:
        return check_in_media(blob, **options), None
    return check_in_embedded_media(record_path, body, **options), None


@artifact_processor
def webkit_cache_records(context):
    source_dirs = set()
    salts_by_folder = {}
    blanked = 0
    no_image = Counter()
    research_mode = context.get_artifact_info().get("research_mode", False)
    data_headers = (
        ('Timestamp', 'datetime'), 'Data Container GUID', 'Records Folder', 'File', 'Salt', 'URI',
        'Partition (as stored)', 'Content Type', 'Body Size', 'Is Body Inline', 'HTTP Headers', 'Response Code', 
        'Full File Path', ('Thumbnail', 'media')
    )
    if research_mode:
        data_headers = RESEARCH_HEADERS

    results = context.create_artifact_result(
        headers=data_headers,
    )

    for file_found in sorted(context.get_files_found(), key=lambda p: not p.endswith('salt')):
        if os.path.isdir(file_found):
            continue
        if file_found.endswith('salt'):
            try:
                with open(file_found, 'rb') as salt_file:
                    salt_value = salt_file.read()
                    salts_by_folder[os.path.dirname(os.path.normpath(file_found))] = salt_value
            except OSError as e:
                logfunc(f"Error reading salt file {file_found}: {str(e)}")
            continue
        # -blob files hold the body of a record; a dot-named file is not a cache record
        if file_found.endswith('-blob') or os.path.basename(file_found).startswith('.'):
            continue
        source_dirs.add(os.path.dirname(file_found))
        if research_mode:
            logfunc(f"Processing {file_found}")
        relative_path = context.get_relative_path(file_found)
        container_guid, records_folder = extract_path_info(relative_path)
        file_data = {
            'Data Container GUID': container_guid,
            'Records Folder': records_folder,
            'File': os.path.basename(file_found),
            'Salt': salts_by_folder.get(version_dir(file_found), b'').hex(),
            'Full File Path': relative_path
        }
        try:
            with open(file_found, 'rb') as f:
                file_data['Header'] = struct.unpack('<I', f.read(4))[0]
                partition, file_data['Partition Flag'] = read_vf(f)
                file_data['Type'], file_data['Type Flag'] = read_vf(f)
                if file_data['Type'] == 'Resource':  # a damaged record gives other text here
                    file_data['Partition (as stored)'] = partition
                file_data['URI'], file_data['URI Flag'] = read_vf(f)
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

                metadata_end = start_of_meta_pos + file_data['Meta Size']
                complete_metadata = metadata_end <= os.fstat(f.fileno()).st_size
                if complete_metadata:
                    read_trailing_fields(f, file_data, metadata_end, headers_read)

                if file_data['Content Type'].startswith('image/'):
                    body = f.read() if file_data['Is Body Inline'] == 'Yes' and complete_metadata else None
                    file_data['Thumbnail'], problem = check_in_image(file_found, file_data, body)
                    if problem:
                        no_image[problem] += 1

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

    if no_image:
        logfunc('WebKit Cache Records: image records without a thumbnail: '
                + ', '.join(f'{count} {reason}' for reason, count in sorted(no_image.items())))

    if blanked:
        logfunc(f"WebKit Cache Records: {blanked} {'record' if blanked == 1 else 'records'} gave a number outside "
                "SQLite's signed 64-bit integer range; those cells are left blank.")

    results.set_source_path('\n'.join(sorted(source_dirs)))
    return results
