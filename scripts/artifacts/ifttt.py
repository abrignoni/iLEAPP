__artifacts_v2__ = {
    "iftttAccount": {
        "name": "IFTTT - Account",
        "description": "The IFTTT account record held in the app's Realm store, with the "
                       "login name, email "
                       "address and time zone the app held for it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Read from class_UserRecord in the app's Realm store (Documents/default.realm) "
                 "with the vendored realm_parser. On the tested extraction the store is Realm "
                 "file format 9, which the "
                 "parser reads through its pre-Cluster path. An iOS data container is named by a "
                 "GUID, so the path pattern cannot carry the bundle identifier and matches any "
                 "Documents/default.realm; a parsed store is reported only when it holds "
                 "class_LiveConnectionRecord or class_LiveValuePropositionRecord, two class "
                 "names present in the IFTTT store on the tested extraction (ctf2020_ios12), and "
                 "is skipped otherwise. The check is on class names "
                 "only, so another app's Realm holding a class of the same name would not be "
                 "told apart. Created At is class_UserRecord's createdAt; what it marks is not "
                 "established. Time Zone is the "
                 "timezone value of the account record, as stored. These are values the account "
                 "held in the app; they are not verified "
                 "identifiers. User Type and Home Screen Preference are reported as stored.",
        "paths": ('*/Documents/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.ifttt.ifttt | 1 row",
        },
    },
    "iftttApplets": {
        "name": "IFTTT - Applets",
        "description": "Applets held in the IFTTT account's Realm store, with the name of each, "
                       "the service its primaryService link names, the author recorded for it "
                       "and the createdAt value "
                       "stored with it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Read from class_LiveConnectionRecord in the app's Realm store, which is where "
                 "the applets are held on the tested extraction (ctf2020_ios12); class_AppletRecord "
                 "held no rows there. The service name is "
                 "joined from class_LiveServiceRecord through the row's own primaryService link; "
                 "where that link does not resolve, the row's serviceId is reported instead. "
                 "Author is the applet's author value as stored and is not necessarily the "
                 "account on this device. Created At is the row's createdAt; what it marks is not "
                 "established, and it is not established to be a time the applet ran. The "
                 "activity classes held no rows on the tested extraction, see the Activity note "
                 "below. Status and Kind are reported as stored. The store's "
                 "installsCount is not reported. Activity: "
                 "class_ActivityItemRecord, class_WidgetRunRecord and class_RegionEvent were "
                 "present in the schema and held no rows on the tested extraction, so no applet "
                 "run, widget run or geofence event was recovered.",
        "paths": ('*/Documents/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "zap",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.ifttt.ifttt | 2 rows",
        },
    },
    "iftttServices": {
        "name": "IFTTT - Service Records",
        "description": "Service records held in the IFTTT app's Realm store, with the "
                       "isConnected and requiresUserAuthentication values of each.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Read from class_LiveServiceRecord in the app's Realm store, every row whatever "
                 "its isConnected value. Created At is the row's createdAt; what it marks is not "
                 "established. Connected is the "
                 "store's own isConnected value; on the tested extraction it was true on every "
                 "row, so the column is uniform there, and what a false value marks was not "
                 "observed and is not established. class_ServiceFragmentRecord holds the same "
                 "three service ids on the tested extraction (ctf2020_ios12); its id, name, "
                 "shortName, isConnected and requiresUserAuthentication values equal the ones "
                 "reported here, so it is not reported separately. Requires Authentication, "
                 "Offline, Hidden and Can Be Auto Activated (the canBeAutoActivated field) are the "
                 "store's boolean values, shown as True or False. The service description the store keeps is not reported.",
        "paths": ('*/Documents/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "grid",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.ifttt.ifttt | 3 rows",
        },
    },
    "iftttDetectedApps": {
        "name": "IFTTT - App-detector Preference Entries",
        "description": "The service identifiers IFTTT recorded under its app-detector "
                       "preference key on this device.",
        "author": "@AlexisBrignoni, Claude; @AlexisBrignoni, Codex",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-10-06",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Read from the app-detector.my-apps key of "
                 "Library/Preferences/com.ifttt.ifttt.plist. Each entry is an IFTTT service "
                 "identifier and the numeric identifier the service carries, reported as "
                 "stored. What puts an entry in this list is not established. Only one "
                 "extraction holding this app was "
                 "available, so it could not be compared against a second device and this "
                 "artifact does not assert that an entry means the corresponding app was "
                 "installed. Treat it as a lead to check against the device's own installed "
                 "application artifacts rather than as an inventory. Entries naming iOS "
                 "built-in functions, and IFTTT's own notification and location services, "
                 "appear alongside third-party ones.",
        "paths": ('*/Library/Preferences/com.ifttt.ifttt.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "list",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.ifttt.ifttt | 24 rows",
        },
    },
}

import os
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, get_plist_file_content, logfunc
from scripts.realm_parser import parse_realm_file

# Classes specific to IFTTT's data model. An iOS container is GUID-named, so the
# path pattern cannot carry the bundle id; this is what keeps another app's
# Documents/default.realm from being reported as IFTTT's. Fails closed.
_MARKER_CLASSES = ('class_LiveConnectionRecord', 'class_LiveValuePropositionRecord')


def _utc(value):
    """A 'YYYY-MM-DD HH:MM:SS UTC' value as an aware datetime, or '' when unusable."""
    text = str(value or '').strip()
    if not text.endswith(' UTC'):
        return ''
    try:
        return datetime.strptime(text[:-4], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
    except ValueError:
        return ''


def _text(value):
    """A displayable scalar. A list is rendered as its members, not its length."""
    if value is None:
        return ''
    if isinstance(value, bool):
        return value
    if isinstance(value, list):
        return ', '.join(str(item) for item in value)
    return value


def _stores(files_found):
    """Each Realm store that carries an IFTTT class, as (path, tables)."""
    found = []
    for file_found in files_found:
        file_found = str(file_found)
        # Realm keeps a default.realm.management directory beside the store, and
        # open() on a directory would end the artifact. Requiring the exact file
        # name excludes it and the .lock and .note siblings as well.
        if not file_found.endswith('default.realm') or os.path.isdir(file_found):
            continue
        try:
            tables = parse_realm_file(file_found).get('active') or {}
        except Exception as error:  # pylint: disable=broad-exception-caught
            logfunc(f'IFTTT: {os.path.basename(file_found)} did not parse: {error}')
            continue
        if not any(name in tables for name in _MARKER_CLASSES):
            # The pattern matches any app's Documents/default.realm, so say which
            # stores were left out. The last three path parts name the container.
            shown = '/'.join(file_found.replace('\\', '/').split('/')[-3:])
            logfunc(f'IFTTT: {shown} carries no IFTTT class, not read')
            continue
        found.append((file_found, tables))
    return found


def _rows(tables, class_name):
    """Every row of ``class_name`` as a {column_name: value} dict."""
    table = tables.get(class_name)
    if not table:
        return []
    names = table['column_names']
    columns = table['columns']
    out = []
    for i in range(table['row_count']):
        row = {}
        for j, name in enumerate(names):
            values = columns.get(j)
            row[name] = values[i] if values is not None and i < len(values) else None
        out.append(row)
    return out


def _linked(rows, index):
    """The row a link column points at, or None. Links are positional row indexes."""
    if index is None or isinstance(index, bool):
        return None
    try:
        position = int(index)
    except (TypeError, ValueError):
        return None
    return rows[position] if 0 <= position < len(rows) else None


@artifact_processor
def iftttAccount(context):
    data_headers = (
        ('Created At', 'datetime'),
        'Login',
        'Email',
        'User ID',
        'Time Zone',
        'User Type (as stored)',
        'Home Screen Preference (as stored)',
        'Is Admin',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context.get_files_found()):
        read_any = False
        for row in _rows(tables, 'class_UserRecord'):
            data_list.append((
                _utc(row.get('createdAt')),
                _text(row.get('login')),
                _text(row.get('email')),
                _text(row.get('id')),
                _text(row.get('timezone')),
                _text(row.get('userType')),
                _text(row.get('homeScreenPreference')),
                _text(row.get('isAdmin')),
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def iftttApplets(context):
    data_headers = (
        ('Created At', 'datetime'),
        'Applet Name',
        'Service',
        'Author',
        'Kind (as stored)',
        'Status (as stored)',
        'By Service Owner',
        'Applet ID',
        'Description',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context.get_files_found()):
        services = _rows(tables, 'class_LiveServiceRecord')
        read_any = False
        for row in _rows(tables, 'class_LiveConnectionRecord'):
            service = _linked(services, row.get('primaryService'))
            data_list.append((
                _utc(row.get('createdAt')),
                _text(row.get('name')),
                _text(service.get('name')) if service else _text(row.get('serviceId')),
                _text(row.get('author')),
                _text(row.get('kind')),
                _text(row.get('status')),
                _text(row.get('byServiceOwner')),
                _text(row.get('id')),
                _text(row.get('details')),
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def iftttServices(context):
    data_headers = (
        ('Created At', 'datetime'),
        'Service Name',
        'Short Name',
        'Service ID',
        'Numeric ID',
        'Connected',
        'Requires Authentication',
        'Offline',
        'Hidden',
        'Can Be Auto Activated',
    )
    data_list = []
    sources = []
    for store, tables in _stores(context.get_files_found()):
        read_any = False
        for row in _rows(tables, 'class_LiveServiceRecord'):
            data_list.append((
                _utc(row.get('createdAt')),
                _text(row.get('name')),
                _text(row.get('shortName')),
                _text(row.get('id')),
                _text(row.get('numericId')),
                _text(row.get('isConnected')),
                _text(row.get('requiresUserAuthentication')),
                _text(row.get('offline')),
                _text(row.get('isHidden')),
                _text(row.get('canBeAutoActivated')),
            ))
            read_any = True
        if read_any:
            sources.append(store)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def iftttDetectedApps(context):
    data_headers = (
        'Service ID',
        'Numeric ID',
        'Source File',
    )
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.isdir(file_found) or not file_found.endswith('com.ifttt.ifttt.plist'):
            continue
        try:
            content = get_plist_file_content(file_found)
        except Exception as error:  # pylint: disable=broad-exception-caught
            logfunc(f'IFTTT: {os.path.basename(file_found)} did not parse: {error}')
            continue
        entries = (content or {}).get('app-detector.my-apps')
        if not isinstance(entries, list):
            continue
        read_any = False
        for entry in entries:
            if not isinstance(entry, dict):
                logfunc('IFTTT: an app-detector entry was not a dictionary, skipped')
                continue
            data_list.append((
                _text(entry.get('id')),
                _text(entry.get('numeric_id')),
                context.get_relative_path(file_found),
            ))
            read_any = True
        if read_any:
            sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
