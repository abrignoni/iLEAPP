__artifacts_v2__ = {
    "softwareUpdateResult": {
        "name": "Mobile Software Update and Restore Dates",
        "description": "The previous restore and previous update dates in MobileSoftwareUpdate's "
                       "last_update_result.plist, with the update state and result stored beside them",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per date of last_update_result.plist: PreviousRestoreDate (Previous restore) and "
                 "PreviousUpdateDate (Previous update), in UTC; a date absent from the plist gives no row. "
                 "Update State is PreviousUpdateState and OTA Result is ota-result, reported as stored, their "
                 "values not documented; both describe the plist as a whole, so they repeat on each row. Boot "
                 "UUID is BootUUID. The source list includes each plist that supplied a date. The file does "
                 "not say what a restore restored. The public iphone11_ios17 image has both dates. A private "
                 "sample had only the restore date and no ota-result.",
        "paths": ('*/MobileSoftwareUpdate/last_update_result.plist',),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | last_update_result.plist | 2 rows"
        },
        "output_types": "standard",
        "artifact_icon": "refresh-cw"
    },
}

from datetime import datetime

from scripts.ilapfuncs import artifact_processor, convert_plist_date_to_utc, get_plist_file_content, logfunc


def _plist(context):
    """The found plists that hold a dictionary, as (path, dictionary)."""
    for found in sorted(str(path) for path in context.get_files_found()):
        content = get_plist_file_content(found)
        if isinstance(content, dict) and content:
            yield found, content


def _text(value):
    return '' if value is None else str(value)


@artifact_processor
def softwareUpdateResult(context):
    data_headers = (('Time', 'datetime'), 'Event', 'Boot UUID', 'Update State (as stored)', 'OTA Result (as stored)')
    data_list, sources = [], []
    for found, content in _plist(context):
        start = len(data_list)
        for key, event in (('PreviousRestoreDate', 'Previous restore'), ('PreviousUpdateDate', 'Previous update')):
            when = content.get(key)
            if isinstance(when, datetime):
                data_list.append((convert_plist_date_to_utc(when), event,
                                  _text(content.get('BootUUID')), _text(content.get('PreviousUpdateState')),
                                  _text(content.get('ota-result'))))
            elif when is not None:
                logfunc(f'last_update_result.plist: {key} in {context.get_relative_path(found)} is '
                        f'{type(when).__name__}, expected datetime; skipped')
        if len(data_list) > start:
            sources.append(found)
    return data_headers, data_list, '\n'.join(sources)
