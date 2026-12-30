__artifacts_v2__ = {
    "teamsSegmentLocations": {
        "name": "Microsoft Teams - Locations",
        "description": "Location records from the JSON-lines files under "
                       "Library/DriveIQ/segments/current in the Microsoft Teams app container",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Rows come only from an app container whose "
                 ".com.apple.mobile_container_manager.metadata.plist records MCMMetadataIdentifier "
                 "com.microsoft.skype.teams. A DriveIQ folder in a container that records another "
                 "identifier, or whose metadata plist is absent or unreadable, is skipped and named in the"
                 " run log. On hickman_ios14 the container records com.microsoft.skype.teams. What DriveIQ"
                 " is was not established; the name is the folder's. A line that cannot be read as a "
                 "record is skipped and counted in the run log. Timestamp is the record's sourceTimestamp "
                 "value, which ends in Z and is read as UTC, with fractions of a second dropped. Record "
                 "Time is the record's first element, read the same way; a blank means the record holds no"
                 " time there. The other Microsoft Teams DriveIQ artifacts take their Timestamp from the "
                 "first element of their own records. On hickman_ios14 Record Time is later than "
                 "sourceTimestamp on all 53 records, by 0.05 to 4.04 seconds; with the fractions dropped, "
                 "the two columns differ by 1 to 5 seconds. What each of the two times marks is not "
                 "established. Speed, Altitude, Vertical Accuracy and Horizontal Accuracy are shown as "
                 "stored, and the records name no unit. On hickman_ios14 Speed is close to metres per "
                 "second when compared with the distance and the sourceTimestamp difference between "
                 "consecutive points (median ratio 0.99, using the average Speed of the two points). "
                 "Single pairs vary widely. The units of the other three are not established. The records "
                 "also hold course and approximateSpeed values, which are not reported. The same files "
                 "hold record types that no artifact reports. On hickman_ios14 these are 32 of 140 "
                 "records: 16 permissionUpdate, 12 alarm, 2 stay, 1 departure and 1 "
                 "applicationStateChange. What they record is not established."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/DriveIQ/segments/current/*.*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": ["html", "tsv", "timeline", "lava", "kml"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 53 rows",
        }
    },
    "teamsSegmentMotion": {
        "name": "Microsoft Teams - Motion",
        "description": "Motion records from the JSON-lines files under Library/DriveIQ/segments/current in the "
                       "Microsoft Teams app container",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows come only from an app container whose "
                 ".com.apple.mobile_container_manager.metadata.plist records "
                 "MCMMetadataIdentifier com.microsoft.skype.teams. A DriveIQ folder in a "
                 "container that records another identifier, or whose metadata plist is absent "
                 "or unreadable, is skipped and named in the run log. On hickman_ios14 the "
                 "container records com.microsoft.skype.teams. What DriveIQ is was not "
                 "established; the name is the folder's. A line that cannot be read as a record "
                 "is skipped and counted in the run log. Timestamp is the record's first "
                 "element, which ends in Z and is read as UTC, with fractions of a second "
                 "dropped. Rows with different stored times can therefore show the same time: "
                 "the 9 rows of hickman_ios14 hold 9 different times and show 7. The records "
                 "also hold an activity number, which is not reported and whose meaning is not "
                 "established. The same files hold other record types that no artifact reports.",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/DriveIQ/segments/current/*.*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 9 rows",
        }
    },
    "teamsSegmentTimezone": {
        "name": "Microsoft Teams - Timezone",
        "description": "timeCheck records from the JSON-lines files under Library/DriveIQ/segments/current in "
                       "the Microsoft Teams app container",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Rows come only from an app container whose "
                 ".com.apple.mobile_container_manager.metadata.plist records MCMMetadataIdentifier "
                 "com.microsoft.skype.teams. A DriveIQ folder in a container that records another "
                 "identifier, or whose metadata plist is absent or unreadable, is skipped and named in the"
                 " run log. On hickman_ios14 the container records com.microsoft.skype.teams. What DriveIQ"
                 " is was not established; the name is the folder's. A line that cannot be read as a "
                 "record is skipped and counted in the run log. Timestamp is the record's first element, "
                 "which ends in Z and is read as UTC, with fractions of a second dropped. Timezone Offset "
                 "is shown as stored. On both rows of hickman_ios14 it equals the named timezone's offset "
                 "from UTC, in hours, at the record's time. Reason (as stored) is the record's reason "
                 "value; what it refers to is not established. The same files hold other record types that"
                 " no artifact reports."),
        "paths": ('*/mobile/Containers/Data/Application/*/Library/DriveIQ/segments/current/*.*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 2 rows",
        }
    },
    "teamsSegmentPower": {
        "name": "Microsoft Teams - Power Log",
        "description": "Power records from the JSON-lines files under Library/DriveIQ/segments/current in the "
                       "Microsoft Teams app container",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows come only from an app container whose "
                 ".com.apple.mobile_container_manager.metadata.plist records "
                 "MCMMetadataIdentifier com.microsoft.skype.teams. A DriveIQ folder in a "
                 "container that records another identifier, or whose metadata plist is absent "
                 "or unreadable, is skipped and named in the run log. On hickman_ios14 the "
                 "container records com.microsoft.skype.teams. What DriveIQ is was not "
                 "established; the name is the folder's. A line that cannot be read as a record "
                 "is skipped and counted in the run log. Timestamp is the record's first "
                 "element, which ends in Z and is read as UTC, with fractions of a second "
                 "dropped. Battery Level is shown as stored. On hickman_ios14 every value is a "
                 "fraction between 0 and 1, not a percent. The records also hold a chargingState "
                 "number, which is not reported and whose meaning is not established. The same "
                 "files hold other record types that no artifact reports.",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/DriveIQ/segments/current/*.*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 36 rows",
        }
    },
    "teamsSegmentStateChange": {
        "name": "Microsoft Teams - State Change",
        "description": "stateChange records from the JSON-lines files under Library/DriveIQ/segments/current in "
                       "the Microsoft Teams app container",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Rows come only from an app container whose "
                 ".com.apple.mobile_container_manager.metadata.plist records "
                 "MCMMetadataIdentifier com.microsoft.skype.teams. A DriveIQ folder in a "
                 "container that records another identifier, or whose metadata plist is absent "
                 "or unreadable, is skipped and named in the run log. On hickman_ios14 the "
                 "container records com.microsoft.skype.teams. What DriveIQ is was not "
                 "established; the name is the folder's. A line that cannot be read as a record "
                 "is skipped and counted in the run log. Timestamp is the record's first "
                 "element, which ends in Z and is read as UTC, with fractions of a second "
                 "dropped. Change lists every key and value of the record's third element. On "
                 "hickman_ios14, 5 of the 8 rows hold fromState and toState, and 3 hold only "
                 "initialState. What the states describe is not established. The same files hold "
                 "other record types that no artifact reports.",
        "paths": ('*/mobile/Containers/Data/Application/*/Library/DriveIQ/segments/current/*.*',
                  '*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist'),
        "output_types": "standard",
        "artifact_icon": "repeat",
        "sample_data": {
            "hickman_ios14": "iOS 14.3 | Microsoft Teams 2.3.1 | 8 rows",
        }
    }
}

import json
import os
import plistlib
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import artifact_processor, convert_ts_human_to_utc, logfunc

_METADATA_NAME = '.com.apple.mobile_container_manager.metadata.plist'
_TEAMS_ID = 'com.microsoft.skype.teams'
# What plistlib raises on a damaged plist. A cut-short XML plist raises ExpatError, which is not a
# ValueError, and the metadata plist of every app container is read here.
_PLIST_ERRORS = (plistlib.InvalidFileException, ExpatError, AttributeError, LookupError, OSError,
                 ValueError)
# The record types reported here, each of which holds its values in a third element.
_REPORTED = ('location', 'motion', 'timeCheck', 'power', 'stateChange')


def _is_record(value):
    """Whether a parsed line is a list that names a record type and, for a reported type, has an
    object as third element."""
    if not isinstance(value, list) or len(value) < 2:
        return False
    if value[1] not in _REPORTED:
        return True
    return len(value) > 2 and isinstance(value[2], dict)


def _container_ids(context):
    """{container directory: MCMMetadataIdentifier} from each container's own metadata plist."""
    containers = {}
    for found in context.get_files_found():
        path = str(found)
        if os.path.basename(path) != _METADATA_NAME or os.path.isdir(path):
            continue
        try:
            with open(path, 'rb') as handle:
                plist = plistlib.load(handle)
        except _PLIST_ERRORS as error:
            logfunc(f'Microsoft Teams DriveIQ: could not read {context.get_relative_path(path)}: '
                    f'{type(error).__name__}')
            continue
        if isinstance(plist, dict):
            containers[os.path.dirname(path).replace('\\', '/')] = plist.get('MCMMetadataIdentifier')
    return containers


def _seg_ts(value):
    """Normalize a DriveIQ ISO segment timestamp to aware UTC; pass empties/unparseable through."""
    if not value:
        return ''
    cleaned = str(value).replace('T', ' ').replace('Z', '').strip()
    try:
        return convert_ts_human_to_utc(cleaned)
    except (ValueError, TypeError):
        return value


def _iter_records(context):
    """Read all DriveIQ segment files and return (parsed JSON records, joined source paths)."""
    records = []
    sources = []
    containers = _container_ids(context)
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) == _METADATA_NAME or os.path.isdir(file_found):
            continue
        # <container>/Library/DriveIQ/segments/current/<file>
        container = file_found.replace('\\', '/').rsplit('/Library/DriveIQ/', 1)[0]
        identifier = containers.get(container)
        if identifier != _TEAMS_ID:
            reason = ('the identifier of its container could not be read' if identifier is None else
                      f'its container records identifier {identifier!r}, not {_TEAMS_ID}')
            logfunc(f'Microsoft Teams DriveIQ: skipped {context.get_relative_path(file_found)}; {reason}')
            continue
        unread = 0
        try:
            # Read as bytes, so that a line that is not valid UTF-8 costs only itself.
            with open(file_found, 'rb') as fh:
                # One stored line at a time. splitlines also ends a line at a lone carriage return.
                for line in (part for stored in fh for part in stored.splitlines()):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                    except ValueError:
                        unread += 1
                        continue
                    if _is_record(record):
                        records.append(record)
                    else:
                        unread += 1
        except OSError as ex:
            logfunc(f'Microsoft Teams DriveIQ: could not read {context.get_relative_path(file_found)}: '
                    f'{type(ex).__name__}')
            continue
        if unread:
            logfunc(f'Microsoft Teams DriveIQ: skipped {unread} line(s) that could not be read as a record in '
                    f'{context.get_relative_path(file_found)}')
        sources.append(context.get_relative_path(file_found))
    return records, '\n'.join(dict.fromkeys(sources))


@artifact_processor
def teamsSegmentLocations(context):
    data_headers = (('Timestamp', 'datetime'), ('Record Time', 'datetime'), 'Longitude', 'Latitude',
                    'Speed', 'Altitude', 'Vertical Accuracy', 'Horizontal Accuracy')
    data_list = []
    records, source_path = _iter_records(context)
    for serial in records:
        if len(serial) > 2 and serial[1] == 'location':
            payload = serial[2]
            data_list.append((
                _seg_ts(payload.get('sourceTimestamp', '')),
                _seg_ts(serial[0]),
                payload.get('longitude', ''),
                payload.get('latitude', ''),
                payload.get('speed', ''),
                payload.get('altitude', ''),
                payload.get('verticalAccuracy', ''),
                payload.get('horizontalAccuracy', '')))
    return data_headers, data_list, source_path


@artifact_processor
def teamsSegmentMotion(context):
    data_headers = (('Timestamp', 'datetime'), 'Activity')
    data_list = []
    records, source_path = _iter_records(context)
    for serial in records:
        if len(serial) > 2 and serial[1] == 'motion':
            data_list.append((_seg_ts(serial[0]), serial[2].get('activityName', '')))
    return data_headers, data_list, source_path


@artifact_processor
def teamsSegmentTimezone(context):
    data_headers = (('Timestamp', 'datetime'), 'Timezone', 'Timezone Offset', 'Reason (as stored)')
    data_list = []
    records, source_path = _iter_records(context)
    for serial in records:
        if len(serial) > 2 and serial[1] == 'timeCheck':
            payload = serial[2]
            data_list.append((_seg_ts(serial[0]), payload.get('timezone', ''),
                              payload.get('offset', ''), payload.get('reason', '')))
    return data_headers, data_list, source_path


@artifact_processor
def teamsSegmentPower(context):
    data_headers = (('Timestamp', 'datetime'), 'Is plugged in?', 'Battery Level')
    data_list = []
    records, source_path = _iter_records(context)
    for serial in records:
        if len(serial) > 2 and serial[1] == 'power':
            payload = serial[2]
            data_list.append((_seg_ts(serial[0]), payload.get('isPluggedIn', ''),
                              payload.get('batteryLevel', '')))
    return data_headers, data_list, source_path


@artifact_processor
def teamsSegmentStateChange(context):
    data_headers = (('Timestamp', 'datetime'), 'Change')
    data_list = []
    records, source_path = _iter_records(context)
    for serial in records:
        if len(serial) > 2 and serial[1] == 'stateChange':
            agg = ' '.join(f'{a}: {b}' for a, b in serial[2].items())
            data_list.append((_seg_ts(serial[0]), agg))
    return data_headers, data_list, source_path
