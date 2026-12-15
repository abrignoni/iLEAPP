__artifacts_v2__ = {
    "firefoxCacheStorage": {
        "name": "Firefox - Cache Storage (Service Worker Cache)",
        "description": "Responses kept by websites in Firefox's DOM Cache Storage (the Cache API used by "
                       "service workers and progressive web apps such as Telegram Web). Each row of the "
                       "entries table in caches.sqlite is joined to its body file in the morgue folder; "
                       "the Snappy-framed body is decompressed, typed by its signature and hashed, and "
                       "images and videos are shown in the report.",
        "author": "@alifnurrohmans",
        "creation_date": "2026-12-15",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Firefox keeps one folder per website origin under storage/default, named after the "
                 "origin with '://' written as '+++' (for example https+++web.telegram.org). Under it, "
                 "cache/caches.sqlite lists the cached requests and cache/morgue/<n>/{uuid}.final holds "
                 "each response body, compressed with the Snappy framing format. The uuid is the "
                 "entry's response_body_id. Body files with no row in caches.sqlite are reported with "
                 "an empty Request URL. Response Date is the response's own Date header as sent by "
                 "the server, not the time Firefox stored it, and it is blank when the response has "
                 "no Date header: responses a web app builds itself and puts in the cache (Telegram "
                 "Web avatars and media) carry only a Content-Type, so on the BelkaCTF 6 sample "
                 "Response Date is filled on 39 of 353 rows. On that sample, which holds a single "
                 "origin, Origin, Method and HTTP Status were uniform (https://web.telegram.org, "
                 "GET, 200).",
        "paths": ('*/storage/default/*/cache/caches.sqlite*',
                  '*/storage/default/*/cache/morgue/*/*.final'),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "belkactf6_bogusbill": "Windows Firefox profile, origin https+++web.telegram.org | "
                                   "353 rows, 20 images",
        }
    }
}

import hashlib
import os
import sqlite3
from email.utils import parsedate_to_datetime

from scripts.ilapfuncs import artifact_processor, check_in_embedded_media, logfunc, \
    open_sqlite_db_readonly


def _snappy_raw(buf):
    '''Decompress one raw Snappy block (format_description.txt in google/snappy).'''
    pos = 0
    expected = 0
    shift = 0
    while True:                                   # uncompressed length, varint
        byte = buf[pos]
        pos += 1
        expected |= (byte & 0x7F) << shift
        shift += 7
        if not byte & 0x80:
            break
    out = bytearray()
    while pos < len(buf):
        tag = buf[pos]
        pos += 1
        element = tag & 0x03
        if element == 0:                          # literal
            length = tag >> 2
            if length >= 60:
                extra = length - 59
                length = int.from_bytes(buf[pos:pos + extra], 'little')
                pos += extra
            length += 1
            out += buf[pos:pos + length]
            pos += length
            continue
        if element == 1:                          # copy, 1-byte offset
            length = ((tag >> 2) & 0x07) + 4
            offset = ((tag >> 5) << 8) | buf[pos]
            pos += 1
        elif element == 2:                        # copy, 2-byte offset
            length = (tag >> 2) + 1
            offset = int.from_bytes(buf[pos:pos + 2], 'little')
            pos += 2
        else:                                     # copy, 4-byte offset
            length = (tag >> 2) + 1
            offset = int.from_bytes(buf[pos:pos + 4], 'little')
            pos += 4
        if offset == 0 or offset > len(out):
            raise ValueError('invalid Snappy copy offset')
        start = len(out) - offset
        if offset >= length:
            out += out[start:start + length]
        else:                                     # overlapping copy
            for i in range(length):
                out.append(out[start + i])
    if len(out) != expected:
        raise ValueError(f'Snappy block is {len(out)} bytes, header says {expected}')
    return bytes(out)


def _snappy_framed(buf):
    '''Decompress a Snappy framing-format stream (framing_format.txt in google/snappy).'''
    pos = 0
    out = bytearray()
    while pos + 4 <= len(buf):
        chunk_type = buf[pos]
        length = int.from_bytes(buf[pos + 1:pos + 4], 'little')
        chunk = buf[pos + 4:pos + 4 + length]
        pos += 4 + length
        if chunk_type == 0x00:                    # compressed data (4-byte CRC first)
            out += _snappy_raw(chunk[4:])
        elif chunk_type == 0x01:                  # uncompressed data (4-byte CRC first)
            out += chunk[4:]
        elif chunk_type == 0xFF:                  # stream identifier "sNaPpY"
            continue
        elif chunk_type <= 0x7F:                  # reserved unskippable chunk
            raise ValueError(f'unknown unskippable Snappy chunk 0x{chunk_type:02x}')
        # 0x80-0xFE: skippable chunks (padding and reserved)
    return bytes(out)


def _body_type(data):
    '''File type from the decoded body's signature, and whether the report can show it.'''
    if data[:3] == b'\xff\xd8\xff':
        return 'jpg', True
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return 'png', True
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'webp', True
    if data[:6] in (b'GIF87a', b'GIF89a'):
        return 'gif', True
    if data[4:8] == b'ftyp':
        return 'mp4', True
    if data[:4] == b'\x1a\x45\xdf\xa3':
        return 'webm', True
    if data[:2] == b'\x1f\x8b':
        return 'gz', False
    if data[:4] == b'wOF2':
        return 'woff2', False
    if data[:4] == b'\x00asm':
        return 'wasm', False
    return 'bin', False


def _origin_from_folder(folder):
    '''https+++web.telegram.org -> https://web.telegram.org (port suffix +443 -> :443).'''
    name = folder.split('^')[0]
    if '+++' not in name:
        return folder
    scheme, host = name.split('+++', 1)
    if '+' in host:
        host, port = host.rsplit('+', 1)
        if port.isdigit():
            host = f'{host}:{port}'
        else:
            host = f'{host}+{port}'
    return f'{scheme}://{host}'


def _cache_name(key):
    if isinstance(key, bytes):
        try:
            return key.decode('utf-16-le')
        except UnicodeDecodeError:
            return key.hex()
    return key or ''


def _response_date(value):
    if not value:
        return ''
    try:
        return parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        return value


@artifact_processor
def firefoxCacheStorage(context):
    files_found = context.get_files_found()
    databases = [f for f in files_found if os.path.basename(str(f)) == 'caches.sqlite']
    bodies = {}                                   # cache folder -> {uuid: body file}
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('.final'):
            cache_dir = os.path.dirname(os.path.dirname(os.path.dirname(file_found)))
            body_id = os.path.basename(file_found)[:-len('.final')].strip('{}').lower()
            bodies.setdefault(cache_dir, {})[body_id] = file_found

    query = '''
        SELECT
            entries.id,
            entries.request_method,
            entries.request_url_no_query || entries.request_url_query,
            entries.response_status,
            entries.response_body_id,
            storage.key,
            (SELECT value FROM response_headers
             WHERE response_headers.entry_id = entries.id AND lower(name) = 'date' LIMIT 1),
            (SELECT value FROM response_headers
             WHERE response_headers.entry_id = entries.id AND lower(name) = 'content-type' LIMIT 1)
        FROM entries
        LEFT JOIN storage ON storage.cache_id = entries.cache_id
        ORDER BY entries.id
    '''

    data_list = []
    sources = []
    for db_path in databases:
        db_path = str(db_path)
        cache_dir = os.path.dirname(db_path)
        origin = _origin_from_folder(os.path.basename(os.path.dirname(cache_dir)))
        body_files = dict(bodies.get(cache_dir, {}))
        sources.append(context.get_relative_path(db_path))
        try:
            db = open_sqlite_db_readonly(db_path)
            records = db.execute(query).fetchall()
            db.close()
        except sqlite3.Error as ex:
            logfunc(f'Firefox Cache Storage: cannot read {db_path}: {ex}')
            records = []

        rows = [(record, body_files.pop(str(record[4] or '').strip('{}').lower(), None))
                for record in records]
        # Body files that no entry points to, e.g. left behind after the entry was removed.
        rows += [((None, '', '', '', '{' + body_id + '}', None, None, None), path)
                 for body_id, path in sorted(body_files.items())]

        for record, body_path in rows:
            entry_id, method, url, status, body_id, key, date_header, content_type = record
            body_type = size = sha256 = media_ref = ''
            if body_path:
                try:
                    with open(body_path, 'rb') as body_file:
                        data = _snappy_framed(body_file.read())
                    body_type, showable = _body_type(data)
                    size = len(data)
                    sha256 = hashlib.sha256(data).hexdigest().upper()
                    if showable:
                        media_ref = check_in_embedded_media(
                            body_path, data, f"{str(body_id).strip('{}')}.{body_type}")
                except (OSError, ValueError, IndexError) as ex:
                    body_type = f'decode error: {ex}'
            data_list.append((
                _response_date(date_header), origin, _cache_name(key), method, url, status,
                content_type or '', body_type, size, sha256, media_ref or '',
                str(body_id or ''),
                context.get_relative_path(body_path) if body_path else 'body file not found',
                entry_id if entry_id is not None else ''))

    data_headers = (
        ('Response Date', 'datetime'), 'Origin', 'Cache Name', 'Method', 'Request URL',
        'HTTP Status', 'Content-Type', 'Decoded Type', 'Decoded Size (bytes)', 'SHA-256',
        ('Media', 'media'), 'Response Body ID', 'Body File', 'Entry ID')
    return data_headers, data_list, '\n'.join(sources)
