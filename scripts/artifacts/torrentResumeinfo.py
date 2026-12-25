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
                 "It is blank when the file has no info dictionary.",
        'paths': ('*/*.resume',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'cloud-download',
        'multiline_columns': ['Data']
    }
}

import bencoding
import hashlib
from scripts.ilapfuncs import (
    artifact_processor,
    convert_unix_ts_to_utc
    )


@artifact_processor
def torrent_resume_info(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        source_path = context.get_relative_path(file_found)

        try:
            with open(file_found, 'rb') as f:
                decodedDict = bencoding.bdecode(f.read())
        except (OSError, TypeError, ValueError):
            continue

        lines = []
        infohash = ''
        if b"info" in decodedDict:
            try:
                infohash = hashlib.sha1(bencoding.bencode(decodedDict[b"info"])).hexdigest()
            except (TypeError, ValueError):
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
        data_list.append((context.get_relative_path(file_found), infohash, '\n'.join(lines)))

    data_headers = ('File', 'InfoHash', 'Data')

    return data_headers, data_list, source_path
