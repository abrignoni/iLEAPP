__artifacts_v2__ = {
    "appleWifiKnownNetworks": {
        "name": "WiFi Known Networks Info",
        "description": "Known WiFi network entries and their stored settings",
        "author": "@AlexisBrignoni, @Hexordia, Claude",
        "creation_date": "2024-10-21",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("Parses multiple plist files with varying structures. Some fields may be blank. Security "
                 "Type is the SupportedSecurityTypes value of a com.apple.wifi.known-networks.plist entry,"
                 " written as text. Home State (as stored), Auto Join Disabled and Disabled Reason are the"
                 " NetworkOfInterestHomeState, AutoJoinDisabled and networkDisabledReason values. The "
                 "first two are read from com.apple.wifi.known-networks.plist entries only. A blank there "
                 "means the entry does not store the value. On otto_ios17 the Home State values are 0 (22 "
                 "entries), 1 (1 entry) and 2 (1 entry), and 9 entries store none. Their meaning is not "
                 "established. Disabled Reason can be filled where Auto Join Disabled is blank. What sets "
                 "each reason is not established. Disabled Timestamp in WiFi Known Networks Times is the "
                 "date stored with the reason. A plist in the extraction and a same-named plist inside a "
                 "sysdiagnose archive each give their own rows, and the two can differ. On hickman_ios13 "
                 "and hickman_ios14 one row comes from the extraction and one from the archive. On "
                 "felix23_ios16 3 rows come from the extraction and 3 from two sysdiagnose archives (1 and"
                 " 2). On jess_ios15 3 rows come from the extraction plist and 3 from a same-named plist "
                 "in an unpacked sysdiagnose folder, identical apart from Source File. Also reads plists "
                 "inside a sysdiagnose archive (sysdiagnose_*.tar.gz or *_sysdiagnose.tar.gz). A member is"
                 " read when its path ends with one of the plist names this artifact reads, at any depth "
                 "and with any prefix before the name, and also when it ends with "
                 "com.apple.wifi-networks.plist or with the .plist.backup form of any of these names; "
                 "Source File then names the archive and the member. BSSID is shown with every octet as "
                 "two hexadecimal digits (an octet can be stored without its leading zero), in the case "
                 "stored."),
        "paths": ('*/com.apple.wifi.plist', 
                  '*/com.apple.wifi-networks.plist.backup', 
                  '*/com.apple.wifi.known-networks.plist',
                  '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz'),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "wifi",
        "sample_data": {
            "hickman_ios13_sysdiag": "iOS 13.3.1 | 1 row",
            "hickman_ios14_sysdiag": "iOS 14.3 | 1 row",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 8 rows",
            "dexter_ios18": "iOS 18.3.2 | 8 rows",
            "felix_ios17": "iOS 17.6.1 | 11 rows",
            "fsfull002_ios17": "iOS 17.1 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 17 rows",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 33 rows",
            "abe_ios16": "iOS 16.5 | 55 rows",
            "felix23_ios16": "iOS 16.5 | 6 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | 5 rows",
            "hickman_ios13_itunes_backup_decrypted": "iOS 13.3.1 | 1 row",
            "hickman_ios14_itunes_backup_decrypted": "iOS 14.3 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 6 rows",
            "belkactf6_tar": "iOS 16.3 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "falken_ios26": "iOS 26.2.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 7 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 18 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 10 rows",
        }
    },
    "appleWifiKnownNetworksTimes": {
        "name": "WiFi Known Networks Times",
        "description": "Parses time-related data for known WiFi networks",
        "author": "@AlexisBrignoni, @Hexordia, Claude",
        "creation_date": "2024-10-21",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("Parses multiple plist files with varying structures. Some fields may be blank. System "
                 "Joined and User Joined are the stored JoinedBySystemAt and JoinedByUserAt values; what "
                 "sets each is not established here. Disabled Timestamp is the networkDisabledTimestamp "
                 "value, stored with the Disabled Reason shown in WiFi Known Networks Info. WiFi Network "
                 "Disabled Until Date and Network Of Interest Home State Updated At are the "
                 "WiFiNetworkDisabledUntilDate and NetworkOfInterestHomeStateUpdatedAt values. "
                 "They are read from com.apple.wifi.known-networks.plist only and are blank on rows from "
                 "the other plists. An entry can store a Home State, shown in WiFi Known Networks Info, "
                 "without its date. The date columns take their names from the stored keys; Last Updated "
                 "is UpdatedAt in com.apple.wifi.known-networks.plist and lastUpdated in the others. "
                 "What sets each date is not established here. Dates "
                 "are plist dates shown in UTC to the whole second; the stored fraction of a second is "
                 "dropped. A plist in the extraction and a same-named plist inside a sysdiagnose archive "
                 "each give their own rows, and the two can differ. On hickman_ios13 and hickman_ios14 one"
                 " row comes from the extraction and one from the archive. On felix23_ios16 3 rows come "
                 "from the extraction and 3 from two sysdiagnose archives (1 and 2). On jess_ios15 3 rows "
                 "come from the extraction plist and 3 from a same-named plist in an unpacked sysdiagnose "
                 "folder, identical apart from Source File. Also reads plists inside a sysdiagnose archive"
                 " (sysdiagnose_*.tar.gz or *_sysdiagnose.tar.gz). A member is read when its path ends "
                 "with one of the plist names this artifact reads, at any depth and with any prefix before"
                 " the name, and also when it ends with com.apple.wifi-networks.plist or with the "
                 ".plist.backup form of any of these names; Source File then names the archive and the "
                 "member. A member whose file name starts with ._ is not read. "
                 "BSSID is shown with every octet as two hexadecimal digits (an octet can be "
                 "stored without its leading zero), in the case stored."),
        "paths": ('*/com.apple.wifi.plist', 
                  '*/com.apple.wifi-networks.plist.backup', 
                  '*/com.apple.wifi.known-networks.plist',
                  '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz'),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "hickman_ios13_sysdiag": "iOS 13.3.1 | 1 row",
            "hickman_ios14_sysdiag": "iOS 14.3 | 1 row",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 8 rows",
            "dexter_ios18": "iOS 18.3.2 | 8 rows",
            "felix_ios17": "iOS 17.6.1 | 11 rows",
            "fsfull002_ios17": "iOS 17.1 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 17 rows",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 33 rows",
            "abe_ios16": "iOS 16.5 | 55 rows",
            "felix23_ios16": "iOS 16.5 | 6 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | 5 rows",
            "hickman_ios13_itunes_backup_decrypted": "iOS 13.3.1 | 1 row",
            "hickman_ios14_itunes_backup_decrypted": "iOS 14.3 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 6 rows",
            "belkactf6_tar": "iOS 16.3 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "falken_ios26": "iOS 26.2.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 7 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 18 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 10 rows",
        }
    },
    "appleWifiScannedPrivate": {
        "name": "WiFi Scanned Networks (Private)",
        "description": "Entries of the 'List of scanned networks with private mac' list in "
                       "com.apple.wifi-private-mac-networks.plist and com.apple.wifi.plist, with their stored dates and "
                       "private MAC address values",
        "author": "@AlexisBrignoni, @Hexordia, Claude",
        "creation_date": "2023-05-24",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("MAC Valid and In Known Networks are the PRIVATE_MAC_ADDRESS_VALID and "
                 "PresentInKnownNetworks values, blank where the entry does not store them. Some entries "
                 "store PRIVATE_MAC_ADDRESS_TYPE, which is not shown. Private MAC Address In Use and "
                 "Private MAC Address Value are the PRIVATE_MAC_ADDRESS_IN_USE and "
                 "PRIVATE_MAC_ADDRESS_VALUE values stored under PRIVATE_MAC_ADDRESS, shown as six "
                 "hexadecimal octets. What each means is not established here. Private MAC Address In Use "
                 "is blank where the entry does not store it. Each date column is named for its stored "
                 "key. What sets each date is not established here. Dates are plist dates shown in UTC to "
                 "the whole second; the stored fraction of a second is dropped. Each row is an entry of a "
                 "'List of scanned networks with private mac', in "
                 "com.apple.wifi-private-mac-networks.plist or com.apple.wifi.plist. On "
                 "wilkerson_iphone16_ios26 10 rows come from the first and 3 from the second, with no SSID"
                 " in both. A com.apple.wifi-private-mac-networks.plist in the extraction and one inside a"
                 " sysdiagnose archive each give their own rows, and the two can differ. On hickman_ios14 "
                 "one row comes from the extraction and one from the archive. On felix23_ios16 3 rows come"
                 " from the extraction and 3 from two sysdiagnose archives (1 and 2). Also reads plists "
                 "inside a sysdiagnose archive (sysdiagnose_*.tar.gz or *_sysdiagnose.tar.gz). A member is"
                 " read when its path ends with one of the plist names this artifact reads, at any depth "
                 "and with any prefix before the name; Source File then names the archive and the member. "
                 "BSSID is shown with every octet as two hexadecimal digits (an octet can be stored "
                 "without its leading zero), in the case stored."),
        "paths": ('*/com.apple.wifi-private-mac-networks.plist',
                  '*/com.apple.wifi.plist',
                  '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz'),
        "output_types": "standard",
        "artifact_icon": "eye-off",
        "sample_data": {
            "hickman_ios13_sysdiag": "iOS 13.3.1 | 0 rows",
            "hickman_ios14_sysdiag": "iOS 14.3 | 1 row",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 16 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 2 rows",
            "dexter_ios18": "iOS 18.3.2 | 9 rows",
            "felix_ios17": "iOS 17.6.1 | 11 rows",
            "fsfull002_ios17": "iOS 17.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 17 rows",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 35 rows",
            "abe_ios16": "iOS 16.5 | 47 rows",
            "felix23_ios16": "iOS 16.5 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 5 rows",
            "hickman_ios13_itunes_backup_decrypted": "iOS 13.3.1 | 0 rows",
            "hickman_ios14_itunes_backup_decrypted": "iOS 14.3 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 3 rows",
            "belkactf6_tar": "iOS 16.3 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "falken_ios26": "iOS 26.2.1 | 5 rows",
            "hc_ios17_2": "iOS 17.2.1 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 7 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 18 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 13 rows",
        }
    },
    "appleWifiBSSList": {
        "name": "WiFi BSS List",
        "description": ("BSS (Basic Service Set) records stored with known and scanned WiFi network entries"),
        "author": "@JamesHabben, @Hexordia, Claude",
        "creation_date": "2023-05-25",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("Each row is one stored access point record: a BSSList or networkKnownBSSListKey record "
                 "of a com.apple.wifi.known-networks.plist entry, or a networkKnownBSSListKey record of a "
                 "'List of known networks' or 'List of scanned networks with private mac' entry of a "
                 "com.apple.wifi.plist or com.apple.wifi-private-mac-networks.plist. Last "
                 "Associated/Roamed At is the LastAssociatedAt value of a BSSList record and the "
                 "lastRoamed value of a networkKnownBSSListKey record. What sets either value is not "
                 "established here. IPv4 Network Signature is the IPv4NetworkSignature value, as stored. "
                 "Where a record on the tested images stores it, it is text of the form "
                 "IPv4.Router=address;IPv4.RouterHardwareAddress=address. A plist found more than once, in"
                 " the extraction or inside a sysdiagnose archive, gives rows from each copy that holds "
                 "BSS entries, and each row names its own Source File. On hickman_ios13 the "
                 "com.apple.wifi.plist in the extraction and the one in its sysdiagnose archive give 7 "
                 "rows each for the same 7 SSID and BSSID pairs: 2 pairs are identical apart from Source "
                 "File, and the other 5 differ in Last Associated/Roamed At, 2 of them also in Channel. On"
                 " hickman_ios14 the two copies give 7 rows each for the same 7 pairs, and 6 pairs differ "
                 "in Last Associated/Roamed At. On jess_ios15 the 44 rows come from two copies of "
                 "com.apple.wifi.known-networks.plist, 22 each, identical apart from Source File. "
                 "Latitude, Longitude, Location Accuracy and Location Timestamp are the LocationLatitude, "
                 "LocationLongitude, LocationAccuracy and LocationTimestamp values of a BSSList record, or"
                 " the networkLocnLat, networkLocnLong, networkLocnAccuracy and networkLocnTimestamp "
                 "values of a networkKnownBSSListKey record. These four columns and IPv4 Network Signature"
                 " are blank where the record does not store the value. What the location values locate "
                 "and how they were obtained is not established here. The same access point can have a row"
                 " from more than one plist: on otto_ios17 com.apple.wifi-private-mac-networks.plist gives"
                 " 7 rows, and 6 of their BSSIDs also have a row from com.apple.wifi.known-networks.plist,"
                 " under a different SSID and with the same Last Associated/Roamed At. Dates are plist "
                 "dates shown in UTC to the whole second; the stored fraction of a second is dropped. Also"
                 " reads plists inside a sysdiagnose archive (sysdiagnose_*.tar.gz or "
                 "*_sysdiagnose.tar.gz). A member is read when its path ends with one of the plist names "
                 "this artifact reads, at any depth and with any prefix before the name; Source File then "
                 "names the archive and the member. BSSID is shown with every octet as two hexadecimal "
                 "digits (an octet can be stored without its leading zero), in the case stored."),
        "paths": ('*/com.apple.wifi.known-networks.plist',
                  '*/com.apple.wifi.plist',
                  '*/com.apple.wifi-private-mac-networks.plist',
                  '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz'),
        "output_types": "all",
        "artifact_icon": "wifi",
        "sample_data": {
            "hickman_ios13_sysdiag": "iOS 13.3.1 | 7 rows",
            "hickman_ios14_sysdiag": "iOS 14.3 | 7 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 5 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 43 rows",
            "felix_ios17": "iOS 17.6.1 | 34 rows",
            "fsfull002_ios17": "iOS 17.1 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 5 rows",
            "iphone11_ios17": "iOS 17.3 | 100 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 6 rows",
            "otto_ios17": "iOS 17.5.1 | 201 rows",
            "abe_ios16": "iOS 16.5 | 271 rows",
            "felix23_ios16": "iOS 16.5 | 15 rows",
            "hickman_ios14": "iOS 14.3 | 14 rows",
            "hickman_ios15": "iOS 15.3.1 | 9 rows",
            "jess_ios15": "iOS 15.0.2 | 44 rows",
            "magnet_ios16": "iOS 16.1.1 | 37 rows",
            "ctf2020_ios12": "iOS 12.4 | 52 rows",
            "hickman_ios13": "iOS 13.3.1 | 14 rows",
            "hickman_ios13_itunes_backup_decrypted": "iOS 13.3.1 | 7 rows",
            "hickman_ios14_itunes_backup_decrypted": "iOS 14.3 | 7 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 8 rows",
            "belkactf6_tar": "iOS 16.3 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 5 rows",
            "falken_ios26": "iOS 26.2.1 | 12 rows",
            "hc_ios17_2": "iOS 17.2.1 | 22 rows",
            "hc_ios26": "iOS 26.5.2 | 10 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 16 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 87 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 12 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 8 rows",
        }
    }
}

import re
import plistlib
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import device_info, artifact_processor, convert_plist_date_to_utc, get_sysdiagnose_files, logfunc
from datetime import datetime as _dt

_READ_ERRORS = (OSError, EOFError, plistlib.InvalidFileException, ExpatError, ValueError)

def _safe_plist_date(value):
    """Convert plist <date> objects to UTC; pass strings/None through unchanged."""
    return convert_plist_date_to_utc(value) if isinstance(value, _dt) else value

def _bytes_to_mac_address(encoded_bytes):
    return ':'.join(f"{byte:02x}" for byte in encoded_bytes[:6])

def _decode_ssid(ssid_bytes):
    if isinstance(ssid_bytes, bytes):
        try:
            return ssid_bytes.decode('utf-8')
        except UnicodeDecodeError:
            return ssid_bytes.hex()
    return str(ssid_bytes)

def _format_bssid(bssid_str):
    """Each octet as two hexadecimal digits (a plist can store one without its leading zero), case unchanged."""
    if not bssid_str or not isinstance(bssid_str, str):
        return bssid_str
    return ':'.join(octet.zfill(2) for octet in bssid_str.split(':'))

def _known_bss_row(ssid, bss, rel):
    """One WiFi BSS List row for a networkKnownBSSListKey record."""
    return [_safe_plist_date(bss.get('lastRoamed', '')), _safe_plist_date(bss.get('networkLocnTimestamp', '')),
            ssid, _format_bssid(bss.get('BSSID', '')), bss.get('CHANNEL_FLAGS', ''), bss.get('CHANNEL', ''),
            bss.get('IPv4NetworkSignature', ''), bss.get('networkLocnAccuracy', ''),
            bss.get('networkLocnLat', ''), bss.get('networkLocnLong', ''), rel]

def _get_wifi_plists(context, target_regex_pattern):
    """Yield (plist_dict, relative_path, source_path) for WiFi plists, including embedded sysdiagnose archives."""
    target = re.compile(target_regex_pattern)
    for file_obj, source_path in get_sysdiagnose_files(context.get_files_found(), target, text_mode=False):
        rel = context.get_relative_path(source_path)
        try:
            deserialized = plistlib.loads(file_obj.read())
        except _READ_ERRORS as ex:
            logfunc(f'Failed to read {rel}: {ex}')
            continue
        
        if isinstance(deserialized, dict):
            yield deserialized, rel, source_path

@artifact_processor
def appleWifiKnownNetworks(context):
    data_list = []
    source_files = set()
    target_re = r'com\.apple\.wifi(\.known-networks|\-networks)?\.plist(\.backup)?$'
    
    for deserialized, rel, source_path in _get_wifi_plists(context, target_re):
        source_files.add(source_path)
        
        if 'KeepWiFiPoweredAirplaneMode' in deserialized:
            val = (deserialized['KeepWiFiPoweredAirplaneMode'])
            device_info('WiFi', 'Keep Wifi Powered Airplane Mode', val, rel)

        if 'List of known networks' in deserialized:
            for known_network in deserialized['List of known networks']:
                ssid = _decode_ssid(known_network.get('SSID_STR', b''))
                bssid = _format_bssid(known_network.get('BSSID', ''))
                net_usage = known_network.get('networkUsage', '')
                country_code = known_network.get('80211D_IE', {}).get('IE_KEY_80211D_COUNTRY_CODE', '')
                enabled = known_network.get('enabled', '')
                carplay = known_network.get('CarPlayNetwork', known_network.get('CARPLAY_NETWORK', ''))
                hidden = known_network.get('Hidden', known_network.get('HIDDEN_NETWORK', ''))

                wps_info = known_network.get('WPS_PROB_RESP_IE', {})
                device_name = wps_info.get('IE_KEY_WPS_DEV_NAME', '')
                manufacturer = wps_info.get('IE_KEY_WPS_MANUFACTURER', '')
                serial_number = wps_info.get('IE_KEY_WPS_SERIAL_NUM', '')
                model_name = wps_info.get('IE_KEY_WPS_MODEL_NAME', '')

                # These entries keep the captive values on the entry itself.
                captive_profile = known_network.get('CaptiveProfile', known_network)
                captive_network = captive_profile.get('CaptiveNetwork', '')
                user_portal_url = captive_profile.get('UserPortalURL', '')
                disabled_reason = known_network.get('networkDisabledReason', '')

                data_list.append([ssid, bssid, net_usage, country_code, device_name, manufacturer, 
                                    serial_number, model_name, enabled, carplay, hidden, captive_network, 
                                    user_portal_url, '', '', '', '', '', disabled_reason, rel])

        if 'com.apple.wifi.known-networks.plist' in rel:
            for _, known_network in deserialized.items():
                ssid = _decode_ssid(known_network.get('SSID', b''))
                add_reason = known_network.get('AddReason', '')
                bundle = known_network.get('BundleID', '')
                hidden = known_network.get('Hidden', '')
                security_type = str(known_network.get('SupportedSecurityTypes', ''))

                os_specific = known_network.get('__OSSpecific__', {})
                bssid = _format_bssid(os_specific.get('BSSID', ''))
                net_usage = os_specific.get('networkUsage', '')
                carplay = known_network.get('CarPlayNetwork', os_specific.get('CARPLAY_NETWORK', ''))
                home_state = known_network.get('NetworkOfInterestHomeState',
                                               os_specific.get('NetworkOfInterestHomeState', ''))
                auto_join_disabled = known_network.get('AutoJoinDisabled', '')
                disabled_reason = os_specific.get('networkDisabledReason', '')

                captive_profile = known_network.get('CaptiveProfile', {})
                captive_network = captive_profile.get('CaptiveNetwork', '')
                user_portal_url = captive_profile.get('UserPortalURL', '')

                data_list.append([ssid, bssid, net_usage, '', '', '', '', '', '', carplay, hidden, 
                                    captive_network, user_portal_url, add_reason, bundle, security_type,
                                    home_state, auto_join_disabled, disabled_reason, rel])

    data_headers = ('SSID', 'BSSID', 'Network Usage', 'Country Code', 'Device Name', 'Manufacturer', 
                    'Serial Number', 'Model Name', 'Enabled', 'Carplay Network', 'Hidden', 
                    'Captive Network', 'User Portal URL', 'Add Reason', 'Bundle ID', 'Security Type',
                    'Home State (as stored)', 'Auto Join Disabled', 'Disabled Reason', 'Source File')

    return data_headers, data_list, '\n'.join(sorted(source_files))

@artifact_processor
def appleWifiKnownNetworksTimes(context):
    data_list = []
    source_files = set()
    target_re = r'com\.apple\.wifi(\.known-networks|\-networks)?\.plist(\.backup)?$'
    
    for deserialized, rel, source_path in _get_wifi_plists(context, target_re):
        source_files.add(source_path)
        
        if 'List of known networks' in deserialized:
            for known_network in deserialized['List of known networks']:
                ssid = _decode_ssid(known_network.get('SSID_STR', b''))
                bssid = _format_bssid(known_network.get('BSSID', ''))
                last_updated = _safe_plist_date(known_network.get('lastUpdated', ''))
                last_auto_joined = _safe_plist_date(known_network.get('lastAutoJoined', ''))
                last_joined = _safe_plist_date(known_network.get('lastJoined', ''))
                wnpmd = _safe_plist_date(known_network.get('WiFiNetworkPasswordModificationDate', ''))
                added_at = _safe_plist_date(known_network.get('addedAt', ''))

                captive_profile = known_network.get('CaptiveProfile', known_network)
                whitelisted_probe_date = _safe_plist_date(captive_profile.get('WhitelistedCaptiveNetworkProbeDate', ''))
                captive_web_sheet_login_date = _safe_plist_date(captive_profile.get('CaptiveWebSheetLoginDate', ''))

                prev_joined = _safe_plist_date(known_network.get('prevJoined', ''))
                disabled_timestamp = _safe_plist_date(known_network.get('networkDisabledTimestamp', ''))

                data_list.append([last_updated, last_auto_joined, last_joined, '', '', wnpmd, '', added_at,
                                    whitelisted_probe_date, captive_web_sheet_login_date, prev_joined,
                                    disabled_timestamp, '', '', ssid, bssid, rel])

        if 'com.apple.wifi.known-networks.plist' in rel:
            for _, known_network in deserialized.items():
                ssid = _decode_ssid(known_network.get('SSID', b''))
                last_updated = _safe_plist_date(known_network.get('UpdatedAt', ''))
                system_joined = _safe_plist_date(known_network.get('JoinedBySystemAt', ''))
                user_joined = _safe_plist_date(known_network.get('JoinedByUserAt', ''))
                last_discovered = _safe_plist_date(known_network.get('LastDiscoveredAt', ''))
                added_at = _safe_plist_date(known_network.get('AddedAt', ''))

                captive_profile = known_network.get('CaptiveProfile', {})
                whitelisted_probe_date = _safe_plist_date(captive_profile.get('WhitelistedCaptiveNetworkProbeDate', ''))
                captive_web_sheet_login_date = _safe_plist_date(captive_profile.get('CaptiveWebSheetLoginDate', ''))

                os_specific = known_network.get('__OSSpecific__', {})
                bssid = _format_bssid(os_specific.get('BSSID', ''))
                wnpmd = _safe_plist_date(os_specific.get('WiFiNetworkPasswordModificationDate', ''))
                prev_joined = _safe_plist_date(os_specific.get('prevJoined', ''))
                disabled_timestamp = _safe_plist_date(os_specific.get('networkDisabledTimestamp', ''))
                disabled_until = _safe_plist_date(os_specific.get('WiFiNetworkDisabledUntilDate', ''))
                home_state_updated = _safe_plist_date(known_network.get('NetworkOfInterestHomeStateUpdatedAt', ''))

                data_list.append([last_updated, '', '', system_joined, user_joined, wnpmd,
                                    last_discovered, added_at, whitelisted_probe_date, captive_web_sheet_login_date,
                                    prev_joined, disabled_timestamp, disabled_until, home_state_updated,
                                    ssid, bssid, rel])

    data_headers = (('Last Updated', 'datetime'), ('Last Auto Joined', 'datetime'),
                    ('Last Joined', 'datetime'), ('System Joined', 'datetime'), ('User Joined', 'datetime'),
                    ('WiFi Network Password Modification Date', 'datetime'), ('Last Discovered', 'datetime'),
                    ('Added At', 'datetime'), ('Whitelisted Captive Network Probe Date', 'datetime'),
                    ('Captive Web Sheet Login Date', 'datetime'), ('Previous Joined', 'datetime'),
                    ('Disabled Timestamp', 'datetime'), ('WiFi Network Disabled Until Date', 'datetime'),
                    ('Network Of Interest Home State Updated At', 'datetime'), 'SSID', 'BSSID', 'Source File')

    return data_headers, data_list, '\n'.join(sorted(source_files))

@artifact_processor
def appleWifiScannedPrivate(context):
    data_list = []
    source_files = set()
    target_re = r'com\.apple\.wifi(-private-mac-networks)?\.plist$'
    
    for deserialized, rel, source_path in _get_wifi_plists(context, target_re):
        source_files.add(source_path)
        
        if 'List of scanned networks with private mac' in deserialized:
            for scanned_network in deserialized['List of scanned networks with private mac']:
                ssid = scanned_network.get('SSID_STR', '')
                bssid = _format_bssid(scanned_network.get('BSSID', ''))
                last_updated = _safe_plist_date(scanned_network.get('lastUpdated', ''))
                last_joined = _safe_plist_date(scanned_network.get('lastJoined', ''))
                added_at = _safe_plist_date(scanned_network.get('addedAt', ''))
                in_known_networks = scanned_network.get('PresentInKnownNetworks', '')
                link_down_timestamp = _safe_plist_date(scanned_network.get('LinkDownTimestamp', ''))
                mac_generation_timestamp = _safe_plist_date(scanned_network.get('MacGenerationTimeStamp', ''))
                first_join_with_new_mac_timestamp = _safe_plist_date(scanned_network.get('FirstJoinWithNewMacTimestamp', ''))

                private_mac = scanned_network.get('PRIVATE_MAC_ADDRESS', {})
                private_mac_in_use = _bytes_to_mac_address(private_mac.get('PRIVATE_MAC_ADDRESS_IN_USE', b''))
                private_mac_value = _bytes_to_mac_address(private_mac.get('PRIVATE_MAC_ADDRESS_VALUE', b''))
                private_mac_valid = private_mac.get('PRIVATE_MAC_ADDRESS_VALID', '')

                data_list.append([last_updated, added_at, last_joined, link_down_timestamp,
                                    mac_generation_timestamp, first_join_with_new_mac_timestamp,
                                    ssid, bssid, private_mac_in_use, private_mac_value, private_mac_valid, 
                                    in_known_networks, rel])

    data_headers = (('Last Updated', 'datetime'), ('Added At', 'datetime'), 
                    ('Last Joined', 'datetime'), ('Link Down Timestamp', 'datetime'),
                    ('MAC Generation Timestamp', 'datetime'), ('First Join With New MAC Timestamp', 'datetime'),
                    'SSID', 'BSSID', 'Private MAC Address In Use', 'Private MAC Address Value', 'MAC Valid', 
                    'In Known Networks', 'Source File')

    return data_headers, data_list, '\n'.join(sorted(source_files))

@artifact_processor
def appleWifiBSSList(context):
    data_list = []
    source_files = set()
    target_re = r'com\.apple\.wifi(\.known-networks|-private-mac-networks)?\.plist$'
    
    for deserialized, rel, source_path in _get_wifi_plists(context, target_re):
        source_files.add(source_path)
        
        if 'com.apple.wifi.known-networks.plist' in rel:
            for _, known_network in deserialized.items():
                ssid = _decode_ssid(known_network.get('SSID', b''))
                bss_list = known_network.get('BSSList', [])
                for bss in bss_list:
                    channel_flags = bss.get('ChannelFlags', '')
                    channel = bss.get('Channel', '')
                    last_associated_at = _safe_plist_date(bss.get('LastAssociatedAt', ''))
                    bssid = _format_bssid(bss.get('BSSID', ''))
                    ipv4_signature = bss.get('IPv4NetworkSignature', '')
                    # The location values sit on the record itself, or under its Location key.
                    location = bss.get('Location', bss)
                    location_accuracy = location.get('LocationAccuracy', '')
                    location_timestamp = _safe_plist_date(location.get('LocationTimestamp', ''))
                    location_latitude = location.get('LocationLatitude', '')
                    location_longitude = location.get('LocationLongitude', '')

                    data_list.append([
                        last_associated_at, location_timestamp, ssid, bssid, channel_flags, channel,
                        ipv4_signature, location_accuracy, location_latitude, location_longitude,
                        rel
                    ])

                os_specific = known_network.get('__OSSpecific__', {})
                for bss in os_specific.get('networkKnownBSSListKey', []):
                    data_list.append(_known_bss_row(ssid, bss, rel))

        for list_name in ('List of known networks', 'List of scanned networks with private mac'):
            for network in deserialized.get(list_name, []):
                ssid = network.get('SSID_STR', '')
                for bss in network.get('networkKnownBSSListKey', []):
                    data_list.append(_known_bss_row(ssid, bss, rel))

    data_headers = (
        ('Last Associated/Roamed At', 'datetime'), ('Location Timestamp', 'datetime'),
        'SSID', 'BSSID', 'Channel Flags', 'Channel',
        'IPv4 Network Signature', 'Location Accuracy', 'Latitude', 'Longitude',
        'Source File'
    )

    return data_headers, data_list, '\n'.join(sorted(source_files))