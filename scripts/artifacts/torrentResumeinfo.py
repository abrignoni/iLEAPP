__artifacts_v2__ = {
    'torrent_resume_info': {
        'name': 'BitTorrent Resume Info',
        'description': 'Lists the keys and values of bencoded .resume files, leaving out pieces.',
        'author': '@AlexisBrignoni',
        'creation_date': '2023-03-27',
        'last_update_date': '2026-12-24',
        'requirements': 'bencoding',
        'category': 'Cloud & Files',
        'notes': "InfoHash is the SHA-1 of the file's info dictionary, encoded again by this parser. "
                 "It is blank when the file has no info dictionary or that dictionary cannot be encoded again. A file that cannot be read as a "
                 "bencoded dictionary with text keys, or whose info value is not a dictionary, is named in the run log and produces no row.",
        'paths': ('*/*.resume',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'cloud-download',
        'multiline_columns': ['Data']
    }
}

import bencoding
import hashlib

from bencoding.decoder import DecoderError
from bencoding.encoder import EncoderError

from scripts.ilapfuncs import (
    artifact_processor,
    convert_unix_ts_to_utc,
    logfunc
    )


def _read(file_found):
    """The info hash and the other keys, one per line, of a bencoded .resume file."""
    with open(file_found, 'rb') as f:
        decodedDict = bencoding.bdecode(f.read())
    if not isinstance(decodedDict, dict):
        raise ValueError('not a bencoded dictionary')

    lines = []
    infohash = ''
    if b"info" in decodedDict:
        try:
            infohash = hashlib.sha1(bencoding.bencode(decodedDict[b"info"])).hexdigest()
        except (EncoderError, TypeError, ValueError):
            infohash = ''

    for key, value in decodedDict.items():
        key_str = key.decode('utf-8', 'ignore')
        if key_str == 'info':
            for x, y in value.items():
                x_str = x.decode('utf-8', 'ignore')
                if x_str == 'pieces':
                    pass
                else:
                    lines.append(f"{x_str}: {'' if y is None else y}")
        elif key_str == 'pieces':
            pass
        elif key_str == 'creation date':
            ts_val = convert_unix_ts_to_utc(value)
            lines.append(f"{key_str}: {'' if ts_val is None else ts_val}")
        else:
            lines.append(f"{key_str}: {'' if value is None else value}")
    return infohash, '\n'.join(lines)


@artifact_processor
def torrent_resume_info(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        source_path = context.get_relative_path(file_found)

        try:
            infohash, data = _read(file_found)
        except (DecoderError, OSError, TypeError, ValueError, AttributeError, OverflowError) as ex:
            logfunc(f'Could not read {context.get_relative_path(file_found)}: {ex}')
            continue
        data_list.append((context.get_relative_path(file_found), infohash, data))

    data_headers = ('File', 'InfoHash', 'Data')

    return data_headers, data_list, source_path
