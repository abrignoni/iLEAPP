__artifacts_v2__ = {
    "zoom_ios_chat_messages": {
        "name": "Zoom - Chat Messages",
        'description': 'Chat messages stored in Zoom per-conversation tables, with sentByMe as stored, the existing '
                       'parser direction interpretation and the linked file where resolved.',
        'author': '@AlexisBrignoni, Codex, Claude',
        "creation_date": "2026-09-06",
        'last_update_date': "2026-12-22",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("One row per row of each per conversation message table (msg_t_*) in "
                 "Documents/data/<account>@xmpp.zoom.us/<account>@xmpp.zoom.us.asyn.db. Counts are from "
                 "hickman_ios13, the one tested image with a store this module reads. On hickman_ios14, "
                 "hickman_ios15 and iphone11_ios17 the store is named asyn.encks.db, does not start with "
                 "the SQLite header and is not read, so no rows there does not mean the app held none. The"
                 " hickman_ios13 store has three such tables, and one holds rows (six). A message table "
                 "that lacks a column the module reads gives no rows. If the file table lacks one, "
                 "messages are reported without attachments. In both cases the run log names the table and"
                 " the first missing column. Timestamp is messageTimestamp (Unix milliseconds) or, where "
                 "that is empty, timeStamp (Unix seconds), shown in UTC. Direction Interpretation is the "
                 "parser's reading: Outgoing where sentByMe is 1, Incoming for every other value, NULL "
                 "included. It does not by itself establish who sent an item or from which device. The six"
                 " rows give three of each label, each label with one sender name. sentByMe (As Stored) "
                 "shows the stored value with no default; the report holds it as text. Conversation ID is "
                 "buddyID, or groupID where buddyID is empty; groupID is empty on all six rows. Message "
                 "Type, Message State and Read show the stored value as text, and their meanings are not "
                 "established. An empty cell can be a stored NULL or an empty text. An attachment is found"
                 " through the file table row that names the message, then by file name inside the "
                 "account's own folder in the same container, and where two subfolders hold a file of that"
                 " name the first one found is attached. One file is shown per message. Two of the six "
                 "messages have a file, and both were found. There is no conversation view, because it "
                 "would present the direction reading as sent and received. Message columns not reported "
                 "include timeStampMS (up to 1.4 seconds from messageTimestamp), thread_t, expire_t "
                 "(filled on five rows) and editActionTime (0 on all six). Tables not read: the tables "
                 "named msg_e2e_t_* (one here, empty); mmkv, 52 rows of settings and other values, among "
                 "them entries named for blocked users and recent chats and three whose names start with "
                 "e2e_my and refer to a certificate, a private key and its password; msg_active_devices, "
                 "one row with its cert, pem and psw columns filled; msg_device_status; "
                 "zoom_mm_private_store, 11 rows named for notification settings, unread positions, "
                 "starred sessions and recent chats; zoom_mm_session, three rows; thread_time_block_table,"
                 " six rows with start and end values; zoom_mm_async_buddy; zoom_mm_file_download_table; "
                 "and 13 other tables that are empty. The values under those names are stored there and "
                 "are not reported. Whether they are a usable key and password was not established. Other "
                 "stores in the account folder (<account>.db, .idx.db, .sync.db and their encks forms) are"
                 " not read."),
        "paths": ('*/Containers/Data/Application/*/Documents/data/*@xmpp.zoom.us/*.asyn.db*',
                  '*/Containers/Data/Application/*/Documents/data/*@xmpp.zoom.us/*/*'),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "sample_data": {
                           "hickman_ios13": "iOS 13.3.1 | Zoom | 6 rows",
                           "hickman_ios14": "iOS 14.3 | Zoom | 0 rows, asyn.encks.db is not read",
                           "hickman_ios15": "iOS 15.3.1 | Zoom | 0 rows, asyn.encks.db is not read",
                           "iphone11_ios17": "iOS 17.3 | Zoom | 0 rows, asyn.encks.db is not read",
                       },
    },
    "zoom_ios_call_history": {
        "name": "Zoom - Call History",
        "description": "Calls the Zoom app recorded, with the two parties and the coded direction, "
                       "length and state each row stores.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("One row per row of zoom_mm_call_history in the account's own store. Counts are from "
                 "hickman_ios13, the one tested image with a store this module reads. On hickman_ios14, "
                 "hickman_ios15 and iphone11_ios17 the store is named asyn.encks.db, does not start with "
                 "the SQLite header and is not read, so no rows there does not mean the app held none. The"
                 " hickman_ios13 store holds one call. Timestamp is the time column read as Unix seconds "
                 "and shown in UTC. Which moment of the call it marks is not established. Call ID equals "
                 "the Message ID of one row in Zoom - Chat Messages, whose time is within 4 seconds of it."
                 " The meanings of the stored direction, length, state and call type numbers are not "
                 "established, so they are shown as stored. A table that lacks a column the module reads "
                 "gives no rows, and the run log names the table and the first missing column."),
        "paths": ('*/Containers/Data/Application/*/Documents/data/*@xmpp.zoom.us/*.asyn.db*',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
                           "hickman_ios13": "iOS 13.3.1 | Zoom | 1 row",
                           "hickman_ios14": "iOS 14.3 | Zoom | 0 rows, asyn.encks.db is not read",
                           "hickman_ios15": "iOS 15.3.1 | Zoom | 0 rows, asyn.encks.db is not read",
                           "iphone11_ios17": "iOS 17.3 | Zoom | 0 rows, asyn.encks.db is not read",
                       },
    },
    "zoom_ios_shared_files": {
        "name": "Zoom - Shared Files",
        'description': 'Zoom file-table entries with sentByMe as stored, the existing parser direction '
                       'interpretation and the linked local copy where resolved.',
        'author': '@AlexisBrignoni, Codex, Claude',
        "creation_date": "2026-09-06",
        'last_update_date': "2026-12-22",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("One row per row of zoom_mm_file in the account's own store, joined on the web file "
                 "identifier to the web file and file share tables. Counts are from hickman_ios13, the one"
                 " tested image with a store this module reads. On hickman_ios14, hickman_ios15 and "
                 "iphone11_ios17 the store is named asyn.encks.db, does not start with the SQLite header "
                 "and is not read, so no rows there does not mean the app held none. The hickman_ios13 "
                 "store holds two files. Shared is share_time from the share record. Where that is empty "
                 "it is create_time from the web file record, then timestamp from the file row; the row "
                 "does not say which was used, and those two are not established as share times. All three"
                 " are read as Unix milliseconds and shown in UTC. Both rows here use share_time; "
                 "create_time is within 0.05 seconds of it, and the file row's timestamp differs by 0.4 "
                 "and 1.2 seconds. File Name, Recorded Size and Owner come from the file row, or from the "
                 "web file record where the file row's value is empty. Direction Interpretation is the "
                 "parser's reading: Outgoing where sentByMe is 1, Incoming for every other value, NULL "
                 "included. It does not by itself establish who sent an item or from which device. There "
                 "is one row of each label. sentByMe (As Stored) shows the stored value with no default; "
                 "the report holds it as text. The file is looked for by the file name of its recorded "
                 "path, inside the account's own folder in the same container, and where two subfolders "
                 "hold a file of that name the first one found is attached. Both files were found, and "
                 "File Bytes equals Recorded Size on both. The meanings of Downloaded and File Type are "
                 "not established. An empty cell can be a stored NULL or an empty text. A table that lacks"
                 " a column the module reads is skipped, and the run log names the table and the first "
                 "missing column."),
        "paths": ('*/Containers/Data/Application/*/Documents/data/*@xmpp.zoom.us/*.asyn.db*',
                  '*/Containers/Data/Application/*/Documents/data/*@xmpp.zoom.us/*/*'),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
                           "hickman_ios13": "iOS 13.3.1 | Zoom | 2 rows",
                           "hickman_ios14": "iOS 14.3 | Zoom | 0 rows, asyn.encks.db is not read",
                           "hickman_ios15": "iOS 15.3.1 | Zoom | 0 rows, asyn.encks.db is not read",
                           "iphone11_ios17": "iOS 17.3 | Zoom | 0 rows, asyn.encks.db is not read",
                       },
    },
    "zoom_ios_giphy": {
        "name": "Zoom - Giphy Images",
        "description": "Animations recorded in the Zoom store giphy table, with the address "
                       "and the copy stored on the device where there is one.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("One row per row of zoom_giphy_info in the account's own store. Counts are from "
                 "hickman_ios13, the one tested image with a store this module reads. On hickman_ios14, "
                 "hickman_ios15 and iphone11_ios17 the store is named asyn.encks.db, does not start with "
                 "the SQLite header and is not read, so no rows there does not mean the app held none. The"
                 " hickman_ios13 store holds eight animations. The table carries no time, so a row does "
                 "not say when an animation was chosen or whether it was sent; no message there has a "
                 "Giphy ID. The device copy is looked for by the file name of localPath, then of "
                 "bigPicPath, inside the account's own folder in the same container, and where two "
                 "subfolders hold a file of that name the first one found is attached. All eight were "
                 "found through localPath; bigPicPath is empty on all eight. Full Size URL is bigPicUrl; "
                 "that it is the full size version is not established. A fourth address (pcUrl) and three "
                 "sizes (pcSize, mobileSize, bigPicSize) are not reported. File Bytes equals none of the "
                 "three sizes on any row, so which version the device copy is was not established. A table"
                 " that lacks a column the module reads gives no rows, and the run log names the table and"
                 " the first missing column."),
        "paths": ('*/Containers/Data/Application/*/Documents/data/*@xmpp.zoom.us/*.asyn.db*',
                  '*/Containers/Data/Application/*/Documents/data/*@xmpp.zoom.us/*/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "image",
        "sample_data": {
                           "hickman_ios13": "iOS 13.3.1 | Zoom | 8 rows",
                           "hickman_ios14": "iOS 14.3 | Zoom | 0 rows, asyn.encks.db is not read",
                           "hickman_ios15": "iOS 15.3.1 | Zoom | 0 rows, asyn.encks.db is not read",
                           "iphone11_ios17": "iOS 17.3 | Zoom | 0 rows, asyn.encks.db is not read",
                       },
    },
}

import os
import re
from datetime import datetime, timezone

from scripts.ilapfuncs import (artifact_processor, is_sqlite_sidecar, check_in_media, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc)

_CONTAINER = re.compile(r'(.*/Containers/Data/Application/[^/]+)/', re.I)
_ACCOUNT = re.compile(r'/Documents/data/([^/]+@xmpp\.zoom\.us)/', re.I)


def _stores(files_found):
    '''Every per account asyn.db among the matches, directories and sidecars skipped.'''
    seen = []
    for found in files_found:
        path = str(found)
        if os.path.isdir(path) or is_sqlite_sidecar(path):
            continue
        if path.endswith('.asyn.db') and path not in seen:
            seen.append(path)
    return seen


def _container(path):
    '''The app data container a file sits in, or '' when it is not under one.'''
    match = _CONTAINER.match(str(path).replace('\\', '/'))
    return match.group(1) if match else ''


def _account(path):
    '''The account folder a file sits under, or ''.'''
    match = _ACCOUNT.search(str(path).replace('\\', '/'))
    return match.group(1) if match else ''


def _stored_files(files_found):
    '''{(container, account, file name): path} for files under an account's own folders.'''
    index = {}
    for found in files_found:
        path = str(found)
        if os.path.isdir(path) or path.endswith(('.asyn.db', '-wal', '-shm')):
            continue
        account = _account(path)
        if account:
            index.setdefault((_container(path), account, os.path.basename(path)), path)
    return index


def _rows(path, table, columns):
    '''Rows of a table, or nothing when the store does not have it or its query fails.'''
    if not does_table_exist_in_db(path, table):
        return []
    try:
        records = get_sqlite_db_records(path, f'SELECT {columns} FROM {table}')
        if not records:                          # [] is a failed query, not a table without rows
            logfunc(f'Zoom: {table} was not read, its rows are not reported (error above)')
        return list(records)
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'Zoom: could not read {table}: {error}')
        return []


def _message_tables(path):
    '''Every per conversation message table in the store.'''
    try:
        rows = get_sqlite_db_records(
            path, "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'msg\\_t\\_%' "
                  "ESCAPE '\\'")
    except Exception as error:                   # pylint: disable=broad-except
        logfunc(f'Zoom: could not list message tables: {error}')
        return []
    return [r[0] for r in rows]


def _text(value):
    '''A stored value as text, with a stored null read as absent.'''
    return '' if value is None else str(value)


def _unix_to_utc(value):
    '''Unix seconds to an aware UTC datetime, or ''.'''
    if value in (None, '', 0, '0'):
        return ''
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _unix_ms_to_utc(value):
    '''Unix milliseconds to an aware UTC datetime, or ''.'''
    if value in (None, '', 0, '0'):
        return ''
    try:
        return datetime.fromtimestamp(float(value) / 1000, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _attach(index, container, account, local_path):
    '''(media reference, present, size) for a recorded local path, without inventing a match.'''
    name = os.path.basename(_text(local_path))
    if not name:
        return '', '', ''
    path = index.get((container, account, name))
    if not path:
        return '', 'No', ''
    try:
        size = str(os.path.getsize(path))
    except OSError:
        size = ''
    return check_in_media(path, name), 'Yes', size


@artifact_processor
def zoom_ios_chat_messages(context):
    data_list = []
    sources = []
    files_found = context.get_files_found()
    index = _stored_files(files_found)
    for source_path in _stores(files_found):
        sources.append(source_path)
        container, account = _container(source_path), _account(source_path)
        by_message = {}
        for (message_id, name, local_path) in _rows(
                source_path, 'zoom_mm_file', 'messageID, name, localPath'):
            if message_id:
                by_message[_text(message_id)] = (_text(name), _text(local_path))
        for table in _message_tables(source_path):
            for (stamp, stamp_ms, sender, body, sent_by_me, buddy, group, message_id,
                 msg_type, msg_state, readed, giphy, thread) in _rows(
                    source_path, table,
                    'timeStamp, messageTimestamp, senderName, body, sentByMe, buddyID, groupID, '
                    'messageID, msgType, msgState, readed, giphyID, thread_id'):
                name, local_path = by_message.get(_text(message_id), ('', ''))
                media, present, size = _attach(index, container, account, local_path)
                data_list.append((
                    _unix_ms_to_utc(stamp_ms) or _unix_to_utc(stamp),
                    'Outgoing' if str(sent_by_me) == '1' else 'Incoming', sent_by_me,
                    _text(sender), _text(body), media, name, present, size,
                    _text(buddy) or _text(group), _text(message_id), _text(msg_type),
                    _text(msg_state), _text(readed), _text(giphy), _text(thread), table,
                    account,
                ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Timestamp', 'datetime'), 'Direction Interpretation', 'sentByMe (As Stored)', 'Sender Name', 'Message',
        ('Attachment', 'media'), 'Attachment Name', 'Attachment Present', 'Attachment Bytes',
        'Conversation ID', 'Message ID', 'Message Type (as stored)', 'Message State (as stored)',
        'Read (as stored)', 'Giphy ID', 'Thread ID', 'Source Table', 'Account',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def zoom_ios_call_history(context):
    data_list = []
    sources = []
    for source_path in _stores(context.get_files_found()):
        sources.append(source_path)
        for (stamp, caller_name, callee_name, number, direction, length, state, call_type,
             caller_jid, callee_jid, call_id) in _rows(
                source_path, 'zoom_mm_call_history',
                'time, caller_name, callee_name, number, direction, len, state, call_type, '
                'caller_jid, callee_jid, call_id'):
            data_list.append((
                _unix_to_utc(stamp), _text(caller_name), _text(callee_name), _text(number),
                _text(direction), _text(length), _text(state), _text(call_type),
                _text(caller_jid), _text(callee_jid), _text(call_id), _account(source_path),
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Timestamp', 'datetime'), 'Caller Name', 'Callee Name', 'Number',
        'Direction (as stored)', 'Length (as stored)', 'State (as stored)',
        'Call Type (as stored)', 'Caller JID', 'Callee JID', 'Call ID', 'Account',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def zoom_ios_shared_files(context):
    data_list = []
    sources = []
    files_found = context.get_files_found()
    index = _stored_files(files_found)
    for source_path in _stores(files_found):
        sources.append(source_path)
        container, account = _container(source_path), _account(source_path)
        shared = {}
        for (web_id, share_time, share_to, ext) in _rows(
                source_path, 'zoom_mm_file_share_info',
                'web_file_id, share_time, share_to, file_ext'):
            shared[_text(web_id)] = (share_time, _text(share_to), _text(ext))
        web = {}
        for (web_id, name, size, created, owner) in _rows(
                source_path, 'zoom_mm_web_file_info',
                'webFileID, name, fileSize, create_time, owner'):
            web[_text(web_id)] = (_text(name), _text(size), created, _text(owner))
        for (name, local_path, size, stamp, message_id, web_id, sent_by_me,
             owner, downloaded, file_type) in _rows(
                source_path, 'zoom_mm_file',
                'name, localPath, fileSize, timestamp, messageID, webFileID, sentByMe, owner, '
                'downloaded, type'):
            media, present, on_disk = _attach(index, container, account, local_path)
            share_time, share_to, ext = shared.get(_text(web_id), ('', '', ''))
            web_name, web_size, created, web_owner = web.get(_text(web_id), ('', '', '', ''))
            data_list.append((
                _unix_ms_to_utc(share_time) or _unix_ms_to_utc(created)
                or _unix_ms_to_utc(stamp),
                _text(name) or web_name, media, present, on_disk, _text(size) or web_size,
                'Outgoing' if str(sent_by_me) == '1' else 'Incoming', sent_by_me,
                _text(owner) or web_owner, share_to, _text(ext), _text(message_id),
                _text(web_id), _text(downloaded), _text(file_type), account,
            ))

    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Shared', 'datetime'), 'File Name', ('File', 'media'), 'File Present', 'File Bytes',
        'Recorded Size (as stored)', 'Direction Interpretation', 'sentByMe (As Stored)', 'Owner', 'Shared To', 'Extension',
        'Message ID', 'Web File ID', 'Downloaded (as stored)', 'File Type (as stored)',
        'Account',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def zoom_ios_giphy(context):
    data_list = []
    sources = []
    files_found = context.get_files_found()
    index = _stored_files(files_found)
    for source_path in _stores(files_found):
        sources.append(source_path)
        container, account = _container(source_path), _account(source_path)
        for (giphy_id, url, local_path, mobile_url, big_url, big_path, tags) in _rows(
                source_path, 'zoom_giphy_info',
                'giphyID, url, localPath, mobileUrl, bigPicUrl, bigPicPath, tags'):
            media, present, size = _attach(index, container, account, local_path)
            if not media:
                media, present, size = _attach(index, container, account, big_path)
            data_list.append((
                _text(giphy_id), media, present, size, _text(url), _text(mobile_url),
                _text(big_url), _text(tags), account,
            ))

    data_list.sort(key=lambda row: str(row[0]))
    data_headers = (
        'Giphy ID', ('Animation', 'media'), 'File Present', 'File Bytes', 'Page URL',
        'Mobile URL', 'Full Size URL', 'Tags', 'Account',
    )
    return data_headers, data_list, '\n'.join(sources)
