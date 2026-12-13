__artifacts_v2__ = {
    "google_drive_accounts": {
        "name": "Google Drive - Accounts",
        "description": "Google accounts recorded in a DriveKit cello.db cache, with the account "
                       "id, email, display name and profile image URL, shown with the app "
                       "container the cache was read from",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "The cello.db store sits under a Documents/drivekit directory that several "
                 "Google apps carry, so a store can sit in a container belonging to an app "
                 "other than Google Drive. On the nine images listed for Google Drive - "
                 "Accounts these stores were found in containers with the bundle ids "
                 "com.google.Drive, com.google.Docs, com.google.Sheets, com.google.Gmail and "
                 "com.google.Dynamite, and three of those images had no Google Drive "
                 "container. A store can also sit in an app extension container under "
                 "Data/PluginKitPlugin, which is read the same way and reports the "
                 "extension's own bundle id. The Container App column is the bundle id stored "
                 "as MCMMetadataIdentifier in the container's metadata property list, and is "
                 "empty when the extraction carries no such list for it. A row shows the "
                 "store sat in that container; it does not establish that the Google Drive "
                 "app was installed. One row per cello.db under "
                 "Documents/drivekit/users/<account id>/. Identity fields come from the "
                 "undocumented protobuf stored in the properties table under the key "
                 "driveway_account, or under the key account (11 of the 19 tested stores); "
                 "when both exist driveway_account is used; email, display name and image URL "
                 "are taken by field position. Email is kept only with an address shape and "
                 "the image URL only with a URL shape; the display name is field 9 when it "
                 "holds text, otherwise field 3, with no shape to test. Field 9 was stored "
                 "only on two rows of magnet_ios16, where it differed from field 3; what "
                 "separates the two is not established. The Account ID column is the account "
                 "directory name in the path. The numeric ids inside the protobuf are not "
                 "reported: in the driveway_account value on otto_ios17 the id at field 2 has "
                 "20 digits and the directory name 21, and the driveway_account values on "
                 "abe_ios16 and hill_iphone15pro_ios26 hold no field 2. Email, Display Name "
                 "and Profile Image URL are empty when the store holds no account message: "
                 "one store each on ctf2020_ios12 and iphone14plus_ios18 has neither key, and "
                 "the driveway_account value of the other iphone14plus_ios18 store holds no "
                 "identity fields. Profile Image URL alone is empty on the other "
                 "ctf2020_ios12 store, which holds no image field. The root folder title is "
                 "the items row named by the root_id property, and is empty when that item is "
                 "not in the items table. Reference for the gdx-cello path: Mattia Epifani, "
                 "'iOS 15 Image Forensics Analysis and Tools Comparison - Browsers, Mail "
                 "Clients, and Productivity apps', "
                 "https://blog.digital-forensics.it/2023/11/ios-15-image-forensics-analysis-and_23.html",
        "paths": ('*/Documents/drivekit/users/*/*cello/cello.db*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/mobile/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user-circle",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 2 rows",
            "hickman_ios15": "iOS 15 | 2 rows",
            "magnet_ios16": "iOS 16.1.1 | 4 rows",
            "abe_ios16": "iOS 16.5 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
        },
    },
    "google_drive_items": {
        "name": "Google Drive - Items",
        "description": "Files and folders cached in a DriveKit cello.db, with Drive "
                       "timestamps, the reconstructed folder path, trash and ownership flags, "
                       "and the stored copy of the file where the extraction carries one",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "The cello.db store sits under a Documents/drivekit directory that several "
                 "Google apps carry, so a store can sit in a container belonging to an app "
                 "other than Google Drive. On the nine images listed for Google Drive - "
                 "Accounts these stores were found in containers with the bundle ids "
                 "com.google.Drive, com.google.Docs, com.google.Sheets, com.google.Gmail and "
                 "com.google.Dynamite, and three of those images had no Google Drive "
                 "container. A store can also sit in an app extension container under "
                 "Data/PluginKitPlugin, which is read the same way and reports the "
                 "extension's own bundle id. The Container App column is the bundle id stored "
                 "as MCMMetadataIdentifier in the container's metadata property list, and is "
                 "empty when the extraction carries no such list for it. Container App and "
                 "Account ID do not separate two stores of one account whose containers carry "
                 "no metadata property list, so Source Path names the store each row came "
                 "from. A row shows the store sat in that container; it does not establish "
                 "that the Google Drive app was installed. One row per row of the items table "
                 "of each cello.db under Documents/drivekit/users/<account id>/. Every "
                 "non-zero created, modified, modified by me, viewed by me and shared with me "
                 "value on the tested images has 13 digits and is read as Unix milliseconds, "
                 "shown to the whole second. Trashed Date is converted the same way, but no "
                 "tested row held one, so its unit is not measured. A stored 0 is shown "
                 "empty. The folder path is reconstructed by walking the stable_parents "
                 "table; every tested store had at most one parent per item. Folder Path is "
                 "empty when the store records no parent for the item or the parent is not in "
                 "the items table, so an empty value does not show that the item sits at the "
                 "top of the Drive. Is Tombstone is the is_tombstone value as stored; what it "
                 "records is not established. It was 1 on 21 of the 27 items of one store on "
                 "ctf2020_ios12, each with Trashed No, and 0 on every other tested item. "
                 "Offline Status is reported as stored; no value list was found in the tested "
                 "stores. The Local File column shows a file saved under files/<item id>/ "
                 "when the extraction carries one; if the directory holds more than one, one "
                 "of them is shown, in no fixed order, and the Local Files artifact lists "
                 "them all; no tested directory held more than one. Stores of one account in "
                 "two containers of the same image held different numbers of items, so a "
                 "store should not be read as a complete listing of the account's Drive. No "
                 "tested item has Trashed or Explicitly Trashed set. The trashed_date column "
                 "is absent in the ctf2020_ios12 stores and is reported empty there. Not "
                 "read: the spam columns (marked_as_spam_date, in_spam_view and "
                 "is_inherited_spam, which held no value or 0 on every tested item in the "
                 "stores that have them) and the deleted_items table, which was empty in "
                 "every tested store. The offlineFilename property is not read either: the "
                 "ctf2020_ios12 stores record one for 53 items while the extraction carries "
                 "none of those files.",
        "paths": ('*/Documents/drivekit/users/*/*cello/cello.db*',
                  '*/Documents/drivekit/users/*/files/*/*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/mobile/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "brand-google-drive",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 59 rows",
            "hickman_ios15": "iOS 15 | 21 rows",
            "magnet_ios16": "iOS 16.1.1 | 10 rows",
            "abe_ios16": "iOS 16.5 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 21 rows",
            "otto_ios17": "iOS 17.5.1 | 26 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 20 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 26 rows",
        },
    },
    "google_drive_local_files": {
        "name": "Google Drive - Local Files",
        "description": "Drive file content stored on the device under a DriveKit files directory, "
                       "each shown with the Drive item it belongs to when the account's "
                       "cello.db lists it, and with the app container it was read from",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "The cello.db store sits under a Documents/drivekit directory that several "
                 "Google apps carry, so a store can sit in a container belonging to an app "
                 "other than Google Drive. On the nine images listed for Google Drive - "
                 "Accounts these stores were found in containers with the bundle ids "
                 "com.google.Drive, com.google.Docs, com.google.Sheets, com.google.Gmail and "
                 "com.google.Dynamite, and three of those images had no Google Drive "
                 "container. A store can also sit in an app extension container under "
                 "Data/PluginKitPlugin, which is read the same way and reports the "
                 "extension's own bundle id. The Container App column is the bundle id stored "
                 "as MCMMetadataIdentifier in the container's metadata property list, and is "
                 "empty when the extraction carries no such list for it. A row shows the "
                 "store sat in that container; it does not establish that the Google Drive "
                 "app was installed. One row per file under Documents/drivekit/users/<account "
                 "id>/files/<item id>/. A file whose item id has no row in the cello.db of "
                 "the same container and account is still listed, with the Drive metadata "
                 "columns empty and In cello.db set to No; all three files on otto_ios17, the "
                 "only tested image with any, had such a row, so the No case is unexercised. "
                 "The Drive metadata shown beside a stored file or thumbnail is looked up "
                 "within the container the file sits in, keyed on container, account and item "
                 "id, so a row is described by the store that holds it. That matters because "
                 "an account appeared in more than one container on every tested image except "
                 "hill_iphone15pro_ios26 and the same item id appeared in both containers. Of "
                 "40 items cached in two containers the title, MIME type and trashed value "
                 "agreed on all, the modified date differed on one and the offline last "
                 "modified date on another; neither had a stored file. Offline Last Modified "
                 "is the offlineLastModifiedDate value the app records for the item, "
                 "converted by a shared helper that picks the unit from the size of the value "
                 "and shown to the whole second; on the three tested rows it equals Item "
                 "Modified. The gdx-content sibling directory held no file on any tested "
                 "image and is not covered.",
        "paths": ('*/Documents/drivekit/users/*/*cello/cello.db*',
                  '*/Documents/drivekit/users/*/files/*/*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/mobile/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "file-download",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows, files directory holds 27 item directories and no file",
            "hickman_ios15": "iOS 15 | 0 rows, gdx layout without a files directory",
            "magnet_ios16": "iOS 16.1.1 | 0 rows, files directories present but empty",
            "abe_ios16": "iOS 16.5 | 0 rows, files directory present but empty",
            "iphone11_ios17": "iOS 17.3 | 0 rows, gdx layout without a files directory",
            "otto_ios17": "iOS 17.5.1 | 3 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows, files directory present but empty",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows, files directories present but empty",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows, files directory present but empty",
        },
    },
    "google_drive_thumbnails": {
        "name": "Google Drive - Thumbnails",
        "description": "Thumbnail images cached by a DriveKit thumbnails directory, each shown "
                       "with the Drive item it belongs to when the account's cello.db "
                       "lists it, and with the app container it was read from",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "The cello.db store sits under a Documents/drivekit directory that several "
                 "Google apps carry, so a store can sit in a container belonging to an app "
                 "other than Google Drive. On the nine images listed for Google Drive - "
                 "Accounts these stores were found in containers with the bundle ids "
                 "com.google.Drive, com.google.Docs, com.google.Sheets, com.google.Gmail and "
                 "com.google.Dynamite, and three of those images had no Google Drive "
                 "container. A store can also sit in an app extension container under "
                 "Data/PluginKitPlugin, which is read the same way and reports the "
                 "extension's own bundle id. The Container App column is the bundle id stored "
                 "as MCMMetadataIdentifier in the container's metadata property list, and is "
                 "empty when the extraction carries no such list for it. A row shows the "
                 "store sat in that container; it does not establish that the Google Drive "
                 "app was installed. One row per file under Documents/drivekit/users/<account "
                 "id>/thumbnails/<item id>/. Files are stored without an extension; the image "
                 "type is read from the file content (PNG and JPEG observed). Thumbnail "
                 "filenames end in an undocumented number, reported as stored; on every "
                 "tested row it has 13 digits and, read as Unix milliseconds, falls between "
                 "the earliest and latest item date in the same store. What it records is not "
                 "established. A thumbnail whose item id has no row in the cello.db of the "
                 "same container and account is still listed, with Drive Title empty; every "
                 "tested thumbnail had such a row, so that case is unexercised. The Drive "
                 "metadata shown beside a stored file or thumbnail is looked up within the "
                 "container the file sits in, keyed on container, account and item id, so a "
                 "row is described by the store that holds it. That matters because an "
                 "account appeared in more than one container on every tested image except "
                 "hill_iphone15pro_ios26 and the same item id appeared in both containers; "
                 "the title agreed on all 40 such items. The gdx-thumbnails sibling directory "
                 "was empty on every tested image and is not covered.",
        "paths": ('*/Documents/drivekit/users/*/*cello/cello.db*',
                  '*/Documents/drivekit/users/*/thumbnails/*/*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/mobile/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 29 rows",
            "hickman_ios15": "iOS 15 | 0 rows, gdx layout without a thumbnails directory",
            "magnet_ios16": "iOS 16.1.1 | 2 rows",
            "abe_ios16": "iOS 16.5 | 0 rows, thumbnails directory present but empty",
            "iphone11_ios17": "iOS 17.3 | 0 rows, gdx layout without a thumbnails directory",
            "otto_ios17": "iOS 17.5.1 | 13 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows, thumbnails directory holds one item directory and no file",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows, thumbnails directory present but empty",
        },
    },
    "google_drive_comments": {
        "name": "Google Drive - Comments",
        "description": "Document comments stored in a comments_snapshot database in a Google "
                       "app container, with the comment text, author name and email, and the "
                       "stored quote and anchor values",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "This store sits under Documents/<account id>/ and a cello.db can sit under "
                 "Documents/drivekit/ in the same container. Neither path is specific to the "
                 "Google Drive app, so a store can sit in a container belonging to an app "
                 "other than Google Drive. On the tested images the comments_snapshot "
                 "databases were found in Google Drive, Google Docs and Google Sheets "
                 "containers. One in an app extension container under Data/PluginKitPlugin "
                 "would be read the same way and report the extension's own bundle id. The "
                 "Container App column is the bundle id stored as MCMMetadataIdentifier in "
                 "the container's metadata property list, and is empty when the extraction "
                 "carries no such list for it. A row shows the store sat in that container; "
                 "it does not establish that the Google Drive app was installed. Read from "
                 "comments_snapshot_<account id>.db under Documents/<account id>/. Each "
                 "comments row carries an NSKeyedArchiver blob whose entries hold the "
                 "comment; the Comment, Author Name, Author Email, Post ID, Origin and Action "
                 "State columns are read from the stored keys content, author "
                 "(KeyActorEncoderName and kKeyActorEmailAddress), postId, origin and "
                 "actionStateString. Published is the entry's own publishedMs, or the row's "
                 "published_date when the entry has none; the two held the same value in the "
                 "rows read while mapping the fields. A blob with several entries gives one "
                 "row per entry, and Updated, Quoted Text, Deleted, Content Reaction and "
                 "Anchor then repeat the values of the stored row. Every blob read held one "
                 "entry, so that case is unexercised. The anchor value is reported as stored. "
                 "Published and Updated are read as Unix time by a shared helper that picks "
                 "the unit from the size of the value; no registered corpus has a row to "
                 "measure the unit on. The is_content_reaction column is absent in the "
                 "ctf2020_ios12 store and reported empty there. The stored item_identifier "
                 "reads <prefix>:<item id>; in the comment_items tables of the tested images "
                 "the prefix is a MIME type on one of seven rows and another text on six. the "
                 "Drive Title column is filled only when the id part resolves to an items row "
                 "in a cello.db of the same account in the same container. Account ID is the "
                 "number in the database's file name. Not read: the discussion_id, client_id, "
                 "is_dirty, action_state and serialized_quote_proto columns and the "
                 "comment_items table, which held rows on four tested images whose comments "
                 "tables were empty. No registered corpus holds a comment: every comments "
                 "table on the tested images is empty, so this artifact produced no rows on "
                 "them.",
        "paths": ('*/Documents/*/comments_snapshot_*.db*',
                  '*/Documents/drivekit/users/*/*cello/cello.db*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
                  '*/mobile/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows, comments table empty",
            "magnet_ios16": "iOS 16.1.1 | 0 rows, comments tables empty",
            "abe_ios16": "iOS 16.5 | 0 rows, comments table empty",
            "otto_ios17": "iOS 17.5.1 | 0 rows, comments table empty",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows, comments table empty",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows, comments tables empty",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows, comments table empty",
        },
    },
}

import os
import plistlib
import re
import struct

from google.protobuf.message import DecodeError

from scripts.ilapfuncs import (
    artifact_processor,
    convert_unix_ts_to_utc,
    get_plist_content,
    get_sqlite_db_records,
    check_in_media,
    null_absent_columns,
    logfunc,
)
from scripts import blackboxprotobuf

_ACCOUNT_DIR_RE = re.compile(r'[/\\]drivekit[/\\]users[/\\]([^/\\]+)[/\\]')
_CONTENT_FILE_RE = re.compile(
    r'[/\\]drivekit[/\\]users[/\\][^/\\]+[/\\]files[/\\]([^/\\]+)[/\\][^/\\]+$')
_THUMBNAIL_FILE_RE = re.compile(
    r'[/\\]drivekit[/\\]users[/\\][^/\\]+[/\\]thumbnails[/\\]([^/\\]+)[/\\]([^/\\]+)$')
_EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError,
                  IndexError)


# The DriveKit stores below are written by a Google library that several Google apps
# embed, so a cache can sit in a container belonging to an app other than Google Drive.
# Across the tested images these caches were found in Google Drive, Google Docs, Google
# Sheets, Gmail and Google Chat containers, and three images carried a cache with no
# Google Drive container present at all. The owning app is therefore read from the
# container's own metadata property list and reported on every row, so a row is never
# read as evidence that the Google Drive app was installed.
_CONTAINER_FROM_DOCUMENTS = re.compile(r'^(.*)[/\\]Documents[/\\]')
_METADATA_NAME = '.com.apple.mobile_container_manager.metadata.plist'


def _container_root(path):
    '''The container directory a DriveKit path sits under, or '' when there is none.

    The greedy prefix takes the last Documents segment, so an output directory that
    happens to contain one cannot be mistaken for the evidence container.
    '''
    match = _CONTAINER_FROM_DOCUMENTS.match(str(path).replace('\\', '/'))
    return match.group(1) if match else ''


def _container_apps(files_found):
    '''Map a container directory to the bundle id recorded in its metadata plist.

    Built from this artifact's own matched files, so it does not depend on the order
    artifacts run in.
    '''
    apps = {}
    for found in files_found:
        found = str(found)
        if os.path.basename(found) != _METADATA_NAME:
            continue
        try:
            with open(found, 'rb') as handle:
                plist = plistlib.load(handle)
        except (plistlib.InvalidFileException, OSError, ValueError) as error:
            logfunc(f'Google Drive: could not read a container metadata plist: {error}')
            continue
        bundle_id = plist.get('MCMMetadataIdentifier')
        if bundle_id:
            apps[os.path.dirname(found).replace('\\', '/')] = bundle_id
    return apps


def _account_from_path(path):
    match = _ACCOUNT_DIR_RE.search(str(path))
    return match.group(1) if match else ''


def _yes_no(value):
    '''Render a stored boolean, keeping absence empty.

    NULL means the store does not carry the column (or the row has no value),
    so rendering it as No would turn absence into a negative finding.
    '''
    if value is None:
        return ''
    return 'Yes' if value else 'No'


def _text(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return '' if value is None else str(value)


def _when(value):
    '''Convert a stored Unix timestamp, keeping 0 and NULL empty.

    The items table stores 0 in date columns such as viewed_by_me_date; 0 is
    not an observed event, so it is reported empty rather than as 1970.
    '''
    return convert_unix_ts_to_utc(value) if value else ''


def _cello_dbs(files_found):
    return [str(f) for f in files_found if str(f).endswith('cello.db')]


def _decode_account_proto(blob):
    '''Pick the account identity fields out of the cello.db account protobuf.

    The account message sits at field 2.1 of a driveway_account value and at field 1
    of an account value. The message is undocumented, so the email is accepted only with
    an address shape and the image only with a URL shape, and anything else is reported
    empty. The display name is the first non-empty text in field 9 or 3, with no shape
    to test it against. Field 2 is not required: a store on iOS 16.5 and one on iOS 26.3.1
    have no field 2 and still hold the email, image and name.
    '''
    result = {'email': '', 'name': '', 'image': ''}
    try:
        message, _ = blackboxprotobuf.decode_message(blob)
    except _DECODE_ERRORS as ex:
        logfunc(f'Google Drive account protobuf did not decode: {ex}')
        return result

    account = message.get('2', {})
    if isinstance(account, dict):
        account = account.get('1', {})
    if not isinstance(account, dict) or not account:
        account = message.get('1', {})
    if not isinstance(account, dict):
        return result

    candidate = _text(account.get('8'))
    if _EMAIL_RE.match(candidate):
        result['email'] = candidate
    candidate = _text(account.get('5'))
    if candidate.startswith(('http://', 'https://', '//')):
        result['image'] = candidate
    for field in ('9', '3'):
        candidate = account.get(field)
        if isinstance(candidate, bytes):
            name = _text(candidate)
            if name and '\x00' not in name:
                result['name'] = name
                break
    return result


@artifact_processor
def google_drive_accounts(context):
    data_list = []
    source_files = set()
    apps = _container_apps(context.get_files_found())
    for db_path in _cello_dbs(context.get_files_found()):
        source_files.add(db_path)
        account_id = _account_from_path(db_path)
        rows = get_sqlite_db_records(
            db_path,
            "SELECT property, value FROM properties "
            "WHERE property IN ('driveway_account', 'account', 'root_id')")
        values = {record[0]: record[1] for record in rows}
        blob = values.get('driveway_account') or values.get('account')
        decoded = _decode_account_proto(blob) if blob else {
            'email': '', 'name': '', 'image': ''}

        root_title = ''
        root_id = _text(values.get('root_id'))
        if root_id:
            escaped = root_id.replace("'", "''")
            for record in get_sqlite_db_records(
                    db_path, f"SELECT title FROM items WHERE id = '{escaped}'"):
                root_title = record[0]
        data_list.append((
            account_id,
            decoded['email'],
            decoded['name'],
            decoded['image'],
            root_title,
            apps.get(_container_root(db_path), ''),
            context.get_relative_path(db_path),
        ))

    data_headers = (
        'Account ID',
        'Email',
        'Display Name',
        'Profile Image URL',
        'Root Folder Title',
        'Container App',
        'Source Path',
    )
    return data_headers, data_list, '\n'.join(sorted(source_files))


def _local_file_index(files_found):
    '''Map (container, account id, item id) to the content files stored on the device.

    The container is part of the key because one device carries several of these stores,
    an account can appear in more than one of them, and a Drive item id is the same string
    wherever it is cached. Keying on the account and item alone lets one container's cache
    answer for another's.
    '''
    index = {}
    for found in files_found:
        found = str(found)
        match = _CONTENT_FILE_RE.search(found)
        if match:
            key = (_container_root(found), _account_from_path(found), match.group(1))
            index.setdefault(key, []).append(found)
    return index


def _parent_paths(db_path):
    '''Folder title chain per stable_id, walked up through stable_parents.'''
    titles = {}
    parents = {}
    for record in get_sqlite_db_records(
            db_path, 'SELECT stable_id, title FROM items'):
        titles[record[0]] = record[1]
    for record in get_sqlite_db_records(
            db_path, 'SELECT item_stable_id, parent_stable_id FROM stable_parents'):
        parents.setdefault(record[0], record[1])

    def path_for(stable_id):
        chain = []
        current = parents.get(stable_id)
        seen = set()
        while current is not None and current not in seen and len(chain) < 50:
            seen.add(current)
            chain.append(titles.get(current, ''))
            current = parents.get(current)
        return '/'.join(reversed(chain))

    return path_for


@artifact_processor
def google_drive_items(context):
    files_found = context.get_files_found()
    apps = _container_apps(files_found)
    local_files = _local_file_index(files_found)
    data_list = []
    source_files = set()

    query = '''
    SELECT created_date, modified_date, modified_by_me_date, viewed_by_me_date,
           shared_with_me_date, trashed_date, title, is_folder, mime_type,
           quota_bytes, starred, is_owner, trashed, explicitly_trashed, hidden,
           id, stable_id,
           (SELECT value FROM item_properties
            WHERE key = 'offlineStatus' AND item_stable_id = stable_id) AS offline_status,
           is_tombstone
    FROM items
    ORDER BY created_date, items.rowid
    '''
    for db_path in _cello_dbs(files_found):
        source_files.add(db_path)
        account_id = _account_from_path(db_path)
        path_for = _parent_paths(db_path)
        for record in get_sqlite_db_records(db_path, null_absent_columns(db_path, query)):
            media_ref = ''
            stored = local_files.get(
                (_container_root(db_path), account_id, record[15]), [])
            if stored:
                media_ref = check_in_media(stored[0], record[6] or '') or ''
            data_list.append((
                _when(record[0]),
                _when(record[1]),
                _when(record[2]),
                _when(record[3]),
                _when(record[4]),
                _when(record[5]),
                record[6],
                _yes_no(record[7]),
                record[8],
                record[9],
                _yes_no(record[10]),
                _yes_no(record[11]),
                _yes_no(record[12]),
                _yes_no(record[13]),
                _yes_no(record[14]),
                '' if record[18] is None else record[18],
                path_for(record[16]),
                record[15],
                record[17],
                media_ref,
                account_id,
                apps.get(_container_root(db_path), ''),
                context.get_relative_path(db_path),
            ))

    data_headers = (
        ('Created', 'datetime'),
        ('Modified', 'datetime'),
        ('Modified By Me', 'datetime'),
        ('Viewed By Me', 'datetime'),
        ('Shared With Me', 'datetime'),
        ('Trashed Date', 'datetime'),
        'Title',
        'Folder',
        'Mime Type',
        'Quota Bytes',
        'Starred',
        'User is Owner',
        'Trashed',
        'Explicitly Trashed',
        'Hidden',
        'Is Tombstone (as stored)',
        'Folder Path',
        'Item ID',
        'Offline Status (as stored)',
        ('Local File', 'media'),
        'Account ID',
        'Container App',
        'Source Path',
    )
    return data_headers, data_list, '\n'.join(sorted(source_files))


@artifact_processor
def google_drive_local_files(context):
    files_found = context.get_files_found()
    apps = _container_apps(files_found)
    local_files = _local_file_index(files_found)
    data_list = []
    source_paths = set()

    item_query = '''
    SELECT id, title, mime_type, modified_date, trashed,
           (SELECT value FROM item_properties
            WHERE key = 'offlineLastModifiedDate' AND item_stable_id = stable_id)
           AS offline_last_modified
    FROM items
    '''
    items_by_key = {}
    for db_path in _cello_dbs(files_found):
        source_paths.add(db_path)
        account_id = _account_from_path(db_path)
        container = _container_root(db_path)
        for record in get_sqlite_db_records(db_path, null_absent_columns(db_path, item_query)):
            items_by_key[(container, account_id, record[0])] = record

    for (container, account_id, item_id), paths in sorted(local_files.items()):
        item = items_by_key.get((container, account_id, item_id))
        for stored in sorted(paths):
            source_paths.add(os.path.dirname(stored))
            media_ref = check_in_media(stored, os.path.basename(stored)) or ''
            data_list.append((
                _when(item[5]) if item else '',
                _when(item[3]) if item else '',
                os.path.basename(stored),
                item[1] if item else '',
                item[2] if item else '',
                _yes_no(item[4]) if item else '',
                'Yes' if item else 'No',
                item_id,
                media_ref,
                account_id,
                apps.get(_container_root(stored), ''),
                context.get_relative_path(stored),
            ))

    data_headers = (
        ('Offline Last Modified', 'datetime'),
        ('Item Modified', 'datetime'),
        'Local Name',
        'Drive Title',
        'Mime Type',
        'Trashed',
        'In cello.db',
        'Item ID',
        ('File', 'media'),
        'Account ID',
        'Container App',
        'Source Path',
    )
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def google_drive_thumbnails(context):
    files_found = context.get_files_found()
    apps = _container_apps(files_found)
    data_list = []
    source_paths = set()

    titles_by_key = {}
    for db_path in _cello_dbs(files_found):
        source_paths.add(db_path)
        account_id = _account_from_path(db_path)
        container = _container_root(db_path)
        for record in get_sqlite_db_records(db_path, 'SELECT id, title FROM items'):
            titles_by_key[(container, account_id, record[0])] = record[1]

    for found in files_found:
        found = str(found)
        match = _THUMBNAIL_FILE_RE.search(found)
        if not match:
            continue
        source_paths.add(os.path.dirname(found))
        account_id = _account_from_path(found)
        item_id = match.group(1)
        filename = match.group(2)
        suffix = filename.rsplit('-', 1)[-1] if '-' in filename else ''

        extension = None
        try:
            with open(found, 'rb') as handle:
                magic = handle.read(8)
            if magic.startswith(b'\x89PNG'):
                extension = 'png'
            elif magic.startswith(b'\xff\xd8'):
                extension = 'jpg'
        except OSError:
            pass
        media_ref = check_in_media(
            found,
            titles_by_key.get((_container_root(found), account_id, item_id), item_id),
            force_extension=extension) or ''

        data_list.append((
            titles_by_key.get((_container_root(found), account_id, item_id), ''),
            item_id,
            suffix,
            media_ref,
            account_id,
            apps.get(_container_root(found), ''),
            context.get_relative_path(found),
        ))

    data_headers = (
        'Drive Title',
        'Item ID',
        'Filename Number (as stored)',
        ('Thumbnail', 'media'),
        'Account ID',
        'Container App',
        'Source Path',
    )
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def google_drive_comments(context):
    files_found = context.get_files_found()
    apps = _container_apps(files_found)
    data_list = []
    source_files = set()

    titles_by_key = {}
    for db_path in _cello_dbs(files_found):
        source_files.add(db_path)
        cello_account = _account_from_path(db_path)
        cello_container = _container_root(db_path)
        for record in get_sqlite_db_records(db_path, 'SELECT id, title FROM items'):
            titles_by_key[(cello_container, cello_account, record[0])] = record[1]

    query = '''
    SELECT published_date, updated_date, item_identifier, quote, anchor,
           deleted, is_content_reaction, discussion_blob_data
    FROM comments
    ORDER BY published_date
    '''
    for db_path in files_found:
        db_path = str(db_path)
        if not os.path.basename(db_path).startswith('comments_snapshot_') \
                or not db_path.endswith('.db'):
            continue
        source_files.add(db_path)
        account_id = os.path.basename(db_path).replace(
            'comments_snapshot_', '').replace('.db', '')
        for record in get_sqlite_db_records(db_path, null_absent_columns(db_path, query)):
            entries = get_plist_content(record[7]) if record[7] else []
            if not isinstance(entries, list) or not entries:
                entries = [{}]
            identifier = record[2] or ''
            id_part = identifier.split(':', 1)[-1]
            drive_title = titles_by_key.get(
                (_container_root(db_path), account_id, id_part), '')
            for entry in entries:
                if not isinstance(entry, dict):
                    entry = {}
                author = entry.get('author') or {}
                data_list.append((
                    _when(entry.get('publishedMs') or record[0]),
                    _when(record[1]),
                    entry.get('content', ''),
                    author.get('KeyActorEncoderName', ''),
                    author.get('kKeyActorEmailAddress', ''),
                    record[3],
                    drive_title,
                    identifier,
                    entry.get('postId', ''),
                    entry.get('origin', ''),
                    entry.get('actionStateString', ''),
                    _yes_no(record[5]),
                    _yes_no(record[6]),
                    record[4],
                    account_id,
                    apps.get(_container_root(db_path), ''),
                    context.get_relative_path(db_path),
                ))

    data_headers = (
        ('Published', 'datetime'),
        ('Updated', 'datetime'),
        'Comment',
        'Author Name',
        'Author Email',
        'Quoted Text',
        'Drive Title',
        'Item Identifier (as stored)',
        'Post ID',
        'Origin (as stored)',
        'Action State (as stored)',
        'Deleted',
        'Content Reaction',
        'Anchor (as stored)',
        'Account ID',
        'Container App',
        'Source Path',
    )
    return data_headers, data_list, '\n'.join(sorted(source_files))
