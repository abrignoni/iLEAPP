__artifacts_v2__ = {
    "sharedAlbums": {
        "name": "iCloud Shared Albums",
        "description": "Shared Albums recorded in MediaStream's albumshare Model.sqlite: name, owner, "
                       "subscription date and stored URL",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of the Albums table of MediaStream/albumshare/<account>/Model.sqlite; Album "
                 "GUID, Album and URL are its columns and the other values come from the archived object in "
                 "obj. Subscribed is subscriptionDate in UTC; it was absent on the albums the account owned in "
                 "the image checked. Owner and Owner Email are ownerFullName and ownerEmail. Relationship "
                 "State and Family Shared are reported as stored, their meanings not established. URL is the "
                 "stored web address, which does not show whether the album was public. Checked on a public "
                 "iOS 17.3 full file system image (5 albums); also seen on a private sample.",
        "paths": ('*/mobile/Library/MediaStream/albumshare/*/Model.sqlite*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | albumshare Model.sqlite | 5 rows"
        },
        "output_types": "standard",
        "artifact_icon": "image"
    },
    "sharedAlbumMembers": {
        "name": "iCloud Shared Album Members",
        "description": "Members and invitations of Shared Albums recorded in MediaStream's albumshare Model.sqlite",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows from the AccessControls (Member) and Invitations (Invitation) tables of "
                 "MediaStream/albumshare/<account>/Model.sqlite; Email is the row's email column and the other "
                 "values come from the archived object in obj. Subscribed is subscriptionDate in UTC, absent "
                 "when none is stored. Album is the album's name from Albums, or its GUID when it is not "
                 "there or has no name. Is Me (isMine) and State are reported as stored, their meanings not established. An "
                 "invitation records that the album was offered to that address, not that it was accepted. "
                 "Checked on a public iOS 17.3 full file system image (9 members, 2 invitations).",
        "paths": ('*/mobile/Library/MediaStream/albumshare/*/Model.sqlite*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | albumshare Model.sqlite | 11 rows"
        },
        "output_types": "standard",
        "artifact_icon": "users"
    },
    "sharedAlbumPosts": {
        "name": "iCloud Shared Album Posts",
        "description": "Items posted to Shared Albums recorded in MediaStream's albumshare Model.sqlite: who "
                       "posted, when, the stored photo date and the file name",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of the AssetCollections table of MediaStream/albumshare/<account>/Model.sqlite. "
                 "Posted is batchDate and Taken is photoDate, Mac absolute time in UTC; Taken is the date the "
                 "posting device stored, not checked against the media. Posted By, Email, Is Mine and File Name "
                 "come from the archived object in obj. Media Types are the distinct mediaAssetType values of "
                 "its assets list, as stored. The media files are not linked: no stored key tying a post to a "
                 "file was established. Checked on a public iOS 17.3 full file system image (44 posts).",
        "paths": ('*/mobile/Library/MediaStream/albumshare/*/Model.sqlite*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | albumshare Model.sqlite | 44 rows"
        },
        "output_types": "standard",
        "artifact_icon": "upload"
    },
    "sharedAlbumComments": {
        "name": "iCloud Shared Album Comments",
        "description": "Comments, captions and likes on Shared Album posts recorded in MediaStream's albumshare "
                       "Model.sqlite",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of the Comments table of MediaStream/albumshare/<account>/Model.sqlite. Time is "
                 "timestamp, Mac absolute time in UTC. Author, Email, Comment and Is Like come from the archived "
                 "object in obj; a like has no text. Post GUID is assetCollectionGUID, the Post GUID of iCloud "
                 "Shared Album Posts, and Album is reached through that post. Is Like, Is Caption and Is Mine "
                 "are reported as stored. Checked on a public iOS 17.3 full file system image (18 rows, 3 with "
                 "text).",
        "paths": ('*/mobile/Library/MediaStream/albumshare/*/Model.sqlite*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | albumshare Model.sqlite | 18 rows"
        },
        "output_types": "standard",
        "artifact_icon": "message-square"
    },
}

import os
import plistlib
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               sqlite_databases)

MAC_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)
PLIST_ERRORS = (plistlib.InvalidFileException, ValueError, TypeError, IndexError, KeyError, OverflowError,
                RecursionError)


def _cocoa(value):
    """Mac absolute time in UTC; a negative value is a date before 2001."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ''
    try:
        return MAC_EPOCH + timedelta(seconds=value)
    except (OverflowError, ValueError):
        return ''


def _decode(objects, value, depth=0):
    """A value of an NSKeyedArchiver $objects list with its references followed."""
    if isinstance(value, plistlib.UID):
        value = objects[value.data] if 0 <= value.data < len(objects) else None
    if isinstance(value, str) and value == '$null':
        return None
    if depth > 12 or not isinstance(value, dict):
        return value
    if 'NS.time' in value:
        return _cocoa(value['NS.time']) or None
    for key in ('NS.string', 'NS.bytes', 'NS.data'):
        if key in value:
            return _decode(objects, value[key], depth + 1)
    if isinstance(value.get('NS.objects'), list):
        items = [_decode(objects, item, depth + 1) for item in value['NS.objects']]
        if isinstance(value.get('NS.keys'), list):
            names = [_decode(objects, name, depth + 1) for name in value['NS.keys']]
            return {name if isinstance(name, (str, int, float)) else str(name): item
                    for name, item in zip(names, items)}
        return items
    return {name: _decode(objects, item, depth + 1) for name, item in value.items() if not name.startswith('$')}


def _obj(blob):
    """The root of the archived object in an obj column, as a dictionary ({} when it is not one)."""
    if not isinstance(blob, (bytes, bytearray)):
        return {}
    try:
        archive = plistlib.loads(bytes(blob))
    except PLIST_ERRORS:
        return {}
    if not isinstance(archive, dict) or not isinstance(archive.get('$objects'), list):
        return {}
    top = archive.get('$top')
    root = _decode(archive['$objects'], top.get('root')) if isinstance(top, dict) else None
    return root if isinstance(root, dict) else {}


def _value(value):
    return '' if value is None else value


def _models(context):
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) == 'Model.sqlite':
            yield found


def _stores(context, tables):
    for found in _models(context):
        if all(does_table_exist_in_db(found, table) for table in tables):
            yield found
        else:
            logfunc(f'Model.sqlite: {", ".join(tables)} not all present in {context.get_relative_path(found)}; not read')


def _pairs(found, table, query):
    if not does_table_exist_in_db(found, table):
        return {}
    return {row[0]: row[1] for row in get_sqlite_db_records(found, query)}


@artifact_processor
def sharedAlbums(context):
    data_headers = (('Subscribed', 'datetime'), 'Album GUID', 'Album', 'Owner', 'Owner Email', 'URL',
                    'Relationship State (as stored)', 'Family Shared (as stored)', 'Source File')
    data_list, sources = [], []
    for found in _stores(context, ('Albums',)):
        sources.append(found)
        source = context.get_relative_path(found)
        for row in get_sqlite_db_records(found, 'SELECT GUID, name, url, obj FROM Albums'):
            obj = _obj(row[3])
            data_list.append((_value(obj.get('subscriptionDate')), row[0], row[1],
                              _value(obj.get('ownerFullName')), _value(obj.get('ownerEmail')), row[2],
                              _value(obj.get('relationshipState')), _value(obj.get('familySharedAlbum')), source))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def sharedAlbumMembers(context):
    data_headers = (('Subscribed', 'datetime'), 'Person ID', 'Album', 'Record', 'Name', 'Email', 'Is Me (as stored)',
                    'State (as stored)', 'Source File')
    data_list, sources = [], []
    for found in _models(context):
        source = context.get_relative_path(found)
        albums = _pairs(found, 'Albums', 'SELECT GUID, name FROM Albums')
        read = False
        for table, record in (('AccessControls', 'Member'), ('Invitations', 'Invitation')):
            if not does_table_exist_in_db(found, table):
                continue
            read = True
            for row in get_sqlite_db_records(found, f'SELECT albumGUID, email, obj FROM {table}'):
                obj = _obj(row[2])
                data_list.append((_value(obj.get('subscriptionDate')), _value(obj.get('personID')),
                                  albums.get(row[0]) or row[0], record, _value(obj.get('fullName')), row[1],
                                  _value(obj.get('isMine')), _value(obj.get('state')), source))
        if read:
            sources.append(found)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def sharedAlbumPosts(context):
    data_headers = (('Posted', 'datetime'), ('Taken', 'datetime'), 'Post GUID', 'Album', 'Posted By', 'Email',
                    'Is Mine (as stored)', 'File Name', 'Media Types (as stored)', 'Source File')
    data_list, sources = [], []
    for found in _stores(context, ('AssetCollections',)):
        sources.append(found)
        source = context.get_relative_path(found)
        albums = _pairs(found, 'Albums', 'SELECT GUID, name FROM Albums')
        for row in get_sqlite_db_records(found, 'SELECT GUID, albumGUID, batchDate, photoDate, obj FROM AssetCollections'):
            obj = _obj(row[4])
            assets = obj.get('assets') if isinstance(obj.get('assets'), list) else []
            kinds = dict.fromkeys(str(a['mediaAssetType']) for a in assets
                                  if isinstance(a, dict) and a.get('mediaAssetType') is not None)
            data_list.append((_cocoa(row[2]), _cocoa(row[3]), row[0], albums.get(row[1]) or row[1],
                              _value(obj.get('fullName')), _value(obj.get('email')), _value(obj.get('isMine')),
                              _value(obj.get('fileName')), ', '.join(kinds), source))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def sharedAlbumComments(context):
    data_headers = (('Time', 'datetime'), 'Post GUID', 'Album', 'Author', 'Email', 'Comment', 'Is Like (as stored)',
                    'Is Caption (as stored)', 'Is Mine (as stored)', 'Source File')
    data_list, sources = [], []
    for found in _stores(context, ('Comments',)):
        sources.append(found)
        source = context.get_relative_path(found)
        albums = _pairs(found, 'Albums', 'SELECT GUID, name FROM Albums')
        posts = _pairs(found, 'AssetCollections', 'SELECT GUID, albumGUID FROM AssetCollections')
        for row in get_sqlite_db_records(found, '''
                SELECT timestamp, assetCollectionGUID, isCaption, isMine, obj FROM Comments'''):
            obj = _obj(row[4])
            album = posts.get(row[1], '')
            data_list.append((_cocoa(row[0]), row[1], albums.get(album) or album, _value(obj.get('fullName')),
                              _value(obj.get('email')), _value(obj.get('content')), _value(obj.get('isLike')),
                              row[2], row[3], source))
    return data_headers, data_list, '\n'.join(sources)
