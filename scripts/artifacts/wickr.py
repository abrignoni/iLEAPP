__artifacts_v2__ = {
    "wickr_messages": {
        "name": "Wickr - Messages (Metadata Only)",
        "description": "NO MESSAGE CONTENT. Wickr stores message text encrypted and it is not recovered "
                       "here. This artifact reports message metadata only: the timestamp, the conversation, "
                       "the sending user, the read and delivery timestamps, the stored type and visible "
                       "values and any attached file",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Read from ZWICKR_MESSAGE in wickrLocal.sqlite, the Core Data store in the Wickr app "
                 "group container. ZBODY is stored as an encrypted blob and is not decoded. The sender is "
                 "the stored ZUSERIDHASH value. Where a conversation has no stored group id or a sender "
                 "has no stored hash, the cell shows Convo or User followed by the record number, which is"
                 " this module's label. If the extraction holds more than one wickrLocal.sqlite, this and "
                 "the other database artifacts list the rows of all of them together: no column names the "
                 "store and the source shown is the last one read.\nMessage Type and Primary Type are the "
                 "stored ZFULLTYPE and ZPRIMARYTYPE integers. Only ZFULLTYPE 6000 is labelled, as File "
                 "Transfer: Josh Hickman, 'Wickr. Alright. We'll Call It A Draw.', "
                 "https://thebinaryhick.blog/2019/08/23/wickr-alright-well-call-it-a-draw/ (2019-08-23), "
                 "reports it on files sent and received (Wickr 5.22, iOS 12.4), and on hickman_ios13, "
                 "hickman_ios14, hickman_ios15 and iphone11_ios17 the messages with a linked file are "
                 "exactly those with that value. No source was found for the other values.\nZISVISIBLE is "
                 "shown as stored. Hickman found 0 on two messages he deleted inside the app and could not"
                 " test whether recalling a message also sets 0. The value does not by itself show that a "
                 "person deleted a message: on iphone11_ios17 the one row of 44 that holds 0 is also the "
                 "only row of type 4007 and the only row with no Cleanup Time. Cleanup Time is "
                 "ZCLEANUPTIME, which Hickman describes as the time the message will expire. It does not "
                 "show that the message was removed.\nTimes are read as Cocoa seconds in UTC. No image "
                 "tested holds a Read Timestamp or Delivery Timestamp value, so the reading of those two "
                 "columns is not checked against data. On hickman_ios15 and iphone11_ios17 13 of 35 and 21"
                 " of 44 message identifiers also appear in the app's logs, and the notification payload "
                 "line for each is logged less than 2 seconds after this timestamp. Read Timestamp, "
                 "Delivery Timestamp and Read Receipt Status are blank where the app version has no such "
                 "column. On iphone11_ios17 both of those times are empty on all 44 rows, so a blank does "
                 "not show that a message was unread or undelivered. Flag columns show Yes for a non-zero "
                 "stored value, No for a stored zero and are blank where the value is null."),
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 44 rows",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 5 rows",
            "hickman_ios14": "iOS 14.3 | 21 rows",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 35 rows",
        },
    },
    "wickr_conversations": {
        "name": "Wickr - Conversations (No Names)",
        "description": "NO CONVERSATION NAMES. Room names and descriptions are not recovered here. This "
                       "artifact reports the group identifier, the kind of conversation, the stored last "
                       "activity and sync timestamps, the users linked to the conversation record and the "
                       "users linked to the secure room record",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Read from ZSECEX_CONVO in wickrLocal.sqlite. Kind is the Core Data entity name read from"
                 " Z_PRIMARYKEY in the same file. Member User ID Hashes lists the users in the join table "
                 "for Secex_Convo and Secex_User. Secex_Secure_Room User Lookup Values lists the users in "
                 "the join table for Secex_Secure_Room and Secex_User. The store names that second table "
                 "with the word MASTERS (Z_6MASTERS on iphone11_ios17); what rights a user listed there "
                 "has in the room is not established. A user with no stored hash gives an empty value, and"
                 " a user key with no user row is shown as the key.\nLast Timestamp, Last Sync Timestamp "
                 "and Message Sync Timestamp are read as Unix seconds. Josh Hickman, 'Wickr. Alright. "
                 "We'll Call It A Draw.', "
                 "https://thebinaryhick.blog/2019/08/23/wickr-alright-well-call-it-a-draw/ (2019-08-23), "
                 "describes ZLASTTIMESTAMP as the time of the last activity in the conversation, whatever "
                 "it was. It can be earlier or later than the last stored message: on iphone11_ios17 it "
                 "runs from 23.5 hours before to 2.3 hours after it. What the two sync times mark is not "
                 "established.\nConversation names are not decoded. On iphone11_ios17 ZVGROUPTAG holds a "
                 "blob on the four Secex_Secure_Room rows. ZDESC, ZORIGDESC and ZORIGNAME were null on "
                 "every row on felix23_ios16, iphone11_ios17 and the hickman_ios13, hickman_ios14 and "
                 "hickman_ios15 images, so no stored description was seen. ZCHATBLOCKED keeps its stored "
                 "name because its meaning is not established: it is 1 on every conversation on "
                 "felix23_ios16, hickman_ios15 and iphone11_ios17, including conversations with stored "
                 "messages. Flag columns show Yes for a non-zero stored value, No for a stored zero and "
                 "are blank where the value is null or the app version has no such column."),
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 6 rows",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 2 rows",
        },
    },
    "wickr_users": {
        "name": "Wickr - Users (Hashes Only)",
        "description": "NO USER NAMES. Wickr stores user names and aliases encrypted and they are "
                       "not recovered here. Users are identified only by the stored hash values. "
                       "This artifact reports those hashes, the network membership flags and the "
                       "last activity timestamp",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from ZSECEX_USER in wickrLocal.sqlite. ZUSERNAME, ZUSERALIAS, ZUSERID and "
                 "ZUSERIMAGE hold encrypted blobs where they are filled and are not decoded; "
                 "ZUSERIDHASH and ZUSERALIASHASH are reported as stored. Josh Hickman, 'Wickr. "
                 "Alright. We'll Call It A Draw.', "
                 "https://thebinaryhick.blog/2019/08/23/wickr-alright-well-call-it-a-draw/ "
                 "(2019-08-23), found different hash values for the same users in the iOS and Android "
                 "stores, so do not use them to match a user between the two. Source is the stored "
                 "ZSOURCE string.\n"
                 "Last Activity Time is read as Unix seconds, and a stored zero is blank. What updates "
                 "it is not established: Hickman saw app activity after the time in the matching "
                 "Android column, says the iOS values represent the same things and advises against "
                 "taking it at face value. Flag columns show Yes for a non-zero stored value, No for a "
                 "stored zero and are blank where the value is null or the app version has no such "
                 "column.",
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 4 rows",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 3 rows",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 3 rows",
        },
    },
    "wickr_files": {
        "name": "Wickr - Files (Metadata Only)",
        "description": "NO FILE NAMES OR CONTENT. Wickr stores file titles encrypted, and the attachment "
                       "files themselves are not decoded here. This artifact reports the file GUID, the "
                       "stored status value and the message each file is linked to",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from ZWICKR_FILE in wickrLocal.sqlite, linked to messages through the Core Data "
                 "join table for the file and message entities. The table name carries entity numbers "
                 "that differ between app versions (Z_11MSG on hickman_ios14, Z_13MSG on "
                 "hickman_ios15), so it is located at run time through Z_PRIMARYKEY. ZTITLE is stored "
                 "as an encrypted blob and is not decoded. ZMIMETYPE was null on every file row on "
                 "hickman_ios13, hickman_ios14, hickman_ios15 and iphone11_ios17. On iphone11_ios17 "
                 "each ZGUID matches the name of a file in the downloads folder of the app group "
                 "container; those files are not decoded here and are not checked in as media. Status "
                 "is the stored ZSTATUS integer.",
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 4 rows",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 4 rows",
        },
    },
    "wickr_account": {
        "name": "Wickr - Account Settings",
        "description": "The Wickr account row, with the security group identifier, the "
                       "notification and lock settings and the stored ZAFENABLE and ZAFSPEED "
                       "values",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Read from ZSECEX_ACCOUNT in wickrLocal.sqlite. The account user name, keys and "
                 "configuration are stored as encrypted blobs and are not decoded; this artifact reports "
                 "columns held in the clear. ZAFENABLE, ZAFSPEED, ZWANTSCBACKUP, ZHIGHE, ZLASTAPID and "
                 "ZIDCPCOUNT keep their stored names because their meaning is not established. On "
                 "iphone11_ios17 the app container also holds tmp/aforensics/random.af0 and random.af1, "
                 "and the app binary carries the class names ForensicsManager, AntiForencisOperation and "
                 "ManualForensicsSweepOperation. Whether ZAFENABLE and ZAFSPEED belong to that feature, "
                 "and what it does to stored data, is not established. Flag columns show Yes for a "
                 "non-zero stored value, No for a stored zero and are blank where the value is null or the"
                 " app version has no such column.\nNetwork Timestamp is the first ZTIMESTAMP value in "
                 "ZWICKR_NETWORK, shown as Unix seconds because that gives a plausible date. No source or "
                 "other recorded time was found to confirm the unit, and what the value marks is not "
                 "established."),
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 1 row",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 1 row",
        },
    },
    "wickr_devices": {
        "name": 'Wickr - Secex_App Records',
        "description": 'Rows selected from ZSECEX_APP with linked ZSECEX_USER values from wickrLocal.sqlite.',
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from ZSECEX_APP in wickrLocal.sqlite, linked to ZSECEX_USER through ZUSER. Kind "
                 "is the Core Data entity name read from Z_PRIMARYKEY in the same file. ZSAPPID, "
                 "ZPUBS and ZPUBSIG are not decoded. Josh Hickman, 'Wickr. Alright. We'll Call It A "
                 "Draw.', https://thebinaryhick.blog/2019/08/23/wickr-alright-well-call-it-a-draw/ "
                 "(2019-08-23), reports that each ZAPPIDHASH value represents one installation of the "
                 "app: one phone that was wiped and had Wickr installed three times gave three values "
                 "for the same user. Do not count these rows as devices or as people.",
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "smartphone",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 49 rows",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 15 rows",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 22 rows",
        },
    },
    "wickr_recent_searches": {
        "name": "Wickr - Recent Searches",
        "description": "Entries held in the Wickr recent search table, with the stored query text "
                       "and its timestamp",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from ZRECENT_SEARCH in wickrLocal.sqlite. ZSEARCHQUERY is held as plain text "
                 "and is reported as stored. The timestamp is read as Cocoa seconds in UTC.",
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 0 rows",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 0 rows",
        },
    },
    "wickr_keychain_account": {
        "name": "Wickr - Account Identity (Keychain)",
        "description": "The Wickr account identity held in the iOS keychain, including the user "
                       "name in the clear, the device identifier and the stored baseURL value. "
                       "Needs a keychain, supplied or carried by the extraction",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the keychain items whose access group holds the Wickr team identifier "
                 "W8RC3R952A. Four accounts are reported: !wickrusername!, userID, !devid! and "
                 "baseURL. The keychain on iphone11_ios17 holds all four; those on felix23_ios16 and "
                 "hickman_ios15 hold all but baseURL. Other items in that access group are not "
                 "reported (activeAccount on all three, wickr on felix23_ios16) and what they hold is "
                 "not established. Nothing here decrypts the message database.\n"
                 "The source shown is the keychain that was read: its path in the extraction, or its "
                 "file name alone when it was supplied with --keychain. Without a keychain this "
                 "artifact is empty. The database stores the user name and alias as encrypted blobs, "
                 "but the account user name also appears in the clear in the app's logs, on the line "
                 "after a NetworkWrapper connection line (1 line on felix23_ios16, 6 on hickman_ios15, "
                 "8 on iphone11_ios17). This module does not report those lines.",
        "paths": ('*/wickrLocal.sqlite*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "key",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod), with the extraction's own keychain | 4 rows",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr), with the extraction's own keychain | 3 rows",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr), with the extraction's own keychain | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod), with the extraction's own keychain | 3 rows",
        },
    },
    "wickr_app_log": {
        "name": "Wickr - App Log Message Events",
        "description": "Notification payload and Download Message lines recorded in the Wickr application logs, with the log timestamp, the message and conversation identifiers, the payload's userId value as decoded from JSON and the logged message type",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Read from the plaintext logs the app writes under its Logs directories. Two kinds of "
                 "line are parsed: notification payloads ('Payload: {\"messageId\"...}') and 'Download "
                 "Message' lines. The Wickr Me logs on felix23_ios16 write the Download Message line "
                 "without a type value, so Message Type is blank there.\nLog Timestamp is the date and time"
                 " at the start of the log line, to the second. The log also writes milliseconds, which "
                 "are not shown. It carries no zone. On felix23_ios16, hickman_ios15 and iphone11_ios17 "
                 "other lines in the same logs print a date with a +0000 offset. Apart from the ConsumeKey"
                 " lines, which print a later time, each matches its own line prefix to within a second "
                 "(26, 110 and 142 lines), so the prefix is UTC there. Check this before relying on it for"
                 " another app version.\nOn iphone11_ios17 the logs name 69 distinct message identifiers. "
                 "21 have a row in ZWICKR_MESSAGE: their payload lines are logged less than 2 seconds "
                 "after the message timestamp and their Download Message lines 1 to 119 seconds after it, "
                 "so a Download Message time is not the message time. The other 48 have no row there and "
                 "include every occurrence of type values 4006 and 9000. On hickman_ios15 22 of 35 have no"
                 " row, and on felix23_ios16 all 4. Why a logged message has no row is not established: a "
                 "log that covers a longer period than the store retains, removal of the rows, or a "
                 "message type the app does not write to the table would each produce this.\nPayload userId"
                 " is the value decoded from the JSON. It matches no ZUSERIDHASH value on hickman_ios15 or"
                 " iphone11_ios17 and does not establish a sender or owner. Rows do not name their log "
                 "file; the source lists every log read."),
        "paths": ('*/Logs/com.wickr*.log', '*/Logs/com.mywickr*.log'),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "iphone11_ios17": "iOS 17 | AWS Wickr (com.wickr.pro.prod) | 120 rows from 9 log files",
            "felix23_ios16": "iOS 16 | Wickr Me (com.mywickr.wickr) | 4 rows from 5 log files",
            "hc_ios17_2": "iOS 17.2.1 | Wickr Me (com.mywickr.wickr) | 0 rows from 1 log file",
            "hickman_ios15": "iOS 15.3.1 | Wickr (com.wickr.pro.prod) | 50 rows from 6 log files",
        },
    },
}

import json
import os
import re

from scripts.ios_keychain import active_keychain_path, find_keychain_secrets
from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc,
                               convert_unix_ts_to_utc, does_column_exist_in_db,
                               does_table_exist_in_db, get_sqlite_db_records, null_absent_columns, logfunc)

PAYLOAD_RE = re.compile(r'^(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}):\d+\s+Payload: (\{"messageId".*\})\s*$')
# Wickr Me logs seen on felix23_ios16 leave out the type and the comma before MsgID.
DOWNLOAD_RE = re.compile(r'^(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}):\d+\s+Download Message (?:with Type: (\d+), )?'
                         r'ConvoID: (?:Optional\("([^"]*)"\)|nil),? MsgID: (\S+)')


def _db_paths(files_found):
    """wickrLocal.sqlite lives in the app group container; Wickr Me and Wickr Pro
    can both be installed, so return every store rather than the first."""
    paths = []
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('wickrLocal.sqlite'):
            paths.append(file_found)
    return paths


def _entity_names(path):
    """Z_PRIMARYKEY maps Z_ENT to the Core Data entity name. The numbering is
    model-version specific and shifts between app versions, so read it per file."""
    names = {}
    if not does_table_exist_in_db(path, 'Z_PRIMARYKEY'):
        return names
    for record in get_sqlite_db_records(path, 'SELECT Z_ENT, Z_NAME FROM Z_PRIMARYKEY'):
        names[record[0]] = record[1]
    return names


def _find_join(path, entities, entity_a, entity_b):
    """Core Data names a many-to-many join table and its columns after the entity
    numbers, so the same relationship is Z_11MSG on one app version and Z_13MSG on
    another. Resolve the table and its two columns by decoding the column names
    through Z_PRIMARYKEY instead of hardcoding either name.

    Returns (table, column_for_entity_a, column_for_entity_b) or None."""
    query = ("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'Z\\_%' "
             "ESCAPE '\\' AND name NOT IN ('Z_PRIMARYKEY','Z_METADATA','Z_MODELCACHE')")
    for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
        table = record[0]
        columns = {}
        for column in get_sqlite_db_records(path, f'PRAGMA table_info("{table}")'):
            match = re.match(r'Z_(\d+)(.+)', column[1])
            if match:
                columns[entities.get(int(match.group(1)))] = column[1]
        if entity_a in columns and entity_b in columns:
            return table, columns[entity_a], columns[entity_b]
    return None


def _cocoa(value):
    if value in (None, '', 0):
        return ''
    return convert_cocoa_core_data_ts_to_utc(value)


def _unix(value):
    if value in (None, '', 0):
        return ''
    return convert_unix_ts_to_utc(value)


def _optional(path, table, column, default='NULL'):
    """Wickr adds columns between app versions; select them only where present."""
    return column if does_column_exist_in_db(path, table, column) else default


def _text(value):
    """Columns absent on older app versions come back as None; report them empty."""
    return '' if value is None else value


def _flag(value):
    """A stored flag as Yes or No. A null, or a column the app version does not
    have, is left blank so it is not read as a stored No."""
    if value is None:
        return ''
    return 'Yes' if value else 'No'


def _message_type(value):
    """ZFULLTYPE is otherwise undocumented, so only the one value with support is
    labelled and the rest ship as the stored integer. See the artifact notes."""
    if value == 6000:
        return '6000 (File Transfer)'
    return value


def _user_hashes(path):
    hashes = {}
    for record in get_sqlite_db_records(path, 'SELECT Z_PK, ZUSERIDHASH FROM ZSECEX_USER'):
        hashes[record[0]] = record[1] or ''
    return hashes


def _joined(path, entities, owner_entity, hashes):
    """Read the join table linking owner_entity to Secex_User into
    {owner pk: [user hash, ...]}."""
    result = {}
    join = _find_join(path, entities, owner_entity, 'Secex_User')
    if not join:
        return result
    table, owner_column, user_column = join
    for record in get_sqlite_db_records(path, f'SELECT {owner_column}, {user_column} FROM {table}'):
        result.setdefault(record[0], []).append(hashes.get(record[1], str(record[1])))
    return result


@artifact_processor
def wickr_messages(context):
    data_list = []
    source_path = ''

    for path in _db_paths(context.get_files_found()):
        if not does_table_exist_in_db(path, 'ZWICKR_MESSAGE'):
            continue
        source_path = path

        files_by_message = {}
        join = _find_join(path, _entity_names(path), 'Wickr_file', 'Wickr_Message')
        if join and does_table_exist_in_db(path, 'ZWICKR_FILE'):
            table, file_column, message_column = join
            guids = {}
            for record in get_sqlite_db_records(path, 'SELECT Z_PK, ZGUID FROM ZWICKR_FILE'):
                guids[record[0]] = record[1] or ''
            query = f'SELECT {file_column}, {message_column} FROM {table}'
            for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
                files_by_message.setdefault(record[1], []).append(guids.get(record[0], ''))

        read_ts = _optional(path, 'ZWICKR_MESSAGE', 'ZREADTIMESTAMP')
        delivery_ts = _optional(path, 'ZWICKR_MESSAGE', 'ZDELIVERYTIMESTAMP')
        receipt_status = _optional(path, 'ZWICKR_MESSAGE', 'ZREADRECEIPTSTATUS')

        query = f'''
        SELECT m.Z_PK, m.ZTIMESTAMP, {read_ts}, {delivery_ts}, c.ZVGROUPID, u.ZUSERIDHASH,
               m.ZFULLTYPE, m.ZPRIMARYTYPE, m.ZISREAD, m.ZISSTARRED, m.ZISLOCKED, m.ZISSYNCED,
               {receipt_status}, m.ZCLEANUPTIME, m.ZMSGID, m.ZCONVO, m.ZUSERSENDER,
               m.ZISVISIBLE
        FROM ZWICKR_MESSAGE m
        LEFT JOIN ZSECEX_CONVO c ON m.ZCONVO = c.Z_PK
        LEFT JOIN ZSECEX_USER u ON m.ZUSERSENDER = u.Z_PK
        ORDER BY m.ZTIMESTAMP
        '''
        for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
            data_list.append((
                _cocoa(record[1]),
                _cocoa(record[2]),
                _cocoa(record[3]),
                record[4] or (f'Convo {record[15]}' if record[15] else ''),
                record[5] or (f'User {record[16]}' if record[16] else ''),
                _message_type(record[6]),
                record[7],
                _flag(record[8]),
                _flag(record[9]),
                _flag(record[10]),
                _flag(record[11]),
                record[17],
                record[12],
                _cocoa(record[13]),
                ', '.join(f for f in files_by_message.get(record[0], []) if f),
                record[14],
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Read Timestamp', 'datetime'),
        ('Delivery Timestamp', 'datetime'),
        'Conversation Group ID',
        'Sender User ID Hash',
        'Message Type',
        'Primary Type (as stored)',
        'Is Read',
        'Is Starred',
        'Is Locked',
        'Is Synced',
        'ZISVISIBLE (as stored)',
        'Read Receipt Status (as stored)',
        ('Cleanup Time', 'datetime'),
        'Attached File GUIDs',
        'Message ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def wickr_conversations(context):
    data_list = []
    source_path = ''

    for path in _db_paths(context.get_files_found()):
        if not does_table_exist_in_db(path, 'ZSECEX_CONVO'):
            continue
        source_path = path
        entities = _entity_names(path)
        hashes = _user_hashes(path)
        members = _joined(path, entities, 'Secex_Convo', hashes)
        masters = _joined(path, entities, 'Secex_Secure_Room', hashes)

        is_external = _optional(path, 'ZSECEX_CONVO', 'ZISEXTERNAL')
        is_pinned = _optional(path, 'ZSECEX_CONVO', 'ZISPINNED')
        pending = _optional(path, 'ZSECEX_CONVO', 'ZPENDINGMESSAGESCOUNT')

        query = f'''
        SELECT Z_PK, Z_ENT, ZVGROUPID, ZLASTTIMESTAMP, ZLASTSYNCTIMESTAMP, ZMSGSYNTIMESTAMP,
               {is_external}, {is_pinned}, ZCHATBLOCKED, ZUNREADMESSAGES, {pending},
               ZENABLENOTIFICATIONS, ZSHOWNOTIFICATIONCONTENT, ZCALLSTATUS
        FROM ZSECEX_CONVO
        ORDER BY ZLASTTIMESTAMP
        '''
        for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
            data_list.append((
                _unix(record[3]),
                _unix(record[4]),
                _unix(record[5]),
                entities.get(record[1], f'Z_ENT {record[1]}'),
                record[2],
                ', '.join(members.get(record[0], [])),
                ', '.join(masters.get(record[0], [])),
                _flag(record[6]),
                _flag(record[7]),
                _text(record[8]),
                _text(record[9]),
                _text(record[10]),
                _flag(record[11]),
                _flag(record[12]),
                _text(record[13]),
            ))

    data_headers = (
        ('Last Timestamp', 'datetime'),
        ('Last Sync Timestamp', 'datetime'),
        ('Message Sync Timestamp', 'datetime'),
        'Kind',
        'Group ID',
        'Member User ID Hashes',
        'Secex_Secure_Room User Lookup Values',
        'Is External',
        'Is Pinned',
        'ZCHATBLOCKED (as stored)',
        'Unread Messages',
        'Pending Messages',
        'Notifications Enabled',
        'Show Notification Content',
        'Call Status (as stored)',
    )
    return data_headers, data_list, source_path


@artifact_processor
def wickr_users(context):
    data_list = []
    source_path = ''

    for path in _db_paths(context.get_files_found()):
        if not does_table_exist_in_db(path, 'ZSECEX_USER'):
            continue
        source_path = path

        domain = _optional(path, 'ZSECEX_USER', 'ZDOMAIN')
        is_guest = _optional(path, 'ZSECEX_USER', 'ZISGUEST')
        capabilities = _optional(path, 'ZSECEX_USER', 'ZCAPABILITIES')

        query = f'''
        SELECT ZLASTACTIVITYTIME, ZUSERIDHASH, ZUSERALIASHASH, ZSOURCE, {domain}, ZISACTIVE,
               ZINNETWORK, ZISBLOCKED, {is_guest}, ZIS_BOT, ZISHIDDEN, ZISSTARRED, ZISSUSPENDED,
               ZHASNODEVICES, {capabilities}, Z_PK
        FROM ZSECEX_USER
        ORDER BY ZLASTACTIVITYTIME
        '''
        for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
            data_list.append((
                _unix(record[0]),
                _text(record[1]),
                _text(record[2]),
                _text(record[3]),
                _text(record[4]),
                _flag(record[5]),
                _flag(record[6]),
                _flag(record[7]),
                _flag(record[8]),
                _flag(record[9]),
                _flag(record[10]),
                _flag(record[11]),
                _flag(record[12]),
                _flag(record[13]),
                _text(record[14]),
                record[15],
            ))

    data_headers = (
        ('Last Activity Time', 'datetime'),
        'User ID Hash',
        'User Alias Hash',
        'Source',
        'Domain',
        'Is Active',
        'In Network',
        'Is Blocked',
        'Is Guest',
        'Is Bot',
        'Is Hidden',
        'Is Starred',
        'Is Suspended',
        'Has No Devices',
        'Capabilities (as stored)',
        'Record ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def wickr_files(context):
    data_list = []
    source_path = ''

    for path in _db_paths(context.get_files_found()):
        if not does_table_exist_in_db(path, 'ZWICKR_FILE'):
            continue
        source_path = path

        messages = {}
        join = _find_join(path, _entity_names(path), 'Wickr_file', 'Wickr_Message')
        if join and does_table_exist_in_db(path, 'ZWICKR_MESSAGE'):
            table, file_column, message_column = join
            query = f'''
            SELECT j.{file_column}, m.ZMSGID, m.ZTIMESTAMP, c.ZVGROUPID
            FROM {table} j
            LEFT JOIN ZWICKR_MESSAGE m ON j.{message_column} = m.Z_PK
            LEFT JOIN ZSECEX_CONVO c ON m.ZCONVO = c.Z_PK
            '''
            for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
                messages[record[0]] = (record[1], record[2], record[3])

        for record in get_sqlite_db_records(path, 'SELECT Z_PK, ZGUID, ZSTATUS FROM ZWICKR_FILE'):
            message = messages.get(record[0], ('', None, ''))
            data_list.append((
                _cocoa(message[1]),
                record[1],
                record[2],
                message[2] or '',
                message[0] or '',
            ))

    data_headers = (
        ('Message Timestamp', 'datetime'),
        'File GUID',
        'Status (as stored)',
        'Conversation Group ID',
        'Message ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def wickr_account(context):
    data_list = []
    source_path = ''

    for path in _db_paths(context.get_files_found()):
        if not does_table_exist_in_db(path, 'ZSECEX_ACCOUNT'):
            continue
        source_path = path

        network_timestamp = 'NULL'
        if does_table_exist_in_db(path, 'ZWICKR_NETWORK'):
            for record in get_sqlite_db_records(path, 'SELECT ZTIMESTAMP FROM ZWICKR_NETWORK'):
                network_timestamp = record[0]
                break

        censorship = _optional(path, 'ZSECEX_ACCOUNT', 'ZENABLECENSORSHIP')
        anonymous = _optional(path, 'ZSECEX_ACCOUNT', 'ZANONYMOUSNOTIFICATION')

        query = f'''
        SELECT ZSECURITYGROUPID, ZAFENABLE, ZAFSPEED, ZTOUCHID, ZENABLENOTIFICATIONS,
               ZSHOWNOTIFICATIONCONTENT, {anonymous}, ZISFRIENDFINDERENABLED,
               ZAUTOUNLOCKMESSAGES, ZWASRECOVERED, ZISNEWUSER, ZNEEDSBACKUP, ZWANTSCBACKUP,
               {censorship}, ZLASTMSGSEQUENCE, ZHIGHE, ZLASTAPID, ZIDCPCOUNT
        FROM ZSECEX_ACCOUNT
        '''
        for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
            data_list.append((
                _unix(network_timestamp) if network_timestamp != 'NULL' else '',
                record[0],
                record[1],
                record[2],
                _flag(record[3]),
                _flag(record[4]),
                _flag(record[5]),
                _flag(record[6]),
                _flag(record[7]),
                _flag(record[8]),
                _flag(record[9]),
                _flag(record[10]),
                _flag(record[11]),
                _flag(record[12]),
                _flag(record[13]),
                record[14],
                record[15],
                record[16],
                record[17],
            ))

    data_headers = (
        ('Network Timestamp', 'datetime'),
        'Security Group ID',
        'ZAFENABLE (as stored)',
        'ZAFSPEED (as stored)',
        'Touch ID',
        'Notifications Enabled',
        'Show Notification Content',
        'Anonymous Notification',
        'Friend Finder Enabled',
        'Auto Unlock Messages',
        'Was Recovered',
        'Is New User',
        'Needs Backup',
        'ZWANTSCBACKUP',
        'Censorship Enabled',
        'Last Message Sequence',
        'ZHIGHE (as stored)',
        'ZLASTAPID (as stored)',
        'ZIDCPCOUNT (as stored)',
    )
    return data_headers, data_list, source_path


@artifact_processor
def wickr_devices(context):
    data_list = []
    source_path = ''

    for path in _db_paths(context.get_files_found()):
        if not does_table_exist_in_db(path, 'ZSECEX_APP'):
            continue
        source_path = path
        entities = _entity_names(path)

        query = '''
        SELECT a.Z_PK, a.Z_ENT, a.ZAPPIDHASH, u.ZUSERIDHASH, u.ZUSERALIASHASH, u.ZSOURCE, a.ZUSER
        FROM ZSECEX_APP a
        LEFT JOIN ZSECEX_USER u ON a.ZUSER = u.Z_PK
        ORDER BY a.Z_PK
        '''
        for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
            data_list.append((
                _text(record[2]),
                record[3] or (f'User {record[6]}' if record[6] else ''),
                _text(record[4]),
                _text(record[5]),
                entities.get(record[1], f'Z_ENT {record[1]}'),
                record[0],
            ))

    data_headers = (
        'App ID Hash',
        'User ID Hash',
        'User Alias Hash',
        'Source',
        'Kind',
        'Record ID',
    )
    return data_headers, data_list, source_path


@artifact_processor
def wickr_recent_searches(context):
    data_list = []
    source_path = ''

    for path in _db_paths(context.get_files_found()):
        if not does_table_exist_in_db(path, 'ZRECENT_SEARCH'):
            continue
        source_path = path
        query = 'SELECT ZTIMESTAMP, ZSEARCHQUERY FROM ZRECENT_SEARCH ORDER BY ZTIMESTAMP'
        for record in get_sqlite_db_records(path, null_absent_columns(path, query)):
            data_list.append((
                _cocoa(record[0]),
                _text(record[1]),
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Search Query',
    )
    return data_headers, data_list, source_path


# The keychain accounts Wickr uses, and what each one holds. The access group is
# the team identifier, which is what keeps this from matching another app.
WICKR_ACCESS_GROUP = 'W8RC3R952A'
WICKR_KEYCHAIN_ACCOUNTS = (
    ('!wickrusername!', 'User Name'),
    ('userID', 'User ID'),
    ('!devid!', 'Device Identifier'),
    ('baseURL', 'Server'),
)


def _printable(raw):
    """Wickr's keychain values are UTF-8 strings, except devid which is a binary
    prefix followed by a UUID. Report text as text and anything else as hex."""
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError:
        tail = raw[32:]
        try:
            return f'{raw[:32].hex()} + {tail.decode("ascii")}'
        except UnicodeDecodeError:
            return raw.hex()
    return text if text.isprintable() else raw.hex()


@artifact_processor
def wickr_keychain_account(context):
    data_list = []

    keychain_path = active_keychain_path()
    if not keychain_path:
        if _db_paths(context.get_files_found()):
            logfunc('Wickr: no keychain is available, so the account identity stays hidden. '
                    'The database holds only hashes. Supply a keychain with --keychain or the '
                    'keychain field in the GUI.')
        return _KEYCHAIN_HEADERS, data_list, ''

    for account, label in WICKR_KEYCHAIN_ACCOUNTS:
        for secret in find_keychain_secrets(keychain_path, WICKR_ACCESS_GROUP, account):
            data_list.append((label, account, _printable(secret), len(secret)))

    # A supplied keychain is named by its file name: the folder is the examiner's.
    source_path = os.path.basename(keychain_path) if context.get_keychain_path() else keychain_path
    return _KEYCHAIN_HEADERS, data_list, source_path


_KEYCHAIN_HEADERS = (
    'Item',
    'Keychain Account',
    'Value',
    'Length',
)


@artifact_processor
def wickr_app_log(context):
    data_list = []
    source_paths = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.log'):
            continue
        try:
            with open(file_found, 'r', encoding='utf-8', errors='replace') as handle:
                lines = handle.readlines()
        except OSError as error:
            logfunc(f'Error reading Wickr log {file_found}: {error}')
            continue
        source_paths.append(file_found)

        for line in lines:
            match = PAYLOAD_RE.match(line.rstrip('\n'))
            if match:
                try:
                    payload = json.loads(match.group(2))
                except ValueError:
                    continue
                data_list.append((
                    match.group(1),
                    'Notification Payload',
                    payload.get('messageId', ''),
                    payload.get('convoId', ''),
                    payload.get('userId', ''),
                    payload.get('messageType', ''),
                ))
                continue
            match = DOWNLOAD_RE.match(line.rstrip('\n'))
            if match:
                data_list.append((
                    match.group(1),
                    'Download Message',
                    match.group(4),
                    match.group(3) or '',
                    '',
                    match.group(2) or '',
                ))

    data_list.sort(key=lambda row: row[0])

    data_headers = (
        'Log Timestamp',
        'Event',
        'Message ID',
        'Conversation Group ID',
        'Payload userId (as decoded)',
        'Message Type (as stored)',
    )
    return data_headers, data_list, '\n'.join(source_paths)
