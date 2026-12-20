__artifacts_v2__ = {
    "applewalletcards": {
        "name": "Apple Wallet Cards",
        "description": "Possible card number and expiry pattern-matched from the proto_props "
                       "blob of Passbook cache entries whose request key ends in cards, with a "
                       "card type guessed from the number, beside three fields from the cached "
                       "response body, with the cache entry time.",
        "author": "@any333",
        "creation_date": "2021-02-05",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Rows come from cache entries whose request key ends in cards and whose "
                 "proto_props blob holds 13 or more consecutive digits; an entry without such "
                 "a run gives no row. On the hickman_ios13 row that blob holds the archived "
                 "request (class PKPaymentEligibilityRequest), not the server response. The "
                 "number is the first run of 19 consecutive digits, or failing that of 18, and "
                 "so on down to 13, so a longer run is cut to its first 19 digits; there is no "
                 "Luhn check. The expiration is the first NN/NN text, blank when there is none; "
                 "the type is guessed from the first one or two digits and the number length. "
                 "These values need verification. The three (response) columns are cardType, "
                 "sanitizedPrimaryAccountNumber and eligibilityStatus from the JSON body cached "
                 "for the same entry, as stored; what the cardType and eligibilityStatus codes "
                 "mean is not established. On the hickman_ios13 row the response account number "
                 "held four digits, equal to the last four of the pattern-matched number. The "
                 "response columns are blank when the body is kept in a separate file "
                 "(isDataOnFS), is missing, is not a JSON object or lacks the field; none of "
                 "those cases occurred on the tested images. Cache Entry Timestamp is "
                 "cfurl_cache_response.time_stamp, whose schema default is CURRENT_TIMESTAMP "
                 "(UTC); what it marks is not established, and it is not shown to be the card "
                 "enrollment time. In tested images only iOS 13.3.1 yields a card row: the "
                 "Passbook Cache.db holds no entry whose request key ends in cards on the 13 "
                 "other recorded images (iOS 12.4-18.7.8), and no card entries were found on the "
                 "21 extractions in Mattia Epifani's 2026-08 comparison (iOS 16.1.1-26.5.2).",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/Caches/com.apple.Passbook/Cache.db*'),
        "output_types": "standard",
        "artifact_icon": "credit-card",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | com.apple.Passbook | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | com.apple.Passbook | 0 rows",
            "felix_ios17": "iOS 17.6.1 | com.apple.Passbook | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | com.apple.Passbook | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | com.apple.Passbook | 0 rows",
            "iphone11_ios17": "iOS 17.3 | com.apple.Passbook | 0 rows",
            "iphone12_ios18": "iOS 18.7 | com.apple.Passbook | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | com.apple.Passbook | 0 rows",
            "otto_ios17": "iOS 17.5.1 | com.apple.Passbook | 0 rows",
            "abe_ios16": "iOS 16.5 | com.apple.Passbook | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | com.apple.Passbook | 1 row",
            "hickman_ios14": "iOS 14.3 | com.apple.Passbook | 0 rows",
            "jess_ios15": "iOS 15.0.2 | com.apple.Passbook | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | com.apple.Passbook | 0 rows",
        },
    }
}


import json
import re
from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_sqlite_db_records, \
    convert_human_ts_to_utc


def get_bank_card_number(card_information):
    num_of_digits = [19, 18, 17, 16, 15, 14, 13]

    for digit_num in num_of_digits:
        found_entry = re.findall(r'\d{{{digits}}}'.format(digits=digit_num), card_information)
        if found_entry:
            return found_entry[0]


def get_card_type(card_num, num_length):
    first_digit = str(card_num)[:1]
    first_two_digits = str(card_num)[:2]

    if first_digit == '4' and (num_length == 13 or num_length == 16):
        return 'Visa'
    elif first_digit == '5' and num_length == 16:
        return 'Mastercard'
    elif first_digit == '6' and num_length == 16:
        return 'Discover'
    elif (first_two_digits == '34' or first_two_digits == '37') and num_length == 15:
        return 'American Express'
    elif (first_two_digits == '30' or first_two_digits == '36' or first_two_digits == '38') and num_length == 14:
        return 'Diners Club Carte Blanche'
    else:
        return 'Unknown'



def _response_json(is_data_on_fs, receiver_data):
    """The cached response body as a dict, or {} when it is in a separate file or not JSON."""
    if is_data_on_fs or not receiver_data:
        return {}
    try:
        body = json.loads(receiver_data)
    except (TypeError, ValueError):
        return {}
    return body if isinstance(body, dict) else {}


@artifact_processor
def applewalletcards(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "Cache.db")
    data_list = []

    query = '''
    SELECT
        time_stamp,
        proto_props,
        cfurl_cache_receiver_data.isDataOnFS,
        cfurl_cache_receiver_data.receiver_data
    FROM cfurl_cache_response
    INNER JOIN cfurl_cache_blob_data ON cfurl_cache_blob_data.entry_ID = cfurl_cache_response.entry_ID
    LEFT JOIN cfurl_cache_receiver_data ON cfurl_cache_receiver_data.entry_ID = cfurl_cache_response.entry_ID
    WHERE request_key LIKE '%CARDS'
    '''

    data_headers = (
        ('Cache Entry Timestamp', 'datetime'),
        'Possible Card Number (pattern match)',
        'Possible Expiration (pattern match)',
        'Possible Card Type (first-digit heuristic)',
        'Card Type Code (response)',
        'Sanitized Account Number (response)',
        'Eligibility Status (response)')
    
    db_records = get_sqlite_db_records(source_path, query)

    for record in db_records:
        card_added_timestamp = convert_human_ts_to_utc(record[0])
        card_info = str(record[1], 'utf-8', 'ignore')
        card_number = get_bank_card_number(card_info)
        if card_number is None:
            pass
        else:
            expiration_date = re.findall(r'\d{2}/\d{2}', card_info)
            card_type = get_card_type(card_number, len(card_number))

            response = _response_json(record[2], record[3])
            data_list.append((card_added_timestamp, card_number,
                              expiration_date[0] if expiration_date else '', card_type,
                              response.get('cardType', ''),
                              response.get('sanitizedPrimaryAccountNumber', ''),
                              response.get('eligibilityStatus', '')))
                
    return data_headers, data_list, source_path
