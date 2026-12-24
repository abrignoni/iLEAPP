__artifacts_v2__ = {
    "dhcpLeases": {
        "name": "DHCP Received List",
        "description": "Properties of the DHCP client lease saved in each lease file.",
        "author": "@abrignoni, Claude",
        "creation_date": "2024-10-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": ("Each file holds one lease, the last one saved "
                 "(https://github.com/apple-oss-distributions/bootp/blob/f13c186e4f24ffe306ec91a7d4cc04a76b152387/IPConfiguration.bproj/DHCPLease.c#L534-L561),"
                 " so the rows are not a history of earlier leases or networks. LeaseStartDate is a plist "
                 "date value and is reported as UTC without a zone shift. In Apple's published source it "
                 "is the device clock time when a DHCP server reply was accepted "
                 "(https://github.com/apple-oss-distributions/bootp/blob/f13c186e4f24ffe306ec91a7d4cc04a76b152387/IPConfiguration.bproj/dhcp.c#L3265-L3266),"
                 " and a renewal sets it again "
                 "(https://github.com/apple-oss-distributions/bootp/blob/f13c186e4f24ffe306ec91a7d4cc04a76b152387/IPConfiguration.bproj/dhcp.c#L4239-L4240),"
                 " so it is not necessarily when the device first joined the network. The file is not "
                 "always rewritten after a renewal of a short lease "
                 "(https://github.com/apple-oss-distributions/bootp/blob/f13c186e4f24ffe306ec91a7d4cc04a76b152387/IPConfiguration.bproj/dhcp.c#L3666-L3679),"
                 " so the stored date can be older than the last renewal. LeaseLength is in seconds from "
                 "LeaseStartDate "
                 "(https://github.com/apple-oss-distributions/bootp/blob/f13c186e4f24ffe306ec91a7d4cc04a76b152387/IPConfiguration.bproj/dhcp.c#L1459-L1466)."
                 " The iOS builds were not compared with this source. The ClientIdentifier, NetworkID and "
                 "PacketData keys are not reported. PacketData is the stored DHCP reply and can hold "
                 "values such as the DNS servers."),
        "paths": ('*/db/dhcpclient/leases/en*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "wifi",
        "sample_data": {
            "felix_ios17": "iOS 17.6.1 | 6 rows",
            "fsfull002_ios17": "iOS 17.1 | 6 rows",
            "hc_ios18_7": "iOS 18.7.8 | 6 rows",
            "otto_ios17": "iOS 17.5.1 | 6 rows",
            "abe_ios16": "iOS 16.5 | 6 rows",
            "felix23_ios16": "iOS 16.5 | 6 rows",
            "hickman_ios13": "iOS 13.3.1 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | 6 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 6 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 6 rows",
            "falken_ios26": "iOS 26.2.1 | 6 rows",
            "hc_ios17_2": "iOS 17.2.1 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 6 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 6 rows",
        }
    }
}

import plistlib

from scripts.ilapfuncs import artifact_processor, logfunc

_WANTED = ("IPAddress", "LeaseLength", "LeaseStartDate", "RouterHardwareAddress",
           "RouterIPAddress", "SSID")


def format_mac_address(mac_bytes):
    if isinstance(mac_bytes, bytes):
        return ':'.join(f'{b:02x}' for b in mac_bytes)
    return mac_bytes


@artifact_processor
def dhcpLeases(context):
    data_headers = ('Property Name', 'Property Value', 'Source File')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        rel = context.get_relative_path(file_found)
        try:
            with open(file_found, "rb") as fp:
                pl = plistlib.load(fp)
        except (plistlib.InvalidFileException, ValueError, OSError) as ex:
            logfunc(f'Failed to read DHCP lease {file_found}: {ex}')
            continue

        for key, val in pl.items():
            if key not in _WANTED:
                continue
            if key == "LeaseStartDate" and hasattr(val, 'strftime'):
                # plist <date> values are UTC; format as-is (no examiner-local shift)
                val = val.strftime('%Y-%m-%d %H:%M:%S')
            elif key == "RouterHardwareAddress":
                val = format_mac_address(val)
            data_list.append((key, val, rel))
        sources.append(rel)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
