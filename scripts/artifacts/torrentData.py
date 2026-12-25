""" torrentData """
__artifacts_v2__ = {
    'torrent_data': {
        'name': 'BitTorrent Data',
        'description': 'Parses .torrent files to extract metadata and file lists.',
        'author': '@AlexisBrignoni',
        'creation_date': '2023-03-27',
        'last_update_date': '2026-12-24',
        'requirements': 'bencoding',
        'category': 'Cloud & Files',
        'notes': "Info Hash is the SHA-1 of the file's info dictionary, encoded again by this parser.",
        'paths': ('*/*.torrent',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'cloud-download',
        'multiline_columns': ['Data']
    }
}

import hashlib
import bencoding
from bencoding.decoder import DecoderError

from scripts.ilapfuncs import (
    artifact_processor,
    logfunc,
    convert_unix_ts_to_utc
)


def _decode_torrent_value(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'ignore')
    return str(value)


@artifact_processor
def torrent_data(context):
    """ see artifact description"""
    files_found = context.get_files_found()
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        source_path = file_found

        try:
            with open(file_found, 'rb') as f:
                encoded_data = f.read()

            decoded_dict = bencoding.bdecode(encoded_data)

            lines = []
            infohash = ''

            try:
                if b"info" in decoded_dict:
                    infoh = hashlib.sha1(bencoding.bencode(decoded_dict[b"info"])).hexdigest()
                    infohash = infoh.upper()
            except (KeyError, TypeError, ValueError):
                infohash = ''

            torrentname = ''

            for key, value in decoded_dict.items():
                key_str = _decode_torrent_value(key)

                if key_str == 'info':
                    for x, y in value.items():
                        x_str = _decode_torrent_value(x)

                        if x_str == 'pieces':
                            continue
                        elif x_str == 'files':
                            for file_item in y:
                                path_str = ''
                                size_str = ''

                                if b'path' in file_item:
                                    try:
                                        path_parts = [_decode_torrent_value(p) for p in file_item[b'path']]
                                        path_str = '/'.join(path_parts)
                                    except (AttributeError, TypeError):
                                        path_str = _decode_torrent_value(file_item[b'path'])

                                if b'length' in file_item:
                                    size_str = str(file_item[b'length'])

                                lines.append(f'Path: {path_str}, Size: {size_str}')

                        elif x_str == 'name':
                            name_val = _decode_torrent_value(y)
                            torrentname = name_val
                            lines.append(f'Name: {name_val}')

                        elif x_str == 'length':
                            size_val = str(y)
                            lines.append(f'Single File Size: {size_val} bytes')

                        else:
                            val_str = _decode_torrent_value(y)
                            lines.append(f'{x_str}: {val_str}')

                elif key_str == 'pieces':
                    continue

                elif key_str == 'creation date':
                    ts_obj = convert_unix_ts_to_utc(value)
                    lines.append(f'{key_str}: {ts_obj}')

                else:
                    val_str = _decode_torrent_value(value)
                    lines.append(f'{key_str}: {val_str}')

            relative_path = context.get_relative_path(file_found)
            data_list.append((torrentname, infohash, '\n'.join(lines), relative_path))

        except (DecoderError, OSError, TypeError, ValueError) as e:
            logfunc(f"Error parsing torrent {file_found}: {str(e)}")

    data_headers = ('Torrent Name', 'Info Hash', 'Data', 'Source File')

    if not data_list:
        logfunc('No Torrent data found')
        return data_headers, [], source_path

    return data_headers, data_list, source_path
