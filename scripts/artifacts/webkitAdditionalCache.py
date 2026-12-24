"""Additional WebKit stores outside the original NetworkCache artifact paths."""

import hashlib
import io
import json
import os
import re
import struct
from pathlib import Path
from urllib.parse import urlsplit

from scripts.ilapfuncs import (
    artifact_processor, check_in_embedded_media, check_in_media, logfunc,
)
from scripts.webkit_helpers import (
    OWNER_HEADERS, WebKitOwnerResolver, evidence_path, unix_timestamp,
)


__artifacts_v2__ = {
    'webkit_additional_cache_records': {
        'name': 'WebKit - Additional Cache Records',
        'description': 'Resource URLs and HTTP response metadata from additional WebKit '
                       'NetworkCache stores, including SafariViewService.',
        'author': '@ForensikITGmbH, Claude',
        'creation_date': '2026-10-12', 'last_update_date': '2026-12-24',
        'requirements': 'none', 'category': 'Browsers',
        'notes': ("Reads WebKit NetworkCache stores outside Library/Caches/WebKit/NetworkCache, which "
                 "WebKit Cache Records covers. Builds on NetworkCache research by @JamesHabben. A row "
                 "shows a cached resource, not a page visit or a link click. Timestamp (Unix seconds, "
                 "shown in UTC) is the device clock when WebKit built the entry: when a response or "
                 "redirect was stored, or when an entry was updated after a check with the server. It is "
                 "not necessarily the first load. In the cited WebKit source, Partition (as stored) is the"
                 " registrable domain of the top-level page's origin. It is empty when WebKit gives none, "
                 "as on 5 wilkerson_iphone16_ios26 rows. URI can be on another site, and the partition "
                 "does not show that the user chose to visit that site. Content Type is the MIME type "
                 "WebKit stored. It can differ from the one in HTTP Headers. Thumbnail is the cached body,"
                 " shown when Content Type starts with image/ and the record has a body. Header Hash "
                 "Status is the result of checking the stored response hash, done when the store's salt "
                 "was acquired. The stored body hash and the persistence checksums are not checked. Byte "
                 "Range held no value on the 28,971 rows of abe_ios16, dexter_ios18 and "
                 "wilkerson_iphone16_ios26. Storage versions 16 and 17 are decoded with the same layout; "
                 "the response hash matched on all 27,843 version 17 records of dexter_ios18 and "
                 "wilkerson_iphone16_ios26. Records of other versions are listed without decoded fields. "
                 "Web Data Store reads SafariViewService for a record under "
                 "SystemData/com.apple.SafariViewService in an app container, and is blank otherwise. "
                 "Outside a container, Container Type reads System service and Identifier is the folder "
                 "name when the folder under Library/WebKit or Library/Caches starts with com.; other "
                 "records there have blank owner columns, as on 421 dexter_ios18 rows under "
                 "Library/WebClips. More fields are shown in the module's research mode, off by default. "
                 "Sources: "
                 "https://github.com/WebKit/WebKit/blob/484500b2c078b29f80e12b8130c3f95ca698e2d3/Source/ "
                 "with WebKit/NetworkProcess/cache/NetworkCacheEntry.cpp#L43 and NetworkCache.cpp#L552 "
                 "(time), NetworkCacheStorage.cpp#L542 and #L571 (hashes), "
                 "WebCore/dom/ScriptExecutionContext.cpp#L653 and "
                 "WebCore/platform/network/ResourceRequestBase.cpp#L828 (partition), "
                 "WebCore/platform/WebCorePersistentCoders.cpp#L668 (response)."),
        'paths': (
            '*/NetworkCache/Version*/salt',
            '*/NetworkCache/Version*/Records/*/Resource/*',
            '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/[Cc]ontainers/Bundle/Application/*/*.app/Info.plist',
            '*/[Cc]ontainers/Bundle/Application/*/iTunesMetadata.plist',
        ),
        'output_types': 'standard', 'research_mode': False, 'artifact_icon': 'archive',
        'sample_data': {
            'abe_ios16': 'iOS 16.5 | 1128 rows | storage version 16',
            'ctf2020_ios12': 'iOS 12.4 | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | 11862 rows | storage version 17',
            'falken_ios26': 'iOS 26.2.1 | 385 rows | storage version 17',
            'felix23_ios16': 'iOS 16.5 | 27 rows | storage version 16',
            'felix_ios17': 'iOS 17.6.1 | 68 rows | storage version 16',
            'hc_ios17_2': 'iOS 17.2.1 | 222 rows | storage version 16',
            'hc_ios18_7': 'iOS 18.7.8 | 4 rows | storage version 17',
            'hexordia_ios1651': 'iOS 16.5.1 | 178 rows | storage version 16',
            'hickman_ios14': 'iOS 14.3 | 41 rows | storage version 16',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 346 rows | storage version 17',
            'iphone11_ios17': 'iOS 17.3 | 272 rows | storage version 16',
            'magnet_ios16': 'iOS 16.1.1 | 20 rows | storage version 16',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 15981 rows | storage version 17',
        },
    },
}

_VERSION_ROOT = re.compile(r'^(.*[/\\]NetworkCache[/\\]Version[^/\\]+)(?:[/\\]|$)')
_SUPPORTED_VERSIONS = (16, 17)
_MAX_STRING_BYTES = 16 * 1024 * 1024
_MAX_IMAGE_BYTES = 64 * 1024 * 1024

# Header is the storage version, Meta SHA1 and Body SHA1 are hashes of the store salt plus the data, Encoding Type is
# the text encoding name, and Has Cookie is Yes when a response header name contains cookie.
RESEARCH_HEADERS = (
    ('Timestamp', 'datetime'), 'Raw Timestamp',
    'Records Folder', 'File', 'Salt', 'Header', 'Partition (as stored)',
    'Partition Flag', 'Type', 'Type Flag', 'URI', 'URI Flag',
    'Filename', 'Foldername', 'Meta SHA1', 'Meta Size',
    'Body SHA1', 'Body Size', 'Is Body Inline', 'Metadata Checksum', 'Start of Meta',
    'Meta URI', 'Meta URI Flag', 'Content Type',
    'Content Type Flag', 'Expected Content Length', 'Encoding Type', 'Encoding Type Flag',
    'HTTP Status Text', 'HTTP Status Text Flag', 'HTTP Version', 'HTTP Version Flag',
    'HTTP Header Count', 'HTTP Headers', 'Has Cookie', 'Response Code', 'Other Trailing Data',
    'Full File Path', ('Thumbnail', 'media'),
)

_EXTRA_HEADERS = (
    'Byte Range', 'Header Hash Status', 'Parse Status', 'Cached Body File',
) + OWNER_HEADERS


class CacheDecodeError(ValueError):
    """A truncated or unsupported encoded field."""


class _Reader:
    def __init__(self, handle, end):
        self.handle, self.end = handle, end

    def read(self, size):
        if size < 0 or size > self.end - self.handle.tell():
            raise CacheDecodeError('Truncated field')
        data = self.handle.read(size)
        if len(data) != size:
            raise CacheDecodeError('Truncated field')
        return data

    def unpack(self, format_string):
        return struct.unpack(format_string, self.read(struct.calcsize(format_string)))[0]

    def string(self):
        length = self.unpack('<I')
        if length == 0xffffffff:
            return '', ''
        flag = self.read(1)
        if flag not in (b'\x00', b'\x01'):
            raise CacheDecodeError('Invalid string encoding flag')
        byte_length = length * (2 if flag == b'\x00' else 1)
        if byte_length > _MAX_STRING_BYTES:
            raise CacheDecodeError('String exceeds decoding limit')
        data = self.read(byte_length)
        encoding = 'utf-16-le' if flag == b'\x00' else 'latin-1'
        try:
            return data.decode(encoding), flag.hex()
        except UnicodeDecodeError as error:
            raise CacheDecodeError('Invalid UTF-16 string') from error


def read_vf(handle):
    """Read a persisted WebKit string without reading beyond the file."""
    position = handle.tell()
    handle.seek(0, os.SEEK_END)
    end = handle.tell()
    handle.seek(position)
    try:
        return _Reader(handle, end).string()
    except CacheDecodeError:
        return None, None


def cache_record_timestamp(timestamp):
    return unix_timestamp(timestamp)


def _records_folder(relative_path):
    """The name of the folder under Records that holds the record."""
    match = re.search(r'/Records/([^/]+)/Resource/[^/]+$', relative_path)
    return match[1] if match else ''


def _store_root(path):
    match = _VERSION_ROOT.match(str(path))
    return os.path.normcase(os.path.normpath(match[1])) if match else ''


def _response_fields(metadata, values):
    reader = _Reader(io.BytesIO(metadata), len(metadata))
    values['Start of Meta'] = reader.read(1).hex()
    for name in ('Meta URI', 'Content Type'):
        values[name], values[name + ' Flag'] = reader.string()
    values['Expected Content Length'] = reader.unpack('<q')
    for name in ('Encoding Type', 'HTTP Status Text', 'HTTP Version'):
        values[name], values[name + ' Flag'] = reader.string()
    count = reader.unpack('<Q')
    values['HTTP Header Count'] = count
    if count > 10000 or count * 10 > len(metadata) - reader.handle.tell():
        raise CacheDecodeError('Invalid HTTP header count')
    headers = {}
    for _ in range(count):
        key, _ = reader.string()
        value, _ = reader.string()
        headers[key] = value
    values['HTTP Headers'] = json.dumps(headers, ensure_ascii=False, sort_keys=True)
    values['Has Cookie'] = 'Yes' if any('cookie' in key.lower() for key in headers) else 'No'
    code = reader.unpack('<H')
    if not 100 <= code <= 599:
        raise CacheDecodeError('Invalid HTTP response status')
    values['Response Code'] = code
    values['Other Trailing Data'] = metadata[reader.handle.tell():].hex()


def _parse_record(path, salt):
    values = {'Parse Status': 'Decoded fields; persistence checksums not verified',
              'Header Hash Status': 'Not checked'}
    body_offset = None
    try:
        with open(path, 'rb') as handle:
            size = os.fstat(handle.fileno()).st_size
            reader = _Reader(handle, size)
            version = reader.unpack('<I')
            values['Header'] = version
            if version not in _SUPPORTED_VERSIONS:
                values['Parse Status'] = f'Unsupported cache version {version}'
                return values, None
            for name in ('Partition', 'Type', 'URI', 'Byte Range'):
                values[name], flag = reader.string()
                values[name + ' Flag'] = flag
            if values['Type'] != 'Resource':
                raise CacheDecodeError('Record type is not Resource')
            values['Filename'] = reader.read(20).hex()
            values['Foldername'] = reader.read(20).hex()
            raw_timestamp = reader.unpack('<d')
            values['Raw Timestamp'] = str(raw_timestamp)
            values['Timestamp'] = cache_record_timestamp(raw_timestamp)
            values['Meta SHA1'] = reader.read(20).hex()
            metadata_size = reader.unpack('<Q')
            values['Meta Size'] = metadata_size
            values['Body SHA1'] = reader.read(20).hex()
            values['Body Size'] = reader.unpack('<Q')
            inline = reader.unpack('<B')
            if inline not in (0, 1):
                raise CacheDecodeError('Invalid inline-body flag')
            values['Is Body Inline'] = 'Yes' if inline else 'No'
            values['Metadata Checksum'] = reader.read(20).hex()
            if metadata_size > _MAX_STRING_BYTES:
                raise CacheDecodeError('Response metadata exceeds decoding limit')
            metadata = reader.read(metadata_size)
            body_offset = handle.tell()
            if salt:
                digest = hashlib.sha1(salt + metadata).hexdigest()
                values['Header Hash Status'] = 'Verified' if digest == values['Meta SHA1'] else 'Mismatch'
            else:
                values['Header Hash Status'] = 'Salt not acquired'
            _response_fields(metadata, values)
            if inline and values['Body Size'] > size - body_offset:
                raise CacheDecodeError('Truncated inline body')
    except (OSError, CacheDecodeError, struct.error) as error:
        values['Parse Status'] = f'Partial: {error}'
    return values, body_offset


def _thumbnail(path, values, body_offset, context):
    external = str(path) + '-blob'
    if values.get('Is Body Inline') == 'No' and os.path.isfile(external):
        values['Cached Body File'] = evidence_path(context, external)
    content_type = values.get('Content Type', '')
    if not content_type.startswith('image/'):
        return None
    try:
        name = Path(urlsplit(values.get('URI', '')).path).name or Path(path).name
    except ValueError:
        name = Path(path).name
    try:
        if values.get('Is Body Inline') == 'Yes' and body_offset is not None:
            length = values.get('Body Size', 0)
            if 0 < length <= _MAX_IMAGE_BYTES and os.path.getsize(path) - body_offset >= length:
                with open(path, 'rb') as handle:
                    handle.seek(body_offset)
                    body = handle.read(length)
                return check_in_embedded_media(path, body, name=name, force_type=content_type)
        elif os.path.isfile(external) and os.path.getsize(external) <= _MAX_IMAGE_BYTES:
            return check_in_media(external, name=name, force_type=content_type)
    except (OSError, ValueError) as error:
        logfunc(f'Could not register WebKit image {evidence_path(context, path)}: {error}')
    return None


@artifact_processor
def webkit_additional_cache_records(context):
    files = tuple(dict.fromkeys(map(str, context.get_files_found())))
    resolver = WebKitOwnerResolver(context, files)
    research = context.get_artifact_info().get('research_mode', False)
    headers = RESEARCH_HEADERS if research else (
        ('Timestamp', 'datetime'), 'Raw Timestamp',
        'Records Folder', 'File', 'Salt', 'URI', 'Partition (as stored)',
        'Content Type', 'Body Size', 'Is Body Inline', 'HTTP Headers', 'Response Code',
        'Full File Path', ('Thumbnail', 'media'),
    )
    headers += _EXTRA_HEADERS
    result = context.create_artifact_result(headers=headers)
    salts, sources = {}, set()
    for path in files:
        if Path(path).name == 'salt' and _store_root(path):
            try:
                with open(path, 'rb') as handle:
                    salts[_store_root(path)] = handle.read(1024)
            except OSError as error:
                logfunc(f'Could not read WebKit salt {evidence_path(context, path)}: {error}')
    for path in sorted(files):
        normalized = path.replace('\\', '/')
        if '/Library/Caches/WebKit/NetworkCache/' in normalized:
            continue
        if not re.search(r'/NetworkCache/Version[^/]+/Records/[^/]+/Resource/[^/]+$', normalized):
            continue
        if path.endswith('-blob'):
            continue
        relative = evidence_path(context, path)
        sources.add(evidence_path(context, os.path.dirname(path)))
        salt = salts.get(_store_root(path), b'')
        values, body_offset = _parse_record(path, salt)
        values.update({'Records Folder': _records_folder(relative), 'File': Path(path).name,
                       'Salt': salt.hex(), 'Full File Path': relative,
                       'Partition (as stored)': values.get('Partition', '')})
        values['Thumbnail'] = _thumbnail(path, values, body_offset, context)
        values.update(zip(OWNER_HEADERS, resolver.resolve(path)))
        result.add_row(tuple(values.get(header[0] if isinstance(header, tuple) else header, '')
                             for header in headers))
    result.set_source_path('\n'.join(sorted(sources)))
    return result
