__artifacts_v2__ = {
    "kikMessages": {
        "name": "Kik Messages",
        "description": "Kik chat messages with attachments (kik.sqlite)",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-06-22",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Messaging",
        "notes": "The Type labels follow the ZTYPE values given in K. Ovens & G. Morison, "
                 "'Forensic analysis of Kik messenger on iOS devices' (Digital Investigation, "
                 "2016), "
                 "https://researchonline.gcu.ac.uk/ws/files/24282895/K.Ovens_revisedKMOvensManuscript3_2.pdf "
                 ": 1 received, 2 sent, 3 housekeeping messages to group admin, 4 housekeeping "
                 "messages to group. That study examined Kik 9.6.0 on iOS 9.0.2; any other value "
                 "is reported as stored. Timestamp is ZTIMESTAMP and Received Time is "
                 "ZRECEIVEDTIMESTAMP, both read as Cocoa seconds; the stored values carry "
                 "fractions of a second and the report shows whole seconds. The cited study "
                 "describes ZRECEIVEDTIMESTAMP as the time a message was received. On every Sent "
                 "row of hickman_ios14 (4) and iphone11_ios17 (16) Received Time equals "
                 "Timestamp; on those rows it gives no time separate from Timestamp, and what it "
                 "marks on a Sent row is not established. Display Name and User Name come from "
                 "the ZKIKUSER row whose Z_PK equals ZUSER, and User is that value (PK in Kik "
                 "Users). The cited study links ZUSER to ZEXTRA instead; on hickman_ios14 and "
                 "iphone11_ios17 the two differ, and the Z_PK link is the one that agrees with "
                 "the ZCHATUSER back reference on every chat (3 of 3 and 5 of 5). On those two "
                 "images every message, Sent and Received, carries the ZUSER of its chat, so on "
                 "a Sent row these columns name the other party of the chat, not the author. The "
                 "cited study reports that a message received through a group carries the "
                 "individual sender there; no group chat was in hickman_ios14 or "
                 "iphone11_ios17. "
                 "Only the first kik.sqlite found is read; when an extraction holds more than "
                 "one, the others are not reported.",
        "paths": ('**/kik.sqlite*',
                  '*/mobile/Containers/Shared/AppGroup/*/cores/private/*/content_manager/data_cache/*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Kik Messaging & Chat App 17.0.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Kik Messaging & Chat App 16.9.3 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Kik Messaging & Chat App 17.11.3 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | Kik Messaging & Chat App 16.16.1 | 32 rows",
            "felix23_ios16": "iOS 16.5 | Kik Messaging & Chat App 16.9.5 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | Kik 15.21.2 | 6 rows",
            "hickman_ios14": "iOS 14.3 | Kik 15.25.1 | 8 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "User Name",
                "textColumn": "Message",
                "directionColumn": "Type",
                "directionSentValue": "Sent",
                "timeColumn": "Timestamp",
                "senderColumn": "Display Name",
                "sentMessageStaticLabel": "Local User",
                "mediaColumn": "Attachment"
            }
        },
    },
    "kikUsers": {
        "name": "Kik Users",
        "description": "Rows of the ZKIKUSER table of kik.sqlite, reported without a filter. "
                       "K. Ovens & G. Morison, 'Forensic analysis of Kik messenger on iOS "
                       "devices' (Digital Investigation, 2016), a study of Kik 9.6.0, reports "
                       "that this table holds groups as well as users; no group row was present "
                       "in hickman_ios14 or iphone11_ios17. Only the first kik.sqlite found is "
                       "read. Profile Pic "
                       "Timestamp is ZPPTIMESTAMP read as Unix milliseconds, the format given for "
                       "that field in K. Ovens & G. Morison, 'Forensic analysis of Kik messenger "
                       "on iOS devices' (Digital Investigation, 2016), a study of Kik 9.6.0; the "
                       "milliseconds are dropped.",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-06-22",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('**/kik.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | Kik Messaging & Chat App 17.0.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Kik Messaging & Chat App 16.9.3 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Kik Messaging & Chat App 17.11.3 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | Kik Messaging & Chat App 16.16.1 | 7 rows",
            "felix23_ios16": "iOS 16.5 | Kik Messaging & Chat App 16.9.5 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | Kik 15.21.2 | 4 rows",
            "hickman_ios14": "iOS 14.3 | Kik 15.25.1 | 4 rows",
        }
    }
}

import datetime

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, check_in_media


def _str_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S').replace(
            tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return ''


def _find_db(files_found):
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('kik.sqlite'):
            return file_found
    return ''


@artifact_processor
def kikMessages(context):
    data_headers = (
        ('Timestamp', 'datetime'),
        ('Received Time', 'datetime'),
        'Type',
        'Display Name',
        'Message',
        ('Attachment', 'media'),
        'User',
        'User Name',
        'Attachment Name',
    )
    data_list = []
    source_path = _find_db(context.get_files_found())
    if not source_path:
        return data_headers, data_list, ''

    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    cursor.execute('''
    SELECT
        datetime(ZKIKMESSAGE.ZRECEIVEDTIMESTAMP +978307200,'UNIXEPOCH'),
        datetime(ZKIKMESSAGE.ZTIMESTAMP +978307200,'UNIXEPOCH'),
        ZKIKMESSAGE.ZBODY,
        CASE ZKIKMESSAGE.ZTYPE
            WHEN 1 THEN 'Received' WHEN 2 THEN 'Sent' WHEN 3 THEN 'Group Housekeeping (Admin)'
            WHEN 4 THEN 'Group Housekeeping' ELSE ZKIKMESSAGE.ZTYPE END,
        ZKIKMESSAGE.ZUSER,
        ZKIKUSER.ZDISPLAYNAME,
        ZKIKUSER.ZUSERNAME,
        ZKIKATTACHMENT.ZCONTENT
    FROM ZKIKMESSAGE
    LEFT JOIN ZKIKUSER ON ZKIKMESSAGE.ZUSER = ZKIKUSER.Z_PK
    LEFT JOIN ZKIKATTACHMENT ON ZKIKMESSAGE.Z_PK = ZKIKATTACHMENT.ZMESSAGE
    ''')

    for row in cursor.fetchall():
        media = ''
        if row[7]:
            media = check_in_media(str(row[7])) or ''
        data_list.append((
            _str_to_utc(row[1]),
            _str_to_utc(row[0]),
            row[3],
            row[5],
            row[2],
            media,
            row[4],
            row[6],
            row[7],
        ))
    db.close()

    return data_headers, data_list, source_path


@artifact_processor
def kikUsers(context):
    data_headers = (('Profile Pic Timestamp', 'datetime'), 'PK', 'Display Name', 'User Name',
                    'Email', 'JID', 'First Name', 'Last Name', 'Profile Pic URL')
    data_list = []
    source_path = _find_db(context.get_files_found())
    if not source_path:
        return data_headers, data_list, ''

    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    cursor.execute('''
    SELECT Z_PK, ZDISPLAYNAME, ZUSERNAME, ZEMAIL, ZJID, ZFIRSTNAME, ZLASTNAME,
        datetime(ZPPTIMESTAMP/1000,'unixepoch'), ZPPURL
    FROM ZKIKUSER
    ''')

    for row in cursor.fetchall():
        data_list.append((_str_to_utc(row[7]), row[0], row[1], row[2], row[3], row[4], row[5], row[6],
                          row[8]))
    db.close()

    return data_headers, data_list, source_path
