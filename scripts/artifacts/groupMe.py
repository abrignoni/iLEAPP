__artifacts_v2__ = {
    'groupMeMessages': {
        'name': 'GroupMe - Messages',
        'description': 'Direct and group messages, attachments and shared locations from GroupMe',
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-22',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': "Picture is a cached copy of the message's image attachment, found by the"
                 " attachment's web address (ZGMATTACHMENT.ZURL) in the caches of the same"
                 " app container. Each size is tried in turn: the address as stored, then "
                 "with .large added, then with .preview added. For each size the URL cache"
                 " databases com.groupme.iphone-app/Cache.db and ImageFetch/Cache.db are "
                 "looked up first, which record the address of each cached response and "
                 "keep it as a file in fsCachedData or as bytes in the database (every "
                 "match on the tested images was a file). Then Library/Caches/imagecache "
                 "is looked up, where the file name is the SHA-512 of the address with "
                 "every character that is not a letter or digit removed. The imagecache "
                 "naming is derived from the files, not from the app's code: of the files "
                 "there, 249 of 252 on iphone11_ios17 and 108 of 109 on hickman_ios15 have"
                 " the name of an address in GroupMe.sqlite or the URL cache under this "
                 "rule, as is or with .large or .preview added. Picture was filled on 10 "
                 "of 18 image messages on iphone11_ios17, 5 of 10 on hickman_ios15 and 2 "
                 "of 2 on hickman_ios14. On 15 of those 17 the picture has the width and "
                 "height written in its address; on the other 2 the copy found was a "
                 ".large one, smaller than that size, and no full-size copy was found in "
                 "those places. A blank Picture beside an image attachment means no copy "
                 "was found in those places. The Library/Caches/GMImages-ver513 folder "
                 "seen on hickman_ios14 is not read. "
                 'Deletion Status Recorded, System Deleted and Deletion Actor (as stored) '
                 'come from ZGMMESSAGE.ZMESSAGEDELETIONSTATUS, an NSKeyedArchiver archive '
                 'of a GMMessageDeletionStatus object whose keys are isSystemDeleted and '
                 'deletionActor. In the tested images the column is populated only on '
                 'rows whose stored message text is the deleted-message placeholder, and '
                 'ZHIDDEN is 0 on every one of them, so the Hidden column does not '
                 'identify these rows. The value domain of deletionActor is not '
                 'documented, so it is reported as stored. The app binary types the '
                 'property as a signed integer and declares the enum '
                 'GroupMe.MessageDeletionStatus.DeletionActor with three cases and no '
                 'payloads, but its case names are absent from the reflection metadata of '
                 'the shipped binary, so the mapping is not recoverable from it '
                 '(GroupMe.app/GroupMe, com.groupme.iphone-app 6.102.4). The separate '
                 'three-case enum GroupMe.MessageDeletionMode (senderAndAdmin, admin, '
                 'nobody) is the deletion permission setting and is not this column. '
                 'Older stores lack the column and are read as NULL, observed on an iOS '
                 '14.3 image; on an iOS 15.3.1 image the archived object carries '
                 'isSystemDeleted with no deletionActor key. From Me is 1 when the row\'s sender id '
                 'equals the userId value in com.groupme.iphone-app.plist, 0 when it does not, and '
                 'blank for system messages or when no userId was read from that file. Chat Type '
                 '(as stored) is the ZCHATTYPE value of the linked ZGMCHAT row, reported as '
                 'stored with no label applied; it is blank when no chat row is linked or the '
                 'stored value is NULL. The meaning of values other than group is not '
                 'established here. ' 'Every GroupMe.sqlite found is read, under Library/Application Support and under '
                 'Documents, and Source File names the store each row came from. On the iOS 17.3 '
                 'image both exist and the Documents copy holds the same tables with no rows in any '
                 'of the GroupMe entity tables (only the Core Data metadata tables hold rows); the '
                 'iOS 14.3 and 15.3.1 images hold only the Documents copy.',
        'paths': (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/GroupMe.sqlite*',
            '*/mobile/Containers/Data/Application/*/Documents/GroupMe.sqlite*',
            '*/mobile/Containers/Data/Application/*/Library/Preferences/com.groupme.iphone-app.plist',
        ),
        'output_types': 'all',
        'artifact_icon': 'message',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 146 rows across 3 conversations; 1 hidden message and 4 carrying a deletion status record (deletionActor 0, isSystemDeleted false)',
            'hickman_ios15': 'iOS 15.3.1 | 66 rows across 2 conversations; 3 carrying a deletion status record that archives isSystemDeleted with no deletionActor key',
            'hickman_ios14': 'iOS 14.3 | 14 rows in 1 conversation; ZMESSAGEDELETIONSTATUS absent from this store and read as NULL',
        },
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Chat ID',
                'conversationLabelColumn': 'Conversation',
                'textColumn': 'Message',
                'mediaColumn': 'Picture',
                'directionColumn': 'From Me',
                'directionSentValue': 1,
                'timeColumn': 'Timestamp',
                'senderColumn': 'Sender',
            }
        }
    },
    'groupMeChats': {
        'name': 'GroupMe - Chats',
        'description': 'Rows of the ZGMCHAT table of GroupMe.sqlite, with the chat type as stored',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-10-19',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': 'Chat Type (as stored) is ZGMCHAT.ZCHATTYPE reported as stored, blank when the '
                 'stored value is NULL. The meaning of values other than group is not '
                 'established here. ' 'Every GroupMe.sqlite found is read, under Library/Application Support and under '
                 'Documents, and Source File names the store each row came from. On the iOS 17.3 '
                 'image both exist and the Documents copy holds the same tables with no rows in any '
                 'of the GroupMe entity tables (only the Core Data metadata tables hold rows); the '
                 'iOS 14.3 and 15.3.1 images hold only the Documents copy.',
        'paths': (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/GroupMe.sqlite*',
            '*/mobile/Containers/Data/Application/*/Documents/GroupMe.sqlite*',
        ),
        'output_types': 'standard',
        'artifact_icon': 'users-group',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 15 rows (2 with the stored type group, 13 with another stored type or none)',
            'hickman_ios15': 'iOS 15.3.1 | 12 rows',
            'hickman_ios14': 'iOS 14.3 | 1 row',
        },
    },
    'groupMeGroupMembers': {
        'name': 'GroupMe - Group Members',
        'description': "Members recorded for GroupMe groups in the app's store, with the member "
                       "state as stored",
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-10-19',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': 'Every GroupMe.sqlite found is read, under Library/Application Support and under '
                 'Documents, and Source File names the store each row came from. On the iOS 17.3 '
                 'image both exist and the Documents copy holds the same tables with no rows in any '
                 'of the GroupMe entity tables (only the Core Data metadata tables hold rows); the '
                 'iOS 14.3 and 15.3.1 images hold only the Documents copy.',
        'paths': (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/GroupMe.sqlite*',
            '*/mobile/Containers/Data/Application/*/Documents/GroupMe.sqlite*',
        ),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'users',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 5 rows',
            'hickman_ios15': 'iOS 15.3.1 | 2 rows',
            'hickman_ios14': 'iOS 14.3 | 2 rows',
        },
    },
    'groupMeContacts': {
        'name': 'GroupMe - Contacts',
        'description': 'Contacts and relationships stored by the GroupMe application',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-10-19',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': 'Every GroupMe.sqlite found is read, under Library/Application Support and under '
                 'Documents, and Source File names the store each row came from. On the iOS 17.3 '
                 'image both exist and the Documents copy holds the same tables with no rows in any '
                 'of the GroupMe entity tables (only the Core Data metadata tables hold rows); the '
                 'iOS 14.3 and 15.3.1 images hold only the Documents copy.',
        'paths': (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/GroupMe.sqlite*',
            '*/mobile/Containers/Data/Application/*/Documents/GroupMe.sqlite*',
        ),
        'output_types': 'standard',
        'artifact_icon': 'address-book',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 14 rows',
            'hickman_ios15': 'iOS 15.3.1 | 2 rows',
            'hickman_ios14': 'iOS 14.3 | 1 row',
        },
    },
    'groupMeCachedPictures': {
        'name': 'GroupMe - Cached Pictures',
        'description': "Pictures in the GroupMe app's caches, with where the app's store records each one's address",
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-22',
        'last_update_date': '2026-12-22',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': "One row per picture found in the app's caches: Library/Caches/com.groupme.iphone-app"
                 " and ImageFetch (Cache.db and fsCachedData) and Library/Caches/imagecache. A cached "
                 "item is listed when its first bytes are those of an image format the tool "
                 "recognizes, such as JPEG, PNG, GIF, WebP, HEIC or AVIF. A file in fsCachedData with "
                 "no row in Cache.db is not read; none was seen on the tested images. The "
                 "Library/Caches/GMImages-ver513 folder seen on hickman_ios14 is not read. When a "
                 "picture is cached under several addresses one copy is shown. Size is the ending of "
                 "the address it was cached under: full means no ending, then large, preview and "
                 "avatar, tried in that order. It is not a measured pixel size. Recorded In lists "
                 "where GroupMe.sqlite holds the picture's address. Blank means the address is not the"
                 " value of any of these nine columns: ZGMATTACHMENT.ZURL and ZVIDEOTHUMBNAILURL, "
                 "ZGMMESSAGE.ZFIRSTIMAGEURL and ZAVATARURL, ZGMGALLERYIMAGE.ZURL and ZAVATARURL, and "
                 "ZAVATARURL of ZGMCHAT, ZGMMEMBER and ZGMRELATIONSHIP. Other columns are not "
                 "searched. On iphone11_ios17 one address with a blank Recorded In is inside "
                 "ZGMMESSAGE.ZGENERICDATA. A blank Recorded In does not show that a message was "
                 "deleted. Why the app cached a picture whose address the store does not hold is not "
                 "established. Cached is the earliest time_stamp the URL cache holds for the address "
                 "of the copy shown, a UTC text time whose column defaults to SQLite's "
                 "CURRENT_TIMESTAMP. It is the cache's time, not the time the picture was sent, and is"
                 " blank when the URL cache has no entry for that copy. File Modified is the modified "
                 "time the tool reads from the input for the file shown. When the input records only a"
                 " date and time with no zone, as a zip entry with only its DOS time does, File "
                 "Modified is blank and Modified (no zone, as stored) shows that reading. From a "
                 "folder copy File Modified can be the copy's time and not the device's. Both are "
                 "blank when the picture is stored as bytes inside Cache.db. imagecache names follow "
                 "the rule described in GroupMe - Messages, which is derived from the files. Picture "
                 "Address is blank when no address in those columns or in the URL cache gives that "
                 "name; Recorded In is then blank too. Entries from powerups.s3.amazonaws.com (PNG "
                 "files under /emoji/), powerup.groupme.com, ss3.4sqi.net (place category icons by "
                 "their path) and images.mxpnl.com are left out. A container with no GroupMe.sqlite is"
                 " not read.",
        'paths': (
            '*/mobile/Containers/Data/Application/*/Library/Application Support/GroupMe.sqlite*',
            '*/mobile/Containers/Data/Application/*/Documents/GroupMe.sqlite*',
        ),
        'output_types': 'standard',
        'artifact_icon': 'photo',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 34 rows',
            'hickman_ios15': 'iOS 15.3.1 | 9 rows',
            'hickman_ios14': 'iOS 14.3 | 2 rows',
        },
    },
    'groupMeAccount': {
        'name': 'GroupMe - Account Information',
        'description': 'Local GroupMe account details from the application preferences',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-08-18',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': '',
        'paths': ('*/mobile/Containers/Data/Application/*/Library/Preferences/com.groupme.iphone-app.plist',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'user',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 13 rows',
            'hickman_ios15': 'iOS 15.3.1 | 11 rows',
            'hickman_ios14': 'iOS 14.3 | 10 rows',
        },
    },
}

import hashlib
import os
import plistlib
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from scripts import filetype
from scripts.artifacts.spotlightIndex import _file_times
from scripts.ilapfuncs import artifact_processor, check_in_embedded_media, check_in_media, logfunc, \
    convert_unix_ts_to_utc, does_column_exist_in_db, does_table_exist_in_db, \
    get_file_path, get_plist_content, get_plist_file_content, get_sqlite_db_records, \
    convert_cocoa_core_data_ts_to_utc, null_absent_columns

# Z_ENT values from Z_PRIMARYKEY. GroupMe keeps direct messages and group
# messages in the same ZGMMESSAGE table and tells them apart by entity.
ENTITY_DIRECT_MESSAGE = 15
ENTITY_GROUP_LINE = 16

# Account keys worth surfacing from the preferences plist. The plist also holds
# a large amount of SDK/telemetry noise which is deliberately left out.
ACCOUNT_KEYS = (
    ('userId', 'User ID'),
    ('GMAppVersion', 'App Version'),
    ('GMLastChatViewed', 'Last Chat Viewed'),
    ('GMTimeLastDidFullRefresh', 'Last Full Refresh'),
    ('kLastScannedAddressBook', 'Address Book Last Scanned'),
    ('lastFetchedRelationships', 'Relationships Last Fetched'),
    ('userProfileLastRefresh', 'Profile Last Refreshed'),
    ('syncContactsToServer', 'Sync Contacts To Server'),
    ('apnsId', 'APNS ID'),
)

def _store_paths(files_found):
    """Every GroupMe.sqlite found, in a fixed order.

    The app has kept its store under Documents (iOS 14.3 and 15.3.1 images) and
    under Library/Application Support (iOS 17.3 image), and an extraction can
    hold both. Reading only the first match let file order decide which one was
    reported, so every copy is read and each row names its store.
    """
    return sorted({path for path in files_found if Path(path).match('GroupMe.sqlite')})


# The app asks for a picture at its full address, and for smaller copies at the address with
# one of these added. The full picture is looked up first.
_RENDITIONS = ('', '.large', '.preview')


def _web_cache(context, database):
    """{address: (cached file or None, bytes or None)} from one of the app's URL cache databases."""
    query = """
    SELECT r.request_key AS address, d.isDataOnFS AS onDisk, d.receiver_data AS body
    FROM cfurl_cache_response r
    JOIN cfurl_cache_receiver_data d ON d.entry_ID = r.entry_ID
    WHERE r.request_key LIKE 'http%'
    """
    cached = {}
    try:
        for record in get_sqlite_db_records(database, query):
            body = record['body']
            if record['onDisk']:
                name = body.decode('utf-8', 'replace') if isinstance(body, bytes) else str(body)
                cached[record['address']] = (os.path.join(os.path.dirname(database), 'fsCachedData', name), None)
            elif isinstance(body, bytes):
                cached[record['address']] = (None, body)
    except sqlite3.DatabaseError as ex:
        logfunc(f'GroupMe: {context.get_relative_path(database)} not read: {ex}')
    return cached


def _picture_caches(context, store_path):
    """({address: its URL cache entries}, {file name: path} of imagecache) for the container a store sits in."""
    container = re.search(r'/Data/Application/([^/]+)/', '/' + context.get_relative_path(store_path).replace('\\', '/'))
    if not container:
        return {}, {}
    base = f'*/Data/Application/{container.group(1)}/Library/Caches/'
    search = context.get_seeker().search
    entries = {}
    for folder in ('com.groupme.iphone-app', 'ImageFetch'):
        search(f'{base}{folder}/fsCachedData/*')
        for database in sorted(str(path) for path in search(f'{base}{folder}/Cache.db*') or []):
            if os.path.basename(database) == 'Cache.db':
                for address, entry in _web_cache(context, database).items():
                    entries.setdefault(address, []).append((database, *entry))
    images = {os.path.basename(path).lower(): str(path) for path in search(f'{base}imagecache/*') or []}
    return entries, images


def _copies(address, entries, images, sizes=_RENDITIONS):
    """(size, cache database, file or None, bytes or None) of every cached copy of a picture, the best first."""
    for size in sizes:
        for database, path, body in entries.get(address + size, ()):
            if path and os.path.isfile(path):
                yield size, database, path, None
            elif body:
                yield size, database, None, body
        key = re.sub(r'[^A-Za-z0-9]', '', address + size)
        path = images.get(hashlib.sha512(key.encode('utf-8')).hexdigest())
        if path:
            yield size, None, path, None


def _is_ten_bit_heic(path, body):
    """True for a HEIC of the 10 bit brand heix, which the shared image matchers do not name."""
    if path:
        with open(path, 'rb') as handle:
            body = handle.read(12)
    return body[4:12] == b'ftypheix'


def _check_in(size, database, path, body):
    """The media reference of one cached copy."""
    name = 'GroupMe picture' + size
    kind = {'force_type': 'image/heic', 'force_extension': 'heic'} if _is_ten_bit_heic(path, body) else {}
    return check_in_media(path, name, **kind) if path else check_in_embedded_media(database, body, name, **kind)


def _picture(address, entries, images):
    """The cached copy of a picture attachment, from the first cache and size that hold it."""
    for copy in _copies(address, entries, images):
        reference = _check_in(*copy)
        if reference:
            return reference
    return ''


def _pictures_by_message(context, path):
    """Message row id mapped to the media reference of its picture, or a list when it has several."""
    query = """
    SELECT ZMESSAGE AS messageRowId, ZURL AS address
    FROM ZGMATTACHMENT
    WHERE ZTYPE = 'image' AND ZURL LIKE 'http%'
    ORDER BY ZMESSAGE, Z_PK
    """
    records = list(get_sqlite_db_records(path, null_absent_columns(path, query)))
    if not records:
        return {}
    entries, images = _picture_caches(context, path)
    found = {}
    for record in records:
        reference = _picture(record['address'], entries, images)
        if reference:
            found.setdefault(record['messageRowId'], []).append(reference)
    return {row: references[0] if len(references) == 1 else references for row, references in found.items()}


# Resolves both direct messages (ZUSER) and group lines (ZGROUP) to ZGMCHAT.
CHAT_JOIN = 'LEFT JOIN ZGMCHAT c ON c.Z_PK = COALESCE(m.ZGROUP, m.ZUSER)'


def _get_local_user_id(files_found):
    """Read the signed-in GroupMe user ID from the application preferences.

    Message rows carry the sender's user ID but no direction flag, so the local
    user ID is what makes 'From Me' possible. Returns None when the preferences
    plist was not collected, in which case direction is left blank rather than
    guessed.
    """
    plist_path = get_file_path(files_found, 'com.groupme.iphone-app.plist')
    if not plist_path:
        return None
    try:
        plist = get_plist_file_content(plist_path)
    except (plistlib.InvalidFileException, OSError, ValueError) as ex:
        logfunc(f'Could not read GroupMe preferences plist: {ex}')
        return None
    user_id = plist.get('userId') if plist else None
    return str(user_id) if user_id is not None else None


def _decode_deletion_status(blob):
    """Unpack a ZMESSAGEDELETIONSTATUS archive into its two stored values.

    The column holds an NSKeyedArchiver archive of a GMMessageDeletionStatus
    object. Returns (recorded, isSystemDeleted, deletionActor), where recorded
    says a status object was stored at all. Either key can be absent: an iOS 15
    store archives isSystemDeleted on its own, so a missing key is reported
    empty rather than as a value.
    """
    if not blob:
        return '', '', ''
    status = get_plist_content(blob)
    if not isinstance(status, dict):
        return '', '', ''
    system_deleted = status.get('isSystemDeleted')
    actor = status.get('deletionActor')
    return (
        'Yes',
        '' if system_deleted is None else ('Yes' if system_deleted else 'No'),
        '' if actor is None else actor,
    )


def _coordinate_text(value):
    """Python's own text for a stored coordinate, or '' when there is none.

    Joining the values in SQL with GROUP_CONCAT made SQLite turn each float into text,
    and that text depends on the SQLite library the run links: through 3.51 it keeps 15
    significant digits (35.6612259448805), from 3.52 it keeps 17 (35.661225944880535).
    Python prints the same float the same way on every platform.
    """
    if value is None:
        return ''
    return str(value)


def _locations_by_message(path):
    """Message row id mapped to its location attachments' latitudes, longitudes and venue
    names, each joined with ', ' in attachment row order.

    Only location attachments carry real coordinates; every other type stores 0.0/0.0,
    which would litter the map output with null island. The three columns are built from
    one ordered read, so the nth latitude, longitude and venue belong to the same
    attachment; GROUP_CONCAT gives no order, so three separate ones did not promise that.
    """
    query = """
    SELECT a.ZMESSAGE AS messageRowId, a.ZLAT AS latitude, a.ZLNG AS longitude,
           a.ZVENUENAME AS venueName
    FROM ZGMATTACHMENT a
    WHERE a.ZTYPE = 'location'
    ORDER BY a.ZMESSAGE, a.Z_PK
    """
    grouped = {}
    for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
        grouped.setdefault(record['messageRowId'], []).append(record)
    locations = {}
    for message_row_id, attachments in grouped.items():
        # A missing venue keeps its slot as '', so the nth venue is the nth attachment's.
        venues = [_coordinate_text(a['venueName']) for a in attachments]
        locations[message_row_id] = (
            ', '.join(_coordinate_text(a['latitude']) for a in attachments),
            ', '.join(_coordinate_text(a['longitude']) for a in attachments),
            ', '.join(venues) if any(venues) else None,
        )
    return locations


@artifact_processor
def groupMeMessages(context):
    files_found = context.get_files_found()
    store_paths = _store_paths(files_found)
    data_list = []

    local_user_id = _get_local_user_id(files_found)
    if local_user_id is None:
        logfunc('GroupMe preferences plist not found; message direction will be blank.')

    query = f'''
    SELECT
        m.ZCREATEDAT,
        m.Z_ENT,
        m.ZNAME AS senderName,
        m.ZUSERID AS senderId,
        m.ZMESSAGE AS message,
        m.ZSYSTEM AS isSystem,
        m.ZHIDDEN AS isHidden,
        m.ZFAVORITEDBY AS favoritedBy,
        m.ZMESSAGEDELETIONSTATUS AS deletionStatus,
        m.ZREPLYMESSAGEID AS replyMessageId,
        m.ZSOURCEGUID AS sourceGuid,
        COALESCE(m.ZDIRECTMESSAGEID, m.ZLINEID) AS messageId,
        c.Z_PK AS chatRowId,
        c.ZNAME AS chatName,
        c.ZCHATTYPE AS chatType,
        c.ZCHATID AS chatId,
        (SELECT GROUP_CONCAT(a.ZTYPE, ', ') FROM ZGMATTACHMENT a
          WHERE a.ZMESSAGE = m.Z_PK) AS attachmentType,
        (SELECT GROUP_CONCAT(COALESCE(a.ZURL, a.ZFILENAME), ', ') FROM ZGMATTACHMENT a
          WHERE a.ZMESSAGE = m.Z_PK AND COALESCE(a.ZURL, a.ZFILENAME) IS NOT NULL) AS attachmentUrl,
        m.Z_PK AS messageRowId
    FROM ZGMMESSAGE m
    {CHAT_JOIN}
    ORDER BY m.ZCREATEDAT
    '''

    locations_by_store = {path: _locations_by_message(path) for path in store_paths}
    pictures_by_store = {path: _pictures_by_message(context, path) for path in store_paths}

    for source_path, record in (
            (path, record) for path in store_paths
            for record in get_sqlite_db_records(path, null_absent_columns(path, query))):
        sender_id = record['senderId']
        if local_user_id is not None and not record['isSystem']:
            from_me = 1 if str(sender_id) == local_user_id else 0
        else:
            from_me = ''

        chat_type = record['chatType']
        conversation = record['chatName'] or record['chatId'] or ''

        latitude, longitude, venue_name = locations_by_store[source_path].get(
            record['messageRowId'], ('', '', None))

        deletion_recorded, system_deleted, deletion_actor = \
            _decode_deletion_status(record['deletionStatus'])

        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZCREATEDAT']),
            from_me,
            record['senderName'],
            conversation,
            record['message'],
            pictures_by_store[source_path].get(record['messageRowId'], ''),
            record['chatId'],
            chat_type if chat_type is not None else '',
            sender_id,
            record['attachmentType'],
            record['attachmentUrl'],
            venue_name,
            latitude,
            longitude,
            'Yes' if record['isSystem'] else '',
            'Yes' if record['isHidden'] else '',
            deletion_recorded,
            system_deleted,
            deletion_actor,
            'Yes' if record['favoritedBy'] else '',
            record['replyMessageId'],
            record['messageId'],
            record['sourceGuid'],
            context.get_relative_path(source_path),
        ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'From Me',
        'Sender',
        'Conversation',
        'Message',
        ('Picture', 'media'),
        'Chat ID',
        'Chat Type (as stored)',
        'Sender ID',
        'Attachment Type',
        'Attachment',
        'Venue Name',
        'Latitude',
        'Longitude',
        'System Message',
        'Hidden',
        'Deletion Status Recorded',
        'System Deleted',
        'Deletion Actor (as stored)',
        'Favorited By',
        'Reply To Message ID',
        'Message ID',
        'Source GUID',
        'Source File',
    )

    return data_headers, data_list, '\n'.join(store_paths) or None


@artifact_processor
def groupMeChats(context):
    store_paths = _store_paths(context.get_files_found())
    data_list = []

    query = '''
    SELECT
        c.ZCREATEDAT,
        c.ZUPDATEDAT,
        c.ZLASTMESSAGEDATE,
        c.ZLASTVIEWED,
        c.ZNAME AS chatName,
        c.ZCHATID AS chatId,
        c.ZCHATTYPE AS chatType,
        c.ZGROUPTYPE AS groupType,
        c.ZGROUPDESCRIPTION AS groupDescription,
        c.ZUSERID AS otherUserId,
        c.ZCREATORID AS creatorId,
        c.ZUNREADCOUNT AS unreadCount,
        c.ZMUTED AS muted,
        c.ZHIDDEN AS hidden,
        c.ZSHAREURL AS shareUrl,
        c.ZAVATARURL AS avatarUrl,
        (SELECT COUNT(*) FROM ZGMMESSAGE m
          WHERE COALESCE(m.ZGROUP, m.ZUSER) = c.Z_PK) AS messageCount
    FROM ZGMCHAT c
    ORDER BY c.ZLASTMESSAGEDATE
    '''

    for source_path, record in (
            (path, record) for path in store_paths for record in get_sqlite_db_records(path, query)):
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZCREATEDAT']) if record['ZCREATEDAT'] else '',
            convert_cocoa_core_data_ts_to_utc(record['ZLASTMESSAGEDATE']) if record['ZLASTMESSAGEDATE'] else '',
            convert_cocoa_core_data_ts_to_utc(record['ZLASTVIEWED']) if record['ZLASTVIEWED'] else '',
            record['chatName'],
            record['chatId'],
            record['chatType'] if record['chatType'] is not None else '',
            record['groupType'],
            record['groupDescription'],
            record['otherUserId'],
            record['creatorId'],
            record['messageCount'],
            record['unreadCount'],
            'Yes' if record['muted'] else '',
            'Yes' if record['hidden'] else '',
            record['shareUrl'],
            record['avatarUrl'],
            context.get_relative_path(source_path),
        ))

    data_headers = (
        ('Created', 'datetime'), ('Last Message', 'datetime'), ('Last Viewed', 'datetime'),
        'Chat Name', 'Chat ID', 'Chat Type (as stored)', 'Group Type',
        'Group Description',
        'Other Party User ID', 'Creator ID', 'Message Count', 'Unread Count',
        'Muted', 'Hidden', 'Share URL', 'Avatar URL', 'Source File')

    return data_headers, data_list, '\n'.join(store_paths) or None


@artifact_processor
def groupMeGroupMembers(context):
    store_paths = _store_paths(context.get_files_found())
    data_list = []

    query = '''
    SELECT
        mem.ZNAME AS nickname,
        mem.ZREALNAME AS realName,
        mem.ZGLOBALUSERID AS userId,
        mem.ZMEMBERID AS memberId,
        mem.ZSTATE AS state,
        mem.ZISAUTOKICKED AS autoKicked,
        mem.ZAVATARURL AS avatarUrl,
        c.ZNAME AS groupName,
        c.ZCHATID AS groupId
    FROM ZGMMEMBER mem
    LEFT JOIN ZGMCHAT c ON c.Z_PK = mem.ZGROUP
    ORDER BY c.ZNAME, mem.ZNAME
    '''

    for source_path, record in (
            (path, record) for path in store_paths for record in get_sqlite_db_records(path, query)):
        data_list.append((
            record['groupName'],
            record['groupId'],
            record['nickname'],
            record['realName'],
            record['userId'],
            record['memberId'],
            record['state'],
            'Yes' if record['autoKicked'] else '',
            record['avatarUrl'],
            context.get_relative_path(source_path),
        ))

    data_headers = (
        'Group Name', 'Group ID', 'Nickname', 'Real Name', 'User ID',
        'Member ID', 'State', 'Auto Kicked', 'Avatar URL', 'Source File')

    return data_headers, data_list, '\n'.join(store_paths) or None


@artifact_processor
def groupMeContacts(context):
    store_paths = _store_paths(context.get_files_found())
    data_list = []

    query = '''
    SELECT
        r.ZCREATEDAT,
        r.ZUPDATEDAT,
        r.ZNAME AS name,
        r.ZPHONENUMBER AS phoneNumber,
        r.ZUSERID AS userId,
        r.ZRELATIONSHIPID AS relationshipId,
        r.ZBLOCKED AS blocked,
        r.ZHIDDEN AS hidden,
        r.ZISAPPUSER AS isAppUser,
        r.ZAVATARURL AS avatarUrl,
        ab.ZFULLNAME AS addressBookName,
        ab.ZCONTACTSID AS addressBookId
    FROM ZGMRELATIONSHIP r
    LEFT JOIN ZGMABCONTACT ab ON ab.ZRELATIONSHIP = r.Z_PK
    ORDER BY r.ZNAME
    '''

    for source_path, record in (
            (path, record) for path in store_paths for record in get_sqlite_db_records(path, query)):
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZCREATEDAT']) if record['ZCREATEDAT'] else '',
            convert_cocoa_core_data_ts_to_utc(record['ZUPDATEDAT']) if record['ZUPDATEDAT'] else '',
            record['name'],
            record['addressBookName'],
            record['phoneNumber'],
            record['userId'],
            record['relationshipId'],
            'Yes' if record['blocked'] else '',
            'Yes' if record['hidden'] else '',
            'Yes' if record['isAppUser'] else '',
            record['addressBookId'],
            record['avatarUrl'],
            context.get_relative_path(source_path),
        ))

    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Name',
        'Address Book Name', ('Phone Number', 'phonenumber'), 'User ID',
        'Relationship ID', 'Blocked', 'Hidden', 'GroupMe User',
        'Address Book ID', 'Avatar URL', 'Source File')

    return data_headers, data_list, '\n'.join(store_paths) or None


@artifact_processor
def groupMeAccount(context):
    source_path = get_file_path(context.get_files_found(), 'com.groupme.iphone-app.plist')
    data_list = []

    plist = get_plist_file_content(source_path)
    if plist:
        for key, label in ACCOUNT_KEYS:
            if key in plist:
                data_list.append((label, str(plist[key])))

        # The 'user' key holds the account profile dictionary.
        user = plist.get('user')
        if isinstance(user, dict):
            for key in ('name', 'email', 'phone_number', 'created_at', 'user_id'):
                if key in user:
                    data_list.append((f'Profile {key.replace("_", " ").title()}', str(user[key])))

    data_headers = ('Key', 'Value')

    return data_headers, data_list, source_path


# Where GroupMe.sqlite records a picture's address.
_ADDRESS_COLUMNS = (
    ('ZGMATTACHMENT', 'ZURL', 'Message attachment'),
    ('ZGMATTACHMENT', 'ZVIDEOTHUMBNAILURL', 'Video thumbnail'),
    ('ZGMMESSAGE', 'ZFIRSTIMAGEURL', 'Message image'),
    ('ZGMMESSAGE', 'ZAVATARURL', 'Message sender avatar'),
    ('ZGMGALLERYIMAGE', 'ZURL', 'Gallery'),
    ('ZGMGALLERYIMAGE', 'ZAVATARURL', 'Gallery sender avatar'),
    ('ZGMCHAT', 'ZAVATARURL', 'Chat avatar'),
    ('ZGMMEMBER', 'ZAVATARURL', 'Group member avatar'),
    ('ZGMRELATIONSHIP', 'ZAVATARURL', 'Contact avatar'),
)
_CACHED_SIZES = _RENDITIONS + ('.avatar',)
# Sticker sheets, place icons and an analytics image: nothing a user sent or set.
_CATALOGUE_HOSTS = ('powerups.s3.amazonaws.com', 'powerup.groupme.com', 'ss3.4sqi.net', 'images.mxpnl.com')


def _full_address(address):
    """The address without the size the app adds to it."""
    return re.sub(r'\.(large|preview|avatar)$', '', address)


def _is_picture(path, body):
    """True when a cached copy is an image by its content."""
    return filetype.image_match(path or body) is not None or _is_ten_bit_heic(path, body)


def _recorded_addresses(store_path):
    """{full address: [where the store records it]}."""
    recorded = {}
    for table, column, label in _ADDRESS_COLUMNS:
        if not does_table_exist_in_db(store_path, table) or not does_column_exist_in_db(store_path, table, column):
            continue
        query = f"SELECT DISTINCT {column} AS address FROM {table} WHERE {column} LIKE 'http%'"
        for record in get_sqlite_db_records(store_path, query):
            labels = recorded.setdefault(_full_address(record['address']), [])
            if label not in labels:
                labels.append(label)
    return recorded


def _cached_times(context, databases):
    """{address as cached: earliest response time the URL cache databases hold for it}."""
    times = {}
    for database in databases:
        try:
            for record in get_sqlite_db_records(
                    database, "SELECT request_key AS address, time_stamp AS cached FROM cfurl_cache_response"):
                address, cached = str(record['address']), record['cached']
                if cached and cached < times.get(address, '~'):
                    times[address] = cached
        except (sqlite3.DatabaseError, TypeError) as ex:
            logfunc(f'GroupMe: response times in {context.get_relative_path(database)} not read: {ex}')
    return times


def _utc_reading(text):
    """A 'YYYY-MM-DD HH:MM:SS' UTC reading as a datetime, '' when it is not one."""
    try:
        return datetime.strptime(text, '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return ''


@artifact_processor
def groupMeCachedPictures(context):
    """One row per picture in the app's caches, whether or not anything in the store points to it."""
    data_headers = (
        ('Cached', 'datetime'), ('File Modified', 'datetime'), 'Modified (no zone, as stored)', ('Picture', 'media'), 'Recorded In', 'Picture Address',
        'Size', 'File Name')
    data_list, sources, containers = [], [], {}
    for store_path in _store_paths(context.get_files_found()):
        match = re.search(r'/Data/Application/([^/]+)/', '/' + context.get_relative_path(store_path).replace('\\', '/'))
        if match:
            containers.setdefault(match.group(1), []).append(store_path)

    for stores in containers.values():
        recorded = {}
        for store_path in stores:
            for address, labels in _recorded_addresses(store_path).items():
                known = recorded.setdefault(address, [])
                known.extend(label for label in labels if label not in known)
        entries, images = _picture_caches(context, stores[0])
        databases = sorted({database for found in entries.values() for database, _, _ in found})
        sources += stores + databases
        times = _cached_times(context, databases)
        named = set()
        for address in dict.fromkeys([*recorded, *map(_full_address, entries)]):
            copies = list(_copies(address, entries, images, _CACHED_SIZES))
            named.update(path for _, _, path, _ in copies)
            if urlsplit(address).hostname in _CATALOGUE_HOSTS:
                continue
            for copy in copies:
                size, _, path, body = copy
                reference = _check_in(*copy) if _is_picture(path, body) else None
                if not reference:
                    continue
                modified, no_zone = _file_times(context.get_seeker(), path) if path else (None, '')
                data_list.append((
                    _utc_reading(times.get(address + size)), convert_unix_ts_to_utc(modified) or '', no_zone, reference,
                    ', '.join(recorded.get(address, ())), address, size.lstrip('.') or 'full',
                    os.path.basename(path) if path else ''))
                if path:
                    sources.append(path)
                break
        for name, path in sorted(images.items()):
            if path in named or not os.path.isfile(path) or not _is_picture(path, None):
                continue
            reference = _check_in('', None, path, None)
            if reference:
                modified, no_zone = _file_times(context.get_seeker(), path)
                data_list.append(('', convert_unix_ts_to_utc(modified) or '', no_zone, reference, '', '', '', name))
                sources.append(path)
    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
