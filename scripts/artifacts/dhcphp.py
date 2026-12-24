__artifacts_v2__ = {
    "dhcpHotspotClients": {
        "name": "DHCP Hotspot Leases",
        "description": "Key and value lines from the db/dhcpd_leases file. Which sharing feature a "
                       "lease belongs to is not recorded in a row.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2024-10-29",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "The file holds one block of lines per lease, between braces. The braces are not reported, so "
                 "the rows do not show where one lease ends and the next begins, and some leases have no "
                 "name line. Check the source file before tying a name to an address. The lease value is the "
                 "lease expiry time in Unix seconds (UTC), written in hexadecimal and shown as stored "
                 "(https://github.com/apple-oss-distributions/bootp/blob/63cb751ca6a4e148704a701090481fd9a895dda0/bootpd.tproj/dhcpd.c#L1163-L1170). "
                 "On six images (iOS 16.5 to 26.5.2) the newest one is exactly 1 hour or 24 hours after the "
                 "file was last modified. It is not the time a device connected, and an expired lease can "
                 "stay in the file "
                 "(https://github.com/apple-oss-distributions/bootp/blob/63cb751ca6a4e148704a701090481fd9a895dda0/bootpd.tproj/bootpd.8#L482-L486). "
                 "The hw_address and identifier values are a type number, a comma and bytes in hexadecimal "
                 "with no leading zeros, so 0a is written as a "
                 "(https://github.com/apple-oss-distributions/bootp/blob/63cb751ca6a4e148704a701090481fd9a895dda0/bootplib/host_identifier.c#L71-L86). "
                 "Allow for this when searching for a MAC address. Unless the identifier type is 0, "
                 "hw_address is a copy of the identifier, which the client device can supply "
                 "(https://github.com/apple-oss-distributions/bootp/blob/63cb751ca6a4e148704a701090481fd9a895dda0/bootpd.tproj/dhcpd.c#L660-L697). "
                 "The iOS builds were not compared with this source. A byte that is not valid UTF-8 is "
                 "shown as \\xNN.",
        "paths": ('*/db/dhcpd_leases*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "wifi",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 15 rows",
            "otto_ios17": "iOS 17.5.1 | 10 rows",
            "abe_ios16": "iOS 16.5 | 23 rows",
            "felix23_ios16": "iOS 16.5 | 23 rows",
            "falken_ios26": "iOS 26.2.1 | 5 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 15 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor


@artifact_processor
def dhcpHotspotClients(context):
    data_headers = ('Key Name', 'Value Data', 'Source File')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        rel = context.get_relative_path(file_found)
        with open(file_found, "r", encoding="utf-8", errors="backslashreplace") as filefrom:
            for line in filefrom:
                cline = line.strip()
                if "=" in cline:
                    key, value = cline.split("=", 1)
                    data_list.append((key, value, rel))
        sources.append(rel)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))
