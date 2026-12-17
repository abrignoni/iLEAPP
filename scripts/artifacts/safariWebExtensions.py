__artifacts_v2__ = {
    "safariWebExtensions": {
        "name": "Safari Browser - Web Extensions",
        "description": "Safari web extensions listed in Safari's WebExtensions/Extensions.plist, with when each "
                       "was first listed, its on or off state and when that last changed, when its app was "
                       "removed, and the permissions and sites it asked for, was granted or was denied, with the "
                       "end date stored for each grant or denial.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per key in Safari's Extensions.plist. The key is the extension's bundle identifier "
                 "followed by its team identifier in parentheses, split into Extension ID and Team ID; a Team ID "
                 "of None was written for an unsigned development build. The meanings below come from a "
                 "known-data run on an iPhone 16 simulator on iOS 27.2 with one unsigned test extension "
                 "(2026-12-17); a store extension on a real device was not tested. Installing the extension's "
                 "app wrote no entry. The entry was written when Settings first listed the extension, so Added "
                 "is that time, not the install time. Switching the extension on set Enabled and Enabled Changed; "
                 "switching it off set Enabled to false and a new Enabled Changed and kept every grant. Deleting "
                 "the app kept the entry and set Removed; reinstalling cleared Removed and kept Added and the "
                 "grants. Last Interaction was set when a site was granted from Safari's page menu. The date "
                 "stored beside each granted or denied permission or site is when that grant or denial ends: "
                 "Allow for One Day stored the grant time plus 24 hours, and a permanent Allow or Deny stored "
                 "4001-01-01, which is NSDate distantFuture and is shown as no end date. Enabled, Enabled by "
                 "User, Enabled Changed, Removed and Last Interaction are blank when the entry has no such key; "
                 "on the tested public images the entries held no Enabled key, and why is not established. "
                 "OpenedPerSitePopover, HasAbilityToInjectContentIntoWebpages and RequestsTracking are not "
                 "reported because their meaning is not established. The extension's own stored data is in the "
                 "Safari Browser - Web Extension Storage artifact; it was kept after the app was deleted. On the "
                 "tested public images each list held one extension; Denied Permissions and Denied Sites held "
                 "no value on any of their rows, Granted Sites none either, and Granted Permissions was empty "
                 "on adams_iphone12mini.",
        "paths": ("*/Library/Safari/WebExtensions/Extensions.plist",),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    },
    "safariWebExtensionStorage": {
        "name": "Safari Browser - Web Extension Storage",
        "description": "Keys and values that web extensions saved with browser.storage.local, read from the "
                       "LocalStorage.db in each extension's WebKit WebExtensions folder, with the extension name "
                       "and version from the State.plist beside it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per row of the extension_storage table (key, value) in LocalStorage.db under "
                 "Library/WebKit/<data store>/WebExtensions/Default/<extension>/. Safari keeps these under "
                 "WebKit/com.apple.mobilesafari; an app that runs WebKit extensions itself keeps them under "
                 "WebKit/WebExtensions. Extension ID is the folder name as stored: for Safari the bundle "
                 "identifier and team identifier, for other apps an identifier the app chose. Name and Version "
                 "are LastSeenDisplayName and LastSeenVersion from the State.plist in the same folder, blank when "
                 "it is absent. Value is reported as stored, the JSON text of what the extension saved under that "
                 "key. Any times inside a value are the extension's own; in the known-data run (iPhone 16 "
                 "simulator, iOS 27.2, one unsigned test extension that saved each page it saw) they were when "
                 "the extension's script ran, which was the time a site was granted or the extension was switched "
                 "back on, not only when a page loaded. In that run the folder and its rows were kept after the "
                 "extension was switched off and after its app was deleted. The database is read with its -wal. "
                 "A folder with a State.plist and no LocalStorage.db makes no row: on hc_ios18_7 and hc_ios26 "
                 "DuckDuckGo's own WebExtensions folders held State.plist files and no LocalStorage.db, "
                 "and no tested public image held a LocalStorage.db, so every column of this artifact is "
                 "measured only on the simulator image.",
        "paths": ("*/Library/WebKit/*WebExtensions/Default/*/LocalStorage.db*",
                  "*/Library/WebKit/*WebExtensions/Default/*/State.plist"),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    },
}

import os
import re
from datetime import datetime

from scripts.ilapfuncs import (artifact_processor, convert_plist_date_to_utc, get_plist_file_content,
                               get_sqlite_db_records, logfunc)

# NSDate distantFuture, which Safari stores as the end date of a grant or denial with no end.
DISTANT_FUTURE = datetime(4001, 1, 1)
KEY_RE = re.compile(r'^(.*) \(([^()]*)\)$')


def _date(value):
    return convert_plist_date_to_utc(value) if isinstance(value, datetime) else ''


def _yes_no(value):
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    return '' if value is None else str(value)


def _ends(entries):
    '''A granted or revoked dictionary: name -> end date, one per line.'''
    if not isinstance(entries, dict):
        return '' if entries is None else str(entries)
    lines = []
    for name in sorted(entries, key=str):
        end = entries[name]
        if isinstance(end, datetime) and end.replace(tzinfo=None) == DISTANT_FUTURE:
            when = 'no end date'
        elif isinstance(end, datetime):
            when = 'until ' + convert_plist_date_to_utc(end).strftime('%Y-%m-%d %H:%M:%S UTC')
        else:
            when = str(end)
        lines.append(f'{name} ({when})')
    return '\n'.join(lines)


def _list(values):
    if isinstance(values, (list, tuple)):
        return '\n'.join(str(v) for v in values)
    return '' if values is None else str(values)


@artifact_processor
def safariWebExtensions(context):
    data_list = []
    sources = []
    for file_found in sorted(str(f) for f in context.get_files_found()):
        if not file_found.endswith('Extensions.plist'):
            continue
        sources.append(file_found)
        content = get_plist_file_content(file_found)
        if not isinstance(content, dict):
            logfunc(f'Safari web extensions: {file_found} is not a dictionary plist')
            continue
        for key in sorted(content, key=str):
            entry = content[key]
            if not isinstance(entry, dict):
                logfunc(f'Safari web extensions: entry {key!r} is not a dictionary, skipped')
                continue
            match = KEY_RE.match(str(key))
            ext_id, team = (match.group(1), match.group(2)) if match else (str(key), '')
            data_list.append((
                _date(entry.get('AddedDate')),
                _date(entry.get('EnabledModificationDate')),
                _date(entry.get('RemovedDate')),
                _date(entry.get('LastInteractionDate')),
                ext_id,
                team,
                _yes_no(entry.get('Enabled')),
                _yes_no(entry.get('EnabledByUserGesture')),
                _list(entry.get('Permissions')),
                _list(entry.get('AccessibleOrigins')),
                _ends(entry.get('GrantedPermissions')),
                _ends(entry.get('GrantedPermissionOrigins')),
                _ends(entry.get('RevokedPermissions')),
                _ends(entry.get('RevokedPermissionOrigins')),
            ))

    data_headers = (
        ('Added', 'datetime'), ('Enabled Changed', 'datetime'), ('Removed', 'datetime'),
        ('Last Interaction', 'datetime'), 'Extension ID', 'Team ID', 'Enabled', 'Enabled by User',
        'Requested Permissions', 'Requested Sites', 'Granted Permissions', 'Granted Sites',
        'Denied Permissions', 'Denied Sites')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def safariWebExtensionStorage(context):
    folders = {}
    for file_found in sorted(str(f) for f in context.get_files_found()):
        folder, name = os.path.split(file_found)
        if name == 'LocalStorage.db' or name == 'State.plist':
            folders.setdefault(folder, {})[name] = file_found

    data_list = []
    sources = []
    for folder in sorted(folders):
        files = folders[folder]
        database = files.get('LocalStorage.db')
        if not database:
            continue
        ext_id = os.path.basename(folder)
        display_name = version = ''
        state_path = files.get('State.plist')
        if state_path:
            state = get_plist_file_content(state_path)
            if isinstance(state, dict):
                display_name = str(state.get('LastSeenDisplayName') or '')
                version = str(state.get('LastSeenVersion') or '')
            sources.append(state_path)
        sources.append(database)
        for row in get_sqlite_db_records(database, 'SELECT key, value FROM extension_storage'):
            value = row['value']
            if isinstance(value, bytes):
                value = value.decode('utf-8', 'replace')
            data_list.append((ext_id, display_name, version, row['key'], value))

    data_headers = ('Extension ID', 'Name', 'Version', 'Key', 'Value')
    return data_headers, data_list, '\n'.join(sources)
