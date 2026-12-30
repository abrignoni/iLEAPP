__artifacts_v2__ = {
    "conDev": {
        "name": "iTunes Computers",
        "description": "Extracts computer and user names recorded in iTunesPrefs (FRPD)",
        "author": "@JamesHabben, Claude",
        "creation_date": "2024-10-23",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": ("Reference: Jack Farley, 'Forensic Analysis of iTunes Backups', "
                 "https://web.archive.org/web/20231205234911/https://farleyforensics.com/2019/04/14/forensic-analysis-of-itunes-backups/"
                 " (the post describes the iTunesPrefs entry in a backup's Info.plist as holding the last "
                 "computers and computer users the device was backed up to, and reports older entries "
                 "being overwritten; this module reads the file of the same name on the device). The "
                 "module looks for the first occurrence of the five bytes 01 01 80 00 00, starts reading "
                 "92 bytes from the start of that marker, and takes the text strings that follow in pairs "
                 "as user name then computer name; a file that does not follow that order would be "
                 "mislabelled. A file without those five bytes gives no rows, which does not show that it "
                 "holds no names. User Name File Offset is the byte offset of the user name in the file, "
                 "counted from 0. The same pair can fill more than one row: on eight of the nine images in"
                 " sample_data every row holds the same pair, so the number of rows is not a count of "
                 "computers. No time is reported for an entry, and what the order of the rows means is not"
                 " established. The report is named after the iTunesPrefs file. A row does not show which "
                 "program on the computer wrote it, or whether it marks a backup, a sync or only a "
                 "connection."),
        "paths": ('*/iTunes_Control/iTunes/iTunesPrefs',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "devices",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 3 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | 3 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 2 rows",
            "belkactf6_tar": "iOS 16.3 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | 3 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor
import os

MAGIC_BYTES = b"\x01\x01\x80\x00\x00"
MAGIC_OFFSET = 92
NAME_OFFSET = 157

@artifact_processor
def conDev(context):
    data_list = []
    data_headers = ('User Name', 'Computer Name', 'User Name File Offset', 'Source File')
    source_files = set()

    for file_found in context.get_files_found():
        with open(file_found, "rb") as f:
            data = f.read()

        #logfunc(f"Data being interpreted for FRPD is of type: {type(data)}")
        
        magic_index = data.find(MAGIC_BYTES)
        if magic_index == -1:
            #logfunc("Magic bytes not found in iTunes Prefs FRPD")
            continue

        source_files.add(str(file_found))

        #logfunc("Found magic bytes in iTunes Prefs FRPD... Finding Usernames and Desktop names now")
        
        names = []
        current_name = bytearray()
        names_start = magic_index + MAGIC_OFFSET
        for i, byte in enumerate(data[names_start:]):
            if byte == 0:
                if current_name:
                    names.append((current_name.decode(), names_start + i - len(current_name)))
                    current_name = bytearray()
            else:
                current_name.append(byte)

        # Process names in pairs
        for i in range(0, len(names), 2):
            if i + 1 < len(names):
                user_name, user_offset = names[i]
                computer_name, _ = names[i+1]
                data_list.append((
                    user_name,
                    computer_name,
                    str(user_offset),
                    os.path.basename(file_found)
                ))
            else:
                user_name, user_offset = names[i]
                data_list.append((
                    user_name,
                    '',
                    str(user_offset),
                    os.path.basename(file_found)
                ))

    return data_headers, data_list, '\n'.join(sorted(source_files))
