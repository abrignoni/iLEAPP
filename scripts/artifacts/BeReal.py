__artifacts_v2__ = {
    "bereal_accounts": {
        "name": "BeReal Accounts",
        "description": "Parses and extract BeReal Accounts",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Birthday is typed as a date. Profile location (as stored) is the account's location "
                 "value; the key was absent from the account file on iphone11_ios17, so its shape was not "
                 "seen. Gender and Private are blank where their keys are absent, which is not a stored "
                 "value. The account file also holds a second timestamp (lastBtsPostAt), currentStreak, a "
                 "links list and, per device, the platform and language; these are not read. The file also "
                 "holds customRealmojiEmotion, canUpdateRegion, canPost and freshness, which are not read. "
                 "Source file (folder/name) is the file's parent folder and its name. Reference: Django "
                 "Faiola, 'iOS BeReal - Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-ProfileRepository/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Profile picture URL", "Timezone", "Device UID", "Device Model and OS", "App version", "RealMojis" ],
        "artifact_icon": "user",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0 | 1 row",
        }
    },
    "bereal_contacts": {
        "name": "BeReal Contacts",
        "description": "Address book contacts kept by the BeReal app",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "The rows are address book entries the app keeps (names, phone numbers, optional photo). "
                 "On iphone11_ios17 none of the 5 records holds a BeReal user id. A row does not show "
                 "whether the contact has a BeReal account. phoneNumberHashed and phoneNumbersFormatted "
                 "are not read. Source file (folder/name) is the file's parent folder and its name. Record "
                 "path is the record's position in the source: a JSON path in the cache files, a table and "
                 "Z_PK in the chat database, not a place. Reference: Django Faiola, 'iOS BeReal - Photos & "
                 "Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-RelationshipsContactsManager-contact/*'),
        "output_types": [ "lava", "html", "tsv" ],
        "html_columns": [ "Contact photo", "Phone numbers" ],
        "artifact_icon": "users",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0 | 5 rows",
        }
    },
    "bereal_persons": {
        "name": "BeReal Persons",
        "description": "Parses and extract BeReal Persons",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Relationship status (as stored) is the person's relationship status as written in the "
                 "file, with no label applied. Profile location (as stored) is the person's location "
                 "value. The registered image holds no rows, so this was not exercised on real data. "
                 "Source file (folder/name) is the file's parent folder and its name. Record path is the "
                 "record's position in the source: a JSON path in the cache files, a table and Z_PK in the "
                 "chat database, not a place. A user id that is missing is left blank. Reference: Django "
                 "Faiola, 'iOS BeReal - Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/PersonRepository/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Profile picture URL", "Urls" ],
        "artifact_icon": "users",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0 | 0 rows",
        }
    },
    "bereal_friends": {
        "name": "BeReal Friends",
        "description": "Parses BeReal friends, friend requests sent, friend requests received, following and followers",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Status is relabelled from the stored value: accepted, sent, pending, canceled and "
                 "rejected are shown as Friend, Request Sent, Request Received, Request Canceled and "
                 "Request Rejected, whatever folder the file came from. Any other stored value is shown in "
                 "lower case with no label. On iphone11_ios17 only accepted occurred (2 rows). The other "
                 "labels and the following and followers files were not exercised on real data. For the "
                 "following and followers files a relationship of following reads Following and any other "
                 "value, a missing one included, reads Follower. Source file (folder/name) is the file's "
                 "parent folder and its name. Record path is the record's position in the source: a JSON "
                 "path in the cache files, a table and Z_PK in the chat database, not a place. A user id "
                 "that is missing is left blank. Reference: Django Faiola, 'iOS BeReal - Photos & Friends "
                 "Daily', https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-RelationshipsFriendsListManager/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-RelationshipsRequestSentListManager/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-RelationshipsRequestReceivedListManager/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-Production_FriendsStorage.following/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-Production_FriendsStorage.followers/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Profile picture URL" ],
        "artifact_icon": "user-plus",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0 | 2 rows",
        }
    },
    "bereal_blocked_users": {
        "name": "BeReal Blocked Users",
        "description": "Parses and extract BeReal Blocked Users",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "The blocked users file on iphone11_ios17 holds an empty list. The registered image holds "
                 "no rows, so this was not exercised on real data. Source file (folder/name) is the file's "
                 "parent folder and its name. Record path is the record's position in the source: a JSON "
                 "path in the cache files, a table and Z_PK in the chat database, not a place. A user id "
                 "that is missing is left blank. Reference: Django Faiola, 'iOS BeReal - Photos & Friends "
                 "Daily', https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-BlockedUserManager/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Profile picture URL" ],
        "artifact_icon": "slash",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0 | 0 rows",
        }
    },
    "bereal_posts": {
        "name": "BeReal Posts",
        "description": "Parses and extract BeReal Memories, Person BeReal of the day and Production Feeds",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Post type is built, not stored, for PersonRepository and feed posts: late or onTime from "
                 "isLate, with bonus appended when isMain is not true, so a post without those keys reads "
                 "onTime bonus. For MemoriesRepository posts the stored postType is used, except that a "
                 "stored bonus is shown as late bonus or onTime bonus from the memory's isLate. Moment day "
                 "is the memory's momentAt and is blank for PersonRepository and feed posts. The reference "
                 "describes the memory's memoryDate as the device calendar day at midnight and shows the "
                 "same value in momentAt. If momentAt is that day marker, the date shown in UTC can be the "
                 "day before. Late time is lateInSeconds shown as H:MM:SS, with a day count when it is a "
                 "day or more. A stored 0 is shown as 0. The thumbnail is read only for MemoriesRepository "
                 "posts. For MemoriesRepository posts the module reads no author from the post and shows "
                 "the account id read from group.BeReal.plist. For feed posts the author is the post's "
                 "user, or the moment's where the post has none. In Tagged friends a tagsV2 tag with no id shows its name alone. A tag with a tagName and no userId is not shown. Post visibility and the post's updatedAt time are not read. The "
                 "registered image holds no rows, so this was not exercised on real data. Source file "
                 "(folder/name) is the file's parent folder and its name. Record path is the record's "
                 "position in the source: a JSON path in the cache files, a table and Z_PK in the chat "
                 "database, not a place. A user id that is missing is left blank. Reference: Django "
                 "Faiola, 'iOS BeReal - Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/Library/Preferences/group.BeReal.plist',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-MemoriesRepository-subject-key/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/PersonRepository/*',
                  '*/mobile/Containers/Shared/AppGroup/*/disk-bereal-Production_postFeedItems/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Primary URL", "Secondary URL", "Thumbnail URL", "Tagged friends", "Source file (folder/name)", "Record path" ],
        "artifact_icon": "calendar",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0, group.BeReal | 0 rows",
        }
    },
    "bereal_pinned_memories": {
        "name": "BeReal Pinned Memories",
        "description": "Parses and extract BeReal Pinned Memories",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Taken at is the pinned post's takenAt; no pin time is read. Moment day is the momentDay "
                 "value converted as an instant and shown in UTC; whether it is an instant or a day marker "
                 "at local midnight is not established, and if it is a day marker the date shown can be "
                 "the day before. BeReal ID is the pinned object's id; the reference gives the pin's "
                 "position as the array index. The registered image holds no rows, so this was not "
                 "exercised on real data. Source file (folder/name) is the file's parent folder and its "
                 "name. Record path is the record's position in the source: a JSON path in the cache "
                 "files, a table and Z_PK in the chat database, not a place. Reference: Django Faiola, "
                 "'iOS BeReal - Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-MemoriesRepository-pinnedMemories-key/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-PersonRepository-pinnedMemories-key/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Primary URL", "Secondary URL", "Source file (folder/name)", "Record path" ],
        "artifact_icon": "bookmark",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0 | 0 rows",
        }
    },
    "bereal_realmojis": {
        "name": "BeReal RealMojis",
        "description": "BeReal RealMoji reactions on the account's memories, on posts in a person's BeReal of the day series and on post feed items",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Direction is relative to the account on this device, whose id is read from "
                 "group.BeReal.plist: Outgoing when the author is that account, Incoming when it is "
                 "another id, and blank when the plist or the author id is missing. Owner names the post's "
                 "owner from the record for PersonRepository and feed posts; for MemoriesRepository posts "
                 "the module reads no owner from the post and Owner is the same account id. The registered "
                 "image holds no rows, so this was not exercised on real data. Source file (folder/name) "
                 "is the file's parent folder and its name. Record path is the record's position in the "
                 "source: a JSON path in the cache files, a table and Z_PK in the chat database, not a "
                 "place. A user id that is missing is left blank. Reference: Django Faiola, 'iOS BeReal - "
                 "Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/Library/Preferences/group.BeReal.plist',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-MemoriesRepository-subject-key/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/PersonRepository/*',
                  '*/mobile/Containers/Shared/AppGroup/*/disk-bereal-Production_postFeedItems/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "RealMoji" ],
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "BeReal ID",
                "conversationLabelColumn": "Owner",
                "textColumn": "Emoji",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Created",
                "senderColumn": "Author"
            }
        },
        "artifact_icon": "thumb-up",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0, group.BeReal | 0 rows",
        }
    },
    "bereal_comments": {
        "name": "BeReal Comments",
        "description": "BeReal comments on the account's memories, on posts in a person's BeReal of the day series and on post feed items",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Direction is relative to the account on this device, whose id is read from "
                 "group.BeReal.plist: Outgoing when the author is that account, Incoming when it is "
                 "another id, and blank when the plist or the author id is missing. Owner names the post's "
                 "owner from the record for PersonRepository and feed posts; for MemoriesRepository posts "
                 "the module reads no owner from the post and Owner is the same account id. The registered "
                 "image holds no rows, so this was not exercised on real data. Source file (folder/name) "
                 "is the file's parent folder and its name. Record path is the record's position in the "
                 "source: a JSON path in the cache files, a table and Z_PK in the chat database, not a "
                 "place. A user id that is missing is left blank. Reference: Django Faiola, 'iOS BeReal - "
                 "Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/Library/Preferences/group.BeReal.plist',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/disk-bereal-MemoriesRepository-subject-key/*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/PersonRepository/*',
                  '*/mobile/Containers/Shared/AppGroup/*/disk-bereal-Production_postFeedItems/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "BeReal ID",
                "conversationLabelColumn": "Owner",
                "textColumn": "Text",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Created",
                "senderColumn": "Author"
            }
        },
        "artifact_icon": "message",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | BeReal. Your friends for real. 2.24.0, group.BeReal | 0 rows",
        }
    },
    "bereal_messages": {
        "name": "BeReal Messages",
        "description": "Parses and extract BeReal Messages",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Direction is relative to the account on this device, whose id is read from "
                 "group.BeReal.plist: Outgoing when ZSENDER is that account, Incoming when it is another "
                 "id, and blank when either is missing. Conversation name is ZCONVERSATIONMO.ZNAME and "
                 "Owner is its ZOWNER, which the reference describes as the chat owner's id. Message type "
                 "is a label for ZBODYTYPE taken from the reference: 1 Text, 3 RealMoji, 9 Photo, 10 "
                 "Deleted. Any other value is shown as N/D and the number. Message is ZBODY decoded as "
                 "UTF-8, with any undecodable byte shown as a backslash escape. Media source (as stored) "
                 "is ZMEDIAMO.ZSOURCE. A message with several media rows appears once per media row. "
                 "ZMESSAGEREACTIONMO, ZUNSENTMESSAGEMO, ZUNSENTMEDIAMO, ZREFERENCEMO and the message's "
                 "ZSTATUS and ZSEQUENCENUMBER are not read. ZINVITEMO, ZSENTINVITEMO, ZINVITELINKMO, "
                 "ZCONVERSATIONUSERPREFERENCESMO and ZMEDIAMO.ZINDEX are not read either. The registered "
                 "image holds no rows, so this was not exercised on real data. Record path names the table "
                 "rows the record came from (table and Z_PK), not a place. A user id that is missing is "
                 "left blank. Reference: Django Faiola, 'iOS BeReal - Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/Library/Preferences/group.BeReal.plist',
                  '*/mobile/Containers/Shared/AppGroup/*/bereal-chat.sqlite*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Media URL" ],
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "conversationLabelColumn": "Conversation name",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Sent",
                "senderColumn": "Sender"
            }
        },
        "artifact_icon": "message",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | group.BeReal | 0 rows",
        }
    },
    "bereal_chat_list": {
        "name": "BeReal Chat List",
        "description": "Parses and extract BeReal Chat List",
        "author": "@djangofaiola, Gear-I",
        "creation_date": "2024-12-20",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Type (as stored) is ZCONVERSATIONMO.ZTYPE; the reference names 1 as a private chat and 2 "
                 "as a group. Current sequence number (as stored) is ZCURRENTSEQNUM; the reference reads "
                 "it as the number of messages, which is not established after deletions. Last updated is "
                 "ZLASTUPDATETIME read as Unix time per the reference. ZINACTIVE, ZISFROZEN, ZEMOJI, "
                 "ZMOMENTFREQUENCY, ZVERSION and ZINVITELINK are not read. The registered image holds no "
                 "rows, so this was not exercised on real data. Record path names the table rows the "
                 "record came from (table and Z_PK), not a place. A user id that is missing is left blank. "
                 "Reference: Django Faiola, 'iOS BeReal - Photos & Friends Daily', "
                 "https://djangofaiola.blogspot.com/2025/03/ios-bereal-photos-friends-daily.html",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/Library/Preferences/group.BeReal.plist',
                  '*/mobile/Containers/Shared/AppGroup/*/bereal-chat.sqlite*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Administrators", "Participants" ],
        "artifact_icon": "message-circle",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | group.BeReal | 0 rows",
        }
    }
}

from pathlib import Path
import json
import os
from datetime import timedelta
from base64 import standard_b64decode
from urllib.parse import urlparse, urlunparse
from scripts.ilapfuncs import get_file_path, get_sqlite_db_records, get_plist_content, get_plist_file_content, convert_unix_ts_to_utc, \
    convert_cocoa_core_data_ts_to_utc, check_in_embedded_media, artifact_processor, logfunc, is_platform_windows, \
    null_absent_columns
from scripts.html_safe import esc, safe_url, safe_join




def get_bereal_preferences(files_found):
    """
    Reads the BeReal preferences plist for the current artifact and returns
    the local owner id plus a user id/name map. No module-level state is used.
    """
    preferences_file = get_file_path(files_found, "group.BeReal.plist")

    if not preferences_file:
        return None, {}

    return process_bereal_preferences(preferences_file)


def _account_direction(author_id, account_user_id):
    """Outgoing when the author is the account on this device (the id read from
    group.BeReal.plist), Incoming when it is another id, blank when either id is missing."""
    if not account_user_id or not author_id:
        return ''
    return 'Outgoing' if author_id == account_user_id else 'Incoming'


def _reorder(built_headers, rows, headers):
    """Rows built in built_headers order, rearranged to headers, matched by name."""
    if sorted(built_headers) != sorted(headers):
        raise ValueError('BeReal: header sets differ')
    index = [built_headers.index(name) for name in headers]
    return [tuple(row[i] for i in index) for row in rows]


def _body_text(value):
    """ZBODY as text: UTF-8 bytes decoded, undecodable bytes shown as backslash escapes."""
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='backslashreplace')
    return value


def format_userid(user_id, name=None, user_map=None):
    if user_id:
        # "id (name)"
        if name:
            return f"{user_id} ({name})"

        # "id (mapped_name)"
        mapped_name = user_map.get(user_id) if user_map else None
        return f"{user_id} ({mapped_name})" if bool(mapped_name) else user_id

    return ''


def get_json_data(file_path):
    if not os.path.isfile(file_path):
        return {}

    try:
        with open(file_path, "r", encoding="utf8") as f:
            return json.load(f)

    except json.JSONDecodeError as ex:
        logfunc(f"Invalid JSON in {file_path}: {ex}")

    except UnicodeDecodeError as ex:
        logfunc(f"Encoding error reading {file_path}: {ex}")

    except OSError as ex:
        logfunc(f"Error reading file {file_path}: {ex}")

    return {}


# get key0
def get_key0(obj):
    return list(obj.keys())[0] if bool(obj) and isinstance(obj, dict) else None


# profile picture or thumbnail or media or primary or secondary
def get_media(obj : dict):
    if bool(obj) and isinstance(obj, dict):
        # url
        pp_url = obj.get('url')
        # size 1.x
        if bool(pp_size := obj.get('size')) and len(pp_size) == 2:
            pp_size = f"{pp_size[0]}x{pp_size[1]}"
        # size 2.x, 4.x
        elif (w := obj.get('width')) and (h := obj.get('height')):
            pp_size = f"{w}x{h}"
        # none
        else:
            pp_size = None
        # media type
        media_type = obj.get('mediaType')
        # dict
        if isinstance(media_type, dict):
            pp_mt = get_key0(media_type)
        # string
        elif isinstance(media_type, str):
            pp_mt = media_type
        # none
        else:
            pp_mt = None
    else:
        pp_url = None
        pp_size = None
        pp_mt = None

    # media type, url and size string
    return pp_mt, pp_url, pp_size


# profile type (regular, brand, celebrity, ...)
def get_profile_type(obj):
    profile_type = None

    # profile type 1.x
    is_real_people = obj.get('isRealPeople')
    if is_real_people is not None:
        profile_type = 'regular' if (is_real_people == False) else 'real_people'
    # profile type 2.x, 4.x
    else:
        profile_type = get_key0(obj.get('profileType'))

    return profile_type


# post type (onTime, late, ...)
def get_post_type(obj, is_late=False):
    post_type = obj.get('postType') or ''
    if str(post_type).lower() == 'bonus':
        post_type = f"late {post_type}" if is_late else f"onTime {post_type}"

    return post_type


# post visibilities
def get_post_visibilities(obj):
    visibilities = obj.get('visibilities')
    if visibilities is not None:
        return ', '.join(obj)
    else:
        return None


# generic url
def generic_url(value, html_format=False):
    if value != None and len(value) > 0:
        u = urlparse(value)
        # 0=scheme, 2=path
        if not bool(u[0]) and u[2].startswith('www'):
            u = u._replace(scheme='http')
        url = urlunparse(u)
        return value if not html_format else safe_url(url, value)
    else:
        return None


# links
def get_links(obj, html_format=False):
    if obj:
        links_urls = []
        # array
        for i in range(0, len(obj)):
            url = generic_url(obj[i].get('url'), html_format)
            links_urls.append(url)
        if html_format:
            return '<br />'.join(links_urls)
        else:
            return '\n'.join(links_urls)
    else:
        return None


# realmojis
def get_realmojis(obj, html_format=False):
    # real mojis
    all_mojis = []

    # realmojis
    if bool(real_mojis := obj.get('realmojis')):
        # array
        for i in range(0, len(real_mojis)):
            # real moji
            real_moji = real_mojis[i]
            # emoji->url
            url_moji = generic_url(real_moji.get('media', {}).get('url'), html_format)
            emoji = esc(real_moji.get('emoji')) if html_format else real_moji.get('emoji')
            all_mojis.append(f"{emoji} {url_moji}")
        if html_format:
            return '<br />'.join(all_mojis)
        else:
            return '\n'.join(all_mojis)
    # realMojis
    elif bool(real_mojis := obj.get('realMojis')):
        # array
        for i in range(0, len(real_mojis)):
            # real moji
            real_moji = real_mojis[i]
            # moji identifier
            #id = real_moji.get('id')
            # uid 
            #uid = real_moji.get('uid')
            # user name
            #user_name = real_moji.get('userName')
            # date
            #reaction_date = convert_cocoa_core_data_ts_to_utc(real_moji.get('date'))
            # emoji->uri
            uri_moji = generic_url(real_moji.get('uri'), html_format)
            emoji = esc(real_moji.get('emoji')) if html_format else real_moji.get('emoji')
            all_mojis.append(f"{emoji} {uri_moji}")

        return '<br />'.join(all_mojis) if html_format else '\n'.join(all_mojis)
    # none
    else:
        return None


# get_user
def get_user(obj):
    if obj:
        # user
        user = obj.get('user')
        if user:
            return user.get('id'), user.get('username')
        # userName and uid?
        elif bool(obj.get('userName')) and bool(obj.get('uid')):
            return obj.get('uid'), obj.get('userName')
        # username and id?
        elif bool(obj.get('username')) and bool(obj.get('id')):
            return obj.get('id'), obj.get('username')
        # none
        return None, None
    # none
    else:
        return None, None


# get_tags
def get_tags(obj, html_format=False, user_map=None): 
    tag_list = []

    tags = obj.get('tags')
    if not bool(tags):
        tags = obj.get('tagsV2')

    # array
    if bool(tags) and isinstance(tags, list):
        for i in range(0, len(tags)):
            tag = tags[i]

            # V1?
            if bool(tag.get('tagName')):
                # userid (fullname)
                user = format_userid(tag.get('userId'), user_map=user_map)
            # V2
            else:
                # userid (fullname|username)
                tag_name = tag.get('fullname') or tag.get('username')
                user = format_userid(tag.get('id'), tag_name, user_map=user_map) or tag_name

            if bool(user):
                tag_list.append(esc(user) if html_format else user)
                

    return '<br />'.join(tag_list) if html_format else '\n'.join(tag_list)


def process_bereal_preferences(plist_path):
    owner_id = None
    user_map = {}

    plist_data = get_plist_file_content(plist_path)
    if not plist_data:
        return owner_id, user_map

    try:
        user_id = plist_data.get("bereal-user-id") or plist_data.get("userId") or plist_data.get("myUserID")

        if user_id:
            user_name = plist_data.get("myAccount", {}).get(user_id, {}).get("username")
            user_map[user_id] = user_name
            owner_id = user_id

        for user_id, user_name in plist_data.get("currentFriends", {}).items():
            user_map[user_id] = user_name

    except (AttributeError, TypeError, KeyError) as e:
        logfunc(f"Error: {str(e)}")

    return owner_id, user_map

# accounts
@artifact_processor
def bereal_accounts(context):

    data_headers = [ 'Created', 'Birthday', 'Profile type', 'Full name', 'User name', 'Profile picture URL', 'Gender', 'Biography',
                     'Country code', 'Region', 'Profile location (as stored)', 'Timezone', 'Phone number', 'Device UID', 'Device Model and OS', 'App version', 
                     'Private', 'RealMojis', 'User ID', 'Source file (folder/name)' ]
    data_list = []
    data_list_html = []

    source_dirs = set()

    # all files
    for file_found in context.get_files_found():
        # accounts
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))

            # account
            account = json_data.get('object')
            if not bool(account):
                continue

            # created
            created = convert_cocoa_core_data_ts_to_utc(account.get('createdAt'))
            # profile type
            profile_type = get_profile_type(account)
            # full name
            fullname = account.get('fullname')
            # username
            username = account.get('username')
            # profile picture url
            _, pp_url, _ = get_media(account.get('profilePicture'))
            pp_url_html = generic_url(pp_url, html_format = True)
            # gender          
            gender = get_key0(account.get('gender'))
            # birth date
            birth_date = convert_cocoa_core_data_ts_to_utc(account.get('birthDate'))
            # biography
            biography = account.get('biography')
            # country code
            country_code = account.get('countryCode')
            # region
            region = account.get('region')
            # 2.x, 4.x
            if bool(region) and isinstance(region, dict):
                region = account.get('region', {}).get('value')
            # location/address
            address = account.get('location')
            # phone number
            phone_number = account.get('phoneNumber')
            # devices
            dev_uid = []
            dev_info = []
            app_ver = []
            timezone = []
            dev_uid_html = []
            dev_info_html = []
            app_ver_html = []
            timezone_html = []
            devices = account.get('devices')
            if bool(devices):
                # array
                for i in range(0, len(devices)):
                    # device
                    device = devices[i]
                    # device uid
                    dev_uid.append(device.get('deviceId'))
                    dev_uid_html = dev_uid
                    # device info (model, ios ver)
                    dev_info.append(device.get('device'))
                    dev_info_html = dev_info
                    # app version
                    app_ver.append(device.get('clientVersion'))
                    app_ver_html = app_ver
                    # timezone
                    timezone.append(device.get('timezone'))
                    timezone_html = timezone
            dev_uid = '\n'.join(dev_uid)
            dev_info = '\n'.join(dev_info)
            app_ver = '\n'.join(app_ver)
            timezone = '\n'.join(timezone)
            dev_uid_html = safe_join(dev_uid_html, '<br />')
            dev_info_html = safe_join(dev_info_html, '<br />')
            app_ver_html = safe_join(app_ver_html, '<br />')
            timezone_html = safe_join(timezone_html, '<br />')
            # is private?
            is_private = account.get('isPrivate')
            # realmojis
            realmojis = get_realmojis(account, html_format = False)
            realmojis_html = get_realmojis(account, html_format = True)
            # unique id/user id
            unique_user_id = account.get('id')

            # html row
            data_list_html.append((created, birth_date, profile_type, fullname, username, pp_url_html, gender, biography,
                                   country_code, region, address, timezone_html, phone_number, dev_uid_html, dev_info_html, app_ver_html, 
                                   is_private, realmojis_html, unique_user_id, file_rel_path))

            # lava row
            data_list.append((created, birth_date, profile_type, fullname, username, pp_url, gender, biography,
                              country_code, region, address, timezone, phone_number, dev_uid, dev_info, app_ver, 
                              is_private, realmojis, unique_user_id, file_rel_path))

        except (ValueError, TypeError, AttributeError, IndexError) as e:
            logfunc(f"Error: {str(e)}")

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')
    data_headers[1] = (data_headers[1], 'date')
    data_headers[12] = (data_headers[12], 'phonenumber')

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# contacts
@artifact_processor
def bereal_contacts(context):

    data_headers = ('Full name', 
                    'Family name', 
                    'Middle name', 
                    'Given name', 'Nick name', 
                    ('Contact photo', 'media', 'height: 80px'), 
                    'Organization name', 
                    'Phone numbers', 
                    'Source file (folder/name)', 
                    'Record path')
    data_list = []
    data_list_html = []

    source_dirs = set()

    # all files
    for file_found in context.get_files_found():
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))

            # contacts
            contacts = json_data.get('object')
            if not bool(contacts):
                continue

            # array
            for i in range(0, len(contacts)):
                contact = contacts[i]
                if not bool(contact):
                    continue

                # full name
                full_name = contact.get('completeName')
                # family name
                family_name = contact.get('familyName')
                # middle name
                middle_name = contact.get('middleName')
                # given name
                given_name = contact.get('givenName')
                # nick name
                nick_name = contact.get('nickName')
                # photo (base64)
                photo_b64 = contact.get('photo')
                if bool(photo_b64):
                    photo_raw = standard_b64decode(photo_b64)   # bytes
                    photo = check_in_embedded_media(file_found, photo_raw)
                else:
                    photo = ''
                # organization name
                organization_name = contact.get('organizationName')
                # phone numbers
                phone_numbers = '\n'.join(contact.get('phoneNumbers'))
                phone_numbers_html = safe_join(contact.get('phoneNumbers'), '<br />')

                # location
                location = f"[object][{i}]"

                # html row
                data_list_html.append((full_name, family_name, middle_name, given_name, nick_name, photo, organization_name,
                                       phone_numbers_html, file_rel_path, location))

                # lava row
                data_list.append((full_name, family_name, middle_name, given_name, nick_name, photo, organization_name,
                                  phone_numbers, file_rel_path, location))

        except (ValueError, TypeError, IndexError, AttributeError) as e:
            logfunc(f"Error: {str(e)}")

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# persons
@artifact_processor
def bereal_persons(context):

    data_headers = [ 'Created', 'Friended at', 'Profile type', 'Full name', 'User name', 'Profile picture URL', 'Biography',
                     'Profile location (as stored)', 'Relationship status (as stored)', 'Urls', 'Streak count', 'Unique ID', 'Source file (folder/name)', 'Record path' ]
    data_list = []
    data_list_html = []

    source_dirs = set()

    # all files
    for file_found in context.get_files_found():
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))
            
            # person
            person = json_data.get('object')
            if not bool(person):
                continue

            # created (utc)
            created = person.get('createdAt')
            created = convert_cocoa_core_data_ts_to_utc(created)
            # profile type
            profile_type = get_profile_type(person)
            # fullname
            fullname = person.get('fullname')
            # username
            username = person.get('username')
            # profile picture url
            pp_url = person.get('profilePictureURL')
            pp_url_html = generic_url(pp_url, html_format = True)
            # biography
            biography = person.get('biography')
            # location
            address = person.get('location')
            # relationship
            relationship = person.get('relationship')
            if bool(relationship):
                # status, as stored
                relationship_type = relationship.get('status') or ''
                # friended at
                relationship_friended_at = convert_cocoa_core_data_ts_to_utc(relationship.get('friendedAt'))
            else:
                relationship_type = ''  # Following?
                relationship_friended_at = ''
            # links
            links = get_links(person.get('links'), html_format = False)
            links_html = get_links(person.get('links'), html_format = True)
            # streak count
            streak_count = person.get('streakCount')
            # unique id
            person_id = person.get('id')

            # location
            location = "[object]"

            # html row
            data_list_html.append((created, relationship_friended_at, profile_type, fullname, username, pp_url_html, biography, address,
                                   relationship_type, links_html, streak_count, person_id, file_rel_path, location))

            # lava row
            data_list.append((created, relationship_friended_at, profile_type, fullname, username, pp_url, biography, address,
                              relationship_type, links, streak_count, person_id, file_rel_path, location))

        except (ValueError, IndexError, TypeError, AttributeError, OverflowError) as e:
            logfunc(f"Error: {str(e)}")
            
    # lava types
    data_headers[0] = (data_headers[0], 'datetime')
    data_headers[1] = (data_headers[1], 'datetime')

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# friends
@artifact_processor
def bereal_friends(context):

    data_headers = [ 'Status updated at', 'Status', 'Profile type', 'Full name', 'Username', 'Profile picture URL', 'Mutual friends', 'Unique ID', 
                     'Source file (folder/name)', 'Record path' ]
    data_list = []
    data_list_html = []

    source_dirs = set()

    # all files
    for file_found in context.get_files_found():
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))
            
            # object?
            obj_ref = json_data.get('object')
            if not bool(obj_ref):
                continue

            # following (dictionary)
            # disk-bereal-Production_FriendsStorage.following/<GUID>.following
            # disk-bereal-Production_FriendsStorage.followers/<GUID>.followers
            if file_rel_path.endswith('.following') or file_rel_path.endswith('.followers'):
                # relationship
                relationship = obj_ref.get('relationship', '')
                # users
                obj_ref = obj_ref.get('users')
                if not bool(obj_ref):
                    continue

                # array
                for i in range(0, len(obj_ref)):
                    user = obj_ref[i]
                    if not bool(user):
                        continue

                    # status
                    status = 'Following' if relationship.lower() == 'following' else "Follower"
                    # profile type
                    profile_type = get_profile_type(user)
                    # fullname
                    fullname = user.get('fullname')
                    # username
                    username = user.get('username')
                    # profile picture url
                    pp_url = user.get('profilePictureURL')
                    pp_url_html = generic_url(pp_url, html_format = True)
                    # unique id
                    user_id = user.get('id')

                    # location
                    location = f"[object][users][{i}]"

                    # html row
                    data_list_html.append((None, status, profile_type, fullname, username, pp_url_html, None, user_id,
                                           file_rel_path, location))
                    # lava row
                    data_list.append((None, status, profile_type, fullname, username, pp_url, None, user_id,
                                      file_rel_path, location))

            # friends (array)
            # disk-bereal-RelationshipsFriendsListManager/*
            # disk-bereal-RelationshipsRequestSentListManager/*
            # disk-bereal-RelationshipsRequestReceivedListManager/*
            elif file_rel_path.startswith('disk-bereal-RelationshipsFriendsListManager') or \
                 file_rel_path.startswith('disk-bereal-RelationshipsRequestSentListManager') or \
                 file_rel_path.startswith('disk-bereal-RelationshipsRequestReceivedListManager'):
                # array
                for i in range(0, len(obj_ref)):
                    friend = obj_ref[i]
                    if not friend:
                        continue

                    # status updated at
                    status_updated_at = convert_cocoa_core_data_ts_to_utc(friend.get('statusUpdatedAt'))
                    # status
                    status = friend.get('status', '').lower()
                    if status == 'accepted': status = 'Friend'
                    elif status == 'sent': status = 'Request Sent'
                    elif status == 'pending': status = 'Request Received'
                    elif status == 'canceled': status = 'Request Canceled'
                    elif status == 'rejected': status = 'Request Rejected'
                    # profile type
                    profile_type = get_profile_type(friend)
                    # fullname
                    fullname = friend.get('fullname')
                    # username
                    username = friend.get('username')
                    # profile picture url
                    pp_url = friend.get('profilePictureURL')
                    pp_url_html = generic_url(pp_url, html_format = True)
                    # mutual friends
                    mutual_friends = friend.get('mutualFriends')
                    # unique id
                    user_id = friend.get('id')

                    # location
                    location = f"[object][{i}]"

                    # html row
                    data_list_html.append((status_updated_at, status, profile_type, fullname, username, pp_url_html, mutual_friends, user_id,
                                           file_rel_path, location))
                    # lava row
                    data_list.append((status_updated_at, status, profile_type, fullname, username, pp_url, mutual_friends, user_id,
                                      file_rel_path, location))

        except (ValueError, TypeError, AttributeError, IndexError, OverflowError) as e:
            logfunc(f"Error: {str(e)}")

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# blocked users
@artifact_processor
def bereal_blocked_users(context):

    data_headers = [ 'Blocked', 'Full name', 'Username', 'Profile picture URL', 'Unique ID', 'Source file (folder/name)', 'Record path' ]
    data_list = []
    data_list_html = []

    source_dirs = set()

    # all files
    for file_found in context.get_files_found():
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))

            # friends
            friends = json_data.get('object')
            if not bool(friends):
                continue

            # array
            for i in range(0, len(friends)):
                friend = friends[i]
                if not bool(friend):
                    continue

                # blocked date
                blocked_date = convert_cocoa_core_data_ts_to_utc(friend.get('blockedDate'))
                # fullname
                fullname = friend.get('fullname')
                # username
                username = friend.get('username')
                # profile picture url
                pp_url = friend.get('profilePictureURL')
                pp_url_html = generic_url(pp_url, html_format = True)
                # unique id
                friend_id = friend.get('id')

                # location
                location = f"[object][{i}]"

                # html row
                data_list_html.append((blocked_date, fullname, username, pp_url_html, friend_id, file_rel_path, location))

                # lava row
                data_list.append((blocked_date, fullname, username, pp_url, friend_id, file_rel_path, location))

        except (ValueError, AttributeError, IndexError, TypeError, OverflowError) as e:
            logfunc(f"Error: {str(e)}")

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# posts
@artifact_processor
def bereal_posts(context):

    data_headers = [ 'Taken at', 'Moment day', 'Post type', 'Author', 'Primary media type', 'Primary URL', 'Secondary media type', 'Secondary URL',
                     'Thumbnail media type', 'Thumbnail URL', 'Caption', 'Latitude', 'Longitude', 'Retake counter', 'Late time', 'Tagged friends',
                     'Moment ID', 'BeReal ID', 'Source file (folder/name)', 'Record path' ]
    data_list = []
    data_list_html = []
    files_found = context.get_files_found()
    bereal_user_id, user_map = get_bereal_preferences(files_found)

    source_dirs = set()

    # all files
    for file_found in files_found:
        if str(file_found).endswith('group.BeReal.plist'):
            continue
        
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))

            # object?
            obj_ref = json_data.get('object')
            if not bool(obj_ref):
                continue

            # PersonRepository
            if file_rel_path.startswith('PersonRepository'):
                # posts
                posts = json_data.get('object', {}).get('beRealOfTheDay', {}).get('series', {}).get('posts')
                if not bool(posts):
                    continue

                # array
                for i in range(0, len(posts)):
                    post = posts[i]
                    if not bool(post):
                        continue

                    # bereal id
                    bereal_id = post.get('id')
                    # moment id
                    moment_id = post.get('momentID')
                    # moment at
                    moment_at = None
                    # is late?
                    is_late = post.get('isLate')
                    # late in seconds
                    late_secs = post.get('lateInSeconds')
                    if bool(late_secs): late_secs = str(timedelta(seconds=late_secs))
                    # is main?
                    is_main = post.get('isMain')                  
                    # post type
                    post_type = 'late' if is_late else 'onTime'
                    if not is_main: post_type = f"{post_type} bonus"
                    # caption
                    caption = post.get('caption')
                    # latitude
                    latitude = post.get('location', {}).get('latitude')
                    # longitude
                    longitude = post.get('location', {}).get('longitude')
                    # author
                    author_id, author_user_name = get_user(post)
                    author = format_userid(author_id, author_user_name)
                    # post visibilities
                    # post_visibilities = get_post_visibilities(post)
                    # taken at
                    taken_at = convert_cocoa_core_data_ts_to_utc(post.get('takenAt'))
                    # retake counter
                    retake_counter = post.get('retakeCounter')
                    # primary
                    p_mt, p_url, _ = get_media(post.get('primaryMedia'))
                    p_url_html = generic_url(p_url, html_format = True)
                    # secondary
                    s_mt, s_url, _ = get_media(post.get('secondaryMedia'))
                    s_url_html = generic_url(s_url, html_format = True)
                    # tags
                    tags = get_tags(post, html_format = False, user_map=user_map)
                    tags_html = get_tags(post, html_format = True, user_map=user_map)

                    # location
                    location = f"[object][beRealOfTheDay][series][posts][{i}]"

                    # html row
                    data_list_html.append((taken_at, moment_at, post_type, author, p_mt, p_url_html, s_mt, s_url_html,
                                           None, None, caption, latitude, longitude, retake_counter, late_secs, tags_html,
                                           moment_id, bereal_id, esc(file_rel_path), location))
                    # lava row
                    data_list.append((taken_at, moment_at, post_type, author, p_mt, p_url, s_mt, s_url,
                                      None, None, caption, latitude, longitude, retake_counter, late_secs, tags,
                                      moment_id, bereal_id, file_rel_path, location))
            
            # disk-bereal-MemoriesRepository-subject-key
            elif file_rel_path.startswith('disk-bereal-MemoriesRepository-subject-key'):
                # author
                author = format_userid(bereal_user_id, user_map=user_map)

                # array
                for i in range(0, len(obj_ref)):
                    memory = obj_ref[i]
                    if not bool(memory):
                        continue

                    # is late
                    is_late = memory.get('isLate')
                    # detailed posts
                    detailed_posts = memory.get('allDetailedPosts')
                    if not bool(detailed_posts):
                        continue

                    for j in range(0, len(detailed_posts)):
                        # detailed post
                        detailed_post = detailed_posts[j]
                        if not bool(detailed_post):
                            continue

                        # bereal id
                        bereal_id = detailed_post.get('id')
                        # moment id
                        moment_id = detailed_post.get('momentID')
                        # moment at
                        moment_at = convert_cocoa_core_data_ts_to_utc(detailed_post.get('momentAt'))
                        # post type
                        post_type = get_post_type(detailed_post, is_late)
#                        # late in seconds???
                        late_secs = detailed_post.get('lateInSeconds')
                        if bool(late_secs): late_secs = str(timedelta(seconds=late_secs))
                        # metadata
                        metadata = detailed_post.get('details', {}).get('full', {}).get('metadata')
                        if not bool(metadata):
                            continue                     
                        # caption
                        caption = metadata.get('caption')
                        # latitude
                        latitude = metadata.get('location', {}).get('latitude')
                        # longitude
                        longitude = metadata.get('location', {}).get('longitude')
                        # tags
                        tags = get_tags(metadata, html_format = False, user_map=user_map)
                        tags_html = get_tags(metadata, html_format = True, user_map=user_map)
                        # full data
                        data = detailed_post.get('details', {}).get('full', {}).get('data')
                        # preview data
                        if not bool(data):
                            data = detailed_post.get('details', {}).get('preview', {}).get('data')
                        if not bool(data):
                            continue                        
                        # taken at
                        taken_at = convert_cocoa_core_data_ts_to_utc(data.get('takenAt'))
                        # retake counter
                        retake_counter = data.get('retakeCounter')
#                        # late in seconds???
                        if not bool(late_secs):
                            late_secs = data.get('lateInSeconds')
                            if bool(late_secs): late_secs = str(timedelta(seconds=late_secs))
                        # primary
                        p_mt, p_url, _ = get_media(data.get('primary'))
                        p_url_html = generic_url(p_url, html_format = True)
                        # secondary
                        s_mt, s_url, _ = get_media(data.get('secondary'))
                        s_url_html = generic_url(s_url, html_format = True)
                        # thumbnail
                        t_mt, t_url, _ = get_media(data.get('thumbnail'))
                        t_url_html = generic_url(t_url, html_format = True)

                        # location
                        location = f"[object][{i}][allDetailedPosts][{j}]"

                        # html row
                        data_list_html.append((taken_at, moment_at, post_type, author, p_mt, p_url_html, s_mt, s_url_html,
                                               t_mt, t_url_html, caption, latitude, longitude, retake_counter, late_secs, tags_html,
                                               moment_id, bereal_id, esc(file_rel_path), location))
                        # lava row
                        data_list.append((taken_at, moment_at, post_type, author, p_mt, p_url, s_mt, s_url,
                                          t_mt, t_url, caption, latitude, longitude, retake_counter, late_secs, tags,
                                          moment_id, bereal_id, file_rel_path, location))
   
            # disk-bereal-Production_postFeedItems
            elif file_rel_path.startswith('disk-bereal-Production_postFeedItems'):
                # array (string, array)
                for i in range(0, len(obj_ref)):
                    # array
                    if not (bool(obj_ref[i]) and isinstance(obj_ref[i], list)):
                        continue

                    # moment
                    for m in range(0, len(obj_ref[i])):
                        moment = obj_ref[i][m]
                        if not bool(moment):
                            continue

                        # posts
                        posts = moment.get('posts')
                        if not bool(posts):
                            continue

                        for p in range(0, len(posts)):
                            post = posts[p]
                            if not bool(post):
                                continue

                            # author: the post's user, else the moment's
                            author_id, author_user_name = get_user(post)
                            if not author_id:
                                author_id, author_user_name = get_user(moment)
                            author = format_userid(author_id, author_user_name)

                            # bereal id
                            bereal_id = post.get('id')
                            # moment id
                            moment_id = post.get('momentID')
                            # moment at
                            moment_at = None
                            # is late?
                            is_late = post.get('isLate')
                            # late in seconds
                            late_secs = post.get('lateInSeconds')
                            if bool(late_secs): late_secs = str(timedelta(seconds=late_secs))
                            # is main?
                            is_main = post.get('isMain')                  
                            # post type
                            post_type = 'late' if is_late else 'onTime'
                            if not is_main: post_type = f"{post_type} bonus"
                            # caption
                            caption = post.get('caption')
                            # latitude
                            latitude = post.get('location', {}).get('latitude')
                            # longitude
                            longitude = post.get('location', {}).get('longitude')
                            # tags
                            tags = get_tags(post, html_format = False, user_map=user_map)
                            tags_html = get_tags(post, html_format = True, user_map=user_map)
                            # post visibilities
                            # post_visibilities = get_post_visibilities(post)
                            # taken at
                            taken_at = convert_cocoa_core_data_ts_to_utc(post.get('takenAt'))
                            # retake counter
                            retake_counter = post.get('retakeCounter')
                            # primary
                            p_mt, p_url, _ = get_media(post.get('primaryMedia'))
                            p_url_html = generic_url(p_url, html_format = True)
                            # secondary
                            s_mt, s_url, _ = get_media(post.get('secondaryMedia'))
                            s_url_html = generic_url(s_url, html_format = True)
                            # no thumbnail is read for feed posts
                            t_mt = t_url = t_url_html = None

                            # location
                            location = f"[object][{i}][{m}][posts][{p}]"

                            # html row
                            data_list_html.append((taken_at, moment_at, post_type, author, p_mt, p_url_html, s_mt, s_url_html,
                                                   t_mt, t_url_html, caption, latitude, longitude, retake_counter, late_secs, tags_html,
                                                   moment_id, bereal_id, esc(file_rel_path), location))
                            # lava row
                            data_list.append((taken_at, moment_at, post_type, author, p_mt, p_url, s_mt, s_url,
                                              t_mt, t_url, caption, latitude, longitude, retake_counter, late_secs, tags,
                                              moment_id, bereal_id, file_rel_path, location))

        except (ValueError, TypeError, AttributeError, IndexError, OverflowError, KeyError) as e:
            logfunc(f"Error: {str(e)}")

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')
    data_headers[1] = (data_headers[1], 'datetime')

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# pinned memories
@artifact_processor
def bereal_pinned_memories(context):

    data_headers = [ 'Taken at', 'Moment day', 'Post type', 'Author ID', 'Primary media type', 'Primary URL', 'Secondary media type', 'Secondary URL',
                     'Moment ID', 'BeReal ID', 'Source file (folder/name)', 'Record path' ]
    data_list = []
    data_list_html = []

    def append_data(obj, index, person_key=None):
        if not bool(obj):
            return

        # taken at
        taken_at = convert_cocoa_core_data_ts_to_utc(obj.get('takenAt'))
        # moment day
        moment_day = convert_cocoa_core_data_ts_to_utc(obj.get('momentDay'))
        # post type
        post_type = obj.get('analyticsPostType')
        # author id
        author_id = obj.get('analyticsAuthorID')
        # primary
        p_mt, p_url, _ = get_media(obj.get('primary'))
        p_url_html = generic_url(p_url, html_format = True)
        # secondary
        s_mt, s_url, _ = get_media(obj.get('secondary'))
        s_url_html = generic_url(s_url, html_format = True)
        # moment id
        moment_id = obj.get('analyticsMomentID')
        # unique id
        pin_id = obj.get('id')


        # location
        location = f"[object][{person_key}][{index}]" if person_key is not None else f"[object][{index}]"

        # html row
        data_list_html.append((taken_at, moment_day, post_type, author_id, p_mt, p_url_html, s_mt, s_url_html,
                               moment_id, pin_id, esc(file_rel_path), esc(location)))
        # lava row
        data_list.append((taken_at, moment_day, post_type, author_id, p_mt, p_url, s_mt, s_url,
                          moment_id, pin_id, file_rel_path, location))
        
        return


    source_dirs = set()

    # all files
    for file_found in context.get_files_found():
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))

            # object?
            obj_ref = json_data.get('object')
            if not bool(obj_ref):
                continue

            # memories repository
            # disk-bereal-MemoriesRepository-pinnedMemories-key
            if file_rel_path.startswith('disk-bereal-MemoriesRepository-pinnedMemories-key'):
                # pinned
                for i in range(0, len(obj_ref)):
                    append_data(obj_ref[i], i)

            # person memories
            # disk-bereal-PersonRepository-pinnedMemories-key
            elif file_rel_path.startswith('disk-bereal-PersonRepository-pinnedMemories-key'):
                # users
                for person_key, val in obj_ref.items():
                    # uids
                    if not bool(val) or not isinstance(val, list):
                        continue
                        
                    # pinned
                    for i in range(0, len(val)):
                        append_data(val[i], i, person_key)

            # none
            else:
                continue
   
        except (ValueError, TypeError, AttributeError, IndexError, OverflowError) as e:
            logfunc(f"Error: {str(e)}")

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')
    data_headers[1] = (data_headers[1], 'datetime')

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# realmojis
@artifact_processor
def bereal_realmojis(context):

    # rows are built in this order and rearranged to data_headers at the end
    built_headers = [ 'Created', 'BeReal ID', 'Direction', 'Owner', 'Author', 'Emoji', 'RealMoji', 'Moment ID', 'RealMoji ID', 'Source file (folder/name)', 'Record path' ]
    data_headers = [ 'Created', 'Direction', 'Author', 'Owner', 'Emoji', 'RealMoji', 'BeReal ID', 'Moment ID', 'RealMoji ID',
                     'Source file (folder/name)', 'Record path' ]
    data_list = []
    data_list_html = []
    
    files_found = context.get_files_found()
    bereal_user_id, user_map = get_bereal_preferences(files_found)

    source_dirs = set()

    # all files
    for file_found in files_found:
        if str(file_found).endswith('group.BeReal.plist'):
            continue
        
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))

            # object?
            obj_ref = json_data.get('object')
            if not bool(obj_ref):
                continue

            # person (dictionary)
            # PersonRepository
            if file_rel_path.startswith('PersonRepository'):
                # series
                series = json_data.get('object', {}).get('beRealOfTheDay', {}).get('series')
                if not bool(series):
                    continue

                # owner: user id, user name
                owner_user_id, owner_user_name = get_user(series)
                # owner
                owner = format_userid(owner_user_id, owner_user_name, user_map=user_map)

                # posts
                posts = series.get('posts')
                if not bool(posts):
                    continue

                # array
                for i in range(0, len(posts)):
                    post = posts[i]
                    if not bool(post):
                        continue

                    # bereal id
                    bereal_id = post.get('id')
                    # moment id
                    moment_id = post.get('momentID')

                    # realmojis
                    rm_key = 'realMojis' if post.get('realMojis') else 'realmojis'
                    realmojis = post.get(rm_key)
                    if not bool(realmojis):
                        continue

                    for r in range(0, len(realmojis)):
                        # realmoji
                        realmoji = realmojis[r]
                        if not bool(realmoji):
                            continue

                        # reation date
                        reaction_date = realmoji.get('date')
                        reaction_date = convert_cocoa_core_data_ts_to_utc(reaction_date)
                        # author: id, user name
                        author_id, author_user_name = get_user(realmoji)
                        # author
                        author = format_userid(author_id, author_user_name)
                        # direction
                        direction = _account_direction(author_id, bereal_user_id)
                        # emoji
                        emoji = realmoji.get('emoji')
                        uri_moji = generic_url(realmoji.get('uri'), False)
                        uri_moji_html = generic_url(realmoji.get('uri'), True)                 
                        # realmoji id
                        realmoji_id = realmoji.get('id')

                        # location
                        location = f"[object][beRealOfTheDay][series][posts][{i}][{rm_key}][{r}]"

                        # html row
                        data_list_html.append((reaction_date, bereal_id, direction, owner, author, emoji, uri_moji_html, moment_id, realmoji_id, file_rel_path, location))

                        # lava row
                        data_list.append((reaction_date, bereal_id, direction, owner, author, emoji, uri_moji, moment_id, realmoji_id, file_rel_path, location))
                
            # memories (array)
            # disk-bereal-MemoriesRepository-subject-key
            elif file_rel_path.startswith('disk-bereal-MemoriesRepository-subject-key'):
                # memories
                memories = json_data.get('object')
                if not bool(memories):
                    continue

                # owner user id
                owner_user_id = bereal_user_id
                # owner
                owner = format_userid(owner_user_id, user_map=user_map)

                # array
                for i in range(0, len(memories)):
                    memory = memories[i]
                    if not bool(memory):
                        continue

                    # detailed posts
                    detailed_posts = memory.get('allDetailedPosts')
                    if not bool(detailed_posts):
                        continue
                    for j in range(0, len(detailed_posts)):
                        # detailed post
                        detailed_post = detailed_posts[j]
                        if not bool(detailed_post):
                            continue

                        # bereal id
                        bereal_id = detailed_post.get('id')
                        # moment id
                        moment_id = detailed_post.get('momentID')

                        # metadata
                        metadata = detailed_post.get('details', {}).get('full', {}).get('metadata')
                        if not bool(metadata):
                            continue

                        # realmojis
                        rm_key = 'realMojis' if metadata.get('realMojis') else 'realmojis'
                        realmojis = metadata.get(rm_key)
                        if not bool(realmojis):
                            continue

                        for r in range(0, len(realmojis)):
                            # realmoji
                            realmoji = realmojis[r]
                            if not bool(realmoji):
                                continue

                            # reaction date
                            reaction_date = realmoji.get('date')
                            reaction_date = convert_cocoa_core_data_ts_to_utc(reaction_date)
                            # author: id, user name
                            author_id, author_user_name = get_user(realmoji)
                            # author
                            author = format_userid(author_id, author_user_name)
                            # direction
                            direction = _account_direction(author_id, owner_user_id)
                            # emoji
                            emoji = realmoji.get('emoji')
                            uri_moji = generic_url(realmoji.get('uri'), False)
                            uri_moji_html = generic_url(realmoji.get('uri'), True)                 
                            # realmoji id
                            realmoji_id = realmoji.get('id')

                            # location
                            location = f"[object][{i}][allDetailedPosts][{j}][details][full][metadata][{rm_key}][{r}]"

                            # html row
                            data_list_html.append((reaction_date, bereal_id, direction, owner, author, emoji, uri_moji_html, moment_id, realmoji_id, file_rel_path, location))
                    
                            # lava row
                            data_list.append((reaction_date, bereal_id, direction, owner, author, emoji, uri_moji, moment_id, realmoji_id, file_rel_path, location))

            # disk-bereal-Production_postFeedItems
            elif file_rel_path.startswith('disk-bereal-Production_postFeedItems'):
                # array (string, array)
                for i in range(0, len(obj_ref)):
                    # array
                    if not (bool(obj_ref[i]) and isinstance(obj_ref[i], list)):
                        continue

                    # moment
                    for m in range(0, len(obj_ref[i])):
                        moment = obj_ref[i][m]
                        if not bool(moment):
                            continue

                        posts = moment.get('posts')
                        if not bool(posts):
                            continue

                        for p in range(0, len(posts)):
                            post = posts[p]
                            if not bool(post):
                                continue

                            # owner: user id, user name
                            owner_user_id, owner_user_name = get_user(post)
                            # owner
                            owner = format_userid(owner_user_id, owner_user_name, user_map=user_map)

                            # bereal id (thread)
                            bereal_id = post.get('id')
                            # moment id
                            moment_id = post.get('momentID')

                            # realmojis
                            realmojis = post.get('realMojis')
                            if not bool(realmojis):
                                continue

                            for r in range(0, len(realmojis)):
                                # realmoji
                                realmoji = realmojis[r]
                                if not bool(realmoji):
                                    continue

                                # reaction date
                                reaction_date = realmoji.get('date')
                                reaction_date = convert_cocoa_core_data_ts_to_utc(reaction_date)
                                # author: id, user name
                                author_id, author_user_name = get_user(realmoji)
                                # author
                                author = format_userid(author_id, author_user_name)
                                # direction
                                direction = _account_direction(author_id, bereal_user_id)
                                # emoji
                                emoji = realmoji.get('emoji')
                                uri_moji = generic_url(realmoji.get('uri'), False)
                                uri_moji_html = generic_url(realmoji.get('uri'), True)                 
                                # realmoji id
                                realmoji_id = realmoji.get('id')

                                # location
                                location = f"[object][{i}][{m}][posts][{p}][realMojis][{r}]"

                                # html row
                                data_list_html.append((reaction_date, bereal_id, direction, owner, author, emoji, uri_moji_html, moment_id, realmoji_id, file_rel_path, location))
                        
                                # lava row
                                data_list.append((reaction_date, bereal_id, direction, owner, author, emoji, uri_moji, moment_id, realmoji_id, file_rel_path, location))

        except (ValueError, AttributeError, IndexError, TypeError, OverflowError, KeyError) as e:
            logfunc(f"Error: {str(e)}")
            
    data_list_html = _reorder(built_headers, data_list_html, data_headers)
    data_list = _reorder(built_headers, data_list, data_headers)

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')

    return data_headers, (data_list, data_list_html), '\n'.join(sorted(source_dirs))


# comments
@artifact_processor
def bereal_comments(context):

    # rows are built in this order and rearranged to data_headers at the end
    built_headers = [ 'Created', 'BeReal ID', 'Direction', 'Owner', 'Author', 'Text', 'Moment ID', 'Comment ID', 'Source file (folder/name)', 'Record path' ]
    data_headers = [ 'Created', 'Direction', 'Author', 'Owner', 'Text', 'BeReal ID', 'Moment ID', 'Comment ID',
                     'Source file (folder/name)', 'Record path' ]
    data_list = []

    files_found = context.get_files_found()
    bereal_user_id, user_map = get_bereal_preferences(files_found)

    source_dirs = set()

    # all files
    for file_found in files_found:
        
        if str(file_found).endswith('group.BeReal.plist'):
            continue
        
        json_data = get_json_data(file_found)
        if not bool(json_data):
            continue
        source_dirs.add(os.path.dirname(file_found))

        try:
            if is_platform_windows() and file_found.startswith('\\\\?\\'):
                file_location = str(Path(file_found[4:]).parents[1])
                file_rel_path = str(Path(file_found[4:]).relative_to(file_location))
            else:
                file_location = str(Path(file_found).parents[1])
                file_rel_path = str(Path(file_found).relative_to(file_location))

            # object?
            obj_ref = json_data.get('object')
            if not bool(obj_ref):
                continue

            # person (dictionary)
            # PersonRepository
            if file_rel_path.startswith('PersonRepository'):               
                # series
                series = json_data.get('object', {}).get('beRealOfTheDay', {}).get('series')
                if not bool(series):
                    continue

                # owner: user id, user name
                owner_user_id, owner_user_name = get_user(series)
                # owner
                owner = format_userid(owner_user_id, owner_user_name, user_map=user_map)

                # posts
                posts = series.get('posts')
                if not bool(posts):
                    continue

                # array
                for i in range(0, len(posts)):
                    post = posts[i]
                    if not bool(post):
                        continue

                    # bereal id
                    bereal_id = post.get('id')
                    # moment id
                    moment_id = post.get('momentID')
                    # comments
                    comments = post.get('comment')
                    if not bool(comments):
                        continue
                                
                    for c in range(0, len(comments)):
                        # comment
                        comment = comments[c]
                        if not bool(comment):
                            continue

                        # creation date
                        creation_date = comment.get('creationDate')
                        creation_date = convert_cocoa_core_data_ts_to_utc(creation_date)
                        # author: id, user name
                        author_id, author_user_name = get_user(comment)
                        # author
                        author = format_userid(author_id, author_user_name)
                        # direction
                        direction = _account_direction(author_id, bereal_user_id)
                        # text
                        text = comment.get('text')
                        # comment id
                        comment_id = comment.get('id')

                        # location
                        location = f"[object][beRealOfTheDay][series][posts][{i}][comment][{c}]"

                        # lava row
                        data_list.append((creation_date, bereal_id, direction, owner, author, text, moment_id, comment_id, file_rel_path, location))

            # memories (array)
            # disk-bereal-MemoriesRepository-subject-key
            elif file_rel_path.startswith('disk-bereal-MemoriesRepository-subject-key'):
                # memories
                memories = json_data.get('object')
                if not bool(memories):
                    continue

                # owner user id
                owner_user_id = bereal_user_id
                owner = format_userid(owner_user_id, user_map=user_map)

                # array
                for i in range(0, len(memories)):
                    memory = memories[i]
                    if not bool(memory):
                        continue
                
                    # detailed posts
                    detailed_posts = memory.get('allDetailedPosts')
                    if not bool(detailed_posts):
                        continue
                    for j in range(0, len(detailed_posts)):
                        # detailed post
                        detailed_post = detailed_posts[j]
                        if not bool(detailed_post):
                            continue

                        # bereal id (thread)
                        bereal_id = detailed_post.get('id')
                        # moment id
                        moment_id = detailed_post.get('momentID')
                        # metadata
                        metadata = detailed_post.get('details', {}).get('full', {}).get('metadata')
                        if not bool(metadata):
                            continue

                        # comments
                        comments = metadata.get('comments')
                        if not bool(comments):
                            continue
                        for c in range(0, len(comments)):
                            # comment
                            comment = comments[c]
                            if not bool(comment):
                                continue

                            # creation date
                            creation_date = comment.get('creationDate')
                            creation_date = convert_cocoa_core_data_ts_to_utc(creation_date)
                            # author: id, user name
                            author_id, author_user_name = get_user(comment)
                            # author
                            author = format_userid(author_id, author_user_name)
                            # direction
                            direction = _account_direction(author_id, owner_user_id)
                            # text
                            text = comment.get('text')
                            # uid
                            comment_id = comment.get('id')

                            # location
                            location = f"[object][{i}][allDetailedPosts][{j}][details][full][metadata][comments][{c}]"

                            # lava row
                            data_list.append((creation_date, bereal_id, direction, owner, author, text, moment_id, comment_id, file_rel_path, location))

            # disk-bereal-Production_postFeedItems
            elif file_rel_path.startswith('disk-bereal-Production_postFeedItems'):
                # array (string, array)
                for i in range(0, len(obj_ref)):
                    # array
                    if not (bool(obj_ref[i]) and isinstance(obj_ref[i], list)):
                        continue

                    # moment
                    for m in range(0, len(obj_ref[i])):
                        moment = obj_ref[i][m]
                        if not bool(moment):
                            continue

                        posts = moment.get('posts')
                        if not bool(posts):
                            continue

                        for p in range(0, len(posts)):
                            post = posts[p]
                            if not bool(post):
                                continue

                            # owner: user id, user name
                            owner_user_id, owner_user_name = get_user(post)
                            # owner
                            owner = format_userid(owner_user_id, owner_user_name, user_map=user_map)

                            # bereal id (thread)
                            bereal_id = post.get('id')
                            # moment id
                            moment_id = post.get('momentID')
                            # comments
                            comments = post.get('comment')
                            if not bool(comments):
                                continue
                            for c in range(0, len(comments)):
                                # comment
                                comment = comments[c]
                                if not bool(comment):
                                    continue
                                # creation date
                                creation_date = comment.get('creationDate')
                                creation_date = convert_cocoa_core_data_ts_to_utc(creation_date)
                                # author: id, user name
                                author_id, author_user_name = get_user(comment)
                                # author
                                author = format_userid(author_id, author_user_name)
                                # direction
                                direction = _account_direction(author_id, bereal_user_id)
                                # text
                                text = comment.get('text')
                                # uid
                                comment_id = comment.get('id')

                                # location
                                location = f"[object][{i}][{m}][posts][{p}][comment][{c}]"

                                # lava row
                                data_list.append((creation_date, bereal_id, direction, owner, author, text, moment_id, comment_id, file_rel_path, location))

        except (ValueError, TypeError, AttributeError, IndexError, OverflowError, KeyError, NameError) as e:
            logfunc(f"Error: {str(e)}")
            
    data_list = _reorder(built_headers, data_list, data_headers)

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))


# messages
@artifact_processor
def bereal_messages(context):

    data_headers = [ 'Sent', 'Direction', 'Sender', 'Conversation name', 'Message', 'Message type',
                    'Media source (as stored)', 'Media URL', 'Owner', 'Thread ID', 'Record path' ]
    data_list = []
    data_list_html = []
    files_found = context.get_files_found()
    bereal_user_id, user_map = get_bereal_preferences(files_found)
    source_path = get_file_path(files_found, "bereal-chat.sqlite")
    if not source_path:
        logfunc("BeReal Messages: bereal-chat.sqlite not found")
        return data_headers, (data_list, data_list_html), ''

    query = '''
    SELECT
        M.Z_PK,
        C.Z_PK,
        ME.Z_PK,        
        M.ZCREATEDAT AS "sent",
        C.ZOWNER,
        C.ZNAME,
        M.ZSENDER AS "sender",
        M.ZBODY,
	    CASE M.ZBODYTYPE
	    	WHEN 1 THEN "Text"
            WHEN 3 THEN "RealMoji"
    		WHEN 9 THEN "Photo"
            WHEN 10 THEN "Deleted"
		    ELSE "N/D " || M.ZBODYTYPE
	    END AS "body_type",
        ME.ZSOURCE,
        ME.ZURL,
        M.ZCONVERSATIONID
    FROM ZMESSAGEMO AS "M"
    LEFT JOIN ZCONVERSATIONMO AS "C" ON (M.ZCONVERSATION = C.Z_PK)
    LEFT JOIN ZMEDIAMO AS "ME" ON (M.Z_PK = ME.ZMESSAGE)
    '''

    db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
    for record in db_records:
        # created
        created = convert_cocoa_core_data_ts_to_utc(record[3])

        # conversation name
        conversation_name = record[5]

        # direction: relative to the account on this device (group.BeReal.plist)
        direction = _account_direction(record[6], bereal_user_id)

        # "id (fullame|userid)"
        owner = format_userid(record[4], user_map=user_map)
        sender = format_userid(record[6], user_map=user_map)

        # body
        body = _body_text(record[7])

        # media url
        media_url_html = generic_url(record[10], html_format = True)
        media_url = generic_url(record[10], html_format = False)

        # location
        location = [ f'ZMESSAGEMO (Z_PK: {record[0]})' ]
        if record[1] is not None: location.append(f'ZCONVERSATIONMO (Z_PK: {record[1]})')
        if record[2] is not None: location.append(f'ZMEDIAMO (Z_PK: {record[2]})')
        location = ', '.join(location)

        # html row
        data_list_html.append((created, direction, sender, conversation_name, body, record[8],
                               record[9], media_url_html, owner, record[11], location))

        # lava row
        data_list.append((created, direction, sender, conversation_name, body, record[8],
                          record[9], media_url, owner, record[11], location))

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')

    return data_headers, (data_list, data_list_html), source_path


# chat list
@artifact_processor
def bereal_chat_list(context):

    data_headers = [ 'Created', 'Last updated', 'Conversation name', 'Owner', 'Type (as stored)', 'Administrators', 'Participants',
                     'Last message', 'Current sequence number (as stored)', 'Unread messages count', 'ID', 'Record path' ]
    data_list = []
    data_list_html = []
    files_found = context.get_files_found()
    _, user_map = get_bereal_preferences(files_found)
    source_path = get_file_path(files_found, "bereal-chat.sqlite")
    if not source_path:
        logfunc("BeReal Chat List: bereal-chat.sqlite not found")
        return data_headers, (data_list, data_list_html), ''

    query = '''
    SELECT
        C.Z_PK,
        S.Z_PK,
        M.Z_PK,
        C.ZCREATEDAT AS "created",
        C.ZOWNER,
        C.ZTYPE AS "chat_type",
        C.ZADMINS,
        C.ZPARTICIPANTS,
        M.ZBODY,
        C.ZCURRENTSEQNUM AS "total_messages",
        C.ZLASTUPDATETIME,
        S.ZUNREADMESSAGECOUNT,
        C.ZID AS "id",
        C.ZNAME
    FROM ZCONVERSATIONMO AS "C"
    LEFT JOIN ZCONVERSATIONSTATUSMO AS "S" ON (C.ZSTATUS = S.Z_PK)
    LEFT JOIN ZMESSAGEMO AS "M" ON (C.ZLASTMESSAGE = M.Z_PK)
    '''

    db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
    for record in db_records:
        # created
        created = convert_cocoa_core_data_ts_to_utc(record[3])

        # owner
        owner = format_userid(record[4], user_map=user_map)

        # last updated
        last_updated = convert_unix_ts_to_utc(record[10])

        # admins (plist)
        admins = get_plist_content(record[6]) or []
        admins_list = []
        for a in admins:
            admins_list.append(format_userid(a, user_map=user_map))
        admins = '\n'.join(admins_list)
        admins_html = esc(admins).replace('\n', '<br />')

        # participants (plist)
        participants = get_plist_content(record[7]) or []
        participants_list = []
        for p in participants:
            participants_list.append(format_userid(p, user_map=user_map))
        participants = '\n'.join(participants_list)
        participants_html = esc(participants).replace('\n', '<br />')

        # body
        body = _body_text(record[8])

        # location
        location = [ f'ZCONVERSATIONMO (Z_PK: {record[0]})' ]
        if record[1] is not None: location.append(f'ZCONVERSATIONSTATUSMO (Z_PK: {record[1]})')
        if record[2] is not None: location.append(f'ZMESSAGEMO (Z_PK: {record[2]})')
        location = ', '.join(location)

        # html row
        data_list_html.append((created, last_updated, record[13], owner, record[5], admins_html, participants_html, body,
                               record[9], record[11], record[12], location))

        # lava row
        data_list.append((created, last_updated, record[13], owner, record[5], admins, participants, body,
                          record[9], record[11], record[12], location))

    # lava types
    data_headers[0] = (data_headers[0], 'datetime')
    data_headers[1] = (data_headers[1], 'datetime')

    return data_headers, (data_list, data_list_html), source_path
