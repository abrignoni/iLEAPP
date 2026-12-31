__artifacts_v2__ = {
    "burnerCache_accounts": {
        "name": "Burner Cache Accounts",
        "description": "Account entries from server responses the Burner app cached in Cache.db.",
        "author": "@djangofaiola",
        "version": "0.3",
        "creation_date": "2024-03-05",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows are read from server responses the app cached in Cache.db (cfurl_cache_response "
                 "and cfurl_cache_receiver_data) and in the fsCachedData folder. Each cached response "
                 "that matches adds its entries, with no de-duplication, so the same account can "
                 "appear in more than one row and the row count is not a count of accounts. Last "
                 "updated and Created are the lastUpdatedDate and dateCreated values, read as Unix "
                 "milliseconds and shown in UTC to the second. Total Number Burners is the response's "
                 "totalNumberBurners value as stored and should not be read as the number of burners "
                 "the account holds now. The responses also carry appVersion, platform, credits, "
                 "lifetimeSubscriptions, pushToken and voipPushToken values and, in the register "
                 "response of hickman_ios15 and iphone11_ios17, a token value; these are not reported. "
                 "Reference: Django Faiola, 'iOS Burner - Cache.db', "
                 "https://djangofaiola.blogspot.com/2024/03/ios-burner-cachedb.html, and 'iOS Burner - "
                 "Update', https://djangofaiola.blogspot.com/2024/09/ios-burner-update.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/com.adhoclabs.burner/Cache.db*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Source file name", "Location" ],
        "artifact_icon": "user",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Burner: Second Phone Number 5.4.11 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | Burner - 2nd Phone Number 4.0.18 | 2 rows",
            "hickman_ios14": "iOS 14.3 | Burner - Private Phone Line 4.3.3 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | Burner: Second Phone Number 5.3.8 | 2 rows",
        }
    },
    "burnerCache_contacts": {
        "name": "Burner Cache Contacts",
        "description": "Contact entries from server responses the Burner app cached in Cache.db.",
        "author": "@djangofaiola",
        "version": "0.3",
        "creation_date": "2024-03-05",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows are read from server responses the app cached in Cache.db (cfurl_cache_response "
                 "and cfurl_cache_receiver_data) and in the fsCachedData folder. Each cached response "
                 "that matches adds its entries, with no de-duplication, so the same contact can "
                 "appear in more than one row and the row count is not a count of contacts. Created is "
                 "the dateCreated value, read as Unix milliseconds and shown in UTC to the second. "
                 "Full name is the entry's name value, which held a phone number on 2 rows of "
                 "hickman_ios13 and 2 of hickman_ios14. Verified, Blocked and Muted read No when the "
                 "response carries a false value or no value. Notes is the entry's notes value, with "
                 "an object or list shown as JSON text and an empty one as blank; it was an empty "
                 "object on all 11 entries of the images in sample_data. Each entry also carries a "
                 "lastUpdatedDate value, which is not reported. Reference: Django Faiola, 'iOS Burner "
                 "- Cache.db', https://djangofaiola.blogspot.com/2024/03/ios-burner-cachedb.html, and "
                 "'iOS Burner - Update', "
                 "https://djangofaiola.blogspot.com/2024/09/ios-burner-update.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/com.adhoclabs.burner/Cache.db*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Source file name", "Location" ],
        "artifact_icon": "users",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Burner: Second Phone Number 5.4.11 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | Burner - 2nd Phone Number 4.0.18 | 3 rows",
            "hickman_ios14": "iOS 14.3 | Burner - Private Phone Line 4.3.3 | 4 rows",
            "hickman_ios15": "iOS 15.3.1 | Burner: Second Phone Number 5.3.8 | 2 rows",
        }
    },
    "burnerCache_numbers": {
        "name": "Burner Cache Numbers",
        "description": "Burner number entries from server responses the Burner app cached in Cache.db.",
        "author": "@djangofaiola",
        "version": "0.3",
        "creation_date": "2024-03-05",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows are read from server responses the app cached in Cache.db (cfurl_cache_response "
                 "and cfurl_cache_receiver_data) and in the fsCachedData folder. Each cached response "
                 "that matches adds its entries, with no de-duplication, so the same number can appear "
                 "in more than one row and the row count is not a count of numbers. Created is the "
                 "dateCreated value, read as Unix milliseconds and shown in UTC to the second. Burner "
                 "number is the phoneNumber value or, where the response has none, phoneNumberId. User "
                 "ID is taken from the request URL when the entry has none. Version is the version "
                 "value as stored, and its meaning is not established. Notifications, Inbound caller "
                 "ID, In-App calling (VoIP) and Auto-reply enabled labels are this module's reading of "
                 "the response values and fall to Off, Burner Number, Standard Voice and No when the "
                 "value is absent. In the settings format any incomingCallNumberDisplay value other "
                 "than BurnerNumber is shown as Caller Number. Burner Expiration is the entry's "
                 "expirationDate, read as Unix milliseconds and shown in UTC to the second; what "
                 "happens to the number at that time is not established. In the two Remaining/Total "
                 "columns a value the response does not carry is left blank. Phone number is filled "
                 "from the user ids the accounts artifact of this module collected and is blank when "
                 "that artifact did not run earlier in the same session or when no cached account "
                 "response holds that user id. Reference: Django Faiola, 'iOS Burner - Cache.db', "
                 "https://djangofaiola.blogspot.com/2024/03/ios-burner-cachedb.html, and 'iOS Burner - "
                 "Update', https://djangofaiola.blogspot.com/2024/09/ios-burner-update.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/com.adhoclabs.burner/Cache.db*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Source file name", "Location" ],
        "artifact_icon": "phone",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Burner: Second Phone Number 5.4.11 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | Burner - 2nd Phone Number 4.0.18 | 3 rows",
            "hickman_ios14": "iOS 14.3 | Burner - Private Phone Line 4.3.3 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | Burner: Second Phone Number 5.3.8 | 1 row",
        }
    },
    "burnerCache_messages": {
        "name": "Burner Cache Messages",
        "description": "Message entries from server responses the Burner app cached in Cache.db.",
        "author": "@djangofaiola",
        "version": "0.3",
        "creation_date": "2024-03-05",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows are read from server responses the app cached in Cache.db (cfurl_cache_response "
                 "and cfurl_cache_receiver_data) and in the fsCachedData folder. Each cached response "
                 "that matches adds its entries, with no de-duplication, so the same message can "
                 "appear in more than one row and the row count is not a count of messages. Date "
                 "Created is the entry's dateCreated value read as Unix milliseconds and shown in UTC "
                 "to the second. It is used for incoming and outgoing messages, calls and voicemail "
                 "alike, so it is not labeled a send time. Direction, Read, Message type and the call "
                 "texts in the Message column are this module's reading of the response values, "
                 "following the cited research. A direction or type value with no label is shown as "
                 "stored, and Picture is given to any text-type entry that has a media URL. Read shows "
                 "Not read when the value is false or absent. When the direction is not incoming, "
                 "Sender is the burner number and Recipient the contact. Names beside numbers are "
                 "filled from the other artifacts of this module; when those did not run earlier in "
                 "the same session the contact shows only the stored phone number and the burner "
                 "number is blank. A contact that no cached contact list holds is also shown without a "
                 "name. The burner number is also blank when no cached burner list holds the entry's "
                 "burner ID, as on 16 of the 34 rows of iphone11_ios17; Burner ID is the stored value "
                 "and still tells those burners apart. Call Duration and Voicemail Duration are shown "
                 "as stored. Two response formats were seen: on iphone11_ios17 the keys are named "
                 "durationMinutes and durationSeconds, and on the other images in sample_data they are "
                 "named duration and messageDuration, which do not state a unit. On those images "
                 "duration was set only on completed calls and messageDuration only on voicemail "
                 "entries, which is the basis for the column each is shown in. The entries also carry "
                 "a lastUpdatedDate value and, for voicemail on iphone11_ios17, its own created and "
                 "updated times; these are not reported. Media is filled only when the cache holds the "
                 "file for the row, and Media URL is the stored remote address (6 of the 15 rows with "
                 "a Media URL have no Media). Thread is the contact's number, with a "
                 "name where one was found. Conversation Key is the Burner ID and the Thread value joined "
                 "by a colon, and the conversation view groups by it, so entries with one contact under "
                 "two Burner IDs are two conversations. One number shown with different names is also "
                 "more than one conversation. A part with no value is left empty. iphone11_ios17 holds "
                 "entries under two Burner IDs, each with a different contact number, and hickman_ios13, "
                 "hickman_ios14 and hickman_ios15 each hold one Burner ID, so one contact under two "
                 "Burner IDs was not seen. Thread and conversation list "
                 "responses are not read. Source file name lists the database, the fsCachedData file "
                 "holding the response and the file holding the row's media, where there is one. "
                 "Reference: Django Faiola, 'iOS Burner - Cache.db', "
                 "https://djangofaiola.blogspot.com/2024/03/ios-burner-cachedb.html, and 'iOS Burner - "
                 "Update', https://djangofaiola.blogspot.com/2024/09/ios-burner-update.html",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/com.adhoclabs.burner/Cache.db*',
                  '*/Library/Caches/com.adhoclabs.burner/fsCachedData/*'),
        "output_types": [ "lava", "html", "tsv", "timeline" ],
        "html_columns": [ "Media URL", "Source file name", "Location" ],
        "artifact_icon": "message-circle",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | Burner: Second Phone Number 5.4.11 | 34 rows",
            "hickman_ios13": "iOS 13.3.1 | Burner - 2nd Phone Number 4.0.18 | 9 rows",
            "hickman_ios14": "iOS 14.3 | Burner - Private Phone Line 4.3.3 | 12 rows",
            "hickman_ios15": "iOS 15.3.1 | Burner: Second Phone Number 5.3.8 | 18 rows",
        },
        "data_views": {
            "conversation": {
                "directionSentValue": "Outgoing",
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Thread",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "timeColumn": "Date Created",
                "senderColumn": "Sender",
                "mediaColumn": "Media",
                "extraColumns": ["Burner ID"]
            }
        }
    }
}

from urllib.parse import urlparse, urlunparse
import json
import re
import sqlite3
from pathlib import Path
from scripts.ilapfuncs import get_file_path, open_sqlite_db_readonly, lava_get_full_media_info, \
    convert_unix_ts_to_utc, check_in_media, check_in_embedded_media, artifact_processor, logfunc
from scripts.html_safe import esc, safe_join, safe_url
from scripts.context import Context


# <id or phone number, phone number (display name)> shared across the artifacts below.
# NOTE: accounts/contacts/numbers populate entries that numbers/messages read,
# so ID-to-number resolution is richer when artifacts run in file order;
# readers fall back to raw IDs when an entry is missing.
burner_uid_map = {}
# constants
LINE_BREAK = '\n'
COMMA_SEP = ', '
HTML_LINE_BREAK = '<br>'
HTML_HORZ_RULE = '<hr>'
# Cache.db query
BURNER_CACHE_DB_QUERY = '''
    SELECT
        crd.entry_ID,
        cr.request_key,
        crd.isDataOnFS,
        crd.receiver_data
    FROM cfurl_cache_response AS "cr"
    LEFT JOIN cfurl_cache_receiver_data AS "crd" ON (cr.entry_ID = crd.entry_ID)
    WHERE cr.request_key REGEXP "{0}"
    '''


def get_sqlite_db_records_regexpr(file_path, query, attach_query=None, regexpr=None):
    """Rows of query against the store, with a REGEXP function when regexpr is set.

    A store that does not open, or a query that fails, is logged and gives no rows. It used
    to give None, which every caller iterates, so a Cache.db without the expected tables
    stopped the artifact with a TypeError. The connection is closed once the rows are read.
    """
    file_path = str(file_path)
    db = open_sqlite_db_readonly(file_path)
    if not bool(db):
        return []

    try:
        # regexp() user function
        if bool(regexpr):
            db.create_function('regexp', 2, lambda x, y: 1 if re.search(x,y) else 0)

        cursor = db.cursor()
        if bool(attach_query):
            cursor.execute(attach_query)
        cursor.execute(query)
        return cursor.fetchall()

    except (sqlite3.OperationalError, sqlite3.ProgrammingError) as e:
        logfunc(f"Error with {file_path}:")
        logfunc(f" - {str(e)}")
        return []

    finally:
        db.close()


def get_json_file_content(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except Exception as e:  # pylint: disable=broad-exception-caught
        logfunc(f"Error reading file {file_path}: {str(e)}")
        return None


def get_json_content(data):
    try:
        return json.loads(data)
    except Exception as e:  # pylint: disable=broad-exception-caught
        logfunc(f"Unexpected error reading json data: {str(e)}")
        return {}


def _device_relative(path):
    """A path as it sits in the evidence: extraction relative, no leading slash.

    The seeker stages every file under <report folder>/data/<extraction relative
    path>, whatever the input type, so stripping that prefix is what makes this
    work the same for a zip, a tar, an iTunes backup and a directory. A media
    item's recorded source path is already the evidence path, for every input
    type, so it only loses its leading slash here.
    """
    text = Context.get_relative_path(Path(str(path)).as_posix()).replace('\\', '/')
    return text.lstrip('/')


# device path/local path
def get_device_file_path(file_path, seeker):
    """Where this file sits in the evidence, for the Source file name column.

    Callers pass either a staged path or a media item's recorded source_path.
    file_infos is keyed by the staged path, so a hit means the first kind and a
    miss means the second; both reduce the same way.

    Previously this returned the staged path whenever it could not find
    '/private/', which published the examiner's own report folder in the report
    and never fired at all on an image whose root is not /private.
    """
    if not file_path:
        return file_path

    file_info = seeker.file_infos.get(file_path) if seeker else None
    return _device_relative(file_info.source_path if file_info else file_path)


def get_cache_db_fs_path(data, file_found, seeker):
    if bool(data):
        # */<GUID>/Library/Caches/com.adhoclabs.burner/fsCachedData/<data>
        search_filter = Path('*').joinpath(*Path(file_found).parts[-5:-1], 'fsCachedData', data)
        json_file = seeker.search(search_filter, return_on_first_hit=True)
        return json_file
    else:
        return None


# unordered list
def unordered_list(values, html_format=False):
    if not bool(values):
        return None

    # HTML path: escape each evidence value; plain/TSV path left unescaped by design.
    if html_format:
        return safe_join(values, HTML_LINE_BREAK)
    return LINE_BREAK.join(values)


# remaining/total pair; a value the response does not carry stays blank
def remaining_total(remaining, total):
    if remaining is None and total is None:
        return ''
    return f"{'' if remaining is None else remaining}/{'' if total is None else total}"


# generic url
def generic_url(value, html_format=False):
    # default
    result = None

    if bool(value) and (value != 'null'):
        u = urlparse(value)
        # 0=scheme, 2=path
        if not bool(u.scheme) and u.path.startswith('www'):
            u = u._replace(scheme='http')
        url = urlunparse(u)
        # HTML path: build a scheme-checked, escaped anchor so a crafted media
        # URL cannot inject markup/script or a javascript:/data: link; plain path
        # returns the raw URL.
        result = safe_url(url, value) if html_format else url

    return result


# accounts
@artifact_processor
def burnerCache_accounts(context):
    files_found = context.get_files_found()
    seeker = context.get_seeker()

    data_headers = (
        ('Last updated', 'datetime'),
        ('Created', 'datetime'),
        ('Phone number', 'phonenumber'),
        'Country code',
        'Carrier name',
        'Total Number Burners (as stored)',
        'User ID',
        'Source file name',
        'Location'
    )
    data_list = []
    data_list_html = []
    device_file_paths = []
    file_found = get_file_path(files_found, "Cache.db")
    device_file_path = get_device_file_path(file_found, seeker)

    # get account
    def get_account(account):
        acc_ref = account.get('user')
        if not bool(acc_ref):
            acc_ref = account

        # last updated date
        last_updated = convert_unix_ts_to_utc(acc_ref.get('lastUpdatedDate'))
        # date created
        created = convert_unix_ts_to_utc(acc_ref.get('dateCreated'))
        # phone number
        phone_number = acc_ref.get('phoneNumber', '')
        # country code
        country_code = acc_ref.get('countryCode')
        # carrier name
        carrier_name = acc_ref.get('carrierName')
        # total number burners
        total_number_burners = acc_ref.get('totalNumberBurners')
        # user id
        user_id = acc_ref.get('id')
        if bool(user_id):
            burner_uid_map[user_id] = phone_number

        # out values
        return last_updated, created, phone_number, country_code, carrier_name, total_number_burners, user_id


    query = BURNER_CACHE_DB_QUERY.format(r'https:\/\/phoenix\.burnerapp\.com(\/v\d)?(\/register(\/phone)?$|\/user\/[a-fA-F\d-]{36}\/token)')
    db_records = get_sqlite_db_records_regexpr(file_found, query, regexpr=True)
    for record in db_records:
        db_device_file_paths = [ device_file_path ]

        # from file?
        isDataOnFS = bool(record[2])
        # from FS
        if isDataOnFS:
            fs_cached_data_path = get_cache_db_fs_path(record[3], file_found, seeker)
            json_data = get_json_file_content(fs_cached_data_path)
            if bool(fs_cached_data_path): db_device_file_paths.append(get_device_file_path(fs_cached_data_path, seeker))
        # from BLOB
        else:
            json_data = get_json_content(record[3])

        device_file_paths = db_device_file_paths

        # accounts
        if isinstance(json_data, (list, tuple)):
            for i in range(0, len(json_data)):
                device_file_paths = db_device_file_paths

                account = json_data[i]
                if not bool(account):
                    continue

                # account
                last_updated, created, phone_number, country_code, carrier_name, total_number_burners, user_id = get_account(account)
        
                # source file name
                device_file_paths = dict.fromkeys(device_file_paths)
                source_file_name = unordered_list(device_file_paths)
                source_file_name_html = unordered_list(device_file_paths, html_format=True)
                # location
                location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
                location.append(f"{record[3]}[{i}]" if isDataOnFS else f"receiver_data[{i}]")
                location = COMMA_SEP.join(location)

                # html row
                data_list_html.append((last_updated, created, phone_number, country_code, carrier_name, total_number_burners, user_id, source_file_name_html, esc(location)))
                # lava row
                data_list.append((last_updated, created, phone_number, country_code, carrier_name, total_number_burners, user_id, source_file_name, location))
        # account
        elif isinstance(json_data, dict):
            # account
            last_updated, created, phone_number, country_code, carrier_name, total_number_burners, user_id = get_account(json_data)
            
            # source file name
            device_file_paths = dict.fromkeys(device_file_paths)
            source_file_name = unordered_list(device_file_paths)
            source_file_name_html = unordered_list(device_file_paths, html_format=True)
            # location
            location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
            location.append(f"{record[3]}" if isDataOnFS else "receiver_data")
            location = COMMA_SEP.join(location)

            # html row
            data_list_html.append((last_updated, created, phone_number, country_code, carrier_name, total_number_burners, user_id, source_file_name_html, esc(location)))
            # lava row
            data_list.append((last_updated, created, phone_number, country_code, carrier_name, total_number_burners, user_id, source_file_name, location))

    return data_headers, (data_list, data_list_html), file_found


# contacts
@artifact_processor
def burnerCache_contacts(context):
    files_found = context.get_files_found()
    seeker = context.get_seeker()

    data_headers = (
        ('Created', 'datetime'),
        ('Phone number', 'phonenumber'),
        'Full name',
        'Notes',
        'Verified',
        'Blocked',
        'Muted',
        'Burner IDs',
        'Contact ID',
        'Source file name',
        'Location'
    )
    data_list = []
    data_list_html = []
    device_file_paths = []
    file_found = get_file_path(files_found, "Cache.db")
    device_file_path = get_device_file_path(file_found, seeker)

    # get contact
    def get_contact(contact):
        # date created
        created = convert_unix_ts_to_utc(contact.get('dateCreated'))
        # display name
        display_name = contact.get('name')
        # phone number
        phone_number = contact.get('phoneNumber')
        if bool(phone_number):
            burner_uid_map[phone_number] = f"{phone_number} ({display_name})" if bool(display_name) else phone_number            
        # other phones ???
        # notes
        notes = contact.get('notes')
        if isinstance(notes, (dict, list)):
            notes = json.dumps(notes, ensure_ascii=False) if notes else ''
        # verified
        verified = 'Yes' if bool(contact.get('verified')) else 'No'
        # blocked
        blocked = 'Yes' if bool(contact.get('blocked')) else 'No'
        # muted
        muted = 'Yes' if bool(contact.get('muted')) else 'No'
        # burner ids
        burner_ids = COMMA_SEP.join(contact.get('burnerIds', []))       
        # contact id
        contact_id = contact.get('id')
        if bool(contact_id):
            burner_uid_map[contact_id] = f"{phone_number} ({display_name})" if bool(display_name) else phone_number

        # out values
        return created, phone_number, display_name, notes, verified, blocked, muted, burner_ids, contact_id


    query = BURNER_CACHE_DB_QUERY.format(r'https:\/\/phoenix\.burnerapp\.com(\/v\d)?\/user\/[a-fA-F\d-]{36}\/contacts\?.+')
    db_records = get_sqlite_db_records_regexpr(file_found, query, regexpr=True)
    for record in db_records:
        db_device_file_paths = [ device_file_path ]

        # from file?
        isDataOnFS = bool(record[2])
        # from FS
        if isDataOnFS:
            fs_cached_data_path = get_cache_db_fs_path(record[3], file_found, seeker)
            json_data = get_json_file_content(fs_cached_data_path)
            if bool(fs_cached_data_path): db_device_file_paths.append(get_device_file_path(fs_cached_data_path, seeker))
        # from BLOB
        else:
            json_data = get_json_content(record[3])

        device_file_paths = db_device_file_paths

        # contacts
        if isinstance(json_data, (list, tuple)):
            for i in range(0, len(json_data)):
                device_file_paths = db_device_file_paths

                contact = json_data[i]
                if not bool(contact):
                    continue

                # contact
                created, phone_number, display_name, notes, verified, blocked, muted, burner_ids, contact_id = get_contact(contact)

                # source file name
                device_file_paths = dict.fromkeys(device_file_paths)
                source_file_name = unordered_list(device_file_paths)
                source_file_name_html = unordered_list(device_file_paths, html_format=True)
                # location
                location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
                location.append(f"{record[3]}[{i}]" if isDataOnFS else f"receiver_data[{i}]")
                location = COMMA_SEP.join(location)

                # html row
                data_list_html.append((created, phone_number, display_name, notes, verified, blocked, muted, burner_ids, contact_id, source_file_name_html, esc(location)))
                # lava row
                data_list.append((created, phone_number, display_name, notes, verified, blocked, muted, burner_ids, contact_id, source_file_name, location))

        # contact
        elif isinstance(json_data, dict):
            created, phone_number, display_name, notes, verified, blocked, muted, burner_ids, contact_id = get_contact(json_data)
            
            # source file name
            device_file_paths = dict.fromkeys(device_file_paths)
            source_file_name = unordered_list(device_file_paths)
            source_file_name_html = unordered_list(device_file_paths, html_format=True)
            # location
            location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
            location.append(f"{record[3]}" if isDataOnFS else "receiver_data")
            location = COMMA_SEP.join(location)

            # html row
            data_list_html.append((created, phone_number, display_name, notes, verified, blocked, muted, burner_ids, contact_id, source_file_name_html, esc(location)))
            # lava row
            data_list.append((created, phone_number, display_name, notes, verified, blocked, muted, burner_ids, contact_id, source_file_name, location))

    return data_headers, (data_list, data_list_html), file_found


# numbers
@artifact_processor
def burnerCache_numbers(context):
    files_found = context.get_files_found()
    seeker = context.get_seeker()

    data_headers = (
        ('Created', 'datetime'),
        ('Burner Expiration', 'datetime'),
        'Burner number',
        'Display name',
        'Version',
        'Notifications',
        'Inbound caller ID',
        'In-App calling (VoIP)',
        'Auto-reply enabled',
        'Auto-reply message',
        'Remaining/Total minutes',
        'Remaining/Total messages',
        ('Phone number', 'phonenumber'),
        'User ID',
        'Burner ID',
        'Source file name',
        'Location'
    )
    data_list = []
    data_list_html = []
    device_file_paths = []
    file_found = get_file_path(files_found, "Cache.db")
    device_file_path = get_device_file_path(file_found, seeker)


    # get number
    def get_number(number):
        # burner number
        burner_number = number.get('phoneNumber')
        if not bool(burner_number):
            burner_number = number.get('phoneNumberId')
        # user id
        user_id = number.get('userId')
        if not bool(user_id):
            # https://phoenix.burnerapp.com/v3/user/<user_id>/burners
            user_id = str(record[1]).split('/')[-2]
        user_phone_number = burner_uid_map.get(user_id)
        # version
        version = number.get('version')
        # date created
        created = convert_unix_ts_to_utc(number.get('dateCreated'))
        # burner expiration
        expires = convert_unix_ts_to_utc(number.get('expirationDate'))
        # entitlements, or the number itself in the older response format
        limits = number.get('entitlements') or number
        # remaining minutes/total minutes
        rt_minutes = remaining_total(limits.get('remainingMinutes'), limits.get('totalMinutes'))
        # remaining messages/total messages
        rt_texts = remaining_total(limits.get('remainingTexts'), limits.get('totalTexts'))
        # settings
        settings = number.get('settings')
        if bool(settings):
            # display name
            display_name = settings.get('name')
            # notifications
            notifications = 'On' if settings.get('notificationsEnabled') == True else 'Off'
            # inbound caller id
            inbound_caller_id = 'Burner Number' if settings.get('incomingCallNumberDisplay', 'BurnerNumber') == 'BurnerNumber' else 'Caller Number'
            # voip
            voip = 'VoIP' if settings.get('voipEnabled') == True else 'Standard Voice'
            # auto-reply message
            auto_reply_message = settings.get('autoReplyMessage')
            # defaults when no auto-reply is configured
            auto_reply_enabled = 'No'
            auto_reply_text = None
            if bool(auto_reply_message):
                # auto-reply enabled
                auto_reply_enabled = 'Yes' if auto_reply_message.get('active') == True else 'No'
                # auto-reply message
                auto_reply_text = auto_reply_message.get('text')
        else:
            # display name
            display_name = number.get('name')
            # notifications
            notifications = 'On' if number.get('notifications') == True else 'Off'
            # inbound caller id
            inbound_caller_id = 'Caller Number' if number.get('callerIdEnabled') == True else 'Burner Number'
            # voip
            voip = 'VoIP' if number.get('useSip') == True else 'Standard Voice'
            # auto-reply enabled
            auto_reply_enabled = 'Yes' if number.get('autoReplyActive') == True else 'No'
            # auto-reply message
            auto_reply_text = number.get('autoReplyText')
        # burned id
        burner_id = number.get('id')
        if bool(burner_id):
            burner_uid_map[burner_id] = f"{burner_number} ({display_name})" if bool(display_name) else burner_number

        # out values
        return created, expires, burner_number, display_name, version, notifications, inbound_caller_id, voip, \
            auto_reply_enabled, auto_reply_text, rt_minutes, rt_texts, user_phone_number, user_id, burner_id


    query = BURNER_CACHE_DB_QUERY.format(r'https:\/\/phoenix\.burnerapp\.com(\/v\d)?\/user\/[a-fA-F\d-]{36}\/burners(\/[a-fA-F\d-]{36})?$')
    db_records = get_sqlite_db_records_regexpr(file_found, query, regexpr=True)
    for record in db_records:
        db_device_file_paths = [ device_file_path ]

        # from file?
        isDataOnFS = bool(record[2])
        # from FS
        if isDataOnFS:
            fs_cached_data_path = get_cache_db_fs_path(record[3], file_found, seeker)
            json_data = get_json_file_content(fs_cached_data_path)
            if bool(fs_cached_data_path): db_device_file_paths.append(get_device_file_path(fs_cached_data_path, seeker))
        # from BLOB
        else:
            json_data = get_json_content(record[3])

        device_file_paths = db_device_file_paths

        # numbers
        if isinstance(json_data, (list, tuple)):
            for i in range(0, len(json_data)):
                device_file_paths = db_device_file_paths

                number = json_data[i]
                if not bool(number):
                    continue

                # number
                created, expires, burner_number, display_name, version, notifications, inbound_caller_id, voip, auto_reply_enabled, auto_reply_text, \
                rt_minutes, rt_texts, user_phone_number, user_id, burner_id = get_number(number)

                # source file name
                device_file_paths = dict.fromkeys(device_file_paths)
                source_file_name = unordered_list(device_file_paths)
                source_file_name_html = unordered_list(device_file_paths, html_format=True)
                # location
                location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
                location.append(f"{record[3]}[{i}]" if isDataOnFS else f"receiver_data[{i}]")
                location = COMMA_SEP.join(location)

                # html row
                data_list_html.append((created, expires, burner_number, display_name, version, notifications, inbound_caller_id, voip, auto_reply_enabled, auto_reply_text,
                                       rt_minutes, rt_texts, user_phone_number, user_id, burner_id, source_file_name_html, esc(location)))
                # lava row
                data_list.append((created, expires, burner_number, display_name, version, notifications, inbound_caller_id, voip, auto_reply_enabled, auto_reply_text,
                                  rt_minutes, rt_texts, user_phone_number, user_id, burner_id, source_file_name, location))

        # number
        elif isinstance(json_data, dict):
            created, expires, burner_number, display_name, version, notifications, inbound_caller_id, voip, auto_reply_enabled, auto_reply_text, \
            rt_minutes, rt_texts, user_phone_number, user_id, burner_id = get_number(json_data)
            
            # source file name
            device_file_paths = dict.fromkeys(device_file_paths)
            source_file_name = unordered_list(device_file_paths)
            source_file_name_html = unordered_list(device_file_paths, html_format=True)
            # location
            location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
            location.append(f"{record[3]}" if isDataOnFS else "receiver_data")
            location = COMMA_SEP.join(location)

            # html row
            data_list_html.append((created, expires, burner_number, display_name, version, notifications, inbound_caller_id, voip, auto_reply_enabled, auto_reply_text,
                                   rt_minutes, rt_texts, user_phone_number, user_id, burner_id, source_file_name_html, esc(location)))
            # lava row
            data_list.append((created, expires, burner_number, display_name, version, notifications, inbound_caller_id, voip, auto_reply_enabled, auto_reply_text,
                              rt_minutes, rt_texts, user_phone_number, user_id, burner_id, source_file_name, location))

    return data_headers, (data_list, data_list_html), file_found


# messages
@artifact_processor
def burnerCache_messages(context):
    files_found = context.get_files_found()
    seeker = context.get_seeker()

    data_headers = (
        ('Date Created', 'datetime'),
        'Direction',
        'Sender',
        'Thread',
        'Message',
        ('Media', 'media', 'height: 96px; border-radius: 5%;'),
        'Read',
        'Recipient',
        'Message type',
        'Media URL',
        'Message ID',
        'Burner ID',
        'Call Duration (as stored)',
        'Voicemail Duration (as stored)',
        'Source file name',
        'Location',
        'Conversation Key',
    )
    data_list = []
    data_list_html = []
    device_file_paths = []
    file_found = get_file_path(files_found, "Cache.db")
    device_file_path = get_device_file_path(file_found, seeker)

    # get message
    def get_message(message):
        # date created
        created = convert_unix_ts_to_utc(message.get('dateCreated'))
        # read
        read = 'Read' if bool(message.get('read')) else 'Not read'
        # state
        state = message.get('state')
        # direction
        dir_val = message.get('direction')
        if dir_val == 1:
            direction = 'Incoming'
        elif dir_val == 2:
            direction = 'Outgoing'
        else:
            direction = dir_val
        # burner id
        burner_id = message.get('burnerId', '')
        # burner number
        burner_number = burner_uid_map.get(burner_id)
        # contact id, falling back to the phone-number key the contacts artifact also stores
        contact_id = message.get('contactId', '')
        contact_temp = burner_uid_map.get(contact_id)
        if not bool(contact_temp):
            contact_temp = burner_uid_map.get(message.get('contactPhoneNumber'))
        contact_phone_number = contact_temp if bool(contact_temp) else message.get('contactPhoneNumber')
        # sender, recipient
        if dir_val == 1:
            sender = contact_phone_number
            recipient = burner_number
        else:
            sender = burner_number
            recipient = contact_phone_number
        # body
        if (dir_val == 1) and (state == 3):
            body = 'Completed incoming call'
        elif (dir_val == 2) and (state == 3):
            body = 'Completed outgoing call'
        elif (dir_val == 1) and (state == 4):
            body = 'Missed incoming call'
        elif (dir_val == 2) and (state == 4):
            body = 'Missed outgoing call'
        elif (dir_val == 1) and (state == 5):
            body = 'Missed incoming call with voicemail'
        elif (dir_val == 2) and (state == 5):
            body = 'Missed outgoing call with voicemail'
        else:
            body = message.get('message')
        # asset url
        media_ref_id = None
        media_url = message.get('assetUrl')
        voice_url = message.get('voiceUrl')
        ref_url = media_url if bool(media_url) else voice_url
        if bool(ref_url):
            for m_record in media_records:
                if m_record[1] != ref_url:
                    continue
                # isDataOnFS
                if bool(m_record[2]):
                    media_ref_id = check_in_media(m_record[3])
                else:
                    media_ref_id = check_in_embedded_media(file_found, m_record[3])
                media_item = lava_get_full_media_info(media_ref_id)
                if media_item: device_file_paths.append(get_device_file_path(media_item['source_path'], seeker))
                break
        # message type
        message_type = message.get('messageType')
        if  (message_type == 1) and (state in (3, 4)):
            message_type = 'Call'
        elif  (message_type == 1) and (state == 5):
            message_type = 'Voicemail'
        elif  (message_type == 2) and not bool(media_url):
            message_type = 'Text'
        elif  (message_type == 2):
            message_type = 'Picture'
        # message id
        message_id = message.get('id')
        # durations, as stored
        call_duration = message.get('duration')
        voicemail_duration = message.get('messageDuration')

        # out values
        return contact_phone_number, created, direction, read, sender, recipient, body, message_type, media_ref_id, ref_url, message_id, \
            burner_id, call_duration, voicemail_duration


    # get conversation
    def get_conversation(conversation):
        # date created
        created = convert_unix_ts_to_utc(conversation.get('dateCreated'))
        # read
        read = 'Read' if bool(conversation.get('read')) else 'Not read'
        # state
        state = conversation.get('state')
        # direction
        dir_val = conversation.get('direction')
        if dir_val == 'Inbound':
            direction = 'Incoming'
        elif dir_val == 'Outbound':
            direction = 'Outgoing'
        else:
            direction = dir_val
        # burner id
        burner_id = conversation.get('burnerId', '')
        # burner number
        burner_number = burner_uid_map.get(burner_id)
        # contact phone number
        contact_phone_number = conversation.get('conversation', {}).get('conversationId')
        contact_temp = burner_uid_map.get(contact_phone_number)
        if bool(contact_temp): contact_phone_number = contact_temp
        # sender, recipient
        if dir_val == 'Inbound':
            sender = contact_phone_number
            recipient = burner_number
        else:
            sender = burner_number
            recipient = contact_phone_number
        # body
        if (dir_val == 'Inbound') and (state == 'CallCompleted'):
            body = 'Completed incoming call'
        elif (dir_val == 'Outbound') and (state == 'CallCompleted'):
            body = 'Completed outgoing call'
        elif (dir_val == 'Inbound') and (state == 'CallMissed'):
            body = 'Missed incoming call'
        elif (dir_val == 'Outbound') and (state == 'CallMissed'):
            body = 'Missed outgoing call'
        elif (dir_val == 'Inbound') and (state == 'Voicemail'):
            body = 'Missed incoming call with voicemail'
        elif (dir_val == 'Outbound') and (state == 'Voicemail'):
            body = 'Missed outgoing call with voicemail'
        else:
            body = conversation.get('text')
        # media url
        media_ref_id = None
        media_url = conversation.get('mediaUrl')
        voice_url = conversation.get('voicemail', {}).get('audioUrl')
        ref_url = media_url if bool(media_url) else voice_url
        if bool(ref_url):
            for m_record in media_records:
                if m_record[1] != ref_url:
                    continue
                # isDataOnFS
                if bool(m_record[2]):
                    media_ref_id = check_in_media(m_record[3])
                else:
                    media_ref_id = check_in_embedded_media(file_found, m_record[3])
                media_item = lava_get_full_media_info(media_ref_id)
                if media_item: device_file_paths.append(get_device_file_path(media_item['source_path'], seeker))
                break
        # message type
        message_type = conversation.get('messageType')
        if  message_type == 'Voice':
            message_type = 'Voicemail' if state == 'Voicemail' else 'Call'
        elif  (message_type == 'Text') and not bool(media_url):
            message_type = 'Text'
        elif  (message_type == 'Text'):
            message_type = 'Picture'
        # message id
        message_id = conversation.get('id')
        # durations, as stored
        call_duration = (conversation.get('callDetails') or {}).get('durationMinutes')
        voicemail_duration = (conversation.get('voicemail') or {}).get('durationSeconds')

        # out values
        return contact_phone_number, created, direction, read, sender, recipient, body, message_type, media_ref_id, ref_url, message_id, \
            burner_id, call_duration, voicemail_duration



    # media
    query = BURNER_CACHE_DB_QUERY.format(r'https:\/\/s3\.amazonaws\.com\/burner-*')
    media_records = get_sqlite_db_records_regexpr(file_found, query, regexpr=True)

    # cache
    query = BURNER_CACHE_DB_QUERY.format(r'https:\/\/phoenix\.burnerapp\.com(\/v\d)?\/user\/[a-fA-F\d-]{36}(\/messages($|\?.*contactPhoneNumber=.+)|(\/burners\/[a-fA-F\d-]{36}\/conversations\/.+\/messages($|\?.*pageSize=.+)))')
    db_records = get_sqlite_db_records_regexpr(file_found, query, regexpr=True)
    for record in db_records:
        db_device_file_paths = [ device_file_path ]

        # from file?
        isDataOnFS = bool(record[2])
        # from FS
        if isDataOnFS:
            fs_cached_data_path = get_file_path(files_found, f"*{record[3]}") #get_cache_db_fs_path(record[3], file_found, seeker)
            json_data = get_json_file_content(fs_cached_data_path)
            if bool(fs_cached_data_path): db_device_file_paths.append(get_device_file_path(fs_cached_data_path, seeker))
        # from BLOB
        else:
            json_data = get_json_content(record[3])

        device_file_paths = list(db_device_file_paths)

        # messages
        if isinstance(json_data, (list, tuple)):
            for i in range(0, len(json_data)):
                # a copy per message: the media file of one message is not a source of the next
                device_file_paths = list(db_device_file_paths)

                message = json_data[i]
                if not bool(message):
                    continue

                # message
                if not bool(message.get('conversation')):
                    thread, created, direction, read, sender, recipient, body, message_type, \
                    media_ref_id, media_url, message_id, burner_id, call_duration, voicemail_duration = get_message(message)
                # conversation
                else:
                    thread, created, direction, read, sender, recipient, body, message_type, \
                    media_ref_id, media_url, message_id, burner_id, call_duration, voicemail_duration = get_conversation(message)

                conversation_key = f"{burner_id or ''}:{thread or ''}"
                media_url_html = generic_url(media_url, html_format=True)

                # source file name
                device_file_paths = dict.fromkeys(device_file_paths)
                source_file_name = unordered_list(device_file_paths)
                source_file_name_html = unordered_list(device_file_paths, html_format=True)
                # location
                location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
                location.append(f"{record[3]}[{i}]" if isDataOnFS else f"receiver_data[{i}]")
                location = COMMA_SEP.join(location)

                # html row
                data_list_html.append((
                    created,
                    direction,
                    sender,
                    thread,
                    body,
                    media_ref_id,
                    read,
                    recipient,
                    message_type,
                    media_url_html,
                    message_id,
                    burner_id,
                    call_duration,
                    voicemail_duration,
                    source_file_name_html,
                    esc(location),
                    conversation_key,
                ))
                # lava row
                data_list.append((
                    created,
                    direction,
                    sender,
                    thread,
                    body,
                    media_ref_id,
                    read,
                    recipient,
                    message_type,
                    media_url,
                    message_id,
                    burner_id,
                    call_duration,
                    voicemail_duration,
                    source_file_name,
                    location,
                    conversation_key,
                ))

        # message
        elif isinstance(json_data, dict):
            # message
            if not bool(json_data.get('conversation')):
                thread, created, direction, read, sender, recipient, body, message_type, \
                media_ref_id, media_url, message_id, burner_id, call_duration, voicemail_duration = get_message(json_data)
            # conversation
            else:
                thread, created, direction, read, sender, recipient, body, message_type, \
                media_ref_id, media_url, message_id, burner_id, call_duration, voicemail_duration = get_conversation(json_data)

            conversation_key = f"{burner_id or ''}:{thread or ''}"
            media_url_html = generic_url(media_url, html_format=True)

            # source file name
            device_file_paths = dict.fromkeys(device_file_paths)
            source_file_name = unordered_list(device_file_paths)
            source_file_name_html = unordered_list(device_file_paths, html_format=True)
            # location
            location = [ f"cfurl_cache_receiver_data (entry_ID: {record[0]})" ]
            location.append(f"{record[3]}" if isDataOnFS else "receiver_data")
            location = COMMA_SEP.join(location)

            # html row
            data_list_html.append((
                created,
                direction,
                sender,
                thread,
                body,
                media_ref_id,
                read,
                recipient,
                message_type,
                media_url_html,
                message_id,
                burner_id,
                call_duration,
                voicemail_duration,
                source_file_name_html,
                esc(location),
                conversation_key,
            ))
            # lava row
            data_list.append((
                created,
                direction,
                sender,
                thread,
                body,
                media_ref_id,
                read,
                recipient,
                message_type,
                media_url,
                message_id,
                burner_id,
                call_duration,
                voicemail_duration,
                source_file_name,
                location,
                conversation_key,
            ))

    return data_headers, (data_list, data_list_html), file_found
