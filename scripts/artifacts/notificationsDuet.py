__artifacts_v2__ = {
    "get_notificationsDuet": {
        "name": "Notification Duet",
        "description": "Records of the DuetExpertCenter userNotificationEvents stream (SEGB files)",
        "author": "@JohnHyla, Claude",
        "creation_date": "2026-06-23",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("The names GUID, Title, Subtitle, Body, Bundle ID, Optional Data, Bundle ID 2, Person "
                 "Identifier, Person Info and GUID 2 are this artifact's labels for numbered protobuf "
                 "fields and are not taken from a published schema: GUID is field 1.2, Title 1.3, Subtitle"
                 " 1.4, Body 1.5, Bundle ID 1.8, Optional Data 1.10, Bundle ID 2 1.12, Person Identifier "
                 "1.13, Person Info 1.20 and GUID 2 field 4. The two Time columns carry their field number"
                 " and are read as seconds from 2001-01-01 UTC. Which event Time (field 1.1) marks is not "
                 "established. It is usually the same on every row with one GUID. It can be days before "
                 "the record, and on 17 records it is more than a second after it, by up to 24 days. A "
                 "blank Time (field 1.1) on a Written row can be a stored 0 (88 records on abe_ios16, "
                 "dexter_ios18, felix_ios17, hickman_ios15, iphone11_ios17 and wilkerson_iphone16_ios26). "
                 "Time (field 3) is within one second of the SEGB Timestamp on all 32,131 Written records "
                 "of the images listed in sample_data, so on those images it gives no separate event time."
                 " Rows often share a GUID: 11,080 of the 14,144 GUIDs on those images are on more than "
                 "one Written row. Do not read a row count as a count of notifications. On those images no"
                 " Body is longer than 256 UTF-16 units and 1,435 records have a Body of exactly 256, so a"
                 " Body of that length may be cut short in the stored record. Some characters, such as "
                 "most emoji, count as two units, so 334 of the 1,435 have only 251 to 255 characters. "
                 "Deleted is the state of the SEGB record and does not show that a person cleared or "
                 "deleted a notification. Such a record is listed with its SEGB timestamp, state, file "
                 "name and offset and no decoded field. A record that does not decode, or whose state is "
                 "neither Written nor Deleted, is not listed. There were none on those images. Files whose"
                 " path contains 'tombstone' are not read."),
        "paths": ('*/userNotificationEvents/local/*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 16542 rows",
            "felix_ios17": "iOS 17.6.1 | 376 rows",
            "fsfull002_ios17": "iOS 17.1 | 183 rows",
            "hc_ios18_7": "iOS 18.7.8 | 353 rows",
            "iphone11_ios17": "iOS 17.3 | 27202 rows",
            "iphone14plus_ios18": "iOS 18.0 | 142 rows",
            "otto_ios17": "iOS 17.5.1 | 26256 rows",
            "abe_ios16": "iOS 16.5 | 18231 rows",
            "felix23_ios16": "iOS 16.5 | 5425 rows",
            "jess_ios15": "iOS 15.0.2 | 325 rows",
            "magnet_ios16": "iOS 16.1.1 | 269 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 430 rows",
            "belkactf6_tar": "iOS 16.3 | 35 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 247 rows",
            "falken_ios26": "iOS 26.2.1 | 628 rows",
            "hc_ios17_2": "iOS 17.2.1 | 2899 rows",
            "hc_ios26": "iOS 26.5.2 | 265 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 574 rows",
            "hickman_ios15": "iOS 15.3.1 | 1796 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 5852 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 904 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 25265 rows",
        }
    }
}

import os
from datetime import timezone

from scripts import blackboxprotobuf

from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, webkit_timestampsconv

_TYPEDEF = {
    '1': {'type': 'message',
          'message_typedef': {'1': {'type': 'double', 'name': ''},
                              '2': {'type': 'str', 'name': ''},
                              '3': {'type': 'str', 'name': ''},
                              '4': {'type': 'str', 'name': ''},
                              '5': {'type': 'str', 'name': ''},
                              '6': {'type': 'int', 'name': ''},
                              '8': {'type': 'str', 'name': ''},
                              '9': {'type': 'message', 'message_typedef': {}, 'name': ''},
                              '10': {'type': 'str', 'name': ''},
                              '12': {'type': 'str', 'name': ''},
                              '13': {'type': 'str', 'name': ''},
                              '14': {'type': 'int', 'name': ''},
                              '15': {'type': 'int', 'name': ''},
                              '16': {'type': 'int', 'name': ''},
                              '17': {'type': 'int', 'name': ''},
                              '19': {'type': 'fixed64', 'name': ''},
                              '20': {'type': 'str', 'name': ''}},
          'name': ''},
    '2': {'type': 'int', 'name': ''},
    '3': {'type': 'double', 'name': ''},
    '4': {'type': 'str', 'name': ''},
    '5': {'type': 'int', 'name': ''}}


@artifact_processor
def get_notificationsDuet(context):
    data_headers = (('SEGB Timestamp', 'datetime'), ('Time (field 1.1)', 'datetime'),
                    ('Time (field 3)', 'datetime'), 'SEGB State', 'GUID', 'Title', 'Subtitle',
                    'Body', 'Bundle ID', 'Bundle ID 2', 'Optional Data', 'Person Identifier',
                    'Person Info', 'GUID 2', 'Filename', 'Offset')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('.') or not os.path.isfile(file_found) or 'tombstone' in context.get_relative_path(file_found):
            continue
        rel = context.get_relative_path(file_found)
        if rel not in sources:
            sources.append(rel)

        for record in read_segb_file(file_found):
            segb_time = record.timestamp1.replace(tzinfo=timezone.utc)
            if record.state == EntryState.Written:
                try:
                    protostuff, _ = blackboxprotobuf.decode_message(record.data, _TYPEDEF)
                except Exception:  # pylint: disable=broad-exception-caught
                    continue  # malformed/variant record
                p1 = protostuff.get('1') or {}
                person_info = p1.get('20')
                if isinstance(person_info, list):
                    person_info = ', '.join(person_info)
                # A stored 0, an absent time and an NSDate sentinel (which converts to '') are None,
                # as in the Deleted rows.
                time_1, time_2 = (webkit_timestampsconv(value) or None if value else None
                                  for value in (p1.get('1'), protostuff.get('3')))
                data_list.append((segb_time, time_1, time_2, record.state.name,
                                  p1.get('2'), p1.get('3'), p1.get('4'), p1.get('5'), p1.get('8'),
                                  p1.get('12'), p1.get('10'), p1.get('13'), person_info,
                                  protostuff.get('4'), filename, record.data_start_offset))
            elif record.state == EntryState.Deleted:
                data_list.append((segb_time, None, None, record.state.name, None, None, None, None,
                                  None, None, None, None, None, None, filename,
                                  record.data_start_offset))

    return data_headers, data_list, '\n'.join(sources)
