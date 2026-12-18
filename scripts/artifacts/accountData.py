__artifacts_v2__ = {
    'accountData': {
        'name': 'Account Data',
        'description': 'Account records from the ZACCOUNT table of Accounts3.sqlite, each with the '
                       'description of its account type, with no filter on the account state.',
        'author': '@AlexisBrignoni',
        'creation_date': '2020-04-30',
        "last_update_date": "2026-12-18",
        'requirements': 'none',
        'category': 'Accounts & Credentials',
        'notes': 'Each ZACCOUNT row that matches a ZACCOUNTTYPE row is listed, with no filter on '
                 'account state. On dexter_ios18 and hickman_ios14 that was every ZACCOUNT row (20 '
                 'and 19). Rows with a parent account, rows stored as not active, not visible or not '
                 'authenticated, and rows with no username are all included. The active, visible and authenticated flags stored with each '
                 'account are not reported. Timestamp is the ZDATE value of the account record, '
                 'stored as seconds since 1 January 2001 UTC and shown in UTC. Which event it marks '
                 'is not established. Fractional seconds in the stored value are not shown. On '
                 'dexter_ios18 and hickman_ios14 every stored ZDATE value was distinct; several '
                 'rows show the same Timestamp because fractional seconds are not shown. Account Type Description is the description of '
                 'the account type (ZACCOUNTTYPE.ZACCOUNTTYPEDESCRIPTION), so several accounts can '
                 'share it; Account Description is the account\'s own ZACCOUNTDESCRIPTION and was '
                 'empty on most rows of dexter_ios18 and hickman_ios14. Owning Bundle ID is ZACCOUNT.ZOWNINGBUNDLEID as stored; some '
                 'values are a single word rather than a dotted bundle identifier, and the account '
                 'type\'s own owning bundle is not reported.',
        'paths': ('*/mobile/Library/Accounts/Accounts3.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'user',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | 14 rows',
            'dexter_ios18': 'iOS 18.3.2 | 20 rows',
            'felix_ios17': 'iOS 17.6.1 | 17 rows',
            'fsfull002_ios17': 'iOS 17.1 | 15 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 15 rows',
            'iphone11_ios17': 'iOS 17.3 | 19 rows',
            'iphone12_ios18': 'iOS 18.7 | 16 rows',
            'iphone14plus_ios18': 'iOS 18.0 | 16 rows',
            'otto_ios17': 'iOS 17.5.1 | 19 rows',
            'abe_ios16': 'iOS 16.5 | 16 rows',
            'felix23_ios16': 'iOS 16.5 | 17 rows',
            'hickman_ios13': 'iOS 13.3.1 | 18 rows',
            'hickman_ios14': 'iOS 14.3 | 19 rows',
            'jess_ios15': 'iOS 15.0.2 | 15 rows',
            'magnet_ios16': 'iOS 16.1.1 | 16 rows',
        }
    }
}


from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_sqlite_db_records, convert_cocoa_core_data_ts_to_utc

@artifact_processor
def accountData(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'Accounts3.sqlite')
    data_list = []

    query = '''
    SELECT
        zdate,
        zaccounttypedescription,
        zusername,
        zaccountdescription,
        zaccount.zidentifier,
        zaccount.zowningbundleid
    FROM zaccount, zaccounttype 
    WHERE zaccounttype.z_pk=zaccount.zaccounttype
    '''

    data_headers = (
        ('Timestamp', 'datetime'),
        'Account Type Description',
        'Username',
        'Account Description',
        'Identifier',
        'Owning Bundle ID'
    )

    db_records = get_sqlite_db_records(source_path, query)

    for record in db_records:
        timestamp = convert_cocoa_core_data_ts_to_utc(record['zdate'])
        data_list.append(
            (timestamp, record[1], record[2], record[3], record[4], record[5]))

    return data_headers, data_list, source_path
