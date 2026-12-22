import glob
import os
import plistlib
import re

from datetime import datetime, timedelta, timezone
from scripts.filetype import guess_mime
from scripts.ilapfuncs import artifact_processor, check_in_media

__artifacts_v2__ = {
    "fsCachedData": {
        "name": "fsCachedData",
        "description": "Media and other files cached under fsCachedData",
        "author": "@abrignoni & @stark4n6, @AlexisBrignoni, Codex",
        "creation_date": "2023-02-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "App Data Stores",
        "notes": "Source location in the extraction is provided for each item. File Modified is "
                 "the modification time the tool reads from the input for the file as a UTC time,"
                 " to the whole second, such as from a tar header or a zip entry's NTFS or "
                 "extended timestamp field. When the tool reads no UTC time, File Modified is "
                 "blank and Modified (no zone, as stored) shows the date and time the input "
                 "holds, with no zone conversion. That is the case for a FAT directory entry, an "
                 "exFAT directory entry (its stored UTC offset is not applied or shown here) and "
                 "a zip entry with only its DOS date and time. Both columns are blank when the "
                 "input holds neither, and a recorded time of 0 is treated as no time. For a "
                 "Cellebrite CLBX zip File Modified is the mtime in the zip's metadata.msgpack "
                 "record for the file, and the zip entry's extended timestamp field is not used. "
                 "A member with no record or no usable mtime shows its DOS date and time in "
                 "Modified (no zone, as stored). For a "
                 "folder or single-file input File Modified is the time the operating system "
                 "reports for that file on the examiner's machine, including any conversion it "
                 "applied, and whatever copied the file there may have set it. The staged copy's "
                 "own time is not reported. File Modified is not read from the cached content. Mime "
                 "Type is the type this tool detects from the file's content. It is not a content "
                 "type recorded by the cache, and it is blank when none is detected. "
                 "Bundle Name (inferred) is inferred from the path and is not a recorded link "
                 "between the file and an app. An AppGroup folder anywhere in the path is tested "
                 "first: for a path under an AppGroup container it is the "
                 "file name, without the .plist extension, of a preferences plist in that "
                 "container; for a path under Caches it is the folder path between the "
                 "first Caches folder and the next folder whose name starts with nsurlcache, or "
                 "with fsCachedData when there is none, which can be several folders; for other application container paths it is a "
                 "CFBundleIdentifier or MCMMetadataIdentifier value read from a preferences plist"
                 " in the same container, or the file name, without the .plist extension, of a "
                 "preferences plist there."
                 " It is blank when none is found. It is also blank for a path outside an "
                 "application data container (Containers/Data/Application) that fits none of these "
                 "cases, such as an fsCachedData folder directly under Caches or outside Caches. A "
                 "file whose name ends in .plist is not listed.",
        "paths": (
            '*/fsCachedData/**',
            '*/Shared/AppGroup/*/Library/Preferences/*.plist',
            '*/AppGroup/*/Library/Preferences/*.plist',
            '*/Containers/Data/Application/*/Library/Preferences/*.plist',
        ),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 2746 rows",
            "dexter_ios18": "iOS 18.3.2 | 1708 rows",
            "felix_ios17": "iOS 17.6.1 | 872 rows",
            "fsfull002_ios17": "iOS 17.1 | 298 rows",
            "hc_ios18_7": "iOS 18.7.8 | 2754 rows",
            "iphone11_ios17": "iOS 17.3 | 3900 rows",
            "iphone12_ios18": "iOS 18.7 | 915 rows",
            "iphone14plus_ios18": "iOS 18.0 | 1101 rows",
            "otto_ios17": "iOS 17.5.1 | 3221 rows",
            "abe_ios16": "iOS 16.5 | 4937 rows",
            "felix23_ios16": "iOS 16.5 | 1056 rows",
            "hickman_ios13": "iOS 13.3.1 | 1056 rows",
            "hickman_ios14": "iOS 14.3 | 1991 rows",
            "jess_ios15": "iOS 15.0.2 | 1138 rows",
            "magnet_ios16": "iOS 16.1.1 | 1037 rows",
        }
    }
}

# System plist stems that should be ignored when looking for the main app bundle
IGNORED_SYSTEM_PLISTS = {
    'com.apple.peoplepicker',
    'com.apple.uikit',
    'com.apple.metal',
    'com.apple.mobilephone',
    'com.apple.security',
    'com.apple.locationd',
    'com.apple.webinspector',
    'com.apple.coremedia',
}


def _evidence_path(context, file_found):
    """The file's path inside the evidence, with a leading slash.

    The path rules below run on this and not on the staged path, where a folder of the
    examiner's own named Caches, AppGroup or Application would be read as evidence.
    """
    return '/' + context.get_relative_path(file_found).lstrip('/\\')


def _staged_preferences(file_found, evidence_path, container):
    """The staged Library/Preferences folder of the container the evidence path names."""
    below = re.search(rf'[\/\\]{container}[\/\\][^\/\\]+(.*)$', evidence_path, re.I)
    root = file_found
    for _ in re.findall(r'[\/\\]', below.group(1)):
        root = os.path.dirname(root)
    return os.path.join(root, 'Library', 'Preferences')


def get_application_bundle_name(file_found, evidence_path, app_plist_map):
    """Determine bundle name for Application container paths by inspecting Preferences plists."""
    match = re.search(r'[\/\\]Application[\/\\]([^\/\\]+)', evidence_path, re.I)
    if not match:
        return ''

    app_guid = match.group(1).upper()

    # 1. Look up in pre-indexed plist map
    if app_guid in app_plist_map:
        plist_paths = app_plist_map[app_guid]

        # Prioritize non-system reverse-domain plists
        candidates = []
        for plist_path in plist_paths:
            stem = os.path.splitext(os.path.basename(plist_path))[0]
            if stem.lower() in IGNORED_SYSTEM_PLISTS:
                continue

            # Check if plist contains internal bundle identifier keys
            try:
                with open(plist_path, 'rb') as f:
                    plist_data = plistlib.load(f)
                    if isinstance(plist_data, dict):
                        bundle_id = (
                            plist_data.get('CFBundleIdentifier')
                            or plist_data.get('MCMMetadataIdentifier')
                        )
                        if bundle_id:
                            return str(bundle_id)
            except (OSError, plistlib.InvalidFileException):
                pass

            candidates.append(stem)

        # Fallback to candidate stem matching com.* or org.*
        for stem in candidates:
            if stem.lower().startswith(('com.', 'org.', 'net.', 'io.')):
                return stem

        if candidates:
            return candidates[0]

    # 2. Filesystem Fallback
    pref_dir = _staged_preferences(file_found, evidence_path, 'Application')
    if os.path.isdir(pref_dir):
        for plist_file in glob.glob(os.path.join(pref_dir, '*.plist')):
            stem = os.path.splitext(os.path.basename(plist_file))[0]
            if stem.lower() in IGNORED_SYSTEM_PLISTS:
                continue
            if stem.lower().startswith(('com.', 'org.', 'net.', 'io.')):
                return stem

    return ''


def get_app_group_bundle_name(file_found, evidence_path, app_group_plist_map):
    """Extract bundle name from pre-indexed plist files or filesystem fallback for AppGroup."""
    match = re.search(r'[\/\\]AppGroup[\/\\]([^\/\\]+)', evidence_path, re.I)
    if not match:
        return ''

    app_group_guid = match.group(1).upper()

    # 1. Look up in pre-indexed plist map
    if app_group_guid in app_group_plist_map:
        plist_paths = app_group_plist_map[app_group_guid]
        for plist_path in plist_paths:
            stem = os.path.splitext(os.path.basename(plist_path))[0]
            if stem.lower().startswith(('group.', 'com.', 'org.')):
                return stem

        if plist_paths:
            return os.path.splitext(os.path.basename(plist_paths[0]))[0]

    # 2. Disk Fallback
    pref_dir = _staged_preferences(file_found, evidence_path, 'AppGroup')
    if os.path.isdir(pref_dir):
        for plist_file in glob.glob(os.path.join(pref_dir, '*.plist')):
            return os.path.splitext(os.path.basename(plist_file))[0]

    return ''


def extract_bundle_name(file_found, evidence_path, app_group_plist_map, app_plist_map):
    """Determine the bundle name based on path structure."""
    # Pattern 1: AppGroup paths
    if re.search(r'[\/\\]AppGroup[\/\\]', evidence_path, re.I):
        return get_app_group_bundle_name(file_found, evidence_path, app_group_plist_map)

    # Pattern 2: Between Caches and nsurlcache
    match = re.search(r'[\/\\]Caches[\/\\](.*?)[\/\\]nsurlcache', evidence_path, re.I)
    if match:
        return match.group(1)

    # Pattern 3: Between Caches and fsCachedData
    match = re.search(r'[\/\\]Caches[\/\\](.*?)[\/\\]fsCachedData', evidence_path, re.I)
    if match:
        return match.group(1)

    # Pattern 4: Application container path fallback (e.g. Application Support/fsCachedData)
    if re.search(r'[\/\\]Containers[\/\\]Data[\/\\]Application[\/\\]', evidence_path, re.I):
        return get_application_bundle_name(file_found, evidence_path, app_plist_map)

    return ''


def _utc(seconds):
    """Unix seconds as a UTC datetime in whole seconds, '' for none or a value datetime cannot hold."""
    if seconds is None:
        return ''
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds // 1)
    except (OverflowError, ValueError):
        return ''


def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file.

    The staged copy's own time is not used: for a FAT, exFAT or DOS-only zip reading it is
    that reading placed in the examiner's time zone.
    """
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    # a reading with no zone comes before the older field, which is never read as its UTC time
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


@artifact_processor
def fsCachedData(context):
    data_headers = (
        ('File Modified', 'datetime'),
        'Modified (no zone, as stored)',
        ('Media', 'media'),
        'Mime Type',
        'Filename',
        'Bundle Name (inferred)',
        'Path')
    files_found = [str(file_found) for file_found in context.get_files_found()]

    # Pre-index plist maps by GUID
    app_group_plist_map = {}
    app_plist_map = {}

    for file_found in files_found:
        evidence_path = _evidence_path(context, file_found)
        if (file_found.lower().endswith('.plist')
                and re.search(r'[\/\\]Library[\/\\]Preferences[\/\\]', evidence_path, re.I)):
            # Index AppGroup plists
            ag_match = re.search(r'[\/\\]AppGroup[\/\\]([^\/\\]+)', evidence_path, re.I)
            if ag_match:
                guid = ag_match.group(1).upper()
                app_group_plist_map.setdefault(guid, []).append(file_found)
                continue

            # Index Application plists
            app_match = re.search(r'[\/\\]Application[\/\\]([^\/\\]+)', evidence_path, re.I)
            if app_match:
                guid = app_match.group(1).upper()
                app_plist_map.setdefault(guid, []).append(file_found)

    source_dirs = set()
    results = context.create_artifact_result(
        headers=data_headers,
        estimated_row_count=len(files_found),
    )

    for file_found in files_found:
        if not os.path.isfile(file_found) or file_found.lower().endswith('.plist'):
            continue

        source_dirs.add(os.path.dirname(file_found))
        modified, no_zone = _file_times(context.get_seeker(), file_found)
        modified_time = _utc(modified)
        mime = guess_mime(file_found)
        media_ref = check_in_media(file_found)
        bundle_name = extract_bundle_name(
            file_found, _evidence_path(context, file_found), app_group_plist_map, app_plist_map)

        results.add_row((
            modified_time,
            no_zone,
            media_ref,
            mime,
            os.path.basename(file_found),
            bundle_name,
            context.get_relative_path(file_found)))

    results.set_source_path('\n'.join(sorted(source_dirs)))
    return results
