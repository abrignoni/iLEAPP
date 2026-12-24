__artifacts_v2__ = {
    "safariTabsBrowserState": {
        "name": "Safari Browser - Tabs (BrowserState)",
        "description": "Rows of the tabs table in Safari's BrowserState.db (title, URL, last viewed time and the stored opened-from-link and private-browsing values)",
        "author": "@abrignoni", "creation_date": "2026-06-23", "last_update_date": "2026-08-21", "requirements": "none",
        "category": "Browsers", "notes": "",
        "paths": ('**/Safari/BrowserState.db*',),
        "output_types": "standard", "artifact_icon": "layout",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.apple.mobilesafari | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 2 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 10 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        }
    },
    "safariTabsiCloud": {
        "name": "Safari Browser - iCloud Tabs",
        "description": "Rows of cloud_tabs in Safari's CloudTabs.db with the device name stored for each, and the RecordCtime, RecordMtime and modifying device from the row's CloudKit system fields",
        "author": "@abrignoni", "creation_date": "2026-06-23", "last_update_date": "2026-12-24", "requirements": "none",
        "category": "Browsers", "notes": "CloudKit RecordCtime and CloudKit RecordMtime are the RecordCtime and RecordMtime items of the row's system_fields, shown in UTC. "
                 "That they are the CloudKit record's creation and modification times is inferred from their names. They are not shown to be when a tab was opened or used.",
        "paths": ('**/Safari/CloudTabs.db*',),
        "output_types": "standard", "artifact_icon": "cloud",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 2 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 23 rows",
            "abe_ios16": "iOS 16.5 | 28 rows",
            "felix23_ios16": "iOS 16.5 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 4 rows",
            "jess_ios15": "iOS 15.0.2 | 2 rows",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
        }
    },
    "safariTabsDatabase": {
        "name": "Safari Browser - Tabs (SafariTabs)",
        "description": "Tab rows of the bookmarks table in SafariTabs.db that have a URL and are not flagged deleted, with a Browsing Mode derived from the titles of the row's parent and ancestor rows",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-07-28",
        "last_update_date": "2026-08-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Parent titles such as Public, LocalProfile and private are reported as stored in "
                 "Parent / Tab Group; rows with an ancestor row titled private or privatepinned, or "
                 "whose parent value reads private, are marked Private and the others Normal, a "
                 "mapping for which no source was located. Rows with no URL and rows whose deleted "
                 "column is set are not reported. The bookmarks.last_modified and date_closed "
                 "columns can be NULL; the per-tab timestamps and state are read from the "
                 "extra_attributes / local_attributes binary plists.",
        "paths": ("**/Safari/SafariTabs.db*",),
        "output_types": "standard",
        "artifact_icon": "layout",
        "sample_data": {
            "hickman_ios15": "iOS 15 | 4 rows",
            "jess_ios15": "iOS 15.0.2 | 2 rows",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "iphone14plus_ios18": "iOS 18.0 | 11 rows",
            "hc_ios18_7": "iOS 18.7.8 | 4 rows",
        },
    },
    "safariTabThumbnails": {
        "name": "Safari Browser - Tab Thumbnails",
        "description": "Thumbnail images Safari keeps in Library/Safari/Thumbnails, one row per image file, "
                       "with the title and URL of the record in Safari's tab databases whose UUID matches "
                       "the one in the file name, when there is one",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Browsers",
        "notes": ("One row per .ktx file in a Safari/Thumbnails folder. Thumbnail is the file decoded with "
                  "iLEAPP's KTX reader (scripts/ktx/ios_ktx2png.py) and shown as a PNG; on the 22 tested images"
                  " (iOS 12.4 to 26.5.2) all 190 files decoded; none was an AAPL or tiled file, so that path is"
                  " unexercised in this artifact. A file the reader rejects is still a row, with Thumbnail and "
                  "Image Size blank, and the run log names it. This did not occur on the tested images; a "
                  "synthetic test covers it with a damaged AAPL file. Image Size is the decoded width x height "
                  "in pixels. Image Size held one value on all rows of 18 of the 22 images. Tab UUID is the "
                  "UUID at the start of the file name. Three name forms were seen: <UUID>.ktx (ctf2020_ios12), "
                  "<UUID>-v<n>.ktx (iOS 13.3.1 to 18.3.2) and <UUID>_<number>.ktx (iphone12_ios18, hc_ios18_7 "
                  "and the iOS 26 images). Name Suffix is the rest of the name after the UUID, as stored; its "
                  "meaning is not established. A name that does not start with a UUID is shown whole in Name "
                  "Suffix with Tab UUID blank (this did not occur on the tested images). Name Suffix held -v2 "
                  "on all 120 rows with the -v<n> form, and is blank for the <UUID>.ktx form. Title, URL and "
                  "Tab Record come from looking the Tab UUID up, ignoring case, in external_uuid of the "
                  "bookmarks table of SafariTabs.db and in uuid of the tabs table of BrowserState.db. Tab "
                  "Record names the database that holds it, reads Not found when no tab database that was found"
                  " holds it and all of them could be read, and is blank when none was read or one could not be"
                  " read and the others do not hold it (the blank case did not occur on the tested images). "
                  "When both hold it, only the first in path order is named; this did not occur on the tested "
                  "images. Tab Record held one value on all rows of 13 of the 22 images. Not found was the "
                  "value on 15 of the 190 rows; whether those thumbnails belong to closed tabs is not "
                  "established. Snapshot Created, In Snapshots Table and Window UUID come from the snapshots "
                  "table of metadata.sqlite in the Thumbnails/metadata folder, which was present on "
                  "iphone12_ios18, hc_ios18_7, hc_ios26, hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 "
                  "and absent on the other tested images. A row of that table names one file (file_name); its "
                  "primary key is tab_uuid and window_uuid. In Snapshots Table is Yes when a row of the table "
                  "names the file, No when the table was read and no row names it, and blank when the table was"
                  " not found or could not be read. A tab had up to 3 files on the tested images, at most one "
                  "of them named by a row. Snapshot Created is created_timestamp read as seconds since "
                  "2001-01-01 UTC. No source for that unit was found; on the 43 rows where the same tab's Date "
                  "Last Viewed in Safari Browser - Tabs (SafariTabs) is also set, 30 are within 120 seconds of "
                  "it. It is blank when no row names the file or the row holds no created_timestamp."),
        "paths": ('*/Safari/Thumbnails/*', '*/Safari/SafariTabs.db*', '*/Safari/BrowserState.db*'),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "hickman_ios15": "iOS 15.3.1 | 4 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "abe_ios16": "iOS 16.5 | 41 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 10 rows",
            "hc_ios17_2": "iOS 17.2.1 | 7 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 28 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 8 rows",
            "dexter_ios18": "iOS 18.3.2 | 3 rows",
            "iphone12_ios18": "iOS 18.7 | 4 rows",
            "hc_ios18_7": "iOS 18.7.8 | 6 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 38 rows",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 17 rows",
        },
    }
}

import io
import os
import plistlib
import re
import sqlite3
import struct
from datetime import datetime, timedelta, timezone

from scripts.ktx.ios_ktx2png import KTX_reader

import nska_deserialize as nd

from scripts.ilapfuncs import (
    artifact_processor, check_in_embedded_media, does_column_exist_in_db, does_table_exist_in_db,
    get_sqlite_db_records, logfunc, open_sqlite_db_readonly,
)

_PLIST_ERRORS = (nd.DeserializeError, nd.biplist.NotBinaryPlistException,
                 nd.biplist.InvalidPlistException, nd.plistlib.InvalidFileException,
                 nd.ccl_bplist.BplistError, ValueError, TypeError, OSError, OverflowError)


def _aware_utc(value):
    """Tag a naive datetime as UTC (RecordCtime/RecordMtime deserialize naive); pass others through."""
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _load_blob_plist(blob):
    """Decode a CloudKit system_fields blob: NSKeyedArchiver via nska_deserialize, else plain plist."""
    if blob is None:
        return None
    obj = io.BytesIO(blob)
    if blob.find(b'NSKeyedArchiver') == -1:
        try:
            return plistlib.load(obj)
        except (plistlib.InvalidFileException, ValueError, OSError):
            return None
    try:
        return nd.deserialize_plist(obj)
    except _PLIST_ERRORS as ex:
        logfunc(f'Safari iCloud Tabs: failed to read plist, error was: {ex}')
        return None


def _yes_no(value):
    """Render a plist boolean as Yes/No, leaving an absent key blank."""
    if value is None:
        return ''
    return 'Yes' if value else 'No'


def _find(context, filename):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(filename):
            return file_found
    return ''


@artifact_processor
def safariTabsBrowserState(context):
    data_headers = (('Associated Timestamp', 'datetime'), 'Title', 'URL', 'User Visible URL',
                    'Opened from Link', 'Private Browsing')
    data_list = []
    source_path = _find(context, 'BrowserState.db')
    if not source_path:
        return data_headers, data_list, ''

    # last_viewed_time is Apple absolute (Cocoa) time on iOS <= 18, but a Unix
    # timestamp on iOS 26+. Cocoa values for realistic dates stay well below the
    # 978307200 offset (which equals year 2032 in Cocoa time), while Unix values
    # are always above it, so the magnitude disambiguates the two encodings.
    query = '''
    SELECT
        CASE
            WHEN last_viewed_time > 978307200
                THEN datetime(last_viewed_time, 'unixepoch')
            ELSE datetime(last_viewed_time + 978307200, 'unixepoch')
        END,
        title, url, user_visible_url, opened_from_link, private_browsing
    FROM tabs
    '''
    for row in get_sqlite_db_records(source_path, query):
        data_list.append(tuple(row))

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def safariTabsiCloud(context):
    data_headers = (('CloudKit RecordCtime', 'datetime'), ('CloudKit RecordMtime', 'datetime'), 'Title',
                    'URL', 'Device Name', 'Device UUID', 'Tab UUID', 'Modified By')
    data_list = []
    source_path = _find(context, 'CloudTabs.db')
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        cloud_tabs.system_fields, cloud_tabs.title, cloud_tabs.url,
        cloud_tab_devices.device_name, cloud_tabs.device_uuid, cloud_tabs.tab_uuid
    FROM cloud_tabs
    LEFT JOIN cloud_tab_devices ON cloud_tab_devices.device_uuid = cloud_tabs.device_uuid
    '''
    for row in get_sqlite_db_records(source_path, query):
        created = modified = mod_dev = ''
        plist = _load_blob_plist(row[0])
        if isinstance(plist, list):
            for entry in plist:
                if not isinstance(entry, dict):
                    continue
                for key, value in entry.items():
                    if key == 'RecordCtime':
                        created = value
                    elif key == 'RecordMtime':
                        modified = value
                    elif key == 'ModifiedByDevice':
                        mod_dev = value
        data_list.append((_aware_utc(created), _aware_utc(modified), row[1], row[2], row[3],
                          row[4], row[5], mod_dev))

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def safariTabsDatabase(context):
    data_headers = (
        ("Last Modified", "datetime"), ("Date Closed", "datetime"), "Tab ID", "Title",
        "URL", "Parent ID", "Parent / Tab Group", "Browsing Mode",
        ("Last Visit Time", "datetime"), ("Date Last Viewed", "datetime"),
        "Opened from Link", "Tab Index", "Muted", "Showing Reader", "Tab UUID",
    )
    data_list = []
    source_path = _find(context, "SafariTabs.db")
    if not source_path or not does_table_exist_in_db(source_path, "bookmarks"):
        return data_headers, data_list, source_path

    # The attribute plists and external_uuid are absent from older/reduced
    # bookmarks schemas, so select them only when the columns really exist.
    extra_col = ('tab.extra_attributes'
                 if does_column_exist_in_db(source_path, 'bookmarks', 'extra_attributes')
                 else 'NULL')
    local_col = ('tab.local_attributes'
                 if does_column_exist_in_db(source_path, 'bookmarks', 'local_attributes')
                 else 'NULL')
    uuid_col = ('tab.external_uuid'
                if does_column_exist_in_db(source_path, 'bookmarks', 'external_uuid')
                else 'NULL')

    query = f"""
        WITH RECURSIVE ancestry(tab_id, ancestor_id, parent_id, ancestor_title, depth) AS (
            SELECT id, id, parent, title, 0
            FROM bookmarks
            WHERE url IS NOT NULL AND trim(url) != '' AND COALESCE(deleted, 0) = 0
            UNION ALL
            SELECT ancestry.tab_id, parent.id, parent.parent, parent.title, ancestry.depth + 1
            FROM ancestry
            JOIN bookmarks AS parent ON parent.id = ancestry.parent_id
            WHERE ancestry.depth < 20
        ),
        tab_context AS (
            SELECT tab_id,
                   MAX(CASE WHEN lower(ancestor_title) IN ('private', 'privatepinned')
                            THEN 1 ELSE 0 END) AS is_private
            FROM ancestry
            GROUP BY tab_id
        )
        SELECT CASE WHEN tab.last_modified IS NULL THEN NULL
                    WHEN tab.last_modified > 978307200
                        THEN datetime(tab.last_modified, 'unixepoch')
                    ELSE datetime(tab.last_modified + 978307200, 'unixepoch') END,
               CASE WHEN tab.date_closed IS NULL THEN NULL
                    WHEN tab.date_closed > 978307200
                        THEN datetime(tab.date_closed, 'unixepoch')
                    ELSE datetime(tab.date_closed + 978307200, 'unixepoch') END,
               tab.id, tab.title, tab.url, tab.parent,
               COALESCE(parent.title, CAST(tab.parent AS TEXT)),
               CASE
                   WHEN lower(CAST(tab.parent AS TEXT)) = 'private'
                        OR tab_context.is_private = 1 THEN 'Private'
                   WHEN lower(CAST(tab.parent AS TEXT)) IN ('public', 'localprofile', 'local')
                        THEN 'Normal'
                   ELSE 'Normal'
               END,
               {extra_col}, {local_col}, {uuid_col}
        FROM bookmarks AS tab
        LEFT JOIN bookmarks AS parent ON parent.id = tab.parent
        LEFT JOIN tab_context ON tab_context.tab_id = tab.id
        WHERE tab.url IS NOT NULL AND trim(tab.url) != '' AND COALESCE(tab.deleted, 0) = 0
        ORDER BY tab.order_index, tab.id
    """
    for row in get_sqlite_db_records(source_path, query):
        # Safari keeps the per-tab timestamps and state in two binary plists rather
        # than in table columns: LastVisitTime/OpenedFromLink/TabIndex/IsMuted/
        # ShowingReader in local_attributes, DateLastViewed in extra_attributes.
        extra = _load_blob_plist(row[8])
        local = _load_blob_plist(row[9])
        extra = extra if isinstance(extra, dict) else {}
        local = local if isinstance(local, dict) else {}
        data_list.append((
            row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            _aware_utc(local.get('LastVisitTime', '')),
            _aware_utc(extra.get('DateLastViewed', '')),
            _yes_no(local.get('OpenedFromLink')),
            local.get('TabIndex', ''),
            _yes_no(local.get('IsMuted')),
            _yes_no(local.get('ShowingReader')),
            row[10] or '',
        ))

    return data_headers, data_list, context.get_relative_path(source_path)


_THUMB_NAME = re.compile(
    r'^([0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12})(.*)$')
_COCOA_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)


def _cocoa_to_utc(value):
    '''Seconds since 2001-01-01 UTC as a datetime, blank when absent or out of range.'''
    if value in (None, ''):
        return ''
    try:
        return _COCOA_EPOCH + timedelta(seconds=float(value))
    except (OverflowError, ValueError, TypeError):
        return ''


def _read_all(path, query):
    '''All rows of a read-only query, or None when the database or the query cannot be read.

    get_sqlite_db_records returns an empty result on failure, which would read as "no
    matching record"; a failed read has to stay distinguishable so the cells stay blank.
    '''
    db = open_sqlite_db_readonly(path)
    if db is None:
        return None
    try:
        return db.execute(query).fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Safari Tab Thumbnails: could not read {os.path.basename(path)}: {type(ex).__name__}')
        return None
    finally:
        db.close()


def _tab_records(path, table, uuid_col):
    '''{UPPERCASE tab UUID: (title, url)} from one tab database, or None when it cannot be read.'''
    if not does_table_exist_in_db(path, table) or not does_column_exist_in_db(path, table, uuid_col):
        return None
    rows = _read_all(path, f'SELECT {uuid_col}, title, url FROM {table} WHERE {uuid_col} IS NOT NULL')
    if rows is None:
        return None
    records = {}
    for uuid, title, url in rows:
        records.setdefault(str(uuid).upper(), (title or '', url or ''))
    return records


def _snapshot_rows(path):
    '''{file_name: (created_timestamp, tab_uuid, window_uuid)} from Thumbnails/metadata/metadata.sqlite,
    or None when the table cannot be read.'''
    if not does_table_exist_in_db(path, 'snapshots'):
        return None
    rows = _read_all(path, 'SELECT file_name, created_timestamp, tab_uuid, window_uuid FROM snapshots')
    if rows is None:
        return None
    return {str(file_name): (created, tab_uuid or '', window_uuid or '')
            for file_name, created, tab_uuid, window_uuid in rows}


def _ktx_to_png(path):
    '''(PNG bytes, "W x H") for a KTX thumbnail, or (None, error text).'''
    reader = KTX_reader()
    try:
        with open(path, 'rb') as handle:
            if not reader.validate_header(handle):
                return None, 'not a KTX image this reader accepts'
            image = reader.to_image(reader.get_uncompressed_texture_data(handle))
    except (OSError, ValueError, struct.error) as ex:
        return None, str(ex)
    out = io.BytesIO()
    image.save(out, 'PNG')
    return out.getvalue(), f'{image.size[0]} x {image.size[1]}'


@artifact_processor
def safariTabThumbnails(context):
    data_headers = (('Snapshot Created', 'datetime'), ('Thumbnail', 'media'), 'Title', 'URL',
                    'Tab Record', 'In Snapshots Table', 'Name Suffix (as stored)', 'Tab UUID',
                    'Window UUID', 'Image Size')
    data_list = []
    sources = []
    files = sorted(str(f) for f in context.get_files_found())

    tabs = {}
    tab_dbs_read = []
    tab_db_unread = False
    for file_found in files:
        name = os.path.basename(file_found)
        if name == 'SafariTabs.db':
            records = _tab_records(file_found, 'bookmarks', 'external_uuid')
        elif name == 'BrowserState.db':
            records = _tab_records(file_found, 'tabs', 'uuid')
        else:
            continue
        if records is None:
            tab_db_unread = True
            continue
        tab_dbs_read.append(name)
        sources.append(file_found)
        for uuid, value in records.items():
            tabs.setdefault(uuid, value + (name,))

    snapshots = {}
    for file_found in files:
        if os.path.basename(file_found) == 'metadata.sqlite' and '/Safari/Thumbnails/' in file_found.replace('\\', '/'):
            rows = _snapshot_rows(file_found)
            if rows is not None:
                thumbs_dir = os.path.dirname(os.path.dirname(file_found))
                snapshots[thumbs_dir] = rows
                sources.append(file_found)

    for file_found in files:
        if not file_found.lower().endswith('.ktx'):
            continue
        name = os.path.basename(file_found)
        match = _THUMB_NAME.match(name[:-4])
        tab_uuid = match.group(1).upper() if match else ''
        suffix = match.group(2) if match else name[:-4]
        meta = snapshots.get(os.path.dirname(file_found))
        created = window_uuid = ''
        current = ''
        if meta is not None:
            row = meta.get(name)
            if row:
                created, window_uuid, current = _cocoa_to_utc(row[0]), row[2], 'Yes'
            else:
                current = 'No'
        title, url, record = '', '', ''
        if tab_dbs_read:
            # A miss reads Not found only when every tab database found was read.
            title, url, record = tabs.get(tab_uuid, ('', '', '' if tab_db_unread else 'Not found'))
        png, size = _ktx_to_png(file_found)
        media = ''
        if png:
            media = check_in_embedded_media(file_found, png, name, force_type='image/png',
                                            force_extension='png') or ''
        else:
            logfunc(f'Safari Tab Thumbnails: {context.get_relative_path(file_found)} was not decoded: {size}')
            size = ''
        sources.append(file_found)
        data_list.append((created, media, title, url, record, current, suffix,
                          match.group(1) if match else '', window_uuid, size))

    return data_headers, data_list, '\n'.join(sources)
