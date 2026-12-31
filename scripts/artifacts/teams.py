__artifacts_v2__ = {
    "teamsMessages": {
        "name": "Teams Messages",
        "description": "Rows of ZSMESSAGE from one Teams database (the first one matched), with "
                       "the message as readable text and as stored, and the first image a "
                       "message references where the image cache holds it",
        "author": "@abrignoni",
        "creation_date": "2021-03-05",
        "last_update_date": "2026-12-30",
        "requirements": "nska_deserialize",
        "category": "Messaging",
        "notes": "Message is readable text made from the stored HTML. Tags are taken out and "
                 "character codes become characters. Runs of ordinary spaces and line breaks "
                 "in the HTML are reduced to at most one space, except in a pre tag, and left "
                 "out at the start and end of a message; a non-breaking space becomes a space "
                 "and a br tag a line break. Square brackets hold what the text alone would "
                 "not show: [picture: name], with the alt of the picture's tag or, when that "
                 "is empty, its title, or [picture, no name]; [quoted: text] for a blockquote "
                 "tag, or [quoted, no text]; [link: address] when the words of a link are not "
                 "its address, leaving aside a mailto: prefix and a slash right after the host "
                 "name; [comment: text] for an HTML comment or other markup that is not a tag, "
                 "except a DOCTYPE, which is left out; and the name and text of any other tag "
                 "that is not one of the usual layout and text tags, such as the tags of a "
                 "threadactivity row. When a tag shown by name holds nothing, its attributes "
                 "are given instead. [no text] is a message whose HTML holds no text and none "
                 "of these; any words after it are the last parts of the itemtype values in "
                 "that HTML. Text hidden by a style is kept. Someone can also type square "
                 "brackets in a message. Raw Message holds the ZCONTENT value, blank when "
                 "there is none. It also has the attributes that Message leaves out, such as a "
                 "picture's address or the eventtime and initiator of a livesharingstopped "
                 "tag. Message is the same as Raw Message, character codes included, when "
                 "Message Content Type is text, when the stored value has no closed tag, line "
                 "break tag or picture tag, or when its HTML could not be read. None of the 72 "
                 "rows of type text with content on the tested images holds a tag, and all of "
                 "their other rows do. Thread Name is the thread's topic, or its type and ID "
                 "when it has no topic. Sender is ZFROM. On the threadactivity rows of the "
                 "tested images it holds the thread's ID, not a person's.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/SkypeSpacesDogfood/*/Skype*.sqlite*',
                 '*/mobile/Containers/Shared/AppGroup/*/SkypeSpacesDogfood/Downloads/*/Images/*'),
        "output_types": "standard",
        "multiline_columns": ["Message"],
        "data_views": {
            "table": {},
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "conversationLabelColumn": "Thread Name",
                "textColumn": "Message",
                "senderColumn": "Display Name",
                "directionColumn": "Sent By Me",
                "directionSentValue": 1,
                "timeColumn": "Timestamp",
                "mediaColumn": "Media",
                #"sentMessageStaticLabel": "This Device" 
            }
        },
        "artifact_icon": "message-circle",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Microsoft Teams 6.13.1 | 125 rows",
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 20 rows",
        }
    },
    "teamsContacts": {
        "name": "Teams Contacts",
        "description": "Names, email addresses and phone numbers from the ZDEVICECONTACTHASH "
                       "table of the Teams database. What populates that table is not "
                       "established here. Parentheses, hyphens, spaces and periods are removed "
                       "from phone numbers; other characters, including a leading plus sign, "
                       "are kept.",
        "author": "@abrignoni",
        "creation_date": "2021-03-05",
        "last_update_date": "2026-12-20",
        "requirements": "nska_deserialize",
        "category": "Messaging",
        "notes": "Only the first Teams database matched is read. Other matched "
                 "databases are skipped without a log line. Each tested image matched one "
                 "database.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/SkypeSpacesDogfood/*/Skype*.sqlite*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "address-book",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Microsoft Teams 6.13.1 | 13 rows",
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 5 rows",
        }
    },
    "teamsUser": {
        "name": "Teams User Information",
        "description": "Rows of the ZUSER table of the Teams database: display name, phone "
                       "number and the ZTS_LASTSYNCEDAT time. The table is read without a "
                       "filter (10 rows on one tested image and 2 on the other)",
        "author": "@abrignoni",
        "creation_date": "2021-03-05",
        "last_update_date": "2026-12-20",
        "requirements": "nska_deserialize",
        "category": "Messaging",
        "notes": "Only the first Teams database matched is read. Other matched "
                 "databases are skipped without a log line. Each tested image matched one "
                 "database. Timestamp Last Sync is ZTS_LASTSYNCEDAT, read as "
                 "seconds since 2001-01-01 UTC. Which sync it marks is not established.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/SkypeSpacesDogfood/*/Skype*.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Microsoft Teams 6.13.1 | 10 rows",
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 2 rows",
        }
    },
    "teamsCalls": {
        "name": "Teams Call Logs",
        "description": "Microsoft Teams calls recorded in the call-log entry of a message's "
                       "properties, with the call-log start, connect and end times",
        "author": "@abrignoni",
        "creation_date": "2021-03-05",
        "last_update_date": "2026-12-20",
        "requirements": "nska_deserialize",
        "category": "Messaging",
        "notes": "A row is a message whose ZMESSAGEPROPERTIES plist holds a call-log key; "
                 "whether every call leaves such a message is not established. Call Start, "
                 "Call Connect and Call End are the call-log startTime, connectTime and endTime. "
                 "On the tested images these are ISO 8601 text with a trailing Z (38 values; one "
                 "row had no connectTime). They are shown in UTC to the whole second: everything from "
                 "the first period on is dropped, including an offset written after a fraction, "
                 "and the Z is not tested for. A value that does not then read as a date and time, "
                 "such as one with an offset and no fraction, is logged and its row is not listed. "
                 "Call Originator Name and Call "
                 "Target Name are the displayName of originatorParticipant and "
                 "targetParticipant. Call Target Name was empty on all 13 rows of the tested "
                 "images. Only the first Teams database matched is read. Other matched "
                 "databases are skipped without a log line. Each tested image matched one "
                 "database.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/SkypeSpacesDogfood/*/Skype*.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Microsoft Teams 6.13.1 | 9 rows",
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 4 rows",
        }
    },
    "teamsLocations": {
        "name": "Teams Shared Locations",
        "description": "Messages whose properties carry a card. The first card is read, with "
                       "the latitude and longitude its id holds where it has them. The card is "
                       "not tested for being a location: a card with no latitude and longitude "
                       "in its id is listed with empty coordinates (2 of 4 and 7 of 13 rows on "
                       "the tested images), and a card whose body has fewer than two elements is "
                       "logged and not listed.",
        "author": "@abrignoni",
        "creation_date": "2021-03-05",
        "last_update_date": "2026-12-20",
        "requirements": "nska_deserialize",
        "category": "Messaging",
        "notes": "Only the first Teams database matched is read. Other matched "
                 "databases are skipped without a log line. Each tested image matched one "
                 "database.",
        "paths": ('*/mobile/Containers/Shared/AppGroup/*/SkypeSpacesDogfood/*/Skype*.sqlite*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Microsoft Teams 6.13.1 | 13 rows",
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 4 rows",
        }
    }
}

import sqlite3
import json
import re
import datetime
from scripts.artifacts.messageHtml import readable_text
from scripts.ilapfuncs import (
    artifact_processor,
    check_in_media,
    convert_ts_human_to_utc,
    get_plist_content,
    get_plist_file_content,
    logfunc,
    open_sqlite_db_readonly
)


def _convert_teams_timestamp(timestamp):
    if not timestamp:
        return ''
    return convert_ts_human_to_utc(str(timestamp).replace('T', ' ').rstrip('Z'))


def _get_first_image_source(content):
    if not content:
        return ''

    match = re.search(
        r'<img\b[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']',
        content,
        flags=re.IGNORECASE | re.DOTALL
    )
    return match.group(1) if match else ''


def _find_cached_media_path(files_found, cached_path):
    if not cached_path:
        return None

    normalized_cached_path = str(cached_path).replace('\\', '/')
    marker = '/SkypeSpacesDogfood/'
    cached_suffix = (
        f'SkypeSpacesDogfood/{normalized_cached_path.split(marker, 1)[1]}'
        if marker in normalized_cached_path
        else ''
    )

    normalized_files = [
        (file_found, str(file_found).replace('\\', '/'))
        for file_found in files_found
    ]

    if cached_suffix:
        for file_found, normalized_file in normalized_files:
            if normalized_file.endswith(cached_suffix):
                return file_found

    cached_name = normalized_cached_path.rsplit('/', 1)[-1]
    for file_found, normalized_file in normalized_files:
        if normalized_file.rsplit('/', 1)[-1] == cached_name:
            return file_found

    return None


@artifact_processor
def teamsMessages(context):
    files_found = context.get_files_found()
    if not files_found:
        return (), [], ''
    
    data_list = []
    cache_file = None
    db_file = None
    unread_dbs = 0
    
    # Find required files
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('.sqlite'):
            if db_file is None:
                db_file = file_found
            else:
                unread_dbs += 1
        elif file_found.endswith('CacheFile'):
            cache_file = file_found
    
    if not db_file:
        return (), [], files_found[0]

    if unread_dbs:
        logfunc(f'Teams Messages: {unread_dbs} other matched .sqlite file(s) not read; '
                'only the first one matched is read')
    
    # Initialize cache dictionary
    nsplist = {}
    if cache_file:
        nsplist = get_plist_file_content(cache_file)
        if not isinstance(nsplist, dict):
            nsplist = {}
    
    db = open_sqlite_db_readonly(db_file)
    cursor = db.cursor()
    cursor.row_factory = sqlite3.Row  # Enable dictionary cursor
    
    cursor.execute('''
        SELECT
            datetime('2001-01-01', "ZARRIVALTIME" || ' seconds') as timestamp,
            ZIMDISPLAYNAME,
            ZCONTENT,
            ZFROM,
            ZTHREADID,
            ZTHREADTYPE,
            t.ZTHREADTOPIC,
            t.ZTSID,
            COALESCE(t.ZTHREADTOPIC, ZTHREADTYPE || ' ' || ZTHREADID) as thread_name,
            ZTS_MESSAGEBASETYPE,
            ZTS_MESSAGECONTENTTYPE,
			ZTS_ISSENTBYME
        FROM ZSMESSAGE m
        LEFT JOIN ZTHREAD t ON m.ZTHREADID = t.ZTSID
        ORDER BY timestamp
    ''')

    for row in cursor:
        timestamp = _convert_teams_timestamp(row['timestamp'])
        media_ref = None
        raw_message = row['ZCONTENT'] or ''
        # No message of type text holds HTML on the tested images, so a tag in one is its text
        is_text = row['ZTS_MESSAGECONTENTTYPE'] == 'text'
        display_message = raw_message if is_text else readable_text(raw_message)
        
        # Process the first cached image associated with the message.
        image_url = _get_first_image_source(raw_message)
        if image_url:
            try:
                cached_path = nsplist.get(image_url, '')
                media_path = _find_cached_media_path(files_found, cached_path)
                if media_path:
                    media_ref = check_in_media(str(media_path))
            except (AttributeError, OSError, TypeError, ValueError) as ex:
                logfunc(f'Error processing image for message at {timestamp}: {ex}')
        
        data_list.append((
            timestamp,
            row['ZTS_ISSENTBYME'],
            row['ZIMDISPLAYNAME'] or '',
            row['thread_name'] or '',
            display_message,
            media_ref,
            raw_message,
            row['ZFROM'] or '',
            row['ZTHREADID'] or '',
            row['ZTHREADTYPE'] or '',
            row['ZTHREADTOPIC'] or '',
            row['ZTSID'] or '',
            row['ZTS_MESSAGEBASETYPE'] or '',
            row['ZTS_MESSAGECONTENTTYPE'] or '',
        ))
    
    db.close()
    
    data_headers = (
        ('Timestamp', 'datetime'),
        'Sent By Me',
        'Display Name',
        'Thread Name',
        'Message',
        ('Media', 'media'),
        'Raw Message',
        'Sender',
        'Thread ID',
        'Thread Type',
        'Thread Topic',
        'Thread TSID',
        'Message Base Type',
        'Message Content Type',
    )
    
    return data_headers, data_list, db_file

@artifact_processor
def teamsContacts(context):
    files_found = context.get_files_found()
    if not files_found:
        return (), [], ''
    
    data_list = []
    db_file = None
    
    for file_found in files_found:
        if file_found.endswith('.sqlite'):
            db_file = file_found
            break
    
    if not db_file:
        return (), [], files_found[0]
    
    db = open_sqlite_db_readonly(db_file)
    cursor = db.cursor()
    cursor.row_factory = sqlite3.Row

    cursor.execute('''
        SELECT
            ZDISPLAYNAME,
            ZEMAIL,
            ZPHONENUMBER
        FROM ZDEVICECONTACTHASH
    ''')
    
    for row in cursor:
        display_name = row['ZDISPLAYNAME'] if row['ZDISPLAYNAME'] else ''
        email = row['ZEMAIL'] if row['ZEMAIL'] else ''
        
        # Clean phone number
        phone = row['ZPHONENUMBER'] if row['ZPHONENUMBER'] else ''
        if phone:
            # Remove common formatting characters
            phone = phone.replace('(', '').replace(')', '').replace('-', '')
            phone = phone.replace(' ', '').replace('.', '')
    
        data_list.append((display_name, email, phone))
    
    db.close()
    
    data_headers = (
        'Display Name',
        'Email',
        ('Phone Number', 'phonenumber')
    )
    
    return data_headers, data_list, db_file

@artifact_processor
def teamsUser(context):
    files_found = context.get_files_found()
    if not files_found:
        return (), [], ''
    
    data_list = []
    db_file = None
    
    for file_found in files_found:
        if file_found.endswith('.sqlite'):
            db_file = file_found
            break
    
    if not db_file:
        return (), [], files_found[0]
    
    db = open_sqlite_db_readonly(db_file)
    cursor = db.cursor()
    cursor.row_factory = sqlite3.Row
    
    cursor.execute('''
        SELECT
            datetime('2001-01-01', "ZTS_LASTSYNCEDAT" || ' seconds') as lastsyncedat,
            ZDISPLAYNAME,
            ZTELEPHONENUMBER
        FROM ZUSER
    ''')
    
    for row in cursor:
        data_list.append((
            _convert_teams_timestamp(row['lastsyncedat']),
            row['ZDISPLAYNAME'] if row['ZDISPLAYNAME'] else '',
            row['ZTELEPHONENUMBER'] if row['ZTELEPHONENUMBER'] else ''
        ))
    
    db.close()
    
    data_headers = (
        ('Timestamp Last Sync', 'datetime'),
        'Display Name',
        ('Phone Number', 'phonenumber')
    )
    
    return data_headers, data_list, db_file

@artifact_processor
def teamsCalls(context):
    files_found = context.get_files_found()
    if not files_found:
        return (), [], ''
    
    data_list = []
    db_file = None
    
    for file_found in files_found:
        if file_found.endswith('.sqlite'):
            db_file = file_found
            break
    
    if not db_file:
        return (), [], files_found[0]
    
    db = open_sqlite_db_readonly(db_file)
    cursor = db.cursor()
    cursor.row_factory = sqlite3.Row
    
    cursor.execute('''
        SELECT
            ZCOMPOSETIME,
            ZFROM,
            ZIMDISPLAYNAME,
            ZCONTENT,
            ZPROPERTIES
        FROM ZSMESSAGE
        JOIN ZMESSAGEPROPERTIES ON ZSMESSAGE.ZTSID = ZMESSAGEPROPERTIES.ZTSID
        WHERE ZPROPERTIES IS NOT NULL
        ORDER BY ZCOMPOSETIME
    ''')
    
    for row in cursor:
        plist = get_plist_content(row['ZPROPERTIES'])
        if not isinstance(plist, dict):
            continue

        if 'call-log' not in plist:
            continue

        try:
            if isinstance(plist['call-log'], dict):
                datacalls = plist['call-log']
            else:
                datacalls = json.loads(plist['call-log'])

            call_start = _convert_teams_timestamp(datacalls.get('startTime'))
            call_connect = _convert_teams_timestamp(datacalls.get('connectTime'))
            call_end = _convert_teams_timestamp(datacalls.get('endTime'))

            data_list.append((
                call_start,
                call_connect,
                call_end,
                datacalls.get('callDirection', ''),
                datacalls.get('callType', ''),
                datacalls.get('callState', ''),
                datacalls.get('originator', ''),
                datacalls.get('target', ''),
                datacalls.get('originatorParticipant', {}).get('displayName', ''),
                datacalls.get('targetParticipant', {}).get('displayName', '')
            ))
        except (AttributeError, IndexError, KeyError, TypeError, ValueError) as ex:
            logfunc(f'Error processing call log data: {ex} - Data: {plist["call-log"]}')
    
    db.close()
    
    data_headers = (
        ('Call Start', 'datetime'),
        ('Call Connect', 'datetime'),
        ('Call End', 'datetime'),
        'Call Direction',
        'Call Type',
        'Call State',
        'Call Originator',
        'Call Target',
        'Call Originator Name',
        'Call Target Name'
    )
    
    return data_headers, data_list, db_file

@artifact_processor
def teamsLocations(context):
    files_found = context.get_files_found()
    if not files_found:
        return (), [], ''
    
    data_list = []
    db_file = None
    
    for file_found in files_found:
        if file_found.endswith('.sqlite'):
            db_file = file_found
            break
    
    if not db_file:
        return (), [], files_found[0]
    
    db = open_sqlite_db_readonly(db_file)
    cursor = db.cursor()
    cursor.row_factory = sqlite3.Row
    
    cursor.execute('''
        SELECT
            ZCOMPOSETIME,
            ZFROM,
            ZIMDISPLAYNAME,
            ZCONTENT,
            ZPROPERTIES
        FROM ZSMESSAGE
        JOIN ZMESSAGEPROPERTIES ON ZSMESSAGE.ZTSID = ZMESSAGEPROPERTIES.ZTSID
        WHERE ZPROPERTIES IS NOT NULL
        ORDER BY ZCOMPOSETIME
    ''')
    
    for row in cursor:
        compose_time = _convert_teams_timestamp(row['ZCOMPOSETIME'])
        plist = get_plist_content(row['ZPROPERTIES'])
        if not isinstance(plist, dict):
            continue

        if 'cards' not in plist:
            continue

        try:
            cards = json.loads(plist['cards'])
            card = cards[0]['content']['body'][0]

            card_url = card.get('selectAction', {}).get('url', '')
            card_title = card.get('selectAction', {}).get('title', '')
            card_text = cards[0]['content']['body'][1].get('text', '')
            card_url2 = card.get('url', '')

            card_lat = None
            card_long = None
            card_expires = None
            card_devid = None

            if card.get('id'):
                try:
                    id_content = json.loads(card['id'])
                    card_lat = id_content.get('latitude')
                    card_long = id_content.get('longitude')
                    expires_ms = id_content.get('expiresAt')
                    if expires_ms:
                        card_expires = datetime.datetime.fromtimestamp(
                            expires_ms / 1000,
                            tz=datetime.timezone.utc
                        )
                    card_devid = id_content.get('deviceId')
                except (AttributeError, TypeError, ValueError, OverflowError, OSError) as ex:
                    logfunc(f'Error processing card ID data: {ex}')

            data_list.append((
                compose_time,
                card_expires,
                row['ZFROM'] if row['ZFROM'] else '',
                row['ZIMDISPLAYNAME'] if row['ZIMDISPLAYNAME'] else '',
                row['ZCONTENT'] if row['ZCONTENT'] else '',
                card_url,
                card_title,
                card_text,
                card_url2,
                card_lat,
                card_long,
                card_devid
            ))
        except (AttributeError, IndexError, KeyError, TypeError, ValueError) as ex:
            logfunc(f'Error processing card data: {ex}')
    
    db.close()
    
    data_headers = (
        ('Timestamp', 'datetime'),
        ('Card Expires', 'datetime'),
        'Sender',
        'Display Name',
        'Content',
        'Card URL',
        'Card Title',
        'Card Text',
        'Card URL2',
        'Latitude',
        'Longitude',
        'Device ID'
    )
    
    return data_headers, data_list, db_file
    
