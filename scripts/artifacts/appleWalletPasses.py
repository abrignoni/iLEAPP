__artifacts_v2__ = {
    "get_appleWalletPKPasses": {
        "name": "Apple Wallet - PK Passes",
        "description": "Top-level fields of each pass.json inside the .pkpass folders of Apple Wallet, one row "
                       "per field",
        "author": "@any333",
        "creation_date": "2021-02-17",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row is one top-level key of a pass.json file and its value, so one pass gives many "
                 "rows; Source File tells the passes apart. Pass Field is the key name as stored. Field "
                 "Value is the value as text: a nested object or list is shown in Python notation, not as "
                 "the JSON in the file, and JSON true, false and null read True, False and None. Dates in "
                 "the file (for example relevantDate, expirationDate, "
                 "expiryDate and originalProvisioningDate) are shown as the stored text, not converted.",
        "paths": ('*/Cards/*.pkpass/pass.json'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "credit-card",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 107 rows",
            "dexter_ios18": "iOS 18.3.2 | 92 rows",
            "felix_ios17": "iOS 17.6.1 | 45 rows",
            "fsfull002_ios17": "iOS 17.1 | 24 rows",
            "hc_ios18_7": "iOS 18.7.8 | 25 rows",
            "iphone11_ios17": "iOS 17.3 | 24 rows",
            "iphone12_ios18": "iOS 18.7 | 25 rows",
            "iphone14plus_ios18": "iOS 18.0 | 25 rows",
            "otto_ios17": "iOS 17.5.1 | 35 rows",
            "abe_ios16": "iOS 16.5 | 32 rows",
            "hickman_ios13": "iOS 13.3.1 | 24 rows",
            "hickman_ios14": "iOS 14.3 | 24 rows",
            "jess_ios15": "iOS 15.0.2 | 25 rows",
            "magnet_ios16": "iOS 16.1.1 | 25 rows",
        }
    },
    "get_appleWalletNanoPasses": {
        "name": "Apple Wallet - Nano Passes",
        "description": "Passes and payment cards in the nanopasses.sqlite3 store the iPhone keeps for a "
                       "paired Apple Watch, with the card number suffix, dates and the fields stored for the pass",
        "author": "@any333, Claude",
        "creation_date": "2021-02-17",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per row of the pass table. Ingested Date is ingested_date read as Cocoa time "
                 "(seconds since 2001-01-01 UTC). On the 2 rows of wilkerson_iphone16_ios26 it is the "
                 "ingestedDate held inside the stored pass, cut to the second. What sets it is not "
                 "established here. Original Provisioning Date, Card Number Suffix, Device Account "
                 "Number Suffix and Serial Number are read from the encoded_pass plist and are blank "
                 "when the pass holds no value for them. Card Number Suffix is primaryAccountSuffix; on "
                 "the one row that has it, it equals the value of the pass's own front card field. "
                 "Device Account Number Suffix is DPANSuffix of devicePrimaryPaymentApplication; the "
                 "header follows Apple's PassKit name for a card's device account number. Front Fields "
                 "and Back Fields list each stored field as its label (its key when there is no label) "
                 "and value; a field with no value uses its unformattedValue. Other Pass Content lists "
                 "the values of encoded_pass, one name and value per line, including those already shown "
                 "in other columns. Dates in it are UTC and print without a zone. It leaves out the "
                 "front and back fields, colors, image sets, binary values, and any value that is empty, "
                 "zero or false. Pending Delete is delete_pending as stored. Device Registry ID is the "
                 "DeviceRegistry folder that holds the store. On all five sample_data images this folder "
                 "name is the Device ID of an Apple Watch in the Apple Watch Registry Devices artifact.",
        "paths": ('*/nanopasses.sqlite3*',),
        "multiline_columns": ("Front Fields", "Back Fields", "Other Pass Content"),
        "output_types": "standard",
        "artifact_icon": "device-watch",
        "sample_data": {
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
        }
    },
    "get_appleWatchWalletTransactions": {
        "name": "Apple Watch Wallet Transactions",
        "description": "Wallet transactions in the nanopasses.sqlite3 store the iPhone keeps for a paired "
                       "Apple Watch, with the merchant, amount, card and recorded location",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per row of the transactions table. On wilkerson_iphone16_ios26 the one row is "
                 "not in payment_transaction of the iPhone's own passes23.sqlite, the table the Apple "
                 "Wallet Transactions artifact reads, so check both. Whether the watch itself was used "
                 "to pay is not established here. Transaction Date is transaction_date read as Cocoa "
                 "time (seconds since 2001-01-01 UTC); on the one tested row it equals the "
                 "transactionDate held inside the stored transaction. Transaction ID and Transaction "
                 "Type are the transaction_id and transaction_type columns. Card is the organization and "
                 "description of the pass that the transaction_source table links to the transaction, or "
                 "of the pass named in pass_unique_id when there is no such link (no tested row needed "
                 "that). The hickman_ios13 store has no transaction_source table. The columns below come "
                 "from the encoded_transaction plist. Merchant is the merchant's displayName and "
                 "Merchant Name its name. Maps Merchant Address joins the street, city, state, postal "
                 "code and country of mapsMerchant's postalAddress. Latitude, Longitude and Horizontal "
                 "Accuracy are locationLatitude, locationLongitude and locationHorizontalAccuracy as "
                 "stored, and Location Date is locationDate. What recorded the location, and the unit of "
                 "the accuracy, are not established here. A row with no Location Date and 0 or no value "
                 "in both coordinates has the three left blank. Amount is the stored decimal number; the "
                 "way it is read was checked against eight amounts archived on macOS. Transaction Status "
                 "and Transaction Type are codes as stored; their meaning is not established here. The "
                 "ephemeral_transactions table, empty on all five images, is not read. Device Registry "
                 "ID is the DeviceRegistry folder that holds the store. On all five sample_data images "
                 "this folder name is the Device ID of an Apple Watch in the Apple Watch Registry "
                 "Devices artifact.",
        "paths": ('*/nanopasses.sqlite3*',),
        "output_types": "all",
        "artifact_icon": "device-watch",
        "sample_data": {
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
        }
    }
}

import json
import os
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from scripts.ilapfuncs import open_sqlite_db_readonly, artifact_processor, convert_cocoa_core_data_ts_to_utc, \
    get_plist_content, logfunc, null_absent_columns


@artifact_processor
def get_appleWalletPKPasses(context):
    data_list = []
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)

        if file_found.endswith('pass.json'):
            source_dirs.add(os.path.dirname(file_found))
            with open(file_found, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for x, y in data.items():
                    data_list.append((x,str(y), context.get_relative_path(file_found)))
    
    data_headers = ['Pass Field', 'Field Value', 'Source File']
    return data_headers, data_list, '\n'.join(sorted(source_dirs))


def _dict(value):
    return value if isinstance(value, dict) else {}


def _read_nano_stores(context, table, read):
    """(rows, files) of read(path, db) over each nanopasses.sqlite3 that holds table.

    Each row gets the device registry id at its end. A store that fails part way keeps the
    rows read before the failure, is logged, and does not stop the other stores.
    """
    data_list = []
    sources = []
    for path in sorted({str(found) for found in context.get_files_found()}):
        if not path.endswith('nanopasses.sqlite3'):
            continue
        relative = str(context.get_relative_path(path)).replace('\\', '/')
        registry_id = relative.rpartition('/DeviceRegistry/')[2].split('/')[0] if '/DeviceRegistry/' in relative else ''
        db = open_sqlite_db_readonly(path)
        if db is None:
            logfunc(f'Apple Wallet: could not open {relative}')
            continue
        try:
            db.row_factory = sqlite3.Row
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone():
                sources.append(path)
                for row in read(path, db):
                    data_list.append((*row, registry_id))
        except sqlite3.Error as ex:
            logfunc(f'Apple Wallet: {relative} could not be read in full: {ex}')
        finally:
            db.close()
    return data_list, sources


def _utc(value):
    return value.replace(tzinfo=timezone.utc) if isinstance(value, datetime) and value.tzinfo is None else value or ''


def _pass_fields(content):
    """The fields of a stored bucket plist, one 'label: value' line each."""
    if isinstance(content, list):
        return '\n'.join(filter(None, (_pass_fields(item) for item in content)))
    if isinstance(content, dict) and 'key' in content and 'value' in content:
        value = next((content[key] for key in ('value', 'unformattedValue') if content.get(key) not in (None, '')), '')
        return f"{content.get('label') or content.get('key') or ''}: {value}"
    if isinstance(content, dict):
        return '\n'.join(_lines(content))
    return str(content) if content else ''


_SKIPPED_PASS_KEYS = ('frontFieldBuckets', 'backFieldBuckets')


def _lines(value, name=''):
    """'name: value' for each value of a nested plist that is not binary, empty, zero or false."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key not in _SKIPPED_PASS_KEYS and not str(key).lower().endswith(('color', 'imageset', 'imagesets')):
                yield from _lines(item, f'{name}.{key}' if name else str(key))
    elif isinstance(value, list):
        for number, item in enumerate(value):
            yield from _lines(item, f'{name}[{number}]')
    elif value and not isinstance(value, bytes):
        yield f'{name}: {value}' if name else str(value)


def _decimal(value):
    """The text of an archived NSDecimalNumber: a mantissa of 16-bit words, an exponent and a sign."""
    stored = _dict(value)
    mantissa = stored.get('NS.mantissa')
    if not isinstance(mantissa, bytes):
        return '' if isinstance(value, (dict, type(None))) else str(value)
    if stored.get('NS.mantissa.bo') != 1:  # 1 is little-endian, the only order seen
        return ''
    try:
        number = Decimal(int.from_bytes(mantissa, 'little')).scaleb(stored.get('NS.exponent', 0))
    except (InvalidOperation, TypeError):
        return ''
    return format(-number if stored.get('NS.negative') else number, 'f')


def _passes(path, db):
    for row in db.execute(null_absent_columns(path, '''
            SELECT ingested_date, unique_id, organization_name, type_id, localized_description,
                   delete_pending, encoded_pass, front_field_buckets, back_field_buckets
            FROM pass''')):
        content = get_plist_content(row[6]) if row[6] else {}
        stored = _dict(content)
        yield (
            convert_cocoa_core_data_ts_to_utc(row[0]) if row[0] else '',
            _utc(stored.get('originalProvisioningDate')), row[2], row[4],
            stored.get('primaryAccountSuffix', ''),
            _dict(stored.get('devicePrimaryPaymentApplication')).get('DPANSuffix', ''),
            stored.get('serialNumber', ''), row[3], row[1], row[5],
            _pass_fields(get_plist_content(row[7]) if row[7] else ''),
            _pass_fields(get_plist_content(row[8]) if row[8] else ''),
            '\n'.join(_lines(content)))


@artifact_processor
def get_appleWalletNanoPasses(context):
    data_list, sources = _read_nano_stores(context, 'pass', _passes)
    data_headers = (
        ('Ingested Date', 'datetime'), ('Original Provisioning Date', 'datetime'), 'Organization Name',
        'Localized Description', 'Card Number Suffix', 'Device Account Number Suffix', 'Serial Number', 'Type ID',
        'Unique ID', 'Pending Delete', 'Front Fields', 'Back Fields', 'Other Pass Content', 'Device Registry ID')
    return data_headers, data_list, '\n'.join(sources)


def _cards(db):
    """{pass id or transaction source id: 'organization - description'} of the passes in a store."""
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    cards = {}
    if 'pass' in tables:
        for row in db.execute('SELECT unique_id, organization_name, localized_description FROM pass'):
            cards[row[0]] = ' - '.join(filter(None, row[1:]))
    if 'transaction_source' in tables:
        for source, pass_id in db.execute('SELECT transaction_source_identifier, pass_unique_id FROM transaction_source'):
            if pass_id in cards:
                cards[source] = cards[pass_id]
    return cards


def _transactions(path, db):
    try:
        cards = _cards(db)
    except sqlite3.Error as ex:
        logfunc(f'Apple Wallet: the cards could not be read, so Card is blank: {ex}')
        cards = {}
    for row in db.execute(null_absent_columns(path, '''
            SELECT transaction_date, encoded_transaction, transaction_id, transaction_type,
                   transaction_source_identifier, pass_unique_id
            FROM transactions''')):
        stored = _dict(get_plist_content(row[1]) if row[1] else {})
        merchant = _dict(stored.get('merchant'))
        address = _dict(_dict(merchant.get('mapsMerchant')).get('postalAddress'))
        location_date = _utc(stored.get('locationDate'))
        position = tuple(stored.get(key, '') for key in
                         ('locationLatitude', 'locationLongitude', 'locationHorizontalAccuracy'))
        if not location_date and not position[0] and not position[1]:
            position = ('',) * 3
        yield (
            convert_cocoa_core_data_ts_to_utc(row[0]) if row[0] else '',
            location_date, merchant.get('displayName', ''), merchant.get('name', ''),
            _decimal(stored.get('amount')), stored.get('currencyCode', ''),
            cards.get(row[4]) or cards.get(row[5], ''),
            stored.get('locality', ''), stored.get('administrativeArea', ''),
            ', '.join(filter(None, (address.get(key) for key in
                                    ('_street', '_city', '_state', '_postalCode', '_country')))),
            *position, stored.get('peerPaymentCounterpartHandle', ''), stored.get('peerPaymentMemo', ''),
            stored.get('transactionStatus', ''), row[3], row[2])


@artifact_processor
def get_appleWatchWalletTransactions(context):
    data_list, sources = _read_nano_stores(context, 'transactions', _transactions)
    data_headers = (
        ('Transaction Date', 'datetime'), ('Location Date', 'datetime'), 'Merchant', 'Merchant Name', 'Amount',
        'Currency', 'Card', 'Locality', 'Administrative Area', 'Maps Merchant Address', 'Latitude', 'Longitude',
        'Horizontal Accuracy (as stored)', 'Peer Payment Handle', 'Peer Payment Memo', 'Transaction Status',
        'Transaction Type', 'Transaction ID', 'Device Registry ID')
    return data_headers, data_list, '\n'.join(sources)
