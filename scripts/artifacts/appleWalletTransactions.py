__artifacts_v2__ = {
    'appleWalletTransactions': {
        'name': 'Apple Wallet Transactions',
        'description': "Wallet transactions from passes23.sqlite, with date, merchant, locality, "
                       "amount and currency, location fields with horizontal accuracy, peer payment handle and "
                       "memo, status and type.",
        'author': '@any333',
        'creation_date': '2021-02-05',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Finance & Payments',
        'notes': "Currency Amount is the stored amount divided by 10000. No source for that divisor is "
                 "cited here, so check a reported amount against a known transaction before relying on "
                 "it; multiply by 10000 and round to a whole number to get the stored number back. "
                 "Latitude, Longitude, Altitude and Horizontal Accuracy are shown as stored, with one "
                 "exception: a row that holds no location_date and 0 or no value in both coordinates has "
                 "all four left blank, so it does not read as a position at 0, 0. That was the case on 6 "
                 "of the 11 rows of abe_ios16 (1) and dexter_ios18 (5), where all four stored values were "
                 "0; the other 5 hold a location_date and non-zero coordinates. The unit of "
                 "Horizontal Accuracy (location_horizontal_accuracy) is not sourced here. Payment Memo is "
                 "peer_payment_memo. Transaction Status and Transaction Type are integer codes as stored; "
                 "what each code means is not established here.",
        'paths': ('*/mobile/Library/Passes/passes23.sqlite*'),
        'output_types': 'all',
        'artifact_icon': 'credit-card',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | 10 rows',
            'felix_ios17': 'iOS 17.6.1 | 0 rows',
            'fsfull002_ios17': 'iOS 17.1 | 0 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 0 rows',
            'iphone11_ios17': 'iOS 17.3 | 0 rows',
            'iphone12_ios18': 'iOS 18.7 | 0 rows',
            'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
            'otto_ios17': 'iOS 17.5.1 | 0 rows',
            'abe_ios16': 'iOS 16.5 | 1 row',
            'felix23_ios16': 'iOS 16.5 | 0 rows',
            'hickman_ios13': 'iOS 13.3.1 | 0 rows',
            'hickman_ios14': 'iOS 14.3 | 0 rows',
            'jess_ios15': 'iOS 15.0.2 | 0 rows',
            'magnet_ios16': 'iOS 16.1.1 | 0 rows',
        },
    }
}


from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_sqlite_db_records, convert_cocoa_core_data_ts_to_utc, null_absent_columns


@artifact_processor
def appleWalletTransactions(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'passes23.sqlite')
    data_list = []

    query = '''
    SELECT
        transaction_date,
        merchant_name,
        locality,
        administrative_area,
        CAST(amount AS REAL)/10000,
        currency_code,
        location_date,
        location_latitude,
        location_longitude,
        location_altitude,
        location_horizontal_accuracy,
        peer_payment_counterpart_handle,
        peer_payment_memo,
        transaction_status,
        transaction_type
    FROM payment_transaction
    '''

    data_headers = (
        ('Transaction Date', 'datetime'),
        'Merchant',
        'Locality',
        'Administrative Area',
        'Currency Amount',
        'Currency Type',
        ('Location Date', 'datetime'),
        'Latitude',
        'Longitude',
        'Altitude',
        'Horizontal Accuracy (as stored)',
        'Peer Payment Handle',
        'Payment Memo',
        'Transaction Status',
        'Transaction Type')

    db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

    for record in db_records:

        transaction_date = convert_cocoa_core_data_ts_to_utc(
            record['transaction_date'])
        location_date = convert_cocoa_core_data_ts_to_utc(
            record['location_date'])

        position = tuple(record[7:11])
        # A row with no location date stores 0, 0: a placeholder, not a position
        if record['location_date'] is None and not record[7] and not record[8]:
            position = ('',) * 4

        data_list.append((
            transaction_date, record[1], record[2], record[3], record[4], record[5], location_date,
            *position, record[11], record[12], record[13], record[14]))

    return data_headers, data_list, source_path
