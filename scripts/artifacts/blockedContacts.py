__artifacts_v2__ = {
    "blockedContacts": {
        "name": "Blocked contacts",
        "description": "Lists the phone numbers and email addresses in the block list stored in "
                       "com.apple.cmfsyncagent.plist",
        "author": "@JohannPLW, Claude",
        "creation_date": "2023-12-08",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": ("One row per entry in the block list. Block List Revision Timestamp is one value stored "
                 "for the whole list (__kCMFBlockListStoreRevisionTimestampKey), shown in UTC and repeated"
                 " on every row. On the images named below it is the only time stored with the block list,"
                 " so it gives a date to compare with other activity. It does not show when any one entry "
                 "was blocked, and which event it marks is not established. On adams_iphone12mini, "
                 "hickman_ios14, hickman_ios15 and iphone11_ios17 the entries hold no time of their own, "
                 "and Country Code is a stored two-letter code, not a dialing prefix."),
        "paths": ('*/mobile/Library/Preferences/com.apple.cmfsyncagent.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user-x",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 5 rows",
            "hickman_ios14": "iOS 14.3 | 5 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | 5 rows",
        }
    }
}

from datetime import datetime

from scripts.ilapfuncs import artifact_processor, convert_plist_date_to_utc, get_file_path, \
    get_plist_file_content

@artifact_processor
def blockedContacts(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "com.apple.cmfsyncagent.plist")
    data_list = []

    pl = get_plist_file_content(source_path)
    if not pl or not isinstance(pl, dict):
        return (), [], source_path or ''
    block_list = pl.get('__kCMFBlockListStoreTopLevelKey', {})
    revision_time = block_list.get('__kCMFBlockListStoreRevisionTimestampKey')
    revision_time = convert_plist_date_to_utc(revision_time) if isinstance(revision_time, datetime) else ''
    for item in block_list.get('__kCMFBlockListStoreArrayKey', []):
        type_key = item.get('__kCMFItemTypeKey', '')
        phone_number = email = country_code = ''
        if type_key == 0:
            phone_number = item.get('__kCMFItemPhoneNumberUnformattedKey', '')
            country_code = item.get('__kCMFItemPhoneNumberCountryCodeKey', '')
        elif type_key == 1:
            email = item.get('__kCMFItemEmailUnformattedKey', '')
        data_list.append((revision_time, phone_number, country_code, email))

    data_headers = (('Block List Revision Timestamp', 'datetime'), ('Phone Number', 'phonenumber'),
                    'Country Code', 'Email')
    return data_headers, data_list, source_path
