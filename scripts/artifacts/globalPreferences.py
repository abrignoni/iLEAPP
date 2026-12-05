__artifacts_v2__ = {
    "globalPreferences": {
        "name": "Global Preferences",
        "description": "Top-level keys and values of the mobile user's .GlobalPreferences.plist, as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per top-level key, sorted by key; nested values are shown as their text form, data "
                 "values as at most 64 bytes of hex followed by an ellipsis when longer. LDMGlobalEnabled is "
                 "the key MVT reads as the Lockdown Mode switch (Reference: MVT, "
                 "mvt/ios/modules/mixed/global_preferences.py, https://github.com/mvt-project/mvt); no Apple "
                 "source documents it, so it is reported as stored, and a missing key is not evidence that "
                 "Lockdown Mode was off. The Managed Preferences copy is not read. A file that is empty or "
                 "not a dictionary gives no row and is logged. Checked on a public iOS 17.3 full file system "
                 "image (13 keys); also seen on a private sample.",
        "paths": ('*/mobile/Library/Preferences/.GlobalPreferences.plist',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | .GlobalPreferences.plist | 13 rows"
        },
        "output_types": "standard",
        "artifact_icon": "settings"
    },
}

from scripts.ilapfuncs import artifact_processor, get_plist_file_content, logfunc


def _text(value):
    if isinstance(value, bytes):
        return value[:64].hex() + ('…' if len(value) > 64 else '')
    return str(value)


@artifact_processor
def globalPreferences(context):
    data_headers = ('Key', 'Value (as stored)')
    data_list, sources = [], []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict) or not plist:  # get_plist_file_content returns {} when it cannot read
            logfunc(f'Global Preferences: {context.get_relative_path(file_found)} not read: '
                    'empty or not a dictionary')
            continue
        data_list.extend((key, _text(plist[key])) for key in sorted(plist))
        sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
