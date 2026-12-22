""" See descriptions below """

__artifacts_v2__ = {
    'viber_settings': {
        'name': 'Viber - Settings',
        'description': "Reports 20 selected keys of the Data table of Settings.data, when present. The table "
                       "holds several hundred other keys, which are not reported.",
        'author': 'Evangelos Dragonas (@theAtropos4n6), @AlexisBrignoni, Codex',
        'creation_date': '2022-03-09',
        'last_update_date': '2026-12-21',
        'requirements': '',
        'category': 'Messaging',
        'notes': "The _autoBackupLastRunTime value is converted from Unix time to UTC unless it is "
                 "negative, in which case it is shown as stored under the key name. The negative value "
                 "on hc_ios18_7, hickman_ios13, hickman_ios14, hickman_ios15 and iphone11_ios17 is "
                 "-62135769600, the distantPast constant of Apple's NSDate counted in Unix seconds; "
                 "what the app means by it is not established. _lastBackupStartDate is reported as "
                 "stored without an asserted epoch. _attemptsToDownloadBackupForRestore and "
                 "_backupAttemptsCount are reported as hexadecimal for bytes and unchanged otherwise "
                 "because their byte order is not established; only the second was present, on "
                 "otto_ios17. Birth Date is the UTC day of the _birthdate value, read as Unix seconds; "
                 "no known birth date was available to check it. On the six images in sample_data that "
                 "value fell between 04:00 and 07:00 UTC, not at midnight. If the app stores local "
                 "midnight, an account set up east of UTC would show one day early; no image in "
                 "sample_data tests this. _wasabiLastKnownUserLocation is a two-letter code, equal to "
                 "the Country Code row on the five images that hold it; it is not a position. "
                 "_myPhotoLocalID held text, not picture bytes, on the three images that have it, and "
                 "what it identifies is not established. The store can also hold an _activationDate "
                 "value, which is not reported: on the four images that have it, read as Unix seconds "
                 "it is 167 to 1,419 days before Registration Date. What either date marks is not "
                 "established, so Registration Date should not be read as the first use of the "
                 "account. The Settings.data.backup copy beside the store is not read; on otto_ios17 "
                 "it holds a different application version. Settings.data is read together with its "
                 "-wal write-ahead log when the extraction holds one, so settings come from the "
                 "database as last committed. On hc_ios18_7, iphone11_ios17, otto_ios17, hickman_ios13 "
                 "and hickman_ios14 the rows this artifact reports were the same with and without the "
                 "log.",
        'paths': ('*/com.viber/settings/Settings.data*',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'settings',
        'sample_data': {
            'hc_ios18_7': 'iOS 18.7.8 | group.viber.share.container | 14 rows',
            'iphone11_ios17': 'iOS 17.3 | group.viber.share.container | 16 rows',
            'otto_ios17': 'iOS 17.5.1 | group.viber.share.container | 17 rows',
            'hickman_ios13': 'iOS 13.3.1 | group.viber.share.container | 14 rows',
            'hickman_ios14': 'iOS 14.3 | group.viber.share.container | 15 rows',
            'hickman_ios15': 'iOS 15.3.1 | group.viber.share.container | 16 rows',
        }
    },
    'viber_contacts': {
        'name': 'Viber - Contacts',
        'description': "Parses contacts db, extracts and reports on user's contacts. "
                       "Be advised that a contact may not participate in a chat "
                       "(therefore a contact is not a chat 'member') and vice versa. "
                       "A chat 'member' may have no row in the contact tables.",
        'author': 'Evangelos Dragonas (@theAtropos4n6)',
        'creation_date': '2022-03-09',
        'last_update_date': '2026-12-21',
        'requirements': '',
        'category': 'Messaging',
        'notes': "Rows come from the ZABCONTACT and ZABCONTACTNUMBER tables of Contacts.data, as "
                 "stored.",
        'paths': ('**/com.viber/database/Contacts.data*',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'users',
        'sample_data': {
            'hc_ios18_7': 'iOS 18.7.8 | group.viber.share.container | 2 rows',
            'iphone11_ios17': 'iOS 17.3 | group.viber.share.container | 12 rows',
            'otto_ios17': 'iOS 17.5.1 | group.viber.share.container | 1016 rows',
            'hickman_ios13': 'iOS 13.3.1 | group.viber.share.container | 3 rows',
            'hickman_ios14': 'iOS 14.3 | group.viber.share.container | 5 rows',
            'hickman_ios15': 'iOS 15.3.1 | group.viber.share.container | 10 rows',
        }
    },
    'viber_call_remnants': {
        'name': 'Viber - Call Remnants',
        'description': "Parses contacts db and reports ZRECENT call rows whose ZCALLLOGMESSAGE "
                       "and ZRECENTSLINE are both NULL; why those values are NULL is not "
                       "established. No registered corpus in sample_data produced a row.",
        'author': 'Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude',
        'creation_date': '2022-03-09',
        'last_update_date': '2026-12-21',
        'requirements': '',
        'category': 'Messaging',
        'notes': "Timestamp is ZRECENT.ZDATE, a Core Data time. Call Type is ZCALLTYPE through the "
                 "CASE mapping of this module, which cites no source for its labels; a value it does "
                 "not map, NULL included, is reported as stored. Caller of a row whose Call Type "
                 "contains Outgoing (a label of that mapping) is the _myUserName and _myPhoneNumber "
                 "values of the Settings.data store beside the database, joined with a comma, and "
                 "blank when that store holds neither. Those values are the account settings at "
                 "extraction, not necessarily at the time of the call. On another row Caller is "
                 "ZRECENTSLINE as stored, which the query selects as NULL. Duration is ZDURATION as "
                 "stored; no source gives its unit. Checked on synthetic databases only, since no "
                 "registered corpus produced a row.",
        'paths': ('**/com.viber/database/Contacts.data*',
                  '**/com.viber/settings/Settings.data*'),
        'output_types': "standard",
        'artifact_icon': 'phone-call',
        'sample_data': {
            'hc_ios18_7': 'iOS 18.7.8 | group.viber.share.container | 0 rows',
            'iphone11_ios17': 'iOS 17.3 | group.viber.share.container | 0 rows',
            'otto_ios17': 'iOS 17.5.1 | group.viber.share.container | 0 rows',
            'hickman_ios13': 'iOS 13.3.1 | group.viber.share.container | 0 rows',
            'hickman_ios14': 'iOS 14.3 | group.viber.share.container | 0 rows',
            'hickman_ios15': 'iOS 15.3.1 | group.viber.share.container | 0 rows',
        }
    },
    'viber_chats': {
        'name': 'Viber - Chats',
        'description': "One row per ZVIBERMESSAGE row of Contacts.data, call log and system event rows "
                       "included, with the row's sender or called party and the linked members of "
                       "its chat. A chat with no message gives no row.",
        'author': 'Evangelos Dragonas (@theAtropos4n6), @AlexisBrignoni, Claude',
        'creation_date': '2022-03-09',
        'last_update_date': '2026-12-22',
        'requirements': '',
        'category': 'Messaging',
        'notes': "Timestamp and Message Date are both ZVIBERMESSAGE.ZDATE and Message State Date is "
                 "ZSTATEDATE; the app's exact semantics are not vendor-documented. State is derived "
                 "by this module: ZSTATE send or delivered is shown as Outgoing and received as "
                 "Incoming; other values are shown as stored. The three Sender or Called Party "
                 "columns hold the sender of a message. On an Outgoing row that is not a call log "
                 "row they are filled from the _myUserName and _myPhoneNumber values of the "
                 "Settings.data store beside the database (this module reads no short name from that "
                 "store). Those are the account settings at extraction, not necessarily at the time "
                 "of the message. On an Outgoing call log row (System Type Description "
                 "systemCallLog) they hold the member stored on the row, and are blank when the row "
                 "stores no member (no such row in sample_data). On each of the 10 such rows (2 each "
                 "on hickman_ios13, hickman_ios14 and hickman_ios15, 4 on iphone11_ios17) that "
                 "member was not the local account. It was the chat's interlocutor, with the phone "
                 "number of the ZRECENTSLINE row of the call, so it is read here as the called "
                 "party. All were in chats with one interlocutor, so a group call is untested. On a "
                 "system event row that is not Outgoing they show the member the store ties to the "
                 "event, such as the one who left the chat, who may have sent nothing. An Outgoing "
                 "system event row that is not a call log row shows the local account, as above. "
                 "Senders, Interlocutor and Local User holds the distinct names of the members "
                 "recorded as the sender of a row in the chat, system event rows included, or the "
                 "chat's interlocutor for a row with no sender, followed by the local account name; "
                 "the Phone(s) column does the same with phone numbers. It is not the member list of "
                 "the chat. Linked Chat Members is: it lists the members the store's link table ties "
                 "to the chat, by name or else phone number, with a repeated name kept. A linked "
                 "member with neither a name nor a phone number is not listed, so the cell can be "
                 "blank for a chat that has one (8 rows on iphone11_ios17, 3 on otto_ios17). The two "
                 "differ: in the largest chat of otto_ios17, 89 of 122 linked members are the sender "
                 "of no row, and 186 of the 219 members recorded as senders are not linked; most of "
                 "those senders have only system event rows. Conversation is a label made by this "
                 "module: the Chat Name or, for a chat with none, the Linked Chat Members or, with "
                 "none listed, the ZMEMBERID of the chat's interlocutor, or else the word Chat and "
                 "the ZCONVERSATION key. In sample_data 9 of the 10 chats with messages have no "
                 "Chat Name: 7 show the linked members and 2 the ZMEMBERID, which is the word Viber "
                 "in both. When two chats with messages would get the same label the key is added to each; that "
                 "did not happen in sample_data. LAVA's conversation view lists and groups the chats "
                 "by it, and a row with no ZCONVERSATION value, of which sample_data has none, has it "
                 "blank. Attachment is the file found in a "
                 "Documents/Attachments folder whose name equals Attachment Name, and is blank when "
                 "none was found there (6 of 10 on iphone11_ios17, 320 of 559 on otto_ios17, 1 of 3 "
                 "on hickman_ios15). A name with no extension is not searched for (5, 4 and 1 of "
                 "those rows). The folder is not limited to Viber's container. Attachment Preview is "
                 "the file of that name in the AttachmentsPreview folder or, for a video with none, "
                 "the file there whose name is the video's with the extension .jpg. That second "
                 "lookup matched one row, on otto_ios17; the other 3 video rows there have no "
                 "preview. That Viber names a video's preview this way is not sourced and rests on "
                 "that one file. It is a preview and not the original file, and on 78 rows of "
                 "otto_ios17 and 1 of iphone11_ios17 it is the only file found for the attachment. "
                 "LAVA's conversation view shows it by default in the message, below the "
                 "Attachment, under the label Attachment Preview; the examiner can turn it off. "
                 "Call Type is ZCALLTYPE through a mapping of this module, which "
                 "cites no source for its labels; an unmapped value is shown as stored. Latitude and "
                 "Longitude are those of ZVIBERLOCATION, or of the Map entry in the message metadata "
                 "when there is one, as on hickman_ios14. They and Location Address describe a "
                 "location carried by the message; nothing here shows it is where the device was. "
                 "Message Time Bomb Timestamp is ZTIMEBOMBTIMESTAMP, a Core Data time. On the 5 rows "
                 "of otto_ios17 that hold one it is 365 days after the message whatever the stored "
                 "duration, so it should not be read as the time the message expires. Message "
                 "Metadata Fragments holds only the ZMETADATA keys this module selects. Others are "
                 "not reported, among them edit (10 messages on otto_ios17), locationInfo and "
                 "1on1reactions.",
        'paths': (
            '**/com.viber/database/Contacts.data*',
            '**/com.viber/settings/Settings.data*',
            '**/Containers/Data/Application/*/Documents/Attachments/*.*',
            '**/com.viber/AttachmentsPreview/*.*',
            '**/com.viber/ViberIcons/*.*'),
        'output_types': "all",
        'artifact_icon': 'message',
        'sample_data': {
            'hc_ios18_7': 'iOS 18.7.8 | group.viber.share.container | 0 rows',
            'iphone11_ios17': 'iOS 17.3 | Rakuten Viber Messenger 23.1.3, group.viber.share.container | 66 rows',
            'otto_ios17': 'iOS 17.5.1 | Rakuten Viber Messenger 23.3.1, group.viber.share.container | 3393 rows',
            'hickman_ios13': 'iOS 13.3.1 | Viber Messenger: Chats & Calls 12.6.0, group.viber.share.container | 10 rows',
            'hickman_ios14': 'iOS 14.3 | Viber Messenger: Chats & Calls 14.6.1, group.viber.share.container | 16 rows',
            'hickman_ios15': 'iOS 15.3.1 | group.viber.share.container | 25 rows',
        },
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Conversation',
                'conversationLabelColumn': 'Conversation',
                'textColumn': 'Message Content',
                'directionColumn': 'State',
                'directionSentValue': 'Outgoing',
                'timeColumn': 'Timestamp',
                'senderColumn': 'Sender or Called Party (Display Full Name)',
                'sentMessageStaticLabel': 'Local User',
                'mediaColumn': 'Attachment',
                'extraColumns': ['Attachment Preview']
            }
        },
    },
    'viber_unlinked_media': {
        'name': 'Viber - Media With No Message',
        'description': "Files in Viber's Attachments and AttachmentsPreview folders whose name is not the "
                       "attachment name of any message row of Contacts.data. Viber - Chats shows them on no "
                       "row as an attachment or preview.",
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-12-22',
        'last_update_date': '2026-12-22',
        'requirements': '',
        'category': 'Messaging',
        'notes': "A file is reported when its name is not the ZATTACHMENT.ZNAME of any ZVIBERMESSAGE row; a "
                 "preview of a video is also taken as named when it has the video's name with the "
                 "extension .jpg and no preview has the video's full name, as in Viber - Chats. Why "
                 "no message names it is not established: a deleted message is one possibility, and nothing "
                 "here shows that a message existed, who sent the file or when. Folder is the app's folder "
                 "the file is in. On the 247 names in sample_data found in both folders the two files "
                 "never had the same bytes; what the app writes to each is not established. Attachment "
                 "Record is Linked to no message when ZATTACHMENT has a row matched that way that no "
                 "message points to, and No attachment record when it has no such row. A name inside the "
                 "quoted part of a message is not compared. Only the Attachments folder of the "
                 "com.viber container is read, identified by "
                 "MCMMetadataIdentifier in the container's metadata plist or, in an iTunes backup, by the "
                 "folder name. An Attachments folder whose container cannot be identified is not read. "
                 "Nothing is reported when the messages or attachments of Contacts.data cannot be read. "
                 "Files whose name starts with ._ are skipped: hickman_ios13 and "
                 "hickman_ios14 hold them beside the media, and there they start with the AppleDouble "
                 "magic number (00 05 16 07), so they are not "
                 "media. No image in sample_data produced a row; "
                 "the reporting path ran only in the module's unit tests, on made-up files.",
        'paths': (
            '**/com.viber/database/Contacts.data*',
            '**/Containers/Data/Application/*/Documents/Attachments/*',
            '**/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
            '**/com.viber/AttachmentsPreview/*'),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'photo',
        'sample_data': {
            'hc_ios18_7': 'iOS 18.7.8 | group.viber.share.container | 0 rows',
            'iphone11_ios17': 'iOS 17.3 | Rakuten Viber Messenger 23.1.3, group.viber.share.container | 0 rows',
            'otto_ios17': 'iOS 17.5.1 | Rakuten Viber Messenger 23.3.1, group.viber.share.container | 0 rows',
            'hickman_ios13': 'iOS 13.3.1 | Viber Messenger: Chats & Calls 12.6.0, group.viber.share.container | 0 rows',
            'hickman_ios14': 'iOS 14.3 | Viber Messenger: Chats & Calls 14.6.1, group.viber.share.container | 0 rows',
            'hickman_ios15': 'iOS 15.3.1 | group.viber.share.container | 0 rows',
        }
    }

}

import json
import os
import plistlib
from collections import Counter
from pathlib import Path
from xml.parsers.expat import ExpatError
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, convert_cocoa_core_data_ts_to_utc, get_birthdate_from_unix_ts, \
    check_in_media, logfunc


def _join(*values):
    """ The non-empty values, comma separated """
    return ', '.join(str(value) for value in values if value)


def _local_user(context, contacts_db):
    """ (_myUserName, _myPhoneNumber) from the Settings.data store of the com.viber folder that
    holds contacts_db, or blanks when that store is missing """
    if not contacts_db:
        return '', ''
    wanted = Path(contacts_db).parent.parent / 'settings' / 'Settings.data'
    settings_db = next((str(f) for f in context.get_files_found() if Path(f) == wanted), None)
    if not settings_db:
        return '', ''
    settings = dict(get_sqlite_db_records(settings_db, '''
        SELECT Data.key, value
        FROM Data
        WHERE Data.key IN ('_myUserName', '_myPhoneNumber')'''))
    return settings.get('_myUserName') or '', settings.get('_myPhoneNumber') or ''


def _linked_members(data_source):
    """ {conversation key: names of the members its link table lists}. Core Data numbers the link
    table and its columns after the entities, so they are looked up and not written in here """
    members = {}
    for (table,) in get_sqlite_db_records(data_source, '''
            SELECT name FROM sqlite_master
            WHERE type = 'table' AND name GLOB 'Z_[0-9]*PHONENUMINDEXES' '''):
        columns = [row[1] for row in get_sqlite_db_records(data_source, f'PRAGMA table_info({table})')]
        chat = next((c for c in columns if c.endswith('CONVERSATIONS')), None)
        member = next((c for c in columns if c.endswith('PHONENUMINDEXES')), None)
        if not chat or not member:
            continue
        for key, name in get_sqlite_db_records(data_source, f'''
                SELECT LINK.{chat}, coalesce(ZMEMBER.ZDISPLAYFULLNAME, ZPHONENUMBER.ZPHONE)
                FROM {table} AS LINK
                LEFT JOIN ZMEMBER ON ZMEMBER.Z_PK = LINK.{member}
                LEFT JOIN ZPHONENUMBER ON ZPHONENUMBER.ZMEMBER = LINK.{member}
                ORDER BY 1, 2'''):
            members.setdefault(key, []).append(name)
    return {key: _join(*names) for key, names in members.items()}


def _chat_labels(data_source, linked_members):
    """ {conversation key: the name the chat is listed by}, different for every chat with a message.
    Most chats have no name of their own """
    labels = {key: name or linked_members.get(key) or member_id or f'Chat {key}'
              for key, name, member_id in get_sqlite_db_records(data_source, '''
        SELECT ZCONVERSATION.Z_PK, ZCONVERSATION.ZNAME, ZMEMBER.ZMEMBERID
        FROM ZCONVERSATION
        LEFT JOIN ZMEMBER ON ZMEMBER.Z_PK = ZCONVERSATION.ZINTERLOCUTOR
        WHERE ZCONVERSATION.Z_PK IN (SELECT ZCONVERSATION FROM ZVIBERMESSAGE)''')}
    used = Counter(labels.values())
    return {key: f'{label} (chat {key})' if used[label] > 1 else label for key, label in labels.items()}


@artifact_processor
def viber_settings(context):
    """ See artifact description """
    data_source = context.get_source_file_path('Settings.data')
    data_list = []

    query = '''
    SELECT Data.key,value
    FROM Data
    WHERE Data.key IN
        (
        '_myUserName',
        '_currentEmail',
        '_myPhoneNumber',
        '_myCanonizedPhoneNumber',
        '_myFormattedPhoneNumber',
        '_myCountryPhoneCode',
        '_myCountryCode',
        '_myLanguageCode',
        '_wasabiLastKnownUserLocation',
        '_uid',
        '_appVersion',
        '_savedDeviceId',
        '_attemptsToDownloadBackupForRestore',
        '_backupAttemptsCount',
        '_hiddenChatsPINData',
        '_myPhotoLocalID',
        '_registrationDate',
        '_autoBackupLastRunTime',
        '_lastBackupStartDate',
        '_birthdate')
    ORDER BY value, Data.rowid
    '''

    data_headers = ('Setting', 'Value')

    db_records = get_sqlite_db_records(data_source, query)

    for record in db_records:
        setting = ''
        value = record[1]
        if record[0] == '_appVersion':
            setting = 'Application Version'
        elif record[0] == '_lastBackupStartDate':
            setting = '_lastBackupStartDate (as stored)'
        elif record[0] == '_myUserName':
            setting = 'User Name'
        elif record[0] == '_currentEmail':
            setting = 'Current Email'
        elif record[0] == '_birthdate':
            setting = 'Birth Date (UTC day)'
            value = get_birthdate_from_unix_ts(record[1])
        elif record[0] == '_registrationDate':
            setting = 'Registration Date - UTC'
            value = convert_unix_ts_to_utc(record[1])
        elif record[0] == '_uid':
            setting = 'User ID'
        elif record[0] == '_myPhoneNumber':
            setting = 'Phone Number'
        elif record[0] == '_myCanonizedPhoneNumber':
            setting = 'Canonized Phone Number'
        elif record[0] == '_myFormattedPhoneNumber':
            setting = 'Formatted Phone Number'
        elif record[0] == '_myCountryPhoneCode':
            setting = 'Country Phone Code'
        elif record[0] == '_myCountryCode':
            setting = 'Country Code'
        elif record[0] == '_myLanguageCode':
            setting = 'Language Code'
        elif record[0] == '_wasabiLastKnownUserLocation':
            setting = '_wasabiLastKnownUserLocation (as stored)'
        elif record[0] == '_savedDeviceId':
            setting = 'Device ID'
        elif record[0] == '_myPhotoLocalID':
            setting = '_myPhotoLocalID (as stored)'
            value = record[1].hex() if isinstance(record[1], bytes) else record[1]
        elif record[0] == '_attemptsToDownloadBackupForRestore':
            setting = '_attemptsToDownloadBackupForRestore (as stored)'
            value = record[1].hex() if isinstance(record[1], bytes) else record[1]
        elif record[0] == '_backupAttemptsCount':
            setting = '_backupAttemptsCount (as stored)'
            value = record[1].hex() if isinstance(record[1], bytes) else record[1]
        elif record[0] == '_autoBackupLastRunTime':
            setting = 'Auto Backup Last Run Time - UTC'
            x = str(record[1])
            if x.startswith("-"):
                setting = '_autoBackupLastRunTime (as stored)'
                value = record[1]
            else:
                value = convert_unix_ts_to_utc(record[1])
        elif record[0] == '_hiddenChatsPINData':
            setting = 'Hidden Chats PIN Data'
        data_list.append((setting, value))

    return data_headers, data_list, data_source


@artifact_processor
def viber_contacts(context):
    """ See artifact description """
    data_source = context.get_source_file_path('Contacts.data')
    data_list = []

    query = '''
    SELECT
        ZABCONTACT.ZMAINNAME AS 'Main Name',
        ZABCONTACT.ZPREFIXNAME AS 'Prefix Name',
        ZABCONTACT.ZSUFFIXNAME AS 'Suffix Name',
        ZABCONTACTNUMBER.ZPHONE AS 'Phone Number',
        ZABCONTACTNUMBER.ZCANONIZEDPHONENUM AS 'Canonized Phone Number',
        ZABCONTACT.ZCONTACTID AS 'Contact ID'
    FROM ZABCONTACT
    LEFT JOIN ZABCONTACTNUMBER ON ZABCONTACT.Z_PK = ZABCONTACTNUMBER.ZCONTACT
    UNION
    SELECT
        ZABCONTACT.ZMAINNAME AS 'Main Name',
        ZABCONTACT.ZPREFIXNAME AS 'Prefix Name',
        ZABCONTACT.ZSUFFIXNAME AS 'Suffix Name',
        ZABCONTACTNUMBER.ZPHONE AS 'Phone Number',
        ZABCONTACTNUMBER.ZCANONIZEDPHONENUM AS 'Canonized Phone Number',
        ZABCONTACT.ZCONTACTID AS 'Contact ID'
    FROM ZABCONTACTNUMBER
    LEFT JOIN ZABCONTACT ON ZABCONTACT.Z_PK = ZABCONTACTNUMBER.ZCONTACT
    ORDER BY ZMAINNAME
    '''

    data_headers = ('Main Name', 'Prefix Name', 'Suffix Name', 'Phone Number',
                    'Canonized Phone Number', 'Contact ID')

    db_records = get_sqlite_db_records(data_source, query)

    for record in db_records:
        data_list.append((record[0], record[1], record[2], record[3], record[4], record[5]))

    return data_headers, data_list, data_source


@artifact_processor
def viber_call_remnants(context):
    """ See artifact description """
    data_source = context.get_source_file_path('Contacts.data')
    data_list = []

    query = '''
    SELECT
        ZRECENT.ZDATE AS 'Timestamp - UTC',
        ZRECENT.ZRECENTSLINE AS 'EMPTY DUMMY COLUMN',
        CASE
            WHEN ZRECENT.ZCALLTYPE = 'missed' THEN 'Missed Audio Call'
            WHEN ZRECENT.ZCALLTYPE = 'missed_with_video' THEN 'Missed Video Call'
            WHEN ZRECENT.ZCALLTYPE = 'outgoing_viber' THEN 'Outgoing Audio Call'
            WHEN ZRECENT.ZCALLTYPE = 'outgoing_viber_with_video' THEN 'Outgoing Video Call'
            WHEN ZRECENT.ZCALLTYPE = 'incoming_with_video' THEN 'Incoming Video Call'
            WHEN ZRECENT.ZCALLTYPE = 'incoming' THEN 'Incoming Audio Call'
            ELSE ZRECENT.ZCALLTYPE
        end AS 'Call Type',
        ZRECENT.ZDURATION AS 'Duration'
    FROM ZRECENT
    WHERE ZRECENT.ZCALLLOGMESSAGE IS NULL AND ZRECENT.ZRECENTSLINE IS NULL
    '''

    data_headers = (
        ('Timestamp - UTC', 'datetime'), 'Caller', 'Call Type', 'Duration')

    db_records = get_sqlite_db_records(data_source, query)
    my_user_name, my_phone_number = _local_user(context, data_source)

    for record in db_records:
        timestamp = convert_cocoa_core_data_ts_to_utc(record[0])
        caller = record[1]
        if isinstance(record[2], str) and 'Outgoing' in record[2]:
            caller = _join(my_user_name, my_phone_number)
        data_list.append((timestamp, caller, record[2], record[3]))

    return data_headers, data_list, data_source


@artifact_processor
def viber_chats(context):
    """ See artifact description """
    data_source = context.get_source_file_path('Contacts.data')
    data_list = []

    query = '''
    SELECT
        CHAT_MEMBER.ZDISPLAYFULLNAME AS 'Sender (Display Full Name)',
        CHAT_MEMBER.ZDISPLAYSHORTNAME AS 'Sender (Display Short Name)',
        CHAT_MEMBER.ZPHONE AS 'Sender (Phone)',
        CHATS.Chat_Name AS 'Chat Name',
        CHATS.CHAT_MEMBERS AS 'Chat Participant(s)',
        CHATS.CHAT_PHONES 'Chat Phone(s)',
        ZVIBERMESSAGE.ZDATE AS 'Message Date - UTC',
        ZVIBERMESSAGE.ZSTATEDATE AS 'Message State Date - UTC',
        RECENT.ZRECENTDATE AS 'Call Date - UTC',
        CASE
            WHEN ZCALLTYPE = 'missed' THEN 'Missed Audio Call'
            WHEN ZCALLTYPE = 'missed_with_video' THEN 'Missed Video Call'
            WHEN ZCALLTYPE = 'outgoing_viber' THEN 'Outgoing Audio Call'
            WHEN ZCALLTYPE = 'outgoing_viber_with_video' THEN 'Outgoing Video Call'
            WHEN ZCALLTYPE = 'incoming_with_video' THEN 'Incoming Video Call'
            WHEN ZCALLTYPE = 'incoming' THEN 'Incoming Audio Call'
            ELSE ZCALLTYPE
        END AS 'Call Type',
        CASE
            WHEN ZVIBERMESSAGE.ZSTATE IN ('send','delivered') THEN 'Outgoing'
            WHEN ZVIBERMESSAGE.ZSTATE = 'received' THEN 'Incoming'
            ELSE ZVIBERMESSAGE.ZSTATE
        END AS 'State',
        RECENT.ZDURATION AS 'Duration',
        ZVIBERMESSAGE.ZSYSTEMTYPE 'System Type Description',
        ZVIBERMESSAGE.ZMETADATA AS 'Message Metadata',
        ZVIBERMESSAGE.ZTEXT AS 'Message Content',
        ZATTACHMENT.ZNAME AS 'Attachment Name',
        ZATTACHMENT.ZTYPE AS 'Attachment Type',
        ZATTACHMENT.ZFILESIZE AS 'Attachment Size',
        ZVIBERLOCATION.ZLATITUDE AS 'Latitude',
        ZVIBERLOCATION.ZLONGITUDE AS 'Longitude',
        CASE
            WHEN CHATS.Chat_Deleted = 1 THEN 'True'
            WHEN CHATS.Chat_Deleted = 0 THEN 'False'
            ELSE CHATS.Chat_Deleted
        END AS 'Conversation Being Deleted',
        CASE
            WHEN ZVIBERMESSAGE.ZBEINGDELETED = 1 THEN 'True'
            WHEN ZVIBERMESSAGE.ZBEINGDELETED = 0 THEN 'False'
            ELSE ZVIBERMESSAGE.ZBEINGDELETED
        END AS 'Message Being Deleted',
        CHATS.ZTIMEBOMBDURATION AS 'Conversation Time Bomb Duration',
        ZVIBERMESSAGE.ZTIMEBOMBDURATION AS 'Message Time Bomb Duration',
        ZVIBERMESSAGE.ZTIMEBOMBTIMESTAMP AS 'Message Time Bomb Timestamp',
        CASE
            WHEN CHATS.Chat_Favorite= 1 THEN 'True'
            WHEN CHATS.Chat_Favorite = 0 THEN 'False'
            ELSE CHATS.Chat_Favorite
        END AS 'Conversation Marked Favorite',
        ZVIBERMESSAGE.ZLIKESCOUNT AS 'Likes Count',
        ZVIBERLOCATION.ZADDRESS AS 'Location Address',
        ZVIBERMESSAGE.ZCONVERSATION AS 'Conversation Key'
    FROM ZVIBERMESSAGE
    LEFT JOIN
    (SELECT
        ZVIBERMESSAGE.ZCONVERSATION,
        ZCONVERSATION.ZNAME AS 'Chat_Name',
        ZCONVERSATION.ZBEINGDELETED AS 'Chat_Deleted',
        ZCONVERSATION.ZFAVORITE AS 'Chat_Favorite',
        ZCONVERSATION.ZTIMEBOMBDURATION,
        coalesce(ZVIBERMESSAGE.ZPHONENUMINDEX,ZCONVERSATION.ZINTERLOCUTOR) AS 'MEMBER_ID',
        MEMBER.ZDISPLAYFULLNAME,
        MEMBER.ZDISPLAYSHORTNAME,
        MEMBER.ZNAME AS 'Participant_Name',
        MEMBER.ZCANONIZEDPHONENUM,
        MEMBER.ZPHONE,
        group_concat(DISTINCT(MEMBER.ZDISPLAYFULLNAME)) AS 'CHAT_MEMBERS',
        group_concat(DISTINCT(MEMBER.ZPHONE)) AS 'CHAT_PHONES',
        group_concat(DISTINCT(MEMBER.ZCANONIZEDPHONENUM)) AS 'CHAT_CANONIZED_PHONES'
    FROM ZVIBERMESSAGE,ZCONVERSATION
    LEFT JOIN
    (SELECT
        ZMEMBER.ZDISPLAYFULLNAME,
        ZMEMBER.ZDISPLAYSHORTNAME,
        ZMEMBER.ZNAME,
        ZPHONENUMBER.ZCANONIZEDPHONENUM,
        ZPHONENUMBER.ZPHONE,
        ZMEMBER.Z_PK
    FROM ZMEMBER
    LEFT JOIN ZPHONENUMBER ON ZMEMBER.Z_PK = ZPHONENUMBER.ZMEMBER
    UNION
    SELECT
        ZMEMBER.ZDISPLAYFULLNAME,
        ZMEMBER.ZDISPLAYSHORTNAME,
        ZMEMBER.ZNAME,
        ZPHONENUMBER.ZCANONIZEDPHONENUM,
        ZPHONENUMBER.ZPHONE,
        ZMEMBER.Z_PK
    FROM ZPHONENUMBER
    LEFT JOIN ZMEMBER ON ZPHONENUMBER.ZMEMBER  = ZMEMBER.Z_PK
    ) AS MEMBER ON MEMBER.Z_PK = MEMBER_ID
    LEFT JOIN ZPHONENUMBER ON MEMBER_ID = ZPHONENUMBER.ZMEMBER
    WHERE ZVIBERMESSAGE.ZCONVERSATION = ZCONVERSATION.Z_PK
    GROUP BY ZVIBERMESSAGE.ZCONVERSATION
    ) CHATS ON ZVIBERMESSAGE.ZCONVERSATION = CHATS.ZCONVERSATION
    LEFT JOIN
    (SELECT
        ZMEMBER.ZDISPLAYFULLNAME,
        ZMEMBER.ZDISPLAYSHORTNAME,
        ZMEMBER.ZNAME,
        ZPHONENUMBER.ZCANONIZEDPHONENUM,
        ZPHONENUMBER.ZPHONE,
        ZMEMBER.Z_PK
    FROM ZMEMBER
    LEFT JOIN ZPHONENUMBER ON ZMEMBER.Z_PK = ZPHONENUMBER.ZMEMBER
    UNION
    SELECT
        ZMEMBER.ZDISPLAYFULLNAME,
        ZMEMBER.ZDISPLAYSHORTNAME,
        ZMEMBER.ZNAME,
        ZPHONENUMBER.ZCANONIZEDPHONENUM,
        ZPHONENUMBER.ZPHONE,
        ZMEMBER.Z_PK
    FROM ZPHONENUMBER
    LEFT JOIN ZMEMBER ON ZPHONENUMBER.ZMEMBER  = ZMEMBER.Z_PK
    ) AS CHAT_MEMBER ON ZVIBERMESSAGE.ZPHONENUMINDEX = CHAT_MEMBER.Z_PK
    LEFT JOIN
    (SELECT
        ZRECENT.ZDURATION,
        ZRECENT.ZCALLLOGMESSAGE,
        ZRECENT.ZDATE AS 'ZRECENTDATE',
        ZRECENTSLINE.ZDATE AS 'ZRECENTSLINEDATE',
        ZRECENT.ZCALLTYPE AS 'CALL TYPE',
        ZRECENTSLINE.ZCALLTYPE AS 'CALL TYPE',
        ZRECENTSLINE.ZPHONENUMBER AS 'PHONE NUMBER'
    FROM ZRECENT
    LEFT JOIN ZRECENTSLINE ON ZRECENT.ZRECENTSLINE = ZRECENTSLINE.Z_PK
    ) AS RECENT ON ZVIBERMESSAGE.Z_PK = RECENT.ZCALLLOGMESSAGE
    LEFT JOIN ZVIBERLOCATION ON ZVIBERMESSAGE.ZLOCATION = ZVIBERLOCATION.Z_PK
    LEFT JOIN ZATTACHMENT ON ZVIBERMESSAGE.ZATTACHMENT = ZATTACHMENT.Z_PK
    ORDER BY ZVIBERMESSAGE.Z_PK
    '''

    data_headers = (
        ('Timestamp', 'datetime'),
        'State',
        'Sender or Called Party (Display Full Name)',
        'Conversation',
        'Message Content',
        ('Attachment', 'media'),
        ('Attachment Preview', 'media'),
        'Sender or Called Party (Display Short Name)',
        'Sender or Called Party (Phone)',
        'Chat Name',
        'Senders, Interlocutor and Local User',
        'Senders, Interlocutor and Local User Phone(s)',
        'Linked Chat Members',
        'Message Date - UTC',
        'Message State Date - UTC',
        'Attachment Name',
        'Call Date - UTC',
        'Call Type',
        'Duration (as stored)',
        'System Type Description',
        'Attachment Type',
        'Attachment Size',
        'Latitude',
        'Longitude',
        'Location Address',
        'Conversation Being Deleted',
        'Message Being Deleted',
        'Conversation Time Bomb Duration',
        'Message Time Bomb Duration',
        'Message Time Bomb Timestamp - UTC',
        'Conversation Marked Favorite',
        'Likes Count',
        'Message Metadata Fragments',
    )

    db_records = get_sqlite_db_records(data_source, query)
    linked_members = _linked_members(data_source) if data_source else {}
    chat_labels = _chat_labels(data_source, linked_members) if data_source else {}
    # A preview has the name of its attachment, so the two folders are kept apart here:
    # a lookup by name alone could show the preview as the attachment.
    attachments, previews = {}, {}
    for file_found in context.get_files_found():
        folder, name = Path(file_found).parent.name, Path(file_found).name
        if folder == 'Attachments':
            attachments.setdefault(name, str(file_found))
        elif folder == 'AttachmentsPreview':
            previews.setdefault(name, str(file_found))
    my_user_name, my_phone_number = _local_user(context, data_source)

    for record in db_records:
        temp_list = list(record)
        temp_list[4] = _join(temp_list[4], my_user_name)
        temp_list[5] = _join(temp_list[5], my_phone_number)
        if temp_list[13]:
            # the key that stores geolocation data is
            # ['pa_message_data']['rich_media']['Buttons'][2]['Map']
            # if the 'Map' key is identified successfully it will assign
            # lat,lon to the corresponding columns, otherwise it will continue
            # on (passing any key,index errors)
            y = json.loads(temp_list[13], strict=False)
            temp_list[13] = ''
            # What this ugly long list of dict keys simply does is that it extracts
            # only specific fields identified as important from the whole dictionary.
            # The reason why we extract only specific fields is because the report
            # is much prettier. In order to have a complete picture you will have
            # to go through the whole dictionary while inspecting the .db itself.
            # Therefore this column is named as 'Message Metadata Fragments'
            try:
                temp_list[18] = y['pa_message_data']['rich_media']['Buttons'][2]['Map']['Latitude']
                temp_list[19] = y['pa_message_data']['rich_media']['Buttons'][2]['Map']['Longitude']
            except (KeyError, IndexError):
                pass

            # general values
            if "Text" in y:
                try:
                    temp_list[13] += "Text: " + str(y['Text']) + ","
                except KeyError:
                    pass
            if "Title" in y:
                try:
                    temp_list[13] += "Title: " + str(y['Title']) + ","
                except KeyError:
                    pass
            if "URL" in y:
                try:
                    temp_list[13] += "URL: " + str(y['URL']) + ","
                except KeyError:
                    pass
            if "ThumbnailURL" in y:
                try:
                    temp_list[13] += "ThumbnailURL: " + str(y['ThumbnailURL']) + ","
                except KeyError:
                    pass
            if "Type" in y:
                try:
                    temp_list[13] += "Type: " + str(y['Type']) + ","
                except KeyError:
                    pass

            if "generalFwdInfo" in y:
                try:
                    temp_list[13] += "Original Chat ID: " + \
                        str(y['generalFwdInfo']['orig_chat_id']) + ","
                except KeyError:
                    pass

            if "audio_ptt" in y:
                try:
                    temp_list[13] += "Audio Duration: " + \
                        str(y['audio_ptt']['duration']) + ","
                except KeyError:
                    pass

            # fileInfo values
            if "fileInfo" in y:
                try:
                    temp_list[13] += "File Info - Content Type: " + \
                        str(y['fileInfo']['ContentType']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File Info - Type: " + \
                        str(y['fileInfo']['Type']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File Info - Hash: " + \
                        str(y['fileInfo']['FileHash']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File Info - Name: " + \
                        str(y['fileInfo']['FileName']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File Info - Extension: " + \
                        str(y['fileInfo']['FileExt']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File Info - Duration: " + \
                        str(y['fileInfo']['Duration']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File Info - Size: " + \
                        str(y['fileInfo']['FileSize']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File Info - Original Size: " + \
                        str(y['fileInfo']['OrigSize']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File|Media Info - iOS Origin: " + \
                        str(y['fileInfo']['mediaInfo']['ios_origin']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File|Media Info - Width: " + \
                        str(y['fileInfo']['mediaInfo']['Width']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File|Media Info - Height: " + \
                        str(y['fileInfo']['mediaInfo']['Height']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "File|Media Info - Media Type: " + \
                        str(y['fileInfo']['mediaInfo']['MediaType']) + ","
                except KeyError:
                    pass

            # custom_sticker_info values
            if "custom_sticker_info" in y:
                try:
                    temp_list[13] += "Custom Sticker Info - Package ID: " + \
                        str(y['custom_sticker_info']['package_id']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Custom Sticker Info - Sticker ID: " + \
                        str(y['custom_sticker_info']['sticker_id'])+","
                except KeyError:
                    pass

            # groupReferralInfo values
            if "groupReferralInfo" in y:
                try:
                    temp_list[13] += "Group ID: " + str(y['groupReferralInfo']['groupID']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Group Name: " + str(y['groupReferralInfo']['groupName']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Invite Link: " + str(y['groupReferralInfo']['inviteLink']) + ","
                except KeyError:
                    pass

            # pa_message_data values
            if "pa_message_data" in y:
                try:
                    temp_list[13] += "Message Data - Text: " + \
                        str(y['pa_message_data']['text']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Message Data - Sender Name: " + \
                        str(y['pa_message_data']['sender']['name']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Message Data - Alt Text: " + \
                        str(y['pa_message_data']['alt_text']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Message Data - Favorites Metadata - URL: " + \
                        str(y['pa_message_data']['rich_media']['FavoritesMetadata']['url']) + ","
                except KeyError:
                    pass

            # pin values
            if "pin" in y:
                try:
                    temp_list[13] += "Pin - Action: " + str(y['pin']['action']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Pin - Text: " + str(y['pin']['text']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Pin - Description: " + \
                        str(y['pin']['extended']['descr']) + ","
                except KeyError:
                    pass

            # poll values
            if "poll" in y:
                try:
                    temp_list[13] += "Poll - Group ID: " + str(y['poll']['groupID']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Poll - Type: " + str(y['poll']['type']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Poll - Sender ID: " + str(y['poll']['senderID']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Poll - Multiple: " + str(y['poll']['multiple']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Poll - Quiz Text: " + str(y['poll']['quiz_text']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Poll - Description: " + \
                        str(y['poll']['extended']['descr']) + ","
                except KeyError:
                    pass
                try:
                    if y['poll']['options']:
                        z = ''
                        for x in y['poll']['options']:
                            try:
                                z = x['count']
                                temp_list[13] += "Poll - Options - Count: " + str(z) + ","
                            except (KeyError, IndexError):
                                pass
                            try:
                                z = x['name']
                                temp_list[13] += "Poll - Options - Name: " + str(z) + ","
                            except (KeyError, IndexError):
                                pass
                            try:
                                z = x['isLiked']
                                temp_list[13] += "Poll - Options - Is Liked: " + str(z) + ","
                            except (KeyError, IndexError):
                                pass
                except (KeyError, IndexError):
                    pass

            # quote values
            if "quote" in y:
                try:
                    temp_list[13] += "Quote - Text: " + str(y['quote']['text']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Quote - Name: " + str(y['quote']['name']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Quote - Attachment Name: " + \
                        str(y['quote']['attachmentName']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Quote - Attachment UID: " + \
                        str(y['quote']['attachmentUID']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Quote - Attachment Preview Path: " + \
                        str(y['quote']['attachmentPreviewPath']) + ","
                except KeyError:
                    pass
                try:
                    temp_list[13] += "Quote - Text Meta Info - Data: " + \
                        y['quote']['textMetaInfo_v2'][0]['data'] + ","
                except (KeyError, IndexError):
                    pass

        # The member of an outgoing call log row is the other party of the call
        if temp_list[10] == 'Outgoing' and temp_list[12] != 'systemCallLog':
            temp_list[0] = my_user_name
            temp_list[1] = ''
            temp_list[2] = my_phone_number

        attachment = attachments.get(record[15])
        preview = previews.get(record[15])
        if not preview and record[15] and record[16] == 'video':
            # The one video with a preview in sample_data has it as a .jpg of the same name
            preview = previews.get(f'{Path(record[15]).stem}.jpg')
        thumb = check_in_media(attachment, record[15]) if attachment else ''
        # The report's copy takes its extension from this name, so it is the preview's own name
        preview_thumb = check_in_media(preview, f'Preview of {Path(preview).name}') if preview else ''

        message_ts = convert_cocoa_core_data_ts_to_utc(record[6])
        state_ts = convert_cocoa_core_data_ts_to_utc(record[7])
        call_ts = convert_cocoa_core_data_ts_to_utc(record[8])
        msg_time_bomb_ts = convert_cocoa_core_data_ts_to_utc(record[24])
        record = tuple(temp_list)
        data_list.append((
            message_ts,
            record[10],
            record[0],
            chat_labels.get(record[28], f'Chat {record[28]}') if record[28] is not None else '',
            record[14],
            thumb,
            preview_thumb,
            record[1],
            record[2],
            record[3],
            record[4],
            record[5],
            linked_members.get(record[28], ''),
            message_ts,
            state_ts,
            record[15],
            call_ts,
            record[9],
            record[11],
            record[12],
            record[16],
            record[17],
            record[18],
            record[19],
            record[27],
            record[20],
            record[21],
            record[22],
            record[23],
            msg_time_bomb_ts,
            record[25],
            record[26],
            record[13],
        ))

    return data_headers, data_list, data_source


def _is_viber_container(container):
    """ True when an app data container is Viber's, by its metadata plist or its backup folder name """
    if container.name == 'com.viber':
        return True
    try:
        with open(container / '.com.apple.mobile_container_manager.metadata.plist', 'rb') as handle:
            metadata = plistlib.load(handle)
    except (OSError, ValueError, TypeError, OverflowError, ExpatError, plistlib.InvalidFileException):
        return False
    return isinstance(metadata, dict) and metadata.get('MCMMetadataIdentifier') == 'com.viber'


@artifact_processor
def viber_unlinked_media(context):
    """ See artifact description """
    data_headers = (('Media', 'media'), 'Folder', 'File Name', 'File Size (bytes)', 'Attachment Record')
    data_source = context.get_source_file_path('Contacts.data')
    # Without the messages or their attachments every file would look like one no message names
    if not data_source or not get_sqlite_db_records(data_source, '''
            SELECT count(ZATTACHMENT.ZNAME), count(ZATTACHMENT.ZTYPE) FROM ZVIBERMESSAGE
            LEFT JOIN ZATTACHMENT ON ZVIBERMESSAGE.ZATTACHMENT = ZATTACHMENT.Z_PK'''):
        logfunc('Viber - Media With No Message: the messages or attachments could not be read, so no file is reported')
        return data_headers, [], data_source
    files_found = sorted(str(f) for f in context.get_files_found())
    preview_names = {Path(f).name for f in files_found if Path(f).parent.name == 'AttachmentsPreview'}
    # Whether a message points to the name, for each folder, matched as viber_chats does
    recorded = {'Attachments': {}, 'AttachmentsPreview': {}}
    for name, kind, linked in get_sqlite_db_records(data_source, '''
        SELECT ZATTACHMENT.ZNAME, ZATTACHMENT.ZTYPE, max(ZVIBERMESSAGE.Z_PK IS NOT NULL)
        FROM ZATTACHMENT
        LEFT JOIN ZVIBERMESSAGE ON ZVIBERMESSAGE.ZATTACHMENT = ZATTACHMENT.Z_PK
        WHERE ZATTACHMENT.ZNAME IS NOT NULL
        GROUP BY ZATTACHMENT.ZNAME, ZATTACHMENT.ZTYPE'''):
        names = [('Attachments', name), ('AttachmentsPreview', name)]
        if kind == 'video' and name not in preview_names:
            names.append(('AttachmentsPreview', f'{Path(name).stem}.jpg'))
        for folder, key in names:
            recorded[folder][key] = max(linked, recorded[folder].get(key, 0))

    data_list = []
    containers = {}
    for file_found in files_found:
        path = Path(file_found)
        folder = path.parent.name
        if folder not in ('Attachments', 'AttachmentsPreview') or path.name.startswith('._') \
                or not path.is_file():
            continue
        if folder == 'Attachments':
            container = path.parents[2]
            if container not in containers:
                containers[container] = _is_viber_container(container)
            if not containers[container]:
                continue
        linked = recorded[folder].get(path.name)
        if linked:
            continue
        label = f'Preview {path.name}' if folder == 'AttachmentsPreview' else path.name
        data_list.append((check_in_media(file_found, label), folder, path.name, os.path.getsize(file_found),
                          'Linked to no message' if linked is not None else 'No attachment record'))

    return data_headers, data_list, data_source
