__artifacts_v2__ = {
    "botimPoseidonMessages": {
        "name": "BOTIM - Messages (poseidon)",
        "description": (
            "Messages from BOTIM's botim_poseidon.<account>.db, with the sender and chat names "
            "the same database holds, the file a message names where it is in the extraction, "
            "and the thumbnail stored with the message."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            "The BOTIM iOS app (im.thebot) keeps these tables in "
            "poseidon/botim_poseidon.<number>.db in its app group container. The CREATE TABLE "
            "text of the tables read here is the same as in the Android store ALEAPP's botim "
            "module was mapped on (BOTIM 4.22.1 per that module); other objects differ on some "
            "iOS stores, where t_call_log_summary has one more column. The column meanings "
            "below are carried from ALEAPP's botim module, which sourced them from the Android "
            "app's native library libposeidon.so; they were not re-derived for iOS. The iOS app"
            " binary was not examined. On private samples the store was present with BOTIM "
            "4.1.60, 4.7.1 and 4.14.0 installed, and the tables read had those definitions on "
            "each; some installs of the same builds held no such store. The -wal beside the "
            "file is read with it. An empty time, or one of 0 or less, is shown blank. Rows "
            "come from t_chat_list. 'Deliver At' is msg_deliver_at in Unix milliseconds: per "
            "ALEAPP's botim module, the Android library orders a conversation's messages by it "
            "and groups them into days with date(msg_deliver_at / 1000, 'unixepoch'). 'Create "
            "At' (msg_create_at) and 'Server Receive At' (msg_server_receive_at) are read as "
            "Unix milliseconds too; what each records beyond its column name is not "
            "established. 'Direction' is Sent when from_me is 1 and Received when it is 0, the "
            "reading ALEAPP's botim module took from the Android library's statistics query, "
            "which counts from_me = 1 as message_sent and from_me = 0 as message_received. "
            "Names come from the same database: the t_friendship name, else the t_user_profile "
            "nick_name, else its user_name, else the t_oa_profile oa_name, looked up by the "
            "repr and auid columns of those tables. 'Sender' is the name for msg_from_repr, "
            "blank when none is held, and 'Sender ID' is msg_from_repr as stored. 'Chat' is the"
            " group_name of the t_group_chat_profile row whose group_repr is the session_repr, "
            "else the name for that id. 'Message' is msg_content, which can be empty, on media "
            "rows and on others. 'Conversation' is the account id and the session_repr. The "
            "meta column is a protobuf whose field 1 is a list of key and value pairs; three "
            "keys are shown as stored: key 2 (a /private/var/mobile/Containers/ path on each of"
            " the 6 messages seen that carry it), key 6 (an https URL on each of those 6 "
            "messages) and key 9 (a short text, whose role is not established). The other keys "
            "and the other top-level fields of meta are not shown. 'Media' is the file at the "
            "key 2 path, matched on the whole path from private/var/ on, container identifier "
            "included, among the files under ae.astratech.app.botim/Media/ and "
            "Documents/BOTResourcesCache/SessionStore/data/ in the extraction. Nothing is "
            "matched on name, size or time. 'Media Status' is File found, or No file at the "
            "named path among the BOTIM media folders read, and blank when the message names no"
            " path; on one sample the named file was in an app data container the extraction "
            "does not hold. iLEAPP lists the files of an iTunes backup under the bundle or "
            "group identifier in place of the container identifier, so a named file in a backup"
            " is not matched. This was not tested. 'Thumbnail' is the bytes in field 4 of meta,"
            " shown from the database itself; the name is ours. 'Reactions' lists the "
            "t_reaction_list rows for the message: emoji, the author's name (the stored id when"
            " no name is held) and reaction_send_time read as Unix milliseconds. 'Message Type'"
            " and 'Message Status' are msg_type and msg_status as stored. No mapping is given: "
            "ALEAPP's botim module found none in the Android library's SQL. Meta Text (meta key"
            " 9) was empty on every row of some samples. t_reaction_list held no rows on the "
            "samples, so Reactions was empty on every row. 'Account' is the number in the "
            "database file name, so Account holds one value on every row from one database. Not"
            " read: t_call_log_summary (see BOTIM - Calls (poseidon)), t_user_contact and "
            "t_user_pending_sync_contact (phone numbers and names; their role is not "
            "established), t_session_list, t_res_download_cache, t_translate_language, "
            "botim_poseidon.global.db and the .db.kv files beside each database (SQLite files "
            "of keys and values whose value format is not established). Also not read: "
            "t_user_account_info, t_apns_msg_ids, the _search full text tables, the tables that"
            " held no rows on the samples, and the .log, .ft, .moe and .json files in the "
            "poseidon folder. The client's search index in t_common_db_<id>.sqlite is read by "
            "BOTIM - Messages. Field mapping was done against private samples; no sample data "
            "is recorded for them, and the module is exercised by a synthetic unit test."),
        "paths": (
            "*/poseidon/botim_poseidon.*.db*",
            "*/ae.astratech.app.botim/Media/*",
            "*/Documents/BOTResourcesCache/SessionStore/data/*",
        ),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Deliver At",
                "senderColumn": "Sender",
                "conversationLabelColumn": "Chat",
                "mediaColumn": "Media",
            },
        },
    },
    "botimPoseidonCalls": {
        "name": "BOTIM - Calls (poseidon)",
        "description": (
            "Voice and video call records from the t_call_log table of BOTIM's "
            "botim_poseidon.<account>.db, with the members of group calls."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": (
            "The BOTIM iOS app (im.thebot) keeps these tables in "
            "poseidon/botim_poseidon.<number>.db in its app group container. The CREATE TABLE "
            "text of the tables read here is the same as in the Android store ALEAPP's botim "
            "module was mapped on (BOTIM 4.22.1 per that module); other objects differ on some "
            "iOS stores, where t_call_log_summary has one more column. The column meanings "
            "below are carried from ALEAPP's botim module, which sourced them from the Android "
            "app's native library libposeidon.so; they were not re-derived for iOS. The iOS app"
            " binary was not examined. On private samples the store was present with BOTIM "
            "4.1.60, 4.7.1 and 4.14.0 installed, and the tables read had those definitions on "
            "each; some installs of the same builds held no such store. The -wal beside the "
            "file is read with it. An empty time, or one of 0 or less, is shown blank. Rows "
            "come from t_call_log. 'Created' is created_at in Unix seconds and 'End Time' is "
            "end_time in Unix milliseconds, the units the database's own trigger uses when it "
            "copies a call into t_call_log_summary (date(created_at, 'unixepoch'), and "
            "created_at * 1000 in place of a missing end_time). created_at can hold one value "
            "on several calls and was up to months away from generate_time on the samples; what"
            " it records is not established, and it should not be read as the call time. "
            "'Generate Time' (generate_time) and 'Invite Send Time' (invite_send_time) are read"
            " as Unix milliseconds; what each records beyond its column name is not "
            "established. 'Is Caller', 'Is Accepted', 'Is Video' and 'Is Group' show 1 as Yes "
            "and 0 as No; their meaning is taken from the column names only. 'Duration (s)' is "
            "duration divided by 1000, read as milliseconds; that unit is not established from "
            "the code. On the samples each duration above 0 was within 5 seconds of end_time "
            "minus generate_time. Names come from the same database: the t_friendship name, "
            "else the t_user_profile nick_name, else its user_name, else the t_oa_profile "
            "oa_name, looked up by the repr and auid columns of those tables. 'Peer' is the "
            "name held for the value in auid, blank when none is held, and 'Peer ID' is auid as"
            " stored. On the group calls of the samples, auid was not the group id, and what it"
            " holds is not established. 'Group' is the group_name whose group_repr matches, and"
            " 'Group ID' is group_id. 'Group Call Members' lists the t_group_call_member rows "
            "for the call: the member's name (the stored id when no name is held) and "
            "answer_state as stored. 'Result Type' and 'Data Flow Size' are result_type and "
            "data_flow_size as stored. 'Account' is the number in the database file name, so "
            "Account holds one value on every row from one database. On one sample with two "
            "calls, Invite Send Time, Group and Group ID were empty on every row, Generate Time"
            " and End Time were identical on all rows, and Peer ID and Call ID were identical "
            "on all rows. t_call_log_summary is not read: the database's triggers fill it from "
            "t_call_log. Field mapping was done against private samples; no sample data is "
            "recorded for them, and the module is exercised by a synthetic unit test."),
        "paths": ("*/poseidon/botim_poseidon.*.db*",),
        "output_types": "standard",
        "artifact_icon": "phone",
    },
    "botimPoseidonContacts": {
        "name": "BOTIM - Contacts (poseidon)",
        "description": (
            "User profiles, friend list entries and official accounts held in BOTIM's "
            "botim_poseidon.<account>.db."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": (
            "The BOTIM iOS app (im.thebot) keeps these tables in "
            "poseidon/botim_poseidon.<number>.db in its app group container. The CREATE TABLE "
            "text of the tables read here is the same as in the Android store ALEAPP's botim "
            "module was mapped on (BOTIM 4.22.1 per that module); other objects differ on some "
            "iOS stores, where t_call_log_summary has one more column. The column meanings "
            "below are carried from ALEAPP's botim module, which sourced them from the Android "
            "app's native library libposeidon.so; they were not re-derived for iOS. The iOS app"
            " binary was not examined. On private samples the store was present with BOTIM "
            "4.1.60, 4.7.1 and 4.14.0 installed, and the tables read had those definitions on "
            "each; some installs of the same builds held no such store. The -wal beside the "
            "file is read with it. An empty time, or one of 0 or less, is shown blank. One row "
            "per id found in t_user_profile or t_friendship, and one per t_oa_profile row (Kind"
            " Official account). 'Name' is the t_friendship name, or oa_name for an official "
            "account. 'Friend List Phone', 'Friend Created' and 'Friend Updated' come from "
            "t_friendship (phone_number, created_at and updated_at, the times read as Unix "
            "seconds); what the two times record is not established. 'Nickname', 'User Name', "
            "'Profile Phone', 'Email', 'Bio', 'Country Code' and 'Profile Create At' "
            "(create_at, read as Unix seconds) come from t_user_profile; what create_at records"
            " is not established, and the table also holds an expire_at, which is not shown. "
            "For an official account, 'User Name' is oa_id and 'Bio' is oa_desc. 'In Friend "
            "List' is Yes when t_friendship has a row for the id. 'Is Account Owner' is Yes "
            "when the id equals the number in the database file name. What each table's "
            "membership means in the app is not established beyond the table names. Email was "
            "filled on one row of one account and empty on every row of the other. 'Account' is"
            " the number in the database file name, so Account holds one value on every row "
            "from one database. Field mapping was done against private samples; no sample data "
            "is recorded for them, and the module is exercised by a synthetic unit test."),
        "paths": ("*/poseidon/botim_poseidon.*.db*",),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "botimPoseidonGroups": {
        "name": "BOTIM - Groups (poseidon)",
        "description": "Group chats and their members from BOTIM's botim_poseidon.<account>.db.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            "The BOTIM iOS app (im.thebot) keeps these tables in "
            "poseidon/botim_poseidon.<number>.db in its app group container. The CREATE TABLE "
            "text of the tables read here is the same as in the Android store ALEAPP's botim "
            "module was mapped on (BOTIM 4.22.1 per that module); other objects differ on some "
            "iOS stores, where t_call_log_summary has one more column. The column meanings "
            "below are carried from ALEAPP's botim module, which sourced them from the Android "
            "app's native library libposeidon.so; they were not re-derived for iOS. The iOS app"
            " binary was not examined. On private samples the store was present with BOTIM "
            "4.1.60, 4.7.1 and 4.14.0 installed, and the tables read had those definitions on "
            "each; some installs of the same builds held no such store. The -wal beside the "
            "file is read with it. An empty time, or one of 0 or less, is shown blank. One row "
            "per t_group_member row of a group in t_group_chat_profile, one row for a group "
            "with no member rows, and one row per member row whose group has no "
            "t_group_chat_profile row (its group columns blank). Group Created, Group Updated, "
            "Group Name, Description, Owner, Owner ID, Group ID and Group Repr come from "
            "t_group_chat_profile (group_create_time and update_time read as Unix milliseconds)"
            " and hold one value on every row of the same group. Names come from the same "
            "database: the t_friendship name, else the t_user_profile nick_name, else its "
            "user_name, else the t_oa_profile oa_name, looked up by the repr and auid columns "
            "of those tables. 'Owner' is the name for group_owner_repr. 'Member' is the name "
            "for group_members_repr, else for group_members_auid, 'Member ID' is "
            "group_members_auid, and 'Member Role' is group_members_role as stored. On the "
            "samples, Description was empty on every row, and Group ID and Group Repr held the "
            "same value on every row. 'Account' is the number in the database file name, so "
            "Account holds one value on every row from one database. Field mapping was done "
            "against private samples; no sample data is recorded for them, and the module is "
            "exercised by a synthetic unit test."),
        "paths": ("*/poseidon/botim_poseidon.*.db*",),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "botimPoseidonMedia": {
        "name": "BOTIM - Media (poseidon)",
        "description": (
            "Files in BOTIM's media folders, each with the message that names it where one "
            "does."),
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Messaging",
        "notes": (
            "One row for every file under ae.astratech.app.botim/Media/ and "
            "Documents/BOTResourcesCache/SessionStore/data/ in the extraction. 'Link' is Named "
            "by a message when the key 2 path in a message's meta names the file, matched on "
            "the whole path as in BOTIM - Messages (poseidon), with one row per such message. "
            "'Message Deliver At', 'Conversation', 'Direction' and 'Message Type' are that "
            "message's, as described there. A file no message read names is listed as Not named"
            " by any message read, with Message Deliver At blank, so Message Deliver At is "
            "filled only on rows linked to a message. On a sample where no message named a "
            "file, Link held one value on all rows, and Conversation, Direction and Message "
            "Type (as stored) were empty on every row. 'Size (bytes)' is the size of the file "
            "in the extraction. Field mapping was done against private samples; no sample data "
            "is recorded for them, and the module is exercised by a synthetic unit test."),
        "paths": (
            "*/poseidon/botim_poseidon.*.db*",
            "*/ae.astratech.app.botim/Media/*",
            "*/Documents/BOTResourcesCache/SessionStore/data/*",
        ),
        "output_types": "standard",
        "artifact_icon": "image",
    },
}

import os
import re
import sqlite3
import struct
from datetime import datetime, timedelta, timezone

from google.protobuf.message import DecodeError

from scripts.blackboxprotobuf import decode_message
from scripts.ilapfuncs import (artifact_processor, check_in_embedded_media, check_in_media,
                               get_sqlite_db_records, logfunc)

_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_STORE = re.compile(r'(?:^|/)poseidon/botim_poseidon\.(\d+)\.db$')
_MEDIA_DIRS = (re.compile(r'(^|/)ae\.astratech\.app\.botim/Media/'),
               re.compile(r'(^|/)Documents/BOTResourcesCache/SessionStore/data/'))
_FOUND = 'File found'
_NOT_AT_PATH = 'No file at the named path among the BOTIM media folders read'

_DECODE_ERRORS = (DecodeError, ValueError, TypeError, KeyError, IndexError, EOFError,
                  struct.error)
# Field 1 is a list of key and value pairs and field 4 image bytes; typed so that a short
# text value is not guessed to be a nested message.
_META_TYPES = {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes'},
                                                              '2': {'type': 'bytes'}}},
               '4': {'type': 'bytes'}}
_DIRECTION = {1: 'Sent', 0: 'Received'}
_YES_NO = {1: 'Yes', 0: 'No'}


def _ms(value):
    '''Unix milliseconds as a UTC datetime, '' for an empty, zero or unreadable value.'''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _seconds(value):
    '''Unix seconds as a UTC datetime, '' for an empty, zero or unreadable value.'''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(seconds=value)
    except OverflowError:
        return ''


def _as_stored(value):
    return '' if value is None else value


def _flag(value):
    return _YES_NO.get(value, _as_stored(value))


def _text(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return '' if value is None else str(value)


def _meta(blob):
    '''The key/value list (field 1) and the embedded image bytes (field 4) of a meta blob.'''
    if not blob:
        return {}, None
    try:
        message, _types = decode_message(bytes(blob), _META_TYPES)
    except _DECODE_ERRORS as ex:
        logfunc(f'BOTIM (poseidon): a meta value of {len(blob)} bytes did not decode ({ex})')
        return {}, None
    pairs = message.get('1', [])
    if not isinstance(pairs, list):
        pairs = [pairs]
    values = {}
    for pair in pairs:
        if isinstance(pair, dict) and '1' in pair:
            value = pair.get('2', b'')
            values.setdefault(_text(pair['1']), _text(value) if isinstance(value, (bytes, str, int))
                              else '')
    image = message.get('4')
    if not isinstance(image, bytes):
        image = None
    return values, image


def _query(path, query):
    try:
        return list(get_sqlite_db_records(path, query))
    except sqlite3.DatabaseError as ex:
        logfunc(f'BOTIM (poseidon): {path} not read ({ex})')
        return []


def _tables(path):
    return {row[0] for row in _query(path, "SELECT name FROM sqlite_master WHERE type='table'")}


def _stores(context):
    '''(path, account id) for every account database found.'''
    stores = []
    seen = set()
    for path in sorted(str(p) for p in context.get_files_found()):
        relative = context.get_relative_path(path).replace('\\', '/')
        match = _STORE.search(relative)
        if match and relative not in seen and os.path.isfile(path):
            seen.add(relative)
            stores.append((path, match.group(1)))
    return stores


def _names(path, tables):
    '''Display names by repr and by auid: friend list name, then nickname, user name, official
    account name.'''
    names = {}
    if 't_oa_profile' in tables:
        for repr_, auid, name in _query(path, 'SELECT oa_repr, oa_auid, oa_name FROM t_oa_profile'):
            for key in (repr_, auid):
                if key and name:
                    names[str(key)] = name
    if 't_user_profile' in tables:
        for repr_, auid, nick, user in _query(path, 'SELECT auid_repr, auid, nick_name, user_name '
                                                    'FROM t_user_profile'):
            for key in (repr_, auid):
                if key and (nick or user):
                    names[str(key)] = nick or user
    if 't_friendship' in tables:
        for repr_, auid, name in _query(path, 'SELECT repr, auid, name FROM t_friendship'):
            for key in (repr_, auid):
                if key and name:
                    names[str(key)] = name
    return names


def _group_names(path, tables):
    if 't_group_chat_profile' not in tables:
        return {}
    return {str(repr_): name for repr_, name in
            _query(path, 'SELECT group_repr, group_name FROM t_group_chat_profile') if repr_}


def _media_index(context):
    '''Evidence relative path to staged path, for the files in BOTIM's media folders.'''
    index = {}
    for path in context.get_files_found():
        relative = context.get_relative_path(str(path)).replace('\\', '/')
        if any(pattern.search(relative) for pattern in _MEDIA_DIRS) and os.path.isfile(path):
            index[relative.lstrip('/')] = str(path)
    return index


def _by_device_path(media):
    '''The device path from private/var/ on to every (relative, staged) copy of that file.'''
    keyed = {}
    for relative, staged in sorted(media.items()):
        start = relative.find('private/var/')
        if start == 0 or (start > 0 and relative[start - 1] == '/'):
            keyed.setdefault(relative[start:], []).append((relative, staged))
    return keyed


def _resolve(device_path, media):
    '''Every (relative, staged) file a /private/var/... path names, matched on the whole path,
    container identifier included.'''
    if not (device_path or '').startswith('/private/var/'):
        return []
    return media.get(device_path[1:], [])


def _messages(path, account, media, render=True):
    '''Message rows of one database and the media files they name.'''
    tables = _tables(path)
    if 't_chat_list' not in tables:
        if tables:
            logfunc(f'BOTIM (poseidon): {path} has no t_chat_list table')
        return [], {}
    names = _names(path, tables)
    groups = _group_names(path, tables)
    reactions = {}
    if 't_reaction_list' in tables:
        for msg_id, emoji, sent, author in _query(
                path, 'SELECT msg_id, reaction_emoji, reaction_send_time, reaction_author_repr '
                      'FROM t_reaction_list ORDER BY reaction_send_time, row_id'):
            when = _ms(sent)
            who = names.get(str(author), str(author))
            reactions.setdefault(bytes(msg_id), []).append(
                f'{emoji} by {who}' + (f' at {when:%Y-%m-%d %H:%M:%S} UTC' if when else ''))
    rows = []
    links = {}
    for (msg_id, created, received, delivered, from_me, session, sender, content, msg_type,
         status, meta) in _query(
            path, 'SELECT msg_id, msg_create_at, msg_server_receive_at, msg_deliver_at, from_me, '
                  'session_repr, msg_from_repr, msg_content, msg_type, msg_status, meta '
                  'FROM t_chat_list ORDER BY msg_deliver_at, row_id'):
        session = _text(session)
        conversation = f'{account}/{session}'
        values, image = _meta(meta)
        local_path = values.get('2', '')
        found = _resolve(local_path, media) if local_path else []
        media_ref = ''
        media_status = ''
        if found:
            staged = found[0][1]
            if render:
                media_ref = check_in_media(staged, os.path.basename(staged)) or ''
            for relative, _staged in found:
                links.setdefault(relative, []).append(
                    (bytes(msg_id), delivered, conversation, from_me, msg_type))
            media_status = _FOUND
        elif local_path:
            media_status = _NOT_AT_PATH
        thumbnail = ''
        if image and render:
            thumbnail = check_in_embedded_media(path, image, 'BOTIM message thumbnail') or ''
        chat = groups.get(session) or names.get(session, '')
        sender = _text(sender)
        rows.append((
            _ms(delivered), _ms(created), _ms(received),
            _DIRECTION.get(from_me, _as_stored(from_me)), names.get(sender, ''), chat,
            _text(content), media_ref, conversation, sender, media_status, local_path,
            values.get('6', ''), thumbnail, values.get('9', ''),
            '; '.join(reactions.get(bytes(msg_id), ())), _as_stored(msg_type),
            _as_stored(status), account))
    return rows, links


@artifact_processor
def botimPoseidonMessages(context):
    by_path = _by_device_path(_media_index(context))
    data_list = []
    sources = []
    for path, account in _stores(context):
        sources.append(path)
        rows, _links = _messages(path, account, by_path)
        data_list.extend(rows)
    data_list.sort(key=lambda row: row[0] or _UNIX_EPOCH)
    data_headers = (('Deliver At', 'datetime'), ('Create At', 'datetime'),
                    ('Server Receive At', 'datetime'), 'Direction', 'Sender', 'Chat', 'Message',
                    ('Media', 'media'), 'Conversation', 'Sender ID', 'Media Status',
                    'Local Path (meta key 2)', 'Remote URL (meta key 6)',
                    ('Thumbnail', 'media'), 'Meta Text (meta key 9)', 'Reactions',
                    'Message Type (as stored)', 'Message Status (as stored)', 'Account')
    return data_headers, data_list, '\n'.join(sources)


def _calls(path, account):
    tables = _tables(path)
    if 't_call_log' not in tables:
        return []
    names = _names(path, tables)
    groups = _group_names(path, tables)
    members = {}
    if 't_group_call_member' in tables:
        for call_id, member, state in _query(
                path, 'SELECT call_id, member_auid, answer_state FROM t_group_call_member '
                      'ORDER BY row_id'):
            members.setdefault(str(call_id), []).append(
                f'{names.get(str(member), str(member))} (answer_state {_as_stored(state)})')
    rows = []
    for (call_id, auid, generated, ended, invited, created, is_caller, is_accepted, is_video,
         is_group, duration, result_type, group_id, group_repr, data_flow) in _query(
            path, 'SELECT call_id, auid, generate_time, end_time, invite_send_time, created_at, '
                  'is_caller, is_accepted, is_video, is_group, duration, result_type, group_id, '
                  'group_repr, data_flow_size FROM t_call_log ORDER BY generate_time, row_id'):
        auid = _text(auid)
        group_repr = _text(group_repr)
        try:
            seconds = round(int(duration) / 1000, 3) if duration is not None else ''
        except (TypeError, ValueError):
            seconds = _as_stored(duration)
        rows.append((
            _ms(generated), _ms(ended), _ms(invited), _seconds(created),
            names.get(auid, ''), auid, _flag(is_caller), _flag(is_accepted), _flag(is_video),
            _flag(is_group), groups.get(group_repr, ''), _text(group_id),
            '; '.join(members.get(_text(call_id), ())), seconds, _as_stored(result_type),
            _as_stored(data_flow), _text(call_id), account))
    return rows


@artifact_processor
def botimPoseidonCalls(context):
    data_list = []
    sources = []
    for path, account in _stores(context):
        sources.append(path)
        data_list.extend(_calls(path, account))
    data_list.sort(key=lambda row: row[0] or _UNIX_EPOCH)
    data_headers = (('Generate Time', 'datetime'), ('End Time', 'datetime'),
                    ('Invite Send Time', 'datetime'), ('Created', 'datetime'), 'Peer', 'Peer ID',
                    'Is Caller', 'Is Accepted', 'Is Video', 'Is Group', 'Group', 'Group ID',
                    'Group Call Members', 'Duration (s)', 'Result Type (as stored)',
                    'Data Flow Size (as stored)', 'Call ID', 'Account')
    return data_headers, data_list, '\n'.join(sources)


def _contacts(path, account, label):
    tables = _tables(path)
    friends = {}
    if 't_friendship' in tables:
        for auid, name, phone, created, updated in _query(
                path, 'SELECT auid, name, phone_number, created_at, updated_at FROM t_friendship'):
            friends[_text(auid)] = (name, phone, created, updated)
    profiles = {}
    if 't_user_profile' in tables:
        for (auid, nick, user_name, phone, email, bio, country, created) in _query(
                path, 'SELECT auid, nick_name, user_name, phone_number, email, bio, '
                      'country_code, create_at FROM t_user_profile'):
            profiles[_text(auid)] = (nick, user_name, phone, email, bio, country, created)
    rows = []
    for auid in sorted(set(friends) | set(profiles)):
        name, friend_phone, created, updated = friends.get(auid, (None, None, None, None))
        nick, user_name, phone, email, bio, country, profile_created = profiles.get(
            auid, (None,) * 7)
        rows.append((
            _seconds(created), _seconds(updated), _seconds(profile_created), 'User',
            _as_stored(name), _as_stored(nick), _as_stored(user_name),
            _as_stored(friend_phone), _as_stored(phone), _as_stored(email), _as_stored(bio),
            _as_stored(country), 'Yes' if auid in friends else 'No',
            'Yes' if auid == account else 'No', auid, label))
    if 't_oa_profile' in tables:
        for oa_auid, oa_id, oa_name, oa_desc in _query(
                path, 'SELECT oa_auid, oa_id, oa_name, oa_desc FROM t_oa_profile ORDER BY row_id'):
            rows.append(('', '', '', 'Official account', _as_stored(oa_name), '',
                         _as_stored(oa_id), '', '', '', _as_stored(oa_desc), '', 'No', 'No',
                         _text(oa_auid), label))
    return rows


@artifact_processor
def botimPoseidonContacts(context):
    data_list = []
    sources = []
    for path, account in _stores(context):
        sources.append(path)
        data_list.extend(_contacts(path, account, account))
    data_headers = (('Friend Created', 'datetime'), ('Friend Updated', 'datetime'),
                    ('Profile Create At', 'datetime'), 'Kind', 'Name', 'Nickname',
                    'User Name', ('Friend List Phone', 'phonenumber'),
                    ('Profile Phone', 'phonenumber'), 'Email', 'Bio', 'Country Code',
                    'In Friend List', 'Is Account Owner', 'User ID', 'Account')
    return data_headers, data_list, '\n'.join(sources)


def _groups(path, account):
    tables = _tables(path)
    if 't_group_chat_profile' not in tables:
        return []
    names = _names(path, tables)
    members = {}
    if 't_group_member' in tables:
        for group_id, auid, repr_, role in _query(
                path, 'SELECT group_id, group_members_auid, group_members_repr, '
                      'group_members_role FROM t_group_member ORDER BY row_id'):
            members.setdefault(_text(group_id), []).append((_text(auid), _text(repr_), role))
    rows = []
    for group_id, group_repr, name, desc, owner, created, updated in _query(
            path, 'SELECT group_id, group_repr, group_name, group_desc, group_owner_repr, '
                  'group_create_time, update_time FROM t_group_chat_profile ORDER BY row_id'):
        group_id = _text(group_id)
        owner = _text(owner)
        base = (_ms(created), _ms(updated), _as_stored(name), _as_stored(desc),
                names.get(owner, ''), owner)
        listed = members.pop(group_id, None) or [('', '', None)]
        for auid, repr_, role in listed:
            rows.append(base + (names.get(repr_) or names.get(auid, ''), auid, _as_stored(role),
                                group_id, _text(group_repr), account))
    for group_id, listed in members.items():  # member rows of a group with no profile row
        for auid, repr_, role in listed:
            rows.append(('', '', '', '', '', '', names.get(repr_) or names.get(auid, ''), auid,
                         _as_stored(role), group_id, '', account))
    return rows


@artifact_processor
def botimPoseidonGroups(context):
    data_list = []
    sources = []
    for path, account in _stores(context):
        sources.append(path)
        data_list.extend(_groups(path, account))
    data_headers = (('Group Created', 'datetime'), ('Group Updated', 'datetime'), 'Group Name',
                    'Description', 'Owner', 'Owner ID', 'Member', 'Member ID',
                    'Member Role (as stored)', 'Group ID', 'Group Repr', 'Account')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def botimPoseidonMedia(context):
    media = _media_index(context)
    links = {}
    sources = []
    by_path = _by_device_path(media)
    for path, account in _stores(context):
        sources.append(path)
        _rows, found = _messages(path, account, by_path, render=False)
        for relative, messages in found.items():
            for msg_id, delivered, session, from_me, msg_type in messages:
                entry = (msg_id, delivered, session,
                         _DIRECTION.get(from_me, _as_stored(from_me)), _as_stored(msg_type))
                if entry not in links.setdefault(relative, []):
                    links[relative].append(entry)
    data_list = []
    for relative in sorted(media):
        staged = media[relative]
        sources.append(staged)
        ref = check_in_media(staged, os.path.basename(staged)) or ''
        try:
            size = os.path.getsize(staged)
        except OSError:
            size = ''
        named = links.get(relative)
        if named:
            for _msg_id, delivered, conversation, direction, msg_type in named:
                data_list.append((_ms(delivered), ref, context.get_relative_path(staged), size,
                                  'Named by a message',
                                  conversation, direction, msg_type))
        else:
            data_list.append(('', ref, context.get_relative_path(staged), size,
                              'Not named by any message read',
                              '', '', ''))
    data_list.sort(key=lambda row: (row[0] or _UNIX_EPOCH, row[2]))
    data_headers = (('Message Deliver At', 'datetime'), ('Media', 'media'), 'File', 'Size (bytes)',
                    'Link', 'Conversation', 'Direction', 'Message Type (as stored)')
    return data_headers, data_list, '\n'.join(sources)
