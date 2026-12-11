__artifacts_v2__ = {
    "sharedAlbums": {
        "name": "iCloud Shared Albums",
        "description": "Shared Albums recorded in MediaStream's albumshare Model.sqlite: name, owner, "
                       "subscription date and stored URL",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of the Albums table of MediaStream/albumshare/<account>/Model.sqlite; Album "
                 "GUID, Album and URL are its columns and the other values come from the archived object in "
                 "obj, read with get_plist_content. Subscribed is subscriptionDate, an archived date, in UTC. Owner and Owner Email are ownerFullName and ownerEmail. Relationship "
                 "State and Family Shared are reported as stored, their meanings not established. URL is the "
                 "stored web address, which does not show whether the album was public. Checked on a public "
                 "iOS 17.3 full file system image, iphone11_ios17 (5 albums); also seen on a private sample.",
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
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows from the AccessControls (Member) and Invitations (Invitation) tables of "
                 "MediaStream/albumshare/<account>/Model.sqlite; Email is the row's email column and the other "
                 "values come from the archived object in obj, read with get_plist_content. Subscribed is "
                 "subscriptionDate, an archived date, in UTC, absent when none is stored. Album is the album's "
                 "name from Albums, or its GUID when it is not there or has no name; Album GUID is the row's "
                 "albumGUID. Is Mine (as stored) is isMine and State is state, both reported as stored, their "
                 "meanings not established. An invitation is reported as stored; whether it was accepted is not "
                 "shown. Checked on a public iOS 17.3 full file system image, iphone11_ios17 (9 members, 2 "
                 "invitations).",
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
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of the AssetCollections table of MediaStream/albumshare/<account>/Model.sqlite. "
                 "Batch Date is batchDate and Photo Date (as stored) is photoDate, both read as Mac absolute time "
                 "and shown in UTC; Photo Date is the date the posting device stored, not checked against the "
                 "media. Album GUID is albumGUID and Album its name from Albums, or the GUID when it has none. "
                 "Name, Email, Is Mine and File Name come from the archived object in obj, read with "
                 "get_plist_content. Media Types are the distinct mediaAssetType values of "
                 "its assets list, as stored. The media files are not linked: no stored key tying a post to a "
                 "file was established. Checked on a public iOS 17.3 full file system image, iphone11_ios17 (44 "
                 "posts).",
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
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of the Comments table of MediaStream/albumshare/<account>/Model.sqlite. Time is "
                 "timestamp, read as Mac absolute time and shown in UTC. Name, Email, Comment and Is Like come "
                 "from the archived object in obj, read with get_plist_content; in the image checked, likes had "
                 "no text. Post GUID is assetCollectionGUID, the Post GUID of iCloud Shared Album Posts, and "
                 "Album GUID and Album are reached through that post. Is Like, Is Caption and Is Mine are "
                 "reported as stored. Checked on a public iOS 17.3 full file system image, iphone11_ios17 (18 "
                 "rows, 3 with text).",
        "paths": ('*/mobile/Library/MediaStream/albumshare/*/Model.sqlite*',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | albumshare Model.sqlite | 18 rows"
        },
        "output_types": "standard",
        "artifact_icon": "message-square"
    },
}

import os
from datetime import datetime, timezone

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc, does_table_exist_in_db,
                               get_plist_content, get_sqlite_db_records, logfunc, sqlite_databases)


def _obj(blob):
    """The archived object in an obj column, read with get_plist_content ({} when it is not a dictionary)."""
    if not isinstance(blob, (bytes, bytearray)) or not blob:
        return {}
    root = get_plist_content(bytes(blob))
    return root if isinstance(root, dict) else {}


def _value(value):
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)   # an archived NSDate, UTC
    return '' if value is None else value


def _mac(value):
    """A Mac absolute time column in UTC, blank where none is stored."""
    return convert_cocoa_core_data_ts_to_utc(value) or ''


def _stores(context, *tables):
    """(path, holds one of tables) for every Model.sqlite found; a store without them is logged."""
    for found in sorted(sqlite_databases(context.get_files_found())):
        if os.path.basename(found) != 'Model.sqlite':
            continue
        held = any(does_table_exist_in_db(found, table) for table in tables)
        if not held:
            logfunc(f'Model.sqlite: no {" or ".join(tables)} table in {context.get_relative_path(found)}; not read')
        yield found, held


def _pairs(found, table, query):
    if not does_table_exist_in_db(found, table):
        return {}
    return {row[0]: row[1] for row in get_sqlite_db_records(found, query)}


@artifact_processor
def sharedAlbums(context):
    data_headers = (('Subscribed', 'datetime'), 'Album GUID', 'Album', 'Owner', 'Owner Email', 'URL',
                    'Relationship State (as stored)', 'Family Shared (as stored)')
    data_list, sources = [], []
    for found, held in _stores(context, 'Albums'):
        sources.append(found)
        if not held:
            continue
        for row in get_sqlite_db_records(found, 'SELECT GUID, name, url, obj FROM Albums'):
            obj = _obj(row[3])
            data_list.append((_value(obj.get('subscriptionDate')), row[0], row[1],
                              _value(obj.get('ownerFullName')), _value(obj.get('ownerEmail')), row[2],
                              _value(obj.get('relationshipState')), _value(obj.get('familySharedAlbum'))))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def sharedAlbumMembers(context):
    data_headers = (('Subscribed', 'datetime'), 'Person ID', 'Album', 'Album GUID', 'Record', 'Name', 'Email',
                    'Is Mine (as stored)', 'State (as stored)')
    data_list, sources = [], []
    for found, held in _stores(context, 'AccessControls', 'Invitations'):
        sources.append(found)
        if not held:
            continue
        albums = _pairs(found, 'Albums', 'SELECT GUID, name FROM Albums')
        for table, record in (('AccessControls', 'Member'), ('Invitations', 'Invitation')):
            if not does_table_exist_in_db(found, table):
                continue
            for row in get_sqlite_db_records(found, f'SELECT albumGUID, email, obj FROM {table}'):
                obj = _obj(row[2])
                data_list.append((_value(obj.get('subscriptionDate')), _value(obj.get('personID')),
                                  albums.get(row[0]) or row[0], row[0], record, _value(obj.get('fullName')), row[1],
                                  _value(obj.get('isMine')), _value(obj.get('state'))))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def sharedAlbumPosts(context):
    data_headers = (('Batch Date', 'datetime'), ('Photo Date (as stored)', 'datetime'), 'Post GUID', 'Album',
                    'Album GUID', 'Name', 'Email', 'Is Mine (as stored)', 'File Name', 'Media Types (as stored)')
    data_list, sources = [], []
    for found, held in _stores(context, 'AssetCollections'):
        sources.append(found)
        if not held:
            continue
        albums = _pairs(found, 'Albums', 'SELECT GUID, name FROM Albums')
        for row in get_sqlite_db_records(found, 'SELECT GUID, albumGUID, batchDate, photoDate, obj FROM AssetCollections'):
            obj = _obj(row[4])
            assets = obj.get('assets') if isinstance(obj.get('assets'), list) else []
            kinds = dict.fromkeys(str(a['mediaAssetType']) for a in assets
                                  if isinstance(a, dict) and a.get('mediaAssetType') is not None)
            data_list.append((_mac(row[2]), _mac(row[3]),
                              row[0], albums.get(row[1]) or row[1], row[1], _value(obj.get('fullName')),
                              _value(obj.get('email')), _value(obj.get('isMine')), _value(obj.get('fileName')),
                              ', '.join(kinds)))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def sharedAlbumComments(context):
    data_headers = (('Time', 'datetime'), 'Post GUID', 'Album', 'Album GUID', 'Name', 'Email', 'Comment',
                    'Is Like (as stored)', 'Is Caption (as stored)', 'Is Mine (as stored)')
    data_list, sources = [], []
    for found, held in _stores(context, 'Comments'):
        sources.append(found)
        if not held:
            continue
        albums = _pairs(found, 'Albums', 'SELECT GUID, name FROM Albums')
        posts = _pairs(found, 'AssetCollections', 'SELECT GUID, albumGUID FROM AssetCollections')
        for row in get_sqlite_db_records(found, '''
                SELECT timestamp, assetCollectionGUID, isCaption, isMine, obj FROM Comments'''):
            obj = _obj(row[4])
            album = posts.get(row[1]) or ''
            data_list.append((_mac(row[0]), row[1], albums.get(album) or album, album,
                              _value(obj.get('fullName')), _value(obj.get('email')), _value(obj.get('content')),
                              _value(obj.get('isLike')), row[2], row[3]))
    return data_headers, data_list, '\n'.join(sources)
