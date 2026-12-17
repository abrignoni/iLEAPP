__artifacts_v2__ = {
    "safariWebExtensions": {
        "name": "Safari Browser - Web Extensions",
        "description": "Safari web extensions listed in Safari's WebExtensions/Extensions.plist, with the Added "
                       "date stored for each, its on or off state and when that last changed, when its app was "
                       "removed, and the permissions and sites it asked for, was granted or was denied, with the "
                       "end date stored for each grant or denial.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per key in Safari's Extensions.plist. Safari's main list is read, and a list under "
                 "Safari/Profiles/<profile>/WebExtensions if one exists; Profile is blank for the main list and "
                 "holds the profile folder name otherwise. No tested image held a profile list (felix_ios17 had "
                 "an empty profile WebExtensions folder). The key is the extension's bundle identifier followed "
                 "by a value in parentheses, split into Extension ID and Team ID. On the tested public images "
                 "that value has the shape of an Apple team identifier, and no source for it was found; it was "
                 "None for the unsigned development build in the known-data run. The meanings below come from "
                 "that run, on an iPhone 16 simulator on iOS 27.2 with one unsigned test extension "
                 "(2026-12-17); a store extension on a real device was not tested. No entry existed right after "
                 "the extension's app was installed. The entry first appeared in the capture taken after "
                 "Settings showed the extension list, with an Added time 11 minutes after the install, so Added "
                 "was not the install time in that run; what triggers the write was not isolated. Switching the "
                 "extension on set Enabled and Enabled Changed; switching it off set Enabled to false and a new "
                 "Enabled Changed and kept every grant. Deleting the app kept the entry and set Removed; "
                 "reinstalling cleared Removed and kept Added and the grants. Last Interaction first appeared "
                 "after a site was granted from Safari's page menu, with the time of that grant; Deny and Allow "
                 "in Settings did not change it, and other actions were not tested. The date stored beside each "
                 "granted or denied permission or site is when that grant or denial ends "
                 "(https://github.com/WebKit/WebKit/blob/1a329f367bc46baf79c8bfc185bf8095299a5e76/Source/WebKit/UIProcess/API/Cocoa/WKWebExtensionContext.h#L253-L290): Allow for One Day from the page menu stored the grant "
                 "time plus 24 hours, and Allow or Deny chosen in Settings stored 4001-01-01, which is NSDate "
                 "distantFuture and is shown as no end date. No capture or tested image held a denied permission, "
                 "so Denied Permissions is unexercised. Enabled, Enabled by User, Enabled Changed, Removed and "
                 "Last Interaction are blank when the entry has no such key; on adams_iphone12mini, "
                 "dexter_ios18, falken_ios26 and hill_iphone15pro_ios26 the entries held none of these keys, and "
                 "why is not established. OpenedPerSitePopover, HasAbilityToInjectContentIntoWebpages and "
                 "RequestsTracking are not reported because their meaning is not established. On those four "
                 "images each list held one extension; Denied Permissions, Denied Sites and Granted Sites held "
                 "no value on any of their rows, and Granted Permissions was empty on adams_iphone12mini. The "
                 "extension's own stored data is in the WebKit - Web Extension Storage artifact; in the "
                 "known-data run it was kept after the app was deleted.",
        "paths": ("*/Library/Safari/WebExtensions/Extensions.plist",
                  "*/Library/Safari/Profiles/*/WebExtensions/Extensions.plist"),
        "output_types": "standard",
        "multiline_columns": ("Requested Permissions", "Requested Sites", "Granted Permissions",
                              "Granted Sites", "Denied Permissions", "Denied Sites"),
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
            "ios27_sim_safari_webext_known_20261217": "iOS 27.2 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    },
    "webkitWebExtensionStorage": {
        "name": "WebKit - Web Extension Storage",
        "description": "Keys and values that web extensions run by Safari or by another app through WebKit saved "
                       "with browser.storage.local or browser.storage.sync, read from LocalStorage.db and "
                       "SyncStorage.db in each extension's WebKit WebExtensions folder, with the app whose "
                       "container holds the store and the extension name and version from the State.plist beside it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per row of the extension_storage table (key, value) in LocalStorage.db "
                 "(browser.storage.local) or SyncStorage.db (browser.storage.sync), as WebKit names them "
                 "(https://github.com/WebKit/WebKit/blob/1a329f367bc46baf79c8bfc185bf8095299a5e76/Source/WebKit/UIProcess/Extensions/WebExtensionStorageSQLiteStore.cpp#L420-L425, "
                 "table at L368); Area says which. App is the bundle identifier recorded in the container's "
                 ".com.apple.mobile_container_manager.metadata.plist, blank when that file is absent; on the "
                 "simulator image it was com.apple.mobilesafari. No SyncStorage.db was "
                 "seen on any tested image, so that file is read with the same query and is unexercised. WebKit "
                 "keeps an extension's folder under Library/WebKit/WebExtensions/<store>/ or "
                 "Library/WebKit/<bundle identifier>/WebExtensions/<store>/, choosing by whether the process has "
                 "a container (https://github.com/WebKit/WebKit/blob/1a329f367bc46baf79c8bfc185bf8095299a5e76/Source/WebKit/UIProcess/Extensions/Cocoa/WebExtensionControllerConfigurationCocoa.mm#L42-L54); "
                 "both are read. On the "
                 "simulator Safari kept these under WebKit/com.apple.mobilesafari/WebExtensions/Default. On "
                 "hc_ios18_7 and hc_ios26 an app's own extensions were under WebKit/WebExtensions/Default. Where "
                 "Safari keeps them on a real device is not established. Extension Folder is the extension's "
                 "folder name as stored: on the simulator Safari's folder name was the same text as the "
                 "Extensions.plist key (Extension ID plus Team ID in parentheses in the Safari Browser - Web "
                 "Extensions artifact); for the app on hc_ios18_7 and hc_ios26 it was UUID-shaped, which WebKit "
                 "generates unless the app sets its own. Name and Version are LastSeenDisplayName and "
                 "LastSeenVersion from the State.plist in the same folder, blank when it or the key is absent. "
                 "Source File is the database's path in the extraction, kept because App and Extension Folder "
                 "do not separate two stores of one app (WebExtensions/Default and a store named by a UUID) or "
                 "rows whose app is unknown. Value is reported as stored, the JSON text of what the extension saved under that key. Any "
                 "times inside a value are the extension's own. In the known-data run (iPhone 16 simulator, iOS "
                 "27.2, one unsigned test extension that saved each page it saw) they were when the extension's "
                 "script ran: two matched the page requests to the second, one carried the time the site was "
                 "granted, 20 seconds after the page loaded, and another was stored one second after Enabled "
                 "returned to true, with no page load; that return to on was not a planned step and its cause is "
                 "not established. In that run the folder and its rows were kept after the extension was switched "
                 "off and after its app was deleted. The -wal is staged and the database is opened with it; the "
                 "simulator image's -wal was empty, so rows held only in a -wal are unexercised. A folder with a "
                 "State.plist and no LocalStorage.db or SyncStorage.db makes no row: on hc_ios18_7 and hc_ios26 "
                 "DuckDuckGo's own WebExtensions folders held State.plist files and no LocalStorage.db, and no "
                 "tested public image held a LocalStorage.db, so every column of this artifact is measured only "
                 "on the simulator image. DeclarativeNetRequestRules.db and DeclarativeNetRequestContentRuleList"
                 ".data, seen in one hc_ios26 extension folder, hold the extension's declarativeNetRequest rules "
                 "as WebKit names them (https://github.com/WebKit/WebKit/blob/1a329f367bc46baf79c8bfc185bf8095299a5e76/Source/WebKit/UIProcess/Extensions/WebExtensionDeclarativeNetRequestSQLiteStore.cpp#L300 "
                 "and https://github.com/WebKit/WebKit/blob/1a329f367bc46baf79c8bfc185bf8095299a5e76/Source/WebKit/UIProcess/Extensions/Cocoa/WebExtensionContextCocoa.mm#L3678); they were not opened and are not read.",
        "paths": ("*/Library/WebKit/*WebExtensions/*/LocalStorage.db*",
                  "*/Library/WebKit/*WebExtensions/*/SyncStorage.db*",
                  "*/Library/WebKit/*WebExtensions/*/State.plist",
                  "*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist",
                  "*/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist"),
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
            "ios27_sim_safari_webext_known_20261217": "iOS 27.2 | 2 rows",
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
        parts = file_found.replace('\\', '/').split('/')
        profile = parts[-3] if len(parts) >= 4 and parts[-4] == 'Profiles' else ''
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
                profile,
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
        ('Last Interaction', 'datetime'), 'Profile', 'Extension ID', 'Team ID', 'Enabled', 'Enabled by User',
        'Requested Permissions', 'Requested Sites', 'Granted Permissions', 'Granted Sites',
        'Denied Permissions', 'Denied Sites')
    return data_headers, data_list, '\n'.join(sources)


AREAS = (('LocalStorage.db', 'local'), ('SyncStorage.db', 'sync'))
CONTAINER_RE = re.compile(r'/Containers/Data/(?:Application|PluginKitPlugin)/([^/]+)/')
METADATA = '.com.apple.mobile_container_manager.metadata.plist'


@artifact_processor
def webkitWebExtensionStorage(context):
    folders = {}
    metadata = {}
    for file_found in sorted(str(f) for f in context.get_files_found()):
        folder, name = os.path.split(file_found)
        if name in ('LocalStorage.db', 'SyncStorage.db', 'State.plist'):
            folders.setdefault(folder, {})[name] = file_found
        elif name == METADATA:
            metadata[os.path.basename(folder)] = file_found

    data_list = []
    sources = []
    for folder in sorted(folders):
        files = folders[folder]
        if not any(files.get(db_name) for db_name, _ in AREAS):
            continue
        ext_folder = os.path.basename(folder)
        app = ''
        container = CONTAINER_RE.search(folder.replace('\\', '/'))
        if container and container.group(1) in metadata:
            meta_path = metadata[container.group(1)]
            meta = get_plist_file_content(meta_path)
            if isinstance(meta, dict):
                app = str(meta.get('MCMMetadataIdentifier') or '')
            if meta_path not in sources:
                sources.append(meta_path)
        display_name = version = ''
        state_path = files.get('State.plist')
        if state_path:
            state = get_plist_file_content(state_path)
            if isinstance(state, dict):
                display_name = str(state.get('LastSeenDisplayName') or '')
                version = str(state.get('LastSeenVersion') or '')
            sources.append(state_path)
        for db_name, area in AREAS:
            database = files.get(db_name)
            if not database:
                continue
            sources.append(database)
            source_file = context.get_relative_path(database)
            for row in get_sqlite_db_records(database, 'SELECT key, value FROM extension_storage'):
                value = row['value']
                if isinstance(value, bytes):
                    value = value.decode('utf-8', 'replace')
                data_list.append((app, ext_folder, display_name, version, area, row['key'], value, source_file))

    data_headers = ('App', 'Extension Folder', 'Name', 'Version', 'Area', 'Key', 'Value', 'Source File')
    return data_headers, data_list, '\n'.join(sources)
