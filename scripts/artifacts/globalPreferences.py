__artifacts_v2__ = {
    "globalPreferences": {
        "name": "Global Preferences",
        "description": "Top-level keys of the mobile user's .GlobalPreferences.plist, with each value's plist type and value",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per top-level key of each matched file, sorted by key within the file. When more than one file matches, the rows of each file follow one another and no column names the file; on abe_ios16 two files matched (2 and 12 rows) and one key appears in both with different values. Type is "
                 "the plist type of the value. Value shows booleans as true or false, dates in UTC "
                 "(plistlib reads them as UTC), data as at most 64 bytes of hex followed by an ellipsis "
                 "when longer, and arrays and dictionaries as JSON with the same rules applied inside "
                 "them. In a binary plist, a value the reader could not recover (a date out of range) has the type none (value not recovered) and an empty Value, or null inside an array or dictionary; the log records it. No tested image held one. LDMGlobalEnabled is the key MVT reads as "
                 "the Lockdown Mode switch (Reference: MVT, src/mvt/ios/modules/mixed/global_preferences.py, "
                 "https://github.com/mvt-project/mvt/blob/829becf8e7a34af64b3db33089d5b84b0917fdd5/src/mvt/ios/modules/mixed/global_preferences.py); "
                 "no Apple source consulted here documents it, and a missing key is not evidence that "
                 "Lockdown Mode was off. LDMGlobalEnabled was not present on the tested image, so its "
                 "handling was not exercised. The Managed Preferences copy is not read. A file that cannot be read as a plist, is empty or is not a dictionary gives no row and is logged. Run on a public iOS 17.3 full "
                 "file system image (13 keys).",
        "paths": ('*/mobile/Library/Preferences/.GlobalPreferences.plist',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | .GlobalPreferences.plist | 13 rows"
        },
        "output_types": "standard",
        "artifact_icon": "settings"
    },
}

import json
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, get_plist_file_content, logfunc

_TYPES = ((bool, 'boolean'), (int, 'integer'), (float, 'real'), (str, 'string'), (bytes, 'data'),
          (datetime, 'date'), (list, 'array'), (tuple, 'array'), (dict, 'dictionary'))


def _type(value):
    if value is None:
        return 'none (value not recovered)'
    for kind, name in _TYPES:
        if isinstance(value, kind):
            return name
    return type(value).__name__


def _plain(value):
    """The value in plist terms: dates in UTC, data as hex (64 bytes at most), at any depth."""
    if isinstance(value, bytes):
        return value[:64].hex() + ('…' if len(value) > 64 else '')
    if isinstance(value, datetime):
        if value.tzinfo is None:  # plistlib returns naive UTC
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def _text(value):
    if value is None:
        return ''
    if isinstance(value, (dict, list, tuple, bool)):
        return json.dumps(_plain(value), ensure_ascii=False)
    return str(_plain(value))


@artifact_processor
def globalPreferences(context):
    data_headers = ('Key', 'Type', 'Value')
    data_list, sources = [], []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict) or not plist:  # get_plist_file_content returns {} when it cannot read
            logfunc(f'Global Preferences: {context.get_relative_path(file_found)} not read: '
                    'empty or not a dictionary')
            continue
        data_list.extend((key, _type(plist[key]), _text(plist[key])) for key in sorted(plist))
        sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
