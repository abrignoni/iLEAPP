__artifacts_v2__ = {
    "wifiIdentifiers": {
        "name": "Network Interface Identifiers",
        "description": "Lists the network interfaces recorded in NetworkInterfaces.plist, with the MAC addresses "
                       "stored for them",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2023-09-30",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("MAC Address shows N/A when no address is stored, as on the cellular (pdp_ip) entries of "
                 "hickman_ios13 and hickman_ios14, or when the stored value is empty or is not six bytes. "
                 "A value of the wrong length is noted in the log, without the value itself. Previous MAC "
                 "Addresses shows the stored MatchingMACs values in stored order and is empty when there "
                 "are none. In Apple's configd source, when a different address is seen for an entry that "
                 "is not built in, the earlier address goes to the top of this list "
                 "(https://github.com/apple-oss-distributions/configd/blob/585b7f2fca293f4642d21d15c5daf187f63c4796/Plugins/InterfaceNamer/ifnamer.c#L1039-L1081)."
                 " A MatchingMACs value that is not data is left out, and its type is written to the log. "
                 "configd can match a device to an entry by type, name and USB product, so the addresses "
                 "can belong to different adapters of the same model "
                 "(https://github.com/apple-oss-distributions/configd/blob/585b7f2fca293f4642d21d15c5daf187f63c4796/Plugins/InterfaceNamer/ifnamer.c#L2648-L2683"
                 " and "
                 "https://github.com/apple-oss-distributions/configd/blob/585b7f2fca293f4642d21d15c5daf187f63c4796/SystemConfiguration.fproj/SCNetworkInterface.c#L7607-L7625)."
                 " On hickman_ios13 one entry has three previous addresses and its current address is not "
                 "one of them. Display Name is the stored UserDefinedName value. configd fills it with the"
                 " interface's display name "
                 "(https://github.com/apple-oss-distributions/configd/blob/585b7f2fca293f4642d21d15c5daf187f63c4796/SystemConfiguration.fproj/SCNetworkInterface.c#L7607-L7611),"
                 " which can come from a Product Name property or from a USB product name "
                 "(https://github.com/apple-oss-distributions/configd/blob/585b7f2fca293f4642d21d15c5daf187f63c4796/SystemConfiguration.fproj/SCNetworkInterface.c#L1675-L1697),"
                 " so it does not by itself show that a person typed it."),
        "paths": ('*/preferences/SystemConfiguration/NetworkInterfaces.plist',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "wifi",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | 3 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | 3 rows",
            "iphone12_ios18": "iOS 18.7 | 4 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 6 rows",
            "abe_ios16": "iOS 16.5 | 4 rows",
            "felix23_ios16": "iOS 16.5 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 9 rows",
            "hickman_ios14": "iOS 14.3 | 8 rows",
            "jess_ios15": "iOS 15.0.2 | 3 rows",
            "magnet_ios16": "iOS 16.1.1 | 3 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 3 rows",
            "belkactf6_tar": "iOS 16.3 | 3 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "falken_ios26": "iOS 26.2.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 3 rows",
            "hc_ios26": "iOS 26.5.2 | 3 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 3 rows",
            "hickman_ios15": "iOS 15.3.1 | 3 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 3 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 3 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 3 rows",
        }
    }
}

import struct
from scripts.ilapfuncs import (
    artifact_processor,
    device_info,
    get_plist_file_content,
    get_file_path,
    logfunc
    )


def pad_mac_adr(adr):
    return ':'.join([i.zfill(2) for i in adr.split(':')]).upper()


def _previous_macs(values):
    """The stored earlier addresses as text. A value that is not data is logged and left out."""
    macs = []
    for value in values if isinstance(values, list) else [values]:
        if isinstance(value, bytes):
            macs.append(value.hex(':').upper())
        elif value is not None:
            logfunc(f"MatchingMACs value of type {type(value).__name__} left out")
    return macs


@artifact_processor
def wifiIdentifiers(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = get_file_path(files_found, 'NetworkInterfaces.plist')
    if not source_path:
        logfunc('NetworkInterfaces.plist not found')
        return (), [], ''
    pl = get_plist_file_content(source_path)

    if pl:
        for key, value in pl.items():
            if key == 'Interfaces':
                for y in value:
                    hexstring = "N/A"
                    sc_info = y.get('SCNetworkInterfaceInfo', {})
                    userdefinedname = sc_info.get('UserDefinedName', 'N/A')
                    bsdname = y.get('BSD Name', 'N/A')
                    hexstring_raw = y.get('IOMACAddress')
                    if hexstring_raw:
                        try:
                            mac_octets = struct.unpack("BBBBBB", hexstring_raw)
                            hexstring = pad_mac_adr(":".join(f"{octet:x}" for octet in mac_octets))
                            device_info(
                                "Network",
                                "MAC Addresses",
                                f"{userdefinedname}: {hexstring}",
                                source_path
                            )
                        except (struct.error, TypeError) as ex:
                            logfunc(f"Error processing Wi-Fi MAC address: {ex}")

                    data_list.append((
                        hexstring,
                        ', '.join(_previous_macs(y.get('MatchingMACs'))),
                        userdefinedname,
                        bsdname
                    ))

    data_headers = (
        'MAC Address',
        'Previous MAC Addresses',
        'Display Name',
        'BSD Name'
        )
    return data_headers, data_list, source_path
