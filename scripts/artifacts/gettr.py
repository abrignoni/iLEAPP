__artifacts_v2__ = {
    "gettr_ios_messages": {
        "name": "GETTR - Messages",
        "description": "Chat messages from the app's chat database, with the "
                       "sender, the conversation and the message text.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "The module reads Documents/db_u*.sqlite. On iphone11_ios17 the one such file "
                 "was named db_<id>.sqlite, and that id begins with u and is the one "
                 "connection_events.own_user records. That the app writes one file per "
                 "account was not observed. Message Direction is derived by comparing each "
                 "message's user id against the id in connection_events.own_user, so it "
                 "comes from a value the app stored rather than from the file name, and it "
                 "is left blank when that row is absent. Sender is read from the JSON in the "
                 "users table's extra_data for that id, taking the username key, then name, "
                 "then nickname, and falls back to the raw id when no users row matches or "
                 "none of those keys holds a value. The timestamps are read as Unix seconds. "
                 "That is the unit the drift library stores a DateTime in by default (drift, "
                 "mapping.dart, "
                 "https://github.com/simolus3/drift/blob/f7e4c72bd10d92b9e1a8bfb768730ca1096b1341/drift/lib/src/runtime/types/mapping.dart#L77), "
                 "and the Stream Chat Flutter persistence package, whose table names this "
                 "database shares, defines its tables with drift "
                 "(https://github.com/GetStream/stream-chat-flutter/blob/7325e18682d9530f3534a55061f5dfd0e3d017a5/packages/stream_chat_persistence/lib/src/entity/messages.dart#L2-L12). "
                 "The release that wrote the database was not checked. On iphone11_ios17 the messages table declares strftime('%s', "
                 "CURRENT_TIMESTAMP) as the default for created_at and updated_at, which is also"
                 " Unix seconds. On that image, 3 of the 32 messages had Message "
                 "Type deleted and a Deleted Timestamp, and all 3 held text. Two held the "
                 "same deletion notice and the third held other text. Whether that third "
                 "text is what was first sent is not established. The 4 messages without "
                 "text were of type regular and each had an attachment descriptor. "
                 "Attachments holds the descriptor JSON as stored, and is blank when the "
                 "stored list is empty (28 of the 32). Those descriptors name remote URLs "
                 "rather than local files, and the four attachment URLs matched no row of "
                 "the app's own image cache, so no media is attached to a message here and "
                 "the Cached Images artifact is where any recovered picture appears. "
                 "Reaction Counts is reported as stored; the Reactions artifact lists each "
                 "stored reaction. Reply Count held the single value 0 on all 32 rows. It is "
                 "reply_count as stored, and what the app counts in it is not sourced here. "
                 "Conversation holds the channel identifier and separates conversations on a "
                 "device that has more than one. The 32 messages were spread across two "
                 "conversations, 17 outgoing and 15 incoming. The channels table and the "
                 "remaining messages columns are not reported.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/db_u*.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation",
                "textColumn": "Message",
                "directionColumn": "Message Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Sender",
            }
        },
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | GETTR | 32 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
        },
    },
    "gettr_ios_reactions": {
        "name": "GETTR - Reactions",
        "description": "Reactions to chat messages, with the reacting account, the message and "
                       "the conversation.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per row of the reactions table in Documents/db_<chat user "
                 "id>.sqlite. Reaction Timestamp is created_at read as Unix seconds, as for "
                 "the messages: on iphone11_ios17 the table declares strftime('%s', "
                 "CURRENT_TIMESTAMP) as the column's default, and the one row's value was "
                 "within a second of the UTC updated_at time in the same row's extra_data. "
                 "Reacting User is the name the users table gives for the account and is blank "
                 "when it gives none. Conversation is the channel identifier of the messages "
                 "row the reaction names and is blank when that row is absent. Reaction Type "
                 "and Score are reported as stored. Stream's chat library describes Score as "
                 "'The score of the reaction (ie. number of reactions sent)' (Reference: "
                 "GetStream/stream-chat-flutter, stream_chat_persistence, reactions.dart line "
                 "21, "
                 "https://github.com/GetStream/stream-chat-flutter/blob/c6eb075cee5e08b8b75ae7ad26f4481efe09c584/packages/stream_chat_persistence/lib/src/entity/reactions.dart#L21). "
                 "That commit has schema version 9, and the database on iphone11_ios17 has the "
                 "same version number and the same columns in this table. The library release "
                 "that wrote the database was not identified. In that commit the library's "
                 "send call takes the score from the app and uses 1 when the app gives none "
                 "(stream_chat, channel.dart line 902, "
                 "https://github.com/GetStream/stream-chat-flutter/blob/c6eb075cee5e08b8b75ae7ad26f4481efe09c584/packages/stream_chat/lib/src/client/channel.dart#L902). "
                 "It also stores reactions received from the server, so a stored Score can be "
                 "the server's value. What a Score above 1 represents is not established. The "
                 "one row on iphone11_ios17 held 1. What the Reaction Type values mean is not "
                 "established. The pinned_message_reactions table, which was empty on "
                 "iphone11_ios17, is not read.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/db_u*.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "mood-smile",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | GETTR | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
        },
    },
    "gettr_ios_conversation_members": {
        "name": "GETTR - Conversation Members",
        "description": "One row per account in each conversation the chat database holds, with "
                       "that account's role and ban state.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Built from the members table of Documents/db_<chat user id>.sqlite, joined "
                 "to the users table for the account details and to the reads table for that "
                 "account's last read position in the conversation. A row records that the "
                 "account belongs to the conversation, which is not the same as the account "
                 "having written anything in it. The created time is users.created_at from "
                 "the chat database, read as Unix seconds. It should not be read as the date "
                 "the GETTR account was opened: for the device account on iphone11_ios17 it "
                 "is more than eight months later than the dateCreated value in the user_me record of g.db, when that value is "
                 "read as Unix milliseconds. The unit of dateCreated is not sourced here. Username is read from the JSON in the users "
                 "table's extra_data, taking the username key, then name, then nickname, and "
                 "falls back to the raw id. The roles, ban flags and the online flag are "
                 "reported as stored. Channel Role, Invited, Banned In Conversation, Shadow "
                 "Banned and Account Banned each held one value across the four rows of "
                 "iphone11_ios17; four rows is too few for that to say anything about the "
                 "app in general, and no meaning is given to the values here. The members "
                 "table also stores created_at, updated_at, is_moderator and two invite "
                 "times, which are not reported. On iphone11_ios17 both times equalled the "
                 "conversation's own created_at on all four rows, is_moderator was 0 and the "
                 "invite times were empty. That image held two conversations and four member "
                 "rows across three accounts, so one account belonged to both.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/db_u*.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | GETTR | 4 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
        },
    },
    "gettr_ios_notifications": {
        "name": "GETTR - Notifications",
        "description": "Rows from the notification tables of the app's private_<account name>.db file,"
                 " with the stored action and payload.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per row of the notification, notification_v, notification_ls, "
                 "notification_poll, mentions and mentions_v tables in "
                 "Documents/private_<account name>.db, told apart by the Source Table "
                 "column. All six tables were empty on iphone11_ios17, so this reader was "
                 "not exercised. Account is the text between private_ and .db in the file "
                 "name; on iphone11_ios17 it equalled the username the chat database records "
                 "for the device account. Source Table is the name of the table read. The "
                 "other columns are the ones the tables declare, reported as stored, and "
                 "what they hold is not established. That includes the unit of msg_date and "
                 "the event it marks, so it is not converted to a time.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/private_*.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "bell",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | GETTR | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
        },
    },
    "gettr_ios_app_state": {
        "name": "GETTR - App State",
        "description": "Key and value rows from the app's two key value stores.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per row of the kv table in Documents/g.db and in "
                 "Documents/private_<account name>.db, told apart by the Store column. For "
                 "the second file the Account column is the text between private_ and .db in "
                 "its name. The name g.db carries no account, so its Account column is "
                 "blank; whether the app keeps one g.db for all accounts was not observed. "
                 "Values are reported as stored, because the store mixes plain strings, JSON "
                 "documents and cached page content under one column and nothing separates "
                 "them but the key. The one exception is the user_me value of g.db: its "
                 "token and refreshToken members are replaced by a marker, and the tokens are in the Session Tokens artifact. The rest of that value is "
                 "written back as compact JSON, which on iphone11_ios17 matched the stored text. On iphone11_ios17 the keys user_me and "
                 "auth_device_id in g.db held an account record and a device identifier, and "
                 "the per account file held a cached timeline, a cached user search result "
                 "list and a direct message chat identifier; these descriptions follow the "
                 "key names. 20 rows were present in g.db and 19 in the per account file.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/g.db*',
                  '*/mobile/Containers/Data/Application/*/Documents/private_*.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | GETTR | 39 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
        },
    },
    "gettr_ios_session_tokens": {
        "name": "GETTR - Session Tokens",
        "description": "The token and refreshToken values the app keeps in its account record, "
                       "with the issue and expiry times written inside them.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "This artifact shows credentials in full. One row per token or refreshToken "
                 "member of the JSON the kv table of Documents/g.db stores under the key "
                 "user_me. Token Name is the member's name as stored; what the app uses each "
                 "for is not sourced here. Account is the userInfo.userId member of the same "
                 "record. Token Issued and Token Expires are the iat and exp claims inside "
                 "the token when it is a JSON Web Token, which are Unix seconds (RFC 7519, "
                 "sections 4.1.4 and 4.1.6, "
                 "https://www.rfc-editor.org/rfc/rfc7519#section-4.1.4), and are blank "
                 "otherwise. The token's signature is not checked. An expiry in the future "
                 "does not show that the service still accepts the token.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/g.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "key",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | GETTR | 2 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
        },
    },
    "gettr_ios_cached_images": {
        "name": "GETTR - Cached Images",
        "description": "Rows from the app's image cache, each pairing the address it requested "
                       "with the file it wrote and the picture where it was recovered.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per row of the cacheObject table in Library/Application "
                 "Support/libCachedImageData.db. libCachedImageData is the default name in the flutter_cache_manager package "
                 "(default_cache_manager.dart, line 7), so another app's container can hold the "
                 "same file names. A cache is read only from a container that also holds "
                 "Library/Preferences/com.gettr.gettr.plist or Documents/g.db. On dexter_ios18 the one libCachedImageData.db is in a container whose metadata"
                 " names another app, so it is skipped. "
                 "Each row names the address the app "
                 "requested and the file it wrote under Library/Caches/libCachedImageData, "
                 "and where that file is in the extraction it is attached to the row, so the "
                 "picture is shown rather than only named. A cached file is paired with the "
                 "database from its own app container, so two containers holding a file of "
                 "the same name are never confused. Touched and Valid Until are read as Unix "
                 "milliseconds. The table's column names match the flutter_cache_manager "
                 "package, which writes both as milliseconds since the Unix epoch "
                 "(cache_object.dart, "
                 "https://github.com/Baseflow/flutter_cache_manager/blob/313bfa1bb232d700b08e64328a434b65426c0599/flutter_cache_manager/lib/src/storage/cache_object.dart#L73-L75). "
                 "That package describes touched as when the file was last used (lines 64 to "
                 "65), so it need not be the time of the first download. The table has no "
                 "column that says a person viewed the picture, and a row is not by itself "
                 "evidence that someone chose to look at it. All 12 rows on iphone11_ios17 "
                 "resolved to a file and every one of them was a picture. URL and Cache Key "
                 "held the same value on all 12 rows. Both are kept because the package "
                 "identifies an entry by its key, which is the URL only when the app "
                 "supplies no key of its own (line 27).",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Application Support/libCachedImageData.db*',
                  '*/mobile/Containers/Data/Application/*/Library/Caches/libCachedImageData/*',
                  '*/mobile/Containers/Data/Application/*/Library/Preferences/com.gettr.gettr.plist',
                  '*/mobile/Containers/Data/Application/*/Documents/g.db'),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | GETTR | 12 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
        },
    },
}

import base64
import json
import os

from scripts.ilapfuncs import (artifact_processor, is_sqlite_sidecar, check_in_media, convert_unix_ts_to_utc,
                               does_table_exist_in_db, get_sqlite_db_records, logfunc)

_CONTAINER_MARK = '/Containers/Data/Application/'
# The image cache carries its library's name, so it appears in other apps' containers too.
CONTAINER_MARKERS = ('Library/Preferences/com.gettr.gettr.plist', 'Documents/g.db')
_TOKEN_MEMBERS = ('token', 'refreshToken')
_TOKEN_MARKER = '[reported in GETTR - Session Tokens]'


def _container(path):
    '''The app data container a path sits in, or '' when it is not under one.

    Keyed on the container directory rather than on a name, so a file from one app's
    container is never paired with another's.
    '''
    text = str(path).replace('\\', '/')
    if _CONTAINER_MARK not in text:
        return ''
    head, tail = text.split(_CONTAINER_MARK, 1)
    guid = tail.split('/', 1)[0]
    return head + _CONTAINER_MARK + guid


def _stores(files_found, matches):
    '''Files whose base name the test accepts, directories and sidecars dropped.'''
    found = []
    for file_found in files_found:
        path = str(file_found)
        if os.path.isdir(path) or is_sqlite_sidecar(path):
            continue
        if matches(os.path.basename(path)) and path not in found:
            found.append(path)
    return found


def _rows(path, table, statement):
    '''Rows of a statement, or nothing when the store lacks the table.'''
    if not does_table_exist_in_db(path, table):
        return []
    try:
        return list(get_sqlite_db_records(path, statement))
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'GETTR: could not read {table}: {error}')
        return []


def _account_from_private(path):
    '''The account name a private_<name>.db file name carries.'''
    name = os.path.basename(path)
    if name.startswith('private_') and name.endswith('.db'):
        return name[len('private_'):-len('.db')]
    return ''


def _own_user(db_path):
    '''(account id, account name) the chat database records for the device account.'''
    for (blob,) in _rows(db_path, 'connection_events',
                         'SELECT own_user FROM connection_events'):
        if not blob:
            continue
        try:
            own = json.loads(blob)
        except (TypeError, ValueError) as error:
            logfunc(f'GETTR: connection_events.own_user did not parse as JSON: {error}')
            continue
        if isinstance(own, dict):
            return own.get('id', ''), (own.get('username') or own.get('name') or '')
    return '', ''


def _usernames(db_path):
    '''{user id: username} out of the users table's extra_data JSON.'''
    names = {}
    for user_id, extra in _rows(db_path, 'users', 'SELECT id, extra_data FROM users'):
        label = ''
        if extra:
            try:
                data = json.loads(extra)
                if isinstance(data, dict):
                    label = data.get('username') or data.get('name') or data.get('nickname') or ''
            except (TypeError, ValueError) as error:
                logfunc(f'GETTR: users.extra_data did not parse as JSON for {user_id}: {error}')
        names[user_id] = label
    return names


def _text(value):
    '''A stored value as text, with a stored null read as absent.'''
    return '' if value is None else str(value)


@artifact_processor
def gettr_ios_messages(context):
    data_list = []
    source_paths = []

    for db_path in _stores(context.get_files_found(),
                           lambda n: n.startswith('db_u') and n.endswith('.sqlite')):
        own_id, _own_name = _own_user(db_path)
        names = _usernames(db_path)
        rows = _rows(db_path, 'messages', '''
            SELECT created_at, updated_at, deleted_at, user_id, channel_cid, message_text,
                   type, attachments, quoted_message_id, reply_count, reaction_counts, id
            FROM messages ORDER BY created_at''')
        if not rows:
            continue
        source_paths.append(db_path)
        for (created, updated, deleted, user_id, channel, text, kind, attachments, quoted,
             replies, reactions, message_id) in rows:
            if not own_id:
                direction = ''
            else:
                direction = 'Outgoing' if user_id == own_id else 'Incoming'
            data_list.append((
                convert_unix_ts_to_utc(created) if created else '',
                convert_unix_ts_to_utc(updated) if updated else '',
                convert_unix_ts_to_utc(deleted) if deleted else '',
                direction, names.get(user_id) or _text(user_id), _text(text), _text(channel),
                _text(kind), '' if attachments in ('[]', None) else _text(attachments),
                _text(quoted), '' if replies is None else _text(replies), _text(reactions),
                _text(message_id), _text(user_id),
            ))

    data_headers = (
        ('Message Timestamp', 'datetime'), ('Updated Timestamp', 'datetime'),
        ('Deleted Timestamp', 'datetime'), 'Message Direction', 'Sender', 'Message',
        'Conversation', 'Message Type', 'Attachments', 'Quoted Message ID', 'Reply Count',
        'Reaction Counts', 'Message ID', 'User ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def gettr_ios_reactions(context):
    data_list = []
    source_paths = []

    for db_path in _stores(context.get_files_found(),
                           lambda n: n.startswith('db_u') and n.endswith('.sqlite')):
        rows = _rows(db_path, 'reactions', '''
            SELECT r.created_at, r.user_id, r.type, r.score, m.channel_cid, r.message_id
            FROM reactions r LEFT JOIN messages m ON m.id = r.message_id
            ORDER BY r.created_at''')
        if not rows:
            continue
        source_paths.append(db_path)
        names = _usernames(db_path)
        for created, user_id, kind, score, channel, message_id in rows:
            data_list.append((
                convert_unix_ts_to_utc(created) if created else '',
                names.get(user_id, ''), _text(kind), _text(score), _text(channel),
                _text(message_id), _text(user_id),
            ))

    data_headers = (
        ('Reaction Timestamp', 'datetime'), 'Reacting User', 'Reaction Type (as stored)',
        'Score (as stored)', 'Conversation', 'Message ID', 'Reacting User ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def gettr_ios_conversation_members(context):
    data_list = []
    source_paths = []

    for db_path in _stores(context.get_files_found(),
                           lambda n: n.startswith('db_u') and n.endswith('.sqlite')):
        names = _usernames(db_path)
        users = {}
        for (user_id, created, active, online, banned) in _rows(
                db_path, 'users',
                'SELECT id, created_at, last_active, online, banned FROM users'):
            users[user_id] = (created, active, online, banned)
        reads = {}
        for (last_read, user_id, channel, unread) in _rows(
                db_path, 'reads',
                'SELECT last_read, user_id, channel_cid, unread_messages FROM reads'):
            reads[(user_id, channel)] = (last_read, unread)
        rows = _rows(db_path, 'members', '''
            SELECT user_id, channel_cid, role, channel_role, invited, banned, shadow_banned
            FROM members''')
        if not rows:
            continue
        source_paths.append(db_path)
        for user_id, channel, role, channel_role, invited, banned, shadow in rows:
            created, active, online, account_banned = users.get(user_id, ('', '', '', ''))
            last_read, unread = reads.get((user_id, channel), ('', ''))
            data_list.append((
                convert_unix_ts_to_utc(last_read) if last_read else '',
                convert_unix_ts_to_utc(created) if created else '',
                convert_unix_ts_to_utc(active) if active else '',
                names.get(user_id) or _text(user_id), _text(channel), _text(channel_role),
                _text(role), _text(invited), _text(banned), _text(shadow), _text(unread),
                _text(online), _text(account_banned), _text(user_id),
            ))

    data_headers = (
        ('Last Read Timestamp', 'datetime'), ('Chat User Created', 'datetime'),
        ('Last Active', 'datetime'), 'Username', 'Conversation', 'Channel Role', 'Member Role',
        'Invited', 'Banned In Conversation', 'Shadow Banned', 'Unread Messages', 'Online',
        'Account Banned', 'User ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


_NOTIFICATION_TABLES = ('notification', 'notification_v', 'notification_ls',
                        'notification_poll', 'mentions', 'mentions_v')


@artifact_processor
def gettr_ios_notifications(context):
    data_list = []
    source_paths = []

    for db_path in _stores(context.get_files_found(),
                           lambda n: n.startswith('private_') and n.endswith('.db')):
        account = _account_from_private(db_path)
        seen = False
        for table in _NOTIFICATION_TABLES:
            for (msg_id, date, action, user_id, tag, is_read, payload) in _rows(
                    db_path, table,
                    f'SELECT msg_id, msg_date, msg_action, msg_user_id, msg_tag, msg_is_read, '
                    f'msg_data FROM {table}'):
                seen = True
                data_list.append((
                    _text(date), account, _text(action), _text(is_read), _text(tag),
                    _text(user_id), _text(msg_id), _text(payload), table,
                ))
        if seen:
            source_paths.append(db_path)

    data_headers = (
        'Notification Date (as stored)', 'Account', 'Action (as stored)', 'Read', 'Tag',
        'Notification User ID (as stored)', 'Notification ID', 'Payload (as stored)',
        'Source Table',
    )
    return data_headers, data_list, '\n'.join(source_paths)


def _split_tokens(value):
    '''({member: token}, account, value to show) of the user_me record in g.db.

    A value that is not a JSON object, or holds neither token, is shown as stored.
    '''
    try:
        record = json.loads(value)
    except (TypeError, ValueError):
        return {}, '', value
    if not isinstance(record, dict):
        return {}, '', value
    tokens = {name: record[name] for name in _TOKEN_MEMBERS if record.get(name)}
    if not tokens:
        return {}, '', value
    info = record.get('userInfo')
    account = info.get('userId') if isinstance(info, dict) else ''
    shown = json.dumps({**record, **dict.fromkeys(tokens, _TOKEN_MARKER)},
                       ensure_ascii=False, separators=(',', ':'))
    return tokens, account, shown


def _token_times(token):
    '''The iat and exp claims of a JSON Web Token as UTC, blank when it is not one.'''
    try:
        payload = token.split('.')[1]
        claims = json.loads(base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4)))
        issued, expires = claims.get('iat'), claims.get('exp')
    except (AttributeError, IndexError, ValueError):
        logfunc('GETTR: a session token is not a JSON Web Token, so its times are blank')
        return '', ''
    return (convert_unix_ts_to_utc(issued) if issued else '',
            convert_unix_ts_to_utc(expires) if expires else '')


@artifact_processor
def gettr_ios_session_tokens(context):
    data_list = []
    source_paths = []

    for db_path in _stores(context.get_files_found(), lambda n: n == 'g.db'):
        for (value,) in _rows(db_path, 'kv', "SELECT value FROM kv WHERE key = 'user_me'"):
            tokens, account, _shown = _split_tokens(value)
            if tokens and db_path not in source_paths:
                source_paths.append(db_path)
            for name, token in tokens.items():
                data_list.append((*_token_times(token), _text(account), name, _text(token)))

    data_headers = (('Token Issued', 'datetime'), ('Token Expires', 'datetime'), 'Account',
                    'Token Name', 'Token')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def gettr_ios_app_state(context):
    data_list = []
    source_paths = []

    def _kv(db_path, store, account):
        rows = _rows(db_path, 'kv', 'SELECT key, value FROM kv ORDER BY key')
        if rows:
            source_paths.append(db_path)
        for key, value in rows:
            if store == 'g.db' and key == 'user_me':
                value = _split_tokens(value)[2]
            data_list.append((_text(key), _text(value), store, account))

    files_found = context.get_files_found()
    for db_path in _stores(files_found, lambda n: n == 'g.db'):
        _kv(db_path, 'g.db', '')
    for db_path in _stores(files_found,
                           lambda n: n.startswith('private_') and n.endswith('.db')):
        _kv(db_path, os.path.basename(db_path), _account_from_private(db_path))

    data_headers = ('Key', 'Value (as stored)', 'Store', 'Account')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def gettr_ios_cached_images(context):
    data_list = []
    source_paths = []

    files_found = context.get_files_found()
    files_by_key = {}
    gettr_containers = set()
    for file_found in files_found:
        path = str(file_found)
        if os.path.isdir(path):
            continue
        if path.replace('\\', '/').endswith(tuple('/' + name for name in CONTAINER_MARKERS)):
            gettr_containers.add(_container(path))
        files_by_key.setdefault((_container(path), os.path.basename(path)), path)

    for db_path in _stores(files_found, lambda n: n == 'libCachedImageData.db'):
        container = _container(db_path)
        if container not in gettr_containers:
            logfunc('GETTR: skipped a libCachedImageData.db outside the GETTR container')
            continue
        rows = _rows(db_path, 'cacheObject', '''
            SELECT touched, validTill, url, relativePath, length, eTag, key
            FROM cacheObject ORDER BY touched''')
        if not rows:
            continue
        source_paths.append(db_path)
        for touched, valid_till, url, relative, length, etag, key in rows:
            media = ''
            cached = files_by_key.get((container, relative)) if relative else None
            if cached:
                media = check_in_media(cached, relative)
            data_list.append((
                convert_unix_ts_to_utc(touched / 1000) if touched else '',
                convert_unix_ts_to_utc(valid_till / 1000) if valid_till else '',
                media, _text(url), _text(relative),
                '' if length is None else _text(length), _text(etag), _text(key),
            ))

    data_headers = (
        ('Touched Timestamp', 'datetime'), ('Valid Until', 'datetime'), ('Media', 'media'),
        'URL', 'Cached File', 'Length', 'ETag', 'Cache Key',
    )
    return data_headers, data_list, '\n'.join(source_paths)
