__artifacts_v2__ = {
    "get_biomeDevWifi": {
        "name": "Biome - WiFi Devices",
        "description": "Parses the SSID and Starting records of the "
                       "Device.Wireless.WiFi biome stream. Starting is field 2, a "
                       "true or false value. Status is worked out by this module from "
                       "Starting: Connected where it is True, Disconnected where it is "
                       "False, and blank otherwise.",
        "author": "@JohnHyla",
        "creation_date": "2024-10-17",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Biome",
        "notes": "Field names are those of the BMDeviceWiFi class, read from BiomeLibrary.framework "
                 "on macOS 27.2.1 (26B131); no iOS copy of the class was read. The framework names "
                 "field 2 starting and does not name its two values. The names Connected and "
                 "Disconnected are listed for this stream in Mattia Epifani, '84 Streams Later, Part"
                 " 2: Inside Apple Biome', https://blog.digital-forensics.it/2026/07/84-streams-late"
                 "r-part-2-inside-apple.html, as values parsed by iLEAPP, so it is not an "
                 "independent source for them, and it does not say which stored value each belongs "
                 "to. Pairing Connected with True is this module's reading and is not sourced. The "
                 "column was reported before as Connect (As Stored), with the integer. On the 17 "
                 "tested images with rows, 2,285 written rows held Starting True on 1,153 and False "
                 "on 1,132. CRC Passed says whether the record's data matched the checksum the SEGB "
                 "container stores for it. A written record that fails the check but still decodes "
                 "is reported and shows False. No row on the tested images shows False. On "
                 "otto_ios17, 77 written records are logged and not reported: 74 failed the check "
                 "and did not give both fields, and 3 were empty. 28 more written trailer entries "
                 "and 30 deleted ones in that file give no row and no log line, because the reader "
                 "skips them. On otto_ios17, 21 of the written rows are records that do not start "
                 "where the record before them in the file ends. Each is read from the first 4-byte "
                 "boundary at or after the end offset of the entry that follows its own in the "
                 "trailer, and only because the stored checksum matches the data there. The trailer "
                 "of that file holds two runs of entries whose end offsets overlap. That fits a data"
                 " area written a second time, but the cause is not sourced. In a SEGB version 2 "
                 "file two trailer entries can point at the same data. The record is then reported "
                 "once per entry, with the same SSID and Offset and two different SEGB Timestamps, "
                 "and which time belongs to the data is not established. On otto_ios17 this happens "
                 "for 6 offsets (12 rows). Deleted rows carry only the SEGB Timestamp, the state, "
                 "the file name and the offset. Their data is not decoded. On the tested images it "
                 "was all zeros or empty, so the check says nothing about what was written and CRC "
                 "Passed is left blank. SEGB Timestamp is the first time of the record header in "
                 "version 1 files and the time of the trailer entry in version 2 files, read as "
                 "seconds from 2001-01-01 UTC. What event it marks is not established. Offset is the"
                 " byte offset in the file named in Filename: where the record data starts in a "
                 "version 1 file, and where the 8-byte entry header before it starts in a version 2 "
                 "file. Files in the stream's tombstone folder are not read. On 14 tested images "
                 "they hold written records with a different message.",
        "paths": ('*/Biome/streams/restricted/Device.Wireless.WiFi/local/*'),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "adams_iphone12mini": "iOS 17.1.1 | 213 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 332 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 38 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1935 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 52 rows",
            "falken_ios26": "iOS 26.2.1 | 250 rows",
            "hc_ios26": "iOS 26.5.2 | 10 rows",
            "dexter_ios18": "iOS 18.3.2 | 432 rows",
            "felix_ios17": "iOS 17.6.1 | 612 rows",
            "fsfull002_ios17": "iOS 17.1 | 228 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1164 rows",
            "iphone11_ios17": "iOS 17.3 | 1287 rows",
            "iphone14plus_ios18": "iOS 18.0 | 16 rows",
            "otto_ios17": "iOS 17.5.1 | 107 rows",
            "abe_ios16": "iOS 16.5 | 2350 rows",
            "felix23_ios16": "iOS 16.5 | 1706 rows",
            "magnet_ios16": "iOS 16.1.1 | 762 rows",
        }
    }
}


import os
import struct
from scripts import blackboxprotobuf
from datetime import timezone
from google.protobuf.message import DecodeError
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, logfunc


@artifact_processor
def get_biomeDevWifi(context):
    typess = {'1': {'type': 'str', 'name': 'SSID'}, '2': {'type': 'int', 'name': 'Starting'}}

    data_list = []
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('.'):
            continue
        if os.path.isfile(file_found):
            if 'tombstone' in context.get_relative_path(file_found):
                continue
        else:
            continue

        stale_slots = 0
        source_dirs.add(os.path.dirname(file_found))
        for record in read_segb_file(file_found):
            ts = record.timestamp1
            ts = ts.replace(tzinfo=timezone.utc)

            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, typess)
                    ssid = protostuff['SSID']
                    connect = protostuff['Starting']
                    status = {1: 'Connected', 0: 'Disconnected'}.get(connect, '')
                    starting = {1: 'True', 0: 'False'}.get(connect, '')
                except (DecodeError, struct.error, KeyError, ValueError, TypeError, IndexError) as ex:
                    # A SEGB v2 file can hold slots whose trailer reads Written while the data there
                    # fails the stored CRC. Most of those do not decode, so they are counted and
                    # reported once per file - one line per record buried the genuine failures.
                    # The CRC only decides how a failure is reported: every record is still decoded,
                    # so a CRC-failed slot that does parse is kept exactly as before.
                    if record.crc_passed is False:
                        stale_slots += 1
                    else:
                        logfunc(f"Skipping biomeDevWifi record due to protobuf decode error: {ex} | "
                                f"File: {context.get_relative_path(file_found)} | "
                                f"Offset: {record.data_start_offset}")
                    continue
                data_list.append((ts, record.state.name, ssid, status, starting,
                                  str(record.crc_passed), filename, record.data_start_offset))

            elif record.state == EntryState.Deleted:
                data_list.append((ts, record.state.name, None, None, None, None, filename, record.data_start_offset))

        if stale_slots:
            logfunc(f"biomeDevWifi: skipped {stale_slots} record(s) with a failed CRC "
                    f"in {context.get_relative_path(file_found)}")

    data_headers = (('SEGB Timestamp', 'datetime'), 'SEGB State', 'SSID', 'Status', 'Starting',
                    'CRC Passed', 'Filename', 'Offset')

    return data_headers, data_list, '\n'.join(sorted(source_dirs))

