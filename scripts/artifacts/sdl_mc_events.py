__artifacts_v2__ = {
    "mc_settings_events": {
        "name": "Sysdiagnose - Managed Configuration Settings Events",
        "description": "Set and remove events recorded per stored field in MCSettingsEvents.plist, with the stored "
                       "process value and time of each event. The file is read from a sysdiagnose or from a "
                       "file system extraction",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-25",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Sysdiagnose",
        "notes": (
            "In a sysdiagnose the file sits under logs/MCState/Shared. In the full file system extractions "
            "listed in sample_data a file of the same name sits under containers/Shared/SystemGroup/"
            "systemgroup.com.apple.configurationprofiles/Library/ConfigurationProfiles. Whether one is a copy "
            "of the other is not established. The key names, words, value shapes and counts below were read on the "
            "images in sample_data other than hickman_ios13_sysdiag, hickman_ios14_sysdiag and "
            "rodeo_ios17_sysdiag. The top-level keys seen are EffectiveSettings, Restrictions, "
            "SystemClientRestrictions, SystemProfileRestrictions and SystemSettings. Not every file has all "
            "five: SystemProfileRestrictions is in the files of ai16_ios26_sysdiag, dexter_ios18, magnet_ios16 "
            "and otto_ios17, and holds events only on ai16_ios26_sysdiag. One row per dictionary in the file "
            "that holds an event, a process and a timestamp. Section is the top-level key and Path is the chain "
            "of keys below it, for example restrictedBool > allowDictation > value. One setting can have several "
            "rows, one per stored field, and under SystemClientRestrictions some rows are on keys named clientType, compliant, "
            "localizedClientDescription or localizedWarning, whose meaning is not established. Event is the "
            "stored event word (set or remove). Process is the value of the stored process "
            "key. On most rows it is a Class.method style label, on others a reverse-DNS name, and on two rows of "
            "hc_ios17_2 a single word. On "
            "ai16_ios26_sysdiag and hc_ios26_sysdiag some end in a UUID or hex suffix. What the writer records in "
            "this key is not established. Timestamp is the stored time, taken as UTC because property list dates "
            "are UTC. The meaning of the event words is not established by a source, and a remove event should "
            "not be read as use of the setting. Each field holds one event, so the file is not a sequence of "
            "changes. Many rows share a time: 586 rows hold 50 distinct times on ai16_ios26_sysdiag and 378 rows "
            "hold 25 on hc_ios26_sysdiag. Settings with no event are not listed, and a setting missing here is "
            "not evidence that it never changed."
        ),
        "paths": (
            '*/MCSettingsEvents.plist',
            '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz',
        ),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "settings",
        "sample_data": {
            "hickman_ios13_sysdiag": "iOS 13.3.1 sysdiagnose | 0 rows",
            "hickman_ios14_sysdiag": "iOS 14.3 sysdiagnose | 271 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 sysdiagnose | 313 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 sysdiagnose | 586 rows",
            "hc_ios26_sysdiag": "iOS 26.6 (23G71) sysdiagnose | 378 rows",
            "abe_ios16": "iOS 16.5 file system | 303 rows",
            "dexter_ios18": "iOS 18.3.2 file system | 362 rows",
            "hc_ios17_2": "iOS 17.2.1 file system | 325 rows",
            "iphone11_ios17": "iOS 17.3 file system | 313 rows",
            "magnet_ios16": "iOS 16.1.1 file system | 301 rows",
            "otto_ios17": "iOS 17.5.1 file system | 336 rows",
        },
    },
    "mc_profile_events": {
        "name": "Sysdiagnose - Managed Configuration Profile Events",
        "description": "Profile operations recorded in MCProfileEvents.plist, with the stored process value and time. "
                       "The file is read from a sysdiagnose or from a file system extraction",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-25",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Sysdiagnose",
        "notes": (
            "One row per entry of the ProfileEvents list. In a sysdiagnose the file sits under "
            "logs/MCState/Shared. In a full file system extraction it was seen under containers/Shared/SystemGroup/"
            "systemgroup.com.apple.configurationprofiles/Library/ConfigurationProfiles. Profile Identifier is the "
            "key of the entry, as stored. It is taken to be the profile's identifier from its shape and the name "
            "of the list; no source was found to confirm that. Operation, Process and Timestamp are as stored. The "
            "operation words are not interpreted. Process need not be a process name: on otto_ios17, the one image "
            "in sample_data with a row, it is a phrase with spaces. Timestamp is a property list date, taken as "
            "UTC. The list can be empty (ai16_ios26_sysdiag, dexter_ios18 and magnet_ios16), and an empty result "
            "is not evidence that no profile was ever installed. On ai16_ios26_sysdiag the list is empty while the settings events file "
            "holds 56 events under SystemProfileRestrictions. What that section records is not established."
        ),
        "paths": (
            '*/MCProfileEvents.plist',
            '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz',
        ),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "certificate",
        "sample_data": {
            "hickman_ios13_sysdiag": "iOS 13.3.1 sysdiagnose | 0 rows",
            "hickman_ios14_sysdiag": "iOS 14.3 sysdiagnose | 0 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 sysdiagnose | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 sysdiagnose | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 (23G71) sysdiagnose | 0 rows",
            "abe_ios16": "iOS 16.5 file system | 0 rows",
            "dexter_ios18": "iOS 18.3.2 file system | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 file system | 0 rows",
            "iphone11_ios17": "iOS 17.3 file system | 0 rows",
            "magnet_ios16": "iOS 16.1.1 file system | 0 rows",
            "otto_ios17": "iOS 17.5.1 file system | 1 rows",
        },
    },
}

import plistlib
import tarfile
import zlib
from datetime import datetime, timezone
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import artifact_processor, get_sysdiagnose_files, logfunc

_READ_ERRORS = (OSError, EOFError, tarfile.TarError, zlib.error,
                plistlib.InvalidFileException, ExpatError, ValueError)


def _utc(value):
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
    return ''


def _events(node, path):
    """Yield (path list, event dict) for every dict holding an event, a process and a timestamp."""
    if isinstance(node, dict):
        if 'event' in node and 'process' in node and 'timestamp' in node:
            yield path, node
            return
        for key, value in node.items():
            yield from _events(value, path + [str(key)])
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _events(value, path + [str(index)])


def _load(file_obj, rel):
    try:
        value = plistlib.loads(file_obj.read())
    except _READ_ERRORS as ex:
        logfunc(f'Failed to read {rel}: {ex}')
        return None
    return value if isinstance(value, dict) else None


@artifact_processor
def mc_settings_events(context):
    data_headers = (('Timestamp', 'datetime'), 'Section', 'Path', 'Event', 'Process', 'Source File')
    data_list = []
    sources = []
    for file_obj, source_path in get_sysdiagnose_files(
            context.get_files_found(), 'MCSettingsEvents.plist', text_mode=False):
        rel = context.get_relative_path(source_path)
        root = _load(file_obj, rel)
        if root is None:
            continue
        sources.append(source_path)
        for section, body in root.items():
            for path, event in _events(body, []):
                data_list.append((_utc(event.get('timestamp')), str(section), ' > '.join(path),
                                  str(event.get('event', '')), str(event.get('process', '')), rel))
    data_list.sort(key=lambda row: (str(row[0]), row[1], row[2]))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def mc_profile_events(context):
    data_headers = (('Timestamp', 'datetime'), 'Profile Identifier', 'Operation', 'Process', 'Source File')
    data_list = []
    sources = []
    for file_obj, source_path in get_sysdiagnose_files(
            context.get_files_found(), 'MCProfileEvents.plist', text_mode=False):
        rel = context.get_relative_path(source_path)
        root = _load(file_obj, rel)
        if root is None:
            continue
        sources.append(source_path)
        entries = root.get('ProfileEvents')
        for entry in entries if isinstance(entries, list) else []:
            if not isinstance(entry, dict):
                continue
            for identifier, body in entry.items():
                if isinstance(body, dict):
                    data_list.append((_utc(body.get('Timestamp')), str(identifier),
                                      str(body.get('Operation', '')), str(body.get('Process', '')), rel))
    data_list.sort(key=lambda row: str(row[0]))
    return data_headers, data_list, '\n'.join(sources)
