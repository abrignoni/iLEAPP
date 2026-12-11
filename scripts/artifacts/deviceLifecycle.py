__artifacts_v2__ = {
    "softwareUpdateResult": {
        "name": "Software Update and Restore",
        "description": "The previous restore and previous update dates in MobileSoftwareUpdate's "
                       "last_update_result.plist, with the update state and result stored beside them",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per date of last_update_result.plist: PreviousRestoreDate (Previous restore) and "
                 "PreviousUpdateDate (Previous update), in UTC; a date absent from the plist gives no row. "
                 "Update State is PreviousUpdateState and OTA Result is ota-result, reported as stored, their "
                 "values not documented; both describe the plist as a whole, so they repeat on each row. Boot "
                 "UUID is BootUUID. Source File is the plist a row comes from. The plist does not say what a "
                 "restore restored. Checked on a public iOS 17.3 full file system image (both dates); also seen "
                 "on a private sample, without PreviousUpdateDate and ota-result.",
        "paths": ('*/MobileSoftwareUpdate/last_update_result.plist',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | last_update_result.plist | 2 rows"
        },
        "output_types": "standard",
        "artifact_icon": "refresh-cw"
    },
}

import json
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, get_plist_file_content


def _plist(context):
    """The found plists that hold a dictionary, as (path, dictionary)."""
    for found in sorted(str(path) for path in context.get_files_found()):
        content = get_plist_file_content(found)
        if isinstance(content, dict) and content:
            yield found, content


def _text(value):
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).hex()
    if isinstance(value, (dict, list)):
        return json.dumps(value, default=lambda v: v.hex() if isinstance(v, bytes) else str(v), sort_keys=True)
    return '' if value is None else str(value)


@artifact_processor
def softwareUpdateResult(context):
    data_headers = (('Time', 'datetime'), 'Event', 'Boot UUID', 'Update State (as stored)', 'OTA Result (as stored)',
                    'Source File')
    data_list, sources = [], []
    for found, content in _plist(context):
        sources.append(found)
        for key, event in (('PreviousRestoreDate', 'Previous restore'), ('PreviousUpdateDate', 'Previous update')):
            when = content.get(key)
            if isinstance(when, datetime):
                data_list.append((when.replace(tzinfo=timezone.utc) if when.tzinfo is None else when, event,
                                  _text(content.get('BootUUID')), _text(content.get('PreviousUpdateState')),
                                  _text(content.get('ota-result')), context.get_relative_path(found)))
    return data_headers, data_list, '\n'.join(sources)

