__artifacts_v2__ = {
    'appleAccountDeviceList': {
        'name': 'Apple Account - Device List',
        'description': 'Rows of the device_list table in the Apple authentication daemon (akd) '
                       'database, with device name, model, OS, serial number, the trusted flag '
                       'and the circle status value',
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-07-29',
        'last_update_date': '2026-12-25',
        'requirements': 'none',
        'category': 'Accounts & Credentials',
        'notes': ("The list is a copy kept by akd. Whether it matches the account state at extraction time "
                 "is not established. Last Cache Updated is the device clock time when akd saved the row, "
                 "and Last Updated is the lastUpdatedDate value that came with the list (decompiled akd, "
                 "iOS 18.2, "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AuthKit.m#L54725-L55160)."
                 " Which event Last Updated marks is not established, and it should not be read as the "
                 "last time the device was used. Both are stored as Unix seconds and shown in UTC without "
                 "the fraction of a second. Trusted shows a stored 1 as Yes and 0 as No, and any other "
                 "value as stored. Circle Status is shown as stored. AuthKit reads it as a yes or no value"
                 " named inCircle "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AKRemoteDevice.m#L192-L201)."
                 " Which circle is meant is not established. machineId, colorCode, coverGlassColorCode, "
                 "backingColorCode, housingColorCode and enclosureColorCode are the names in Apple's "
                 "AuthKit code, with the database column in brackets. Class AKRemoteDevice reads the keys "
                 "mid, dc, clcg, clbg, clhs and dec into properties of those names (decompiled iOS 18.2, "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AKRemoteDevice.m#L143-L261)."
                 " akd saves these properties (same version, "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AuthKit.m#L54803-L55072)"
                 " in the order of the columns in its insert statement (iOS 27.0, "
                 "https://github.com/blacktop/ipsw-diffs/blob/f2051b9dfd7c5dd8f5112e6a86f5e054bf6db99a/iOS/27_0_24A437_vs_27_2_24B5084k/MACHOS/filesystem/System/Library/PrivateFrameworks/AuthKit.framework/akd.md?plain=1#L570)."
                 " The values in these six columns are shown as stored. No source was found for the color "
                 "a code stands for, or for what machineId identifies. IMEI is read from the phones list "
                 "in additional_info, which is shown in full in Additional Info. It is blank when no IMEI "
                 "is stored there."),
        'paths': ('*/mobile/Library/Application Support/com.apple.akd/devicelist.db*',),
        'output_types': 'standard',
        'artifact_icon': 'devices',
        'sample_data': {
            'hc_ios18_7': 'iOS 18.7.8 | 1 row',
            'adams_iphone12mini': 'iOS 17.1.1 | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | 2 rows',
            'falken_ios26': 'iOS 26.2.1 | 3 rows',
            'fsfull002_ios17': 'iOS 17.1 | 0 rows',
            'hc_ios26': 'iOS 26.5.2 | 2 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 1 row',
            'iphone12_ios18': 'iOS 18.7 | 2 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 2 rows',
        },
    },
    'appleAccountDeletedDeviceList': {
        'name': 'Apple Account - Deleted Device List',
        'description': "Rows of the deleted_device_list table in the Apple authentication daemon "
                       "(akd) database, with deleted date and last updated date read as Unix "
                       "seconds and the reason as stored",
        'author': '@AlexisBrignoni, Claude',
        'creation_date': '2026-07-29',
        'last_update_date': '2026-12-25',
        'requirements': 'none',
        'category': 'Accounts & Credentials',
        'notes': (
            'Reason Code is the stored integer. AuthKit reads this value into a property named '
            'removalReason '
            '(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AKRemoteDevice.m#L322-L330). '
            'No source for its values was found. Deleted and Last Updated are written as Unix '
            'seconds by akd (decompiled iOS 18.2, '
            'https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AuthKit.m#L41227-L41334) '
            'and are shown in UTC. The table was empty or absent on the images listed in '
            'sample_data, so this reading was not exercised on real data. akd also deletes old '
            'entries from this table, with a limit of 14 days when the account supplies no other '
            'value (decompiled iOS 18.2, '
            'https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AuthKit.m#L41594-L41640). '
            'Which date it compares is not visible in the decompiled code. An empty table or a '
            'missing device does not show that no device was removed. machineId is the name in '
            "Apple's AuthKit code, with the database column in brackets. Class AKRemoteDevice reads "
            'the key mid into a property named machineId (decompiled iOS 18.2, '
            'https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AKRemoteDevice.m#L143-L153). '
            'akd passes machineId as the first value when it saves a deleted device (same version, '
            'https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/AuthKit.framework/AuthKit.m#L41227-L41334), '
            'and mid is the first column of this table. No source was found for what machineId '
            'identifies.'),
        'paths': ('*/mobile/Library/Application Support/com.apple.akd/devicelist.db*',),
        'output_types': 'standard',
        'artifact_icon': 'device-mobile-off',
        'sample_data': {
            'hc_ios18_7': 'iOS 18.7.8 | 0 rows',
            'adams_iphone12mini': 'iOS 17.1.1 | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | 0 rows',
            'falken_ios26': 'iOS 26.2.1 | 0 rows',
            'fsfull002_ios17': 'iOS 17.1 | 0 rows',
            'hc_ios26': 'iOS 26.5.2 | 0 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 0 rows',
            'iphone12_ios18': 'iOS 18.7 | 0 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 0 rows',
        },
    },
}

import json

from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_sqlite_db_records, does_table_exist_in_db, convert_unix_ts_to_utc


def _decode_additional_info(blob):
    """Return (imei list, raw text) for the additional_info column.

    On the tested image the blob is UTF-8 JSON of the form
    {"phones": [{"imei": "...", "slotID": 1}]}. Anything that does not decode
    as JSON is passed through as text so nothing is silently dropped.
    """
    if not blob:
        return '', ''
    if isinstance(blob, bytes):
        text = blob.decode('utf-8', 'replace')
    else:
        text = str(blob)
    try:
        parsed = json.loads(text)
    except (ValueError, TypeError):
        return '', text
    imeis = []
    if isinstance(parsed, dict):
        for phone in parsed.get('phones') or []:
            if isinstance(phone, dict) and phone.get('imei'):
                imeis.append(str(phone['imei']))
    return ', '.join(imeis), text


def _yes_no(value):
    """Render the 0/1 flag columns, leaving anything unexpected as stored."""
    if value == 1:
        return 'Yes'
    if value == 0:
        return 'No'
    return value


@artifact_processor
def appleAccountDeviceList(context):
    source_path = get_file_path(context.get_files_found(), 'devicelist.db')
    data_list = []
    data_headers = (
        ('Last Updated', 'datetime'), ('Last Cache Updated', 'datetime'), 'Device Name',
        'Model', 'OS', 'OS Version', 'Build Number', 'Serial Number', 'IMEI', 'Trusted',
        'Circle Status', 'Services', 'machineId (mid)', 'altDSID', 'colorCode (dc)',
        'coverGlassColorCode (clcg)', 'backingColorCode (clbg)', 'housingColorCode (clhs)',
        'enclosureColorCode (dec)', 'Additional Info')
    if not source_path:
        return data_headers, data_list, ''

    query = '''
    SELECT last_updated_date, last_cache_updated_date, name, model, os, os_version,
           build_number, serial_number, additional_info, trusted, circle_status, services,
           mid, altDSID, dc, clcg, clbg, clhs, dec
    FROM device_list
    ORDER BY last_updated_date
    '''

    for record in get_sqlite_db_records(source_path, query):
        imei, additional_info = _decode_additional_info(record['additional_info'])
        data_list.append((
            convert_unix_ts_to_utc(record['last_updated_date']),
            convert_unix_ts_to_utc(record['last_cache_updated_date']),
            record['name'],
            record['model'],
            record['os'],
            record['os_version'],
            record['build_number'],
            record['serial_number'],
            imei,
            _yes_no(record['trusted']),
            record['circle_status'],
            record['services'],
            record['mid'],
            record['altDSID'],
            record['dc'],
            record['clcg'],
            record['clbg'],
            record['clhs'],
            record['dec'],
            additional_info,
        ))

    return data_headers, data_list, source_path


@artifact_processor
def appleAccountDeletedDeviceList(context):
    source_path = get_file_path(context.get_files_found(), 'devicelist.db')
    data_list = []
    data_headers = (
        ('Deleted', 'datetime'), ('Last Updated', 'datetime'), 'Reason Code',
        'machineId (mid)', 'altDSID')
    if not source_path or not does_table_exist_in_db(source_path, 'deleted_device_list'):
        return data_headers, data_list, source_path

    query = '''
    SELECT deleted_date, last_updated_date, reason, mid, altDSID
    FROM deleted_device_list
    ORDER BY deleted_date
    '''

    for record in get_sqlite_db_records(source_path, query):
        data_list.append((
            convert_unix_ts_to_utc(record['deleted_date']),
            convert_unix_ts_to_utc(record['last_updated_date']),
            record['reason'],
            record['mid'],
            record['altDSID'],
        ))

    return data_headers, data_list, source_path
