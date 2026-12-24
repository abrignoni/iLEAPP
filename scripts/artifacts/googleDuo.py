__artifacts_v2__ = {
    "googleDuoContacts": {
        "name": "Google Duo - Contacts",
        "description": "Rows of the contact table in the Google Duo or Google Meet DataStore database",
        "author": "@stark4n6, Claude", "creation_date": "2026-06-23", "last_update_date": "2026-12-24", "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Only the first matched file whose path ends in DataStore is read. The path "
                 "pattern is not tied to one app and the container is not checked. Registration "
                 "Data Timestamp is contact_reg_data_timestamp and Sync Date is contact_sync_date, "
                 "both converted as Unix microseconds (UTC). What event Registration Data Timestamp"
                 " marks is not established. One value is shared by all 1,016 contacts on "
                 "otto_ios17, 8 of 10 on iphone11_ios17, 3 of 5 on hickman_ios14 and 6 of 10 on "
                 "hickman_ios15, so do not read it as the date a contact registered. On "
                 "iphone11_ios17 and hickman_ios15 its earliest value is within a second of the "
                 "last contacts sync reset date in com.google.Tachyon.plist, which supports the "
                 "unit. A stored 0 in contact_reg_data_timestamp, its default, shows blank; no "
                 "contact on those images has one. Sync Date is one value for the whole table on "
                 "each of them. On otto_ios17, iphone11_ios17 and hickman_ios14 it is within a "
                 "second of the modification time of DataStore or DataStore-wal. On hickman_ios15 "
                 "it is about 18 hours later than both.",
        "paths": ('*/Application Support/DataStore*',),
        "output_types": "standard", "artifact_icon": "users",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Google Meet 225.0 | 10 rows",
            "otto_ios17": "iOS 17.5.1 | Google Meet 257.0 | 1016 rows",
            "hickman_ios14": "iOS 14.3 | Google Duo 116.0 | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | 10 rows",
        }
    },
    "googleDuoCallHistory": {
        "name": "Google Duo - Call History",
        "description": "Rows of the call_history table in the Google Duo or Google Meet DataStore database, joined to the contact table for the name",
        "author": "@stark4n6, Claude", "creation_date": "2026-06-23", "last_update_date": "2026-12-24", "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Only the first matched file whose path ends in DataStore is read. The path pattern"
                 " is not tied to one app and the container is not checked. Timestamp is converted "
                 "as Unix seconds (UTC): on iphone11_ios17, otto_ios17 and hickman_ios15 the first "
                 "row with a duration above zero is within 3 seconds of the first connected call "
                 "date in com.google.Tachyon.plist. Call Duration is the stored duration read as "
                 "seconds and rendered as HH:MM:SS, so a value of 24 hours or more wraps. Call "
                 "Direction reads Incoming when call_history_is_outgoing_call is 0 and Outgoing when"
                 " it is 1, and is blank for any other value. Video Call? reads Yes when "
                 "call_history_is_video_call is 1. User Action (as stored) is "
                 "call_history_user_action, and what its codes mean is not established. On "
                 "iphone11_ios17, otto_ios17, hickman_ios14 and hickman_ios15 only rows with code 2 "
                 "have a duration above zero. A row is not proof of a call: each of the 5 clips on "
                 "otto_ios17, hickman_ios14 and hickman_ios15 has two Incoming rows of zero duration"
                 " here, stored at the clip's message time. On iphone11_ios17 3 of 10 rows, and on "
                 "hickman_ios15 3 of 16, are dated before the install date in "
                 "com.google.Tachyon.plist, so a row does not show that the call was made on this "
                 "device. Contact Name comes from the contact table row whose contact_id equals "
                 "call_history_other_user_id and is blank when there is no such row or it has no "
                 "stored name. Apart from the Timestamp unit, these readings follow the column "
                 "names; no vendor source is recorded here.",
        "paths": ('*/Application Support/DataStore*',),
        "output_types": "standard", "artifact_icon": "phone",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Google Meet 225.0 | 10 rows",
            "otto_ios17": "iOS 17.5.1 | Google Meet 257.0 | 6 rows",
            "hickman_ios14": "iOS 14.3 | Google Duo 116.0 | 11 rows",
            "hickman_ios15": "iOS 15.3.1 | 16 rows",
        }
    },
    "googleDuoClips": {
        "name": "Google Duo - Clips",
        "description": "Rows of the media_clip_v2 table in the Google Duo or Google Meet DataStore database, with the ClipsCache PNG named for the message id where one is found",
        "author": "@stark4n6, Claude", "creation_date": "2026-06-23", "last_update_date": "2026-12-24", "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "The media_clip_source value's direction semantics are not established; the value "
                 "is reported as stored. Remote User ID is media_clip_remote_user_id or, when that "
                 "is null, the users the media_clip_remote_user table stores for the clip, "
                 "separated by commas. It does not show who sent the clip. On all 5 clips of "
                 "otto_ios17, hickman_ios14 and hickman_ios15 it comes from that table, one user "
                 "each. The Clip column shows the first matched file whose path contains <message "
                 "id>.png. Only .png files in ClipsCache are collected, so a blank Clip does not "
                 "show that nothing else was cached for it. MD5 Checksum is shown as stored, in "
                 "base64; on those 5 clips it is the MD5 of the file in Clip. Creation Date, "
                 "Message Date and Viewed Date are converted as Unix microseconds. On the 5 clips "
                 "Message Date equals the time of two call_history rows, which supports the unit. "
                 "Viewed Date is the stored media_clip_viewed_date value and what event it marks is"
                 " not established. A stored 0, the default of the three columns, shows blank, as "
                 "Viewed Date does on 1 clip of hickman_ios15. Only the first matched file whose "
                 "path ends in DataStore is read.",
        "paths": ('*/Application Support/DataStore*', '*/Application Support/ClipsCache/*.png'),
        "output_types": "standard", "artifact_icon": "movie",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Google Meet 225.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Google Meet 257.0 | 1 row",
            "hickman_ios14": "iOS 14.3 | Google Duo 116.0 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 2 rows",
        }
    }
}

from scripts.ilapfuncs import (
    artifact_processor, get_sqlite_db_records, check_in_media, does_table_exist_in_db)


def _find_datastore(context):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('DataStore'):
            return file_found
    return ''


@artifact_processor
def googleDuoContacts(context):
    data_headers = (('Registration Data Timestamp', 'datetime'), ('Sync Date', 'datetime'), 'Name', 'ID',
                    'Number Label')
    data_list = []
    db_path = _find_datastore(context)
    if not db_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        datetime(NULLIF(contact_reg_data_timestamp, 0)/1000000, 'unixepoch'),
        datetime(contact_sync_date/1000000, 'unixepoch'),
        contact_name,
        contact_id,
        contact_number_label
    FROM contact
    '''
    for row in get_sqlite_db_records(db_path, query):
        data_list.append(tuple(row))
    return data_headers, data_list, context.get_relative_path(db_path)


@artifact_processor
def googleDuoCallHistory(context):
    data_headers = (('Timestamp', 'datetime'), 'Local User ID', 'Remote User ID', 'Contact Name',
                    'Call Duration', 'Call Direction', 'Video Call?', 'User Action (as stored)')
    data_list = []
    db_path = _find_datastore(context)
    if not db_path:
        return data_headers, data_list, ''

    query = '''
    SELECT
        datetime(call_history.call_history_timestamp, 'unixepoch'),
        call_history.call_history_local_user_id,
        call_history.call_history_other_user_id,
        contact.contact_name,
        strftime('%H:%M:%S', call_history.call_history_duration, 'unixepoch'),
        CASE call_history.call_history_is_outgoing_call WHEN 0 THEN 'Incoming' WHEN 1 THEN 'Outgoing' END,
        CASE call_history.call_history_is_video_call WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,
        call_history.call_history_user_action
    FROM call_history
    LEFT JOIN contact ON call_history.call_history_other_user_id = contact.contact_id
    '''
    for row in get_sqlite_db_records(db_path, query):
        data_list.append(tuple(row))
    return data_headers, data_list, context.get_relative_path(db_path)


@artifact_processor
def googleDuoClips(context):
    data_headers = (('Creation Date', 'datetime'), ('Message Date', 'datetime'),
                    ('Viewed Date', 'datetime'), 'Local User ID', 'Remote User ID',
                    'Media Clip Source (as stored)', 'Text Representation', 'Message ID',
                    'MD5 Checksum', 'Content Size', 'Transferred Size', ('Clip', 'media'))
    data_list = []
    db_path = _find_datastore(context)
    if not db_path:
        return data_headers, data_list, ''
    files = [str(f) for f in context.get_files_found()]

    remote_user = 'media_clip_remote_user_id'
    if does_table_exist_in_db(db_path, 'media_clip_remote_user'):
        remote_user = '''COALESCE(media_clip_remote_user_id, (
            SELECT group_concat(remote_id, ', ')
            FROM (
                SELECT media_clip_remote_user_remote_user_id AS remote_id
                FROM media_clip_remote_user
                WHERE media_clip_remote_user_clip_id = media_clip_v2.media_clip_clip_id
                ORDER BY record_id
            )
        ))'''

    query = f'''
    SELECT
        datetime(NULLIF(media_clip_creation_date, 0)/1000000, 'unixepoch'),
        datetime(NULLIF(media_clip_message_date, 0)/1000000, 'unixepoch'),
        datetime(NULLIF(media_clip_viewed_date, 0)/1000000, 'unixepoch'),
        media_clip_local_id,
        {remote_user},
        media_clip_source,
        media_clip_text_representation,
        media_clip_message_id,
        media_clip_md5_checksum,
        media_clip_content_size,
        media_clip_transferred_size
    FROM media_clip_v2
    '''
    for row in get_sqlite_db_records(db_path, query):
        clip_name = f'{row[7]}.png'
        media_ref = ''
        for match in files:
            if clip_name in match:
                media_ref = check_in_media(match)
                break
        data_list.append((*tuple(row), media_ref))
    return data_headers, data_list, context.get_relative_path(db_path)
