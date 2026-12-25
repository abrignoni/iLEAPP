__artifacts_v2__ = {
    "get_bluetoothPairedReg": {
        "name": "Bluetooth Paired",
        "description": "Parses the Bluetooth device entries in com.apple.MobileBluetooth.devices.plist: address, names, vendor ID and its source, product ID, and LastSeenTime as stored where the entry has one.",
        "author": "@JohnHyla, Claude",
        "creation_date": "2024-10-21",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": ("LastSeenTime is the stored number, not converted to a date. No time zone is stored with "
                 "it. On the 14 entries that can be compared, counted as seconds from 1970-01-01, it is "
                 "consistent with a local clock reading, not UTC. On those entries, from 7 images "
                 "(abe_ios16, dexter_ios18, hickman_ios13, hickman_ios14, hickman_ios15, iphone11_ios17 "
                 "and wilkerson_iphone16_ios26), only one whole or half hour offset puts it within 2 "
                 "seconds of the start or end of a knowledgeC Bluetooth record for the same address: 4, 5 "
                 "or 7 hours behind UTC, depending on the entry. On 13 of the 14 that is the UTC offset "
                 "stored in the matching record; on one wilkerson_iphone16_ios26 entry the shift is 7 "
                 "hours and the record stores 6. The other 22 entries with a LastSeenTime have no "
                 "knowledgeC Bluetooth record for their address, so the zone of their value is not "
                 "established. Which event sets the value is not established. It is not always the last "
                 "activity: on one hickman_ios13 entry a knowledgeC record for the same address ends more "
                 "than a day later.\nEach row is one entry of the file, keyed by the device address. A "
                 "blank cell means the entry does not have that key or holds an empty value, and some rows"
                 " show only the address. An entry does not by itself establish that the device was paired"
                 " with or connected to this phone. Device Vendor ID, Device Vendor ID Source and Device "
                 "Product ID are the DeviceIdVendor, DeviceIdVendorSource and DeviceIdProduct numbers as "
                 "stored. On the images listed, 40 of the 80 entries hold all three and the other 40 hold "
                 "none. Read the product number together with the vendor number and its source. In the "
                 "cited Bluetooth source file, vendor ID source 1 is named for the Bluetooth SIG and 2 for"
                 " the USB Implementers Forum "
                 "(https://github.com/LineageOS/android_system_bt/blob/277c3969af59573933adb15d68182cdcc89bbcda/stack/include/sdpdefs.h#L53-L57)."
                 " That the iOS key follows that file rests on its name. 36 of the 40 entries hold 1 or 2."
                 " The other four hold 0 or 992, which the cited file does not define, so who assigned the"
                 " vendor number on those entries is not established. Other keys of the entry are not "
                 "reported, among them DeviceIdVersion."),
        "paths": ('*/com.apple.MobileBluetooth.devices.plist'),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "bluetooth-connected",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 12 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 5 rows",
            "otto_ios17": "iOS 17.5.1 | 8 rows",
            "abe_ios16": "iOS 16.5 | 8 rows",
            "felix23_ios16": "iOS 16.5 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | 4 rows",
            "hickman_ios14": "iOS 14.3 | 4 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 5 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 20 rows",
            "hickman_ios15": "iOS 15.3.1 | 3 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_plist_file_content

@artifact_processor
def get_bluetoothPairedReg(context):
    data_list = []
    source_paths = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)

        plist = get_plist_file_content(file_found)
        if plist and isinstance(plist, dict):
            source_paths.add(file_found)
            for x in plist.items():
                macaddress = x[0]
                if 'LastSeenTime' in x[1]:
                    lastseen = x[1]['LastSeenTime']
                else:
                    lastseen = ''
                if 'UserNameKey' in x[1]:
                    usernkey = x[1]['UserNameKey']
                else:
                    usernkey = ''

                if 'Name' in x[1]:
                    nameu = x[1]['Name']
                else:
                    nameu = ''
                if 'DeviceIdProduct' in x[1]:
                    deviceid = x[1]['DeviceIdProduct']
                else:
                    deviceid = ''
                vendorid = x[1].get('DeviceIdVendor', '')
                vendorsource = x[1].get('DeviceIdVendorSource', '')
                if 'DefaultName' in x[1]:
                    defname = x[1]['DefaultName']
                else:
                    defname = ''

                data_list.append((lastseen, macaddress, usernkey, nameu, vendorid, vendorsource, deviceid, defname,
                                  context.get_relative_path(file_found)))

    data_headers = ('LastSeenTime (as stored)', 'MAC Address', 'UserNameKey', 'Name', 'Device Vendor ID',
                    'Device Vendor ID Source', 'Device Product ID', 'Default Name', 'Source File')

    return data_headers, data_list, '\n'.join(sorted(source_paths))
