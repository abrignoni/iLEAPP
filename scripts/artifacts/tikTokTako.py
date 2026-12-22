__artifacts_v2__ = {
    "get_tiktok_tako_messages": {
        "name": "TikTok - Tako Messages",
        "description": "Messages with TikTok's Tako AI assistant kept in the app's tako folder, with the text, the "
                       "sender fields and the conversation title",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per row of the message table in Documents/tako/<account folder>/db inside the "
                 "TikTok app container. TikTok's own Tako account calls it its AI assistant "
                 "(https://www.tiktok.com/@tiktoktako). The store was present on five "
                 "tested images and its message table was empty on all of them, so the columns are "
                 "named from the table's own column names and no stored message has been seen. Server "
                 "Time and Client Time are serverTime and clientTime as stored; their unit is not "
                 "established. Sender, Conversation ID, Message ID and Reply To Message ID are sender, "
                 "conversationID, msgID and replyMsgID as stored. Is From Me, Message Type, Like Status "
                 "and Is Hidden are shown as stored and their values are not interpreted. Message is "
                 "msgContent as stored. Conversation Title is the title in conversation_new for the same "
                 "conversation ID (and subConvId, where the message has one). No title has been seen: it "
                 "is empty on the one conversation_new row of each of the two images that have the "
                 "table, and the stores on otto_ios17, dexter_ios18 and iphone12_ios18 have no such "
                 "table. A column the store lacks is blank (isHidden on otto_ios17). Account Folder is "
                 "the name of the folder that holds the store; on the two images with a tako_user_info "
                 "row it equals that row's userId. Only stores in a container owned by TikTok "
                 "(com.zhiliaoapp.musically) are read. The owner is taken from the container's metadata "
                 "plist, or from the container folder name when that is a bundle ID, as in a backup. Any "
                 "other store is skipped and logged.",
        "paths": ("*/mobile/Containers/Data/Application/*/Documents/tako/*/db*",
                  "*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "message-circle",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | 0 rows (message table empty)",
            "dexter_ios18": "iOS 18.3.2 | 0 rows (message table empty)",
            "iphone12_ios18": "iOS 18.7 | 0 rows (message table empty)",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows (message table empty)",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows (message table empty)",
        },
    },
}

import sqlite3
from os.path import basename, dirname

from scripts.artifacts.tikTok import _container_owners, _tiktok_owned
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, logfunc,
                               null_absent_columns, open_sqlite_db_readonly)

_QUERY = '''
    SELECT serverTime, clientTime, isFromMe, sender, msgContent, msgType, likeStatus, isHidden,
           conversationID, subConvId, msgID, replyMsgID
    FROM message ORDER BY serverTime
'''


def _titles(db, path):
    """{(conversation id, sub-conversation id): title}; older stores have no conversation_new table."""
    if not does_table_exist_in_db(path, 'conversation_new'):
        return {}
    return {(row[0], row[1] or ''): row[2] or '' for row in db.execute(
        null_absent_columns(path, 'SELECT conversationID, subConvID, title FROM conversation_new'))}


@artifact_processor
def get_tiktok_tako_messages(context):
    files_found = context.get_files_found()
    stores = sorted(str(found) for found in files_found
                    if basename(str(found)) == 'db' and basename(dirname(dirname(str(found)))) == 'tako')
    data_list = []
    sources = []
    for path in _tiktok_owned(stores, _container_owners(files_found)):
        relative = context.get_relative_path(path)
        db = open_sqlite_db_readonly(path)
        if db is None:
            logfunc(f'TikTok Tako: could not open {relative}')
            continue
        sources.append(path)
        try:
            titles = _titles(db, path)
            for row in db.execute(null_absent_columns(path, _QUERY)):
                data_list.append((
                    row[0], row[1], row[2], row[3], row[4],
                    titles.get((row[8], row[9] or ''), ''), *row[5:9], row[10], row[11], basename(dirname(path))))
        except sqlite3.Error as ex:
            logfunc(f'TikTok Tako: {relative} could not be read: {ex}')
        finally:
            db.close()

    data_headers = (
        'Server Time (as stored)', 'Client Time (as stored)', 'Is From Me (as stored)',
        'Sender', 'Message', 'Conversation Title', 'Message Type (as stored)', 'Like Status (as stored)',
        'Is Hidden (as stored)', 'Conversation ID', 'Message ID', 'Reply To Message ID', 'Account Folder')
    return data_headers, data_list, '\n'.join(sources)
