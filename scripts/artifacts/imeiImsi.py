__artifacts_v2__ = {
    "imeiImsi": {
        "name": "IMEI - IMSI",
        "description": ("Lists the top-level keys of each com.apple.commcenter.plist found, other than "
                 "PersonalWallet, with their values shown as text. PhoneNumber and LastKnownICCID are "
                 "labelled Phone Number and Last Known ICCID. From each PersonalWallet entry it reports "
                 "lastGoodImsi, kEntitlementsSelfRegistrationUpdateImsi and "
                 "kEntitlementsSelfRegistrationUpdateImei of CarrierEntitlements, and CopiedSIMPhoneNumber"
                 " and PNRPhoneNumber of phonebook. When a file holds more than one entry, each of those "
                 "labels carries the entry's key in parentheses."),
        "author": "@AlexisBrignoni - @stark4n6, Claude",
        "version": "0.3",
        "creation_date": "2023-10-03",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("An IMSI or IMEI field missing from an entry's CarrierEntitlements is reported as an "
                 "empty value. An entry with no CarrierEntitlements dictionary has no IMSI or IMEI rows, "
                 "and the run log says so. A phone number is reported only when the entry holds it. On "
                 "felix_ios17 and magnet_ios16 some CopiedSIMPhoneNumber values are in no top-level phone "
                 "number key, and each equals the MDN that SIM - UUID shows for the same entry key. What "
                 "CopiedSIMPhoneNumber and PNRPhoneNumber record is not established. Other wallet fields, "
                 "such as homeIMSI and last-used-imsi, are in CommCenter - PersonalWallet Field; on "
                 "dexter_ios18, felix_ios17 and magnet_ios16 the IMSI values among them repeat one "
                 "reported here. Dates are UTC, shown without a zone, and what each one marks is not "
                 "established. A file that does not load is skipped and named in the run log. The Device "
                 "Info page carries Phone Number and the wallet IMSI and IMEI values that are not empty, "
                 "under the labels used here."),
        "paths": ('*/wireless/Library/Preferences/com.apple.commcenter.plist'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "hash",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 20 rows",
            "dexter_ios18": "iOS 18.3.2 | 28 rows",
            "felix_ios17": "iOS 17.6.1 | 37 rows",
            "fsfull002_ios17": "iOS 17.1 | 22 rows",
            "hc_ios18_7": "iOS 18.7.8 | 20 rows",
            "iphone11_ios17": "iOS 17.3 | 23 rows",
            "iphone12_ios18": "iOS 18.7 | 20 rows",
            "iphone14plus_ios18": "iOS 18.0 | 27 rows",
            "otto_ios17": "iOS 17.5.1 | 23 rows",
            "abe_ios16": "iOS 16.5 | 22 rows",
            "felix23_ios16": "iOS 16.5 | 23 rows",
            "hickman_ios13": "iOS 13.3.1 | 22 rows",
            "hickman_ios14": "iOS 14.3 | 23 rows",
            "jess_ios15": "iOS 15.0.2 | 22 rows",
            "magnet_ios16": "iOS 16.1.1 | 26 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 22 rows",
            "belkactf6_tar": "iOS 16.3 | 10 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 29 rows",
            "falken_ios26": "iOS 26.2.1 | 28 rows",
            "hc_ios17_2": "iOS 17.2.1 | 24 rows",
            "hc_ios26": "iOS 26.5.2 | 29 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 25 rows",
            "hickman_ios15": "iOS 15.3.1 | 21 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 25 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 29 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 31 rows",
        }
    },
    "imeiImsiPersonalWallet": {
        "name": "CommCenter - PersonalWallet Field",
        "description": "The decoded PersonalWallet field of the first selected CommCenter plist, with field presence and native value types.",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-10-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row is reported for the first com.apple.commcenter.plist found when its root is "
                 "a dictionary, including when PersonalWallet is absent, null, empty or not a "
                 "dictionary. If its root is not a dictionary, that is logged and no row is "
                 "reported. This is not a wallet count. The IMEI - IMSI artifact "
                 "by @AlexisBrignoni and @stark4n6 writes the device-info entries; this "
                 "artifact adds none. The compact typed JSON keeps decoded "
                 "wallet keys, all fields, order, repeated values and key presence. Integer and "
                 "UID values use decimal text, real values use parsed big-endian binary64 "
                 "hexadecimal bits, data uses base64, and dates keep decoded components without "
                 "assigning a timezone. Dictionaries use ordered typed key/value pairs. This "
                 "preserves supported plistlib-decoded values, not original plist bytes, XML "
                 "spelling, duplicate dictionary keys collapsed by decoding or binary object "
                 "identity. For the original bytes use the plist in the extraction. Only the first input "
                 "plist is read; later matched files remain "
                 "outside this artifact. Stored values do not establish active SIM, subscriber "
                 "or device/person ownership, current validity or meanings of unknown keys.",
        "paths": ('*/wireless/Library/Preferences/com.apple.commcenter.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "hash",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "abe_ios16": "iOS 16.5 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "ctf2020_ios12": "iOS 12.4 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
        },
    }
}

import base64
from datetime import datetime
import json
import os
import plistlib
import struct
from scripts.ilapfuncs import artifact_processor, device_info, get_plist_file_content, logfunc

_WALLET_FIELDS = (
    ('Last Good IMSI', 'lastGoodImsi'),
    ('Self Registration Update IMSI', 'kEntitlementsSelfRegistrationUpdateImsi'),
    ('Self Registration Update IMEI', 'kEntitlementsSelfRegistrationUpdateImei'),
)
_PHONE_FIELDS = ('CopiedSIMPhoneNumber', 'PNRPhoneNumber')


@artifact_processor
def imeiImsi(context):
    data_headers = ('Property', 'Property Value')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.isdir(file_found) or not file_found.endswith('com.apple.commcenter.plist'):
            continue
        pl = get_plist_file_content(file_found)  # logs a file it cannot load and returns {}
        if not isinstance(pl, dict):
            logfunc(f'IMEI - IMSI: {context.get_relative_path(file_found)} root is not a dictionary')
            continue
        if not pl:
            continue
        sources.append(context.get_relative_path(file_found))

        for key, val in pl.items():
            if key == 'PersonalWallet' and isinstance(val, dict):
                # With one entry the labels stay bare; with more than one each label,
                # here and on the Device Info page, carries the entry's key.
                for wallet_key, wallet in val.items():
                    entry = f' ({wallet_key})' if len(val) > 1 else ''
                    wallet = wallet if isinstance(wallet, dict) else {}
                    entitlements = wallet.get('CarrierEntitlements')
                    if isinstance(entitlements, dict):
                        for label, field in _WALLET_FIELDS:
                            value = entitlements.get(field, '')
                            data_list.append((label + entry, value))
                            if value:
                                device_info("Cellular", label + entry, value, file_found)
                    else:
                        logfunc('IMEI - IMSI: a PersonalWallet entry holds no CarrierEntitlements '
                                'dictionary, its IMSI and IMEI fields are not reported')
                    phonebook = wallet.get('phonebook')
                    if isinstance(phonebook, dict):
                        data_list.extend((field + entry, phonebook[field])
                                         for field in _PHONE_FIELDS if field in phonebook)

            elif key == 'LastKnownICCID':
                # celWireless writes the Device Info line for this key.
                data_list.append(('Last Known ICCID', val))

            elif key == 'PhoneNumber':
                data_list.append(('Phone Number', val))
                device_info("Cellular", "Phone Number", val, file_found)

            else:
                data_list.append((key, val))

    return data_headers, data_list, '\n'.join(sources)



def _wallet_value_node(value):
    """Retain supported decoded plist values using collision-safe type nodes."""
    if value is None:
        kind, encoded = 'null', None
    elif isinstance(value, bool):
        kind, encoded = 'bool', value
    elif isinstance(value, str):
        kind, encoded = 'string', value
    elif isinstance(value, int):
        kind, encoded = 'integer', str(value)
    elif isinstance(value, float):
        kind, encoded = 'real', struct.pack('>d', value).hex()
    elif isinstance(value, bytes):
        kind, encoded = 'data', base64.b64encode(value).decode('ascii')
    elif isinstance(value, datetime):
        kind, encoded = 'date', value.isoformat()
    elif isinstance(value, plistlib.UID):
        kind, encoded = 'uid', str(value.data)
    elif isinstance(value, list):
        kind, encoded = 'array', [_wallet_value_node(item) for item in value]
    elif isinstance(value, dict):
        kind = 'dictionary'
        encoded = [[_wallet_value_node(key), _wallet_value_node(item)]
                   for key, item in value.items()]
    else:
        raise TypeError(f'Unsupported wallet field value type: {type(value).__name__}')
    return {'type': kind, 'value': encoded}


def _wallet_field_json(content):
    """Distinguish missing PersonalWallet from present null or empty values."""
    envelope = {'present': 'PersonalWallet' in content}
    if 'PersonalWallet' in content:
        envelope['value'] = _wallet_value_node(content['PersonalWallet'])
    return json.dumps(envelope, ensure_ascii=True, separators=(',', ':'), allow_nan=False)


@artifact_processor
def imeiImsiPersonalWallet(context):
    source_path = str(context.get_files_found()[0])
    source_file = context.get_relative_path(source_path)
    headers = ('PersonalWallet Field (Typed JSON)',)
    with open(source_path, 'rb') as stream:
        content = plistlib.load(stream)
    if not isinstance(content, dict):
        logfunc(f'CommCenter PersonalWallet: {source_file[:240]!r}: '
                'root is not a dictionary; field presence was not evaluated')
        return headers, [], source_file
    return headers, [(_wallet_field_json(content),)], source_file
