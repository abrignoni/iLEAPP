__artifacts_v2__ = {
    "get_spotlightIndexCache": {
        "name": "Spotlight Index Cache V2",
        "description": "Text and pictures in the CoreSpotlight index.spotlightV2 cache files, with the app, date "
                       "and title of the index item each belongs to and the modified time the tool reads from the "
                       "input for each file.",
        "author": '@snoop168, @AlexisBrignoni, Codex, Claude',
        "creation_date": "2025-10-09",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "App, Title, Item ID and Item Created or Start come from the index's store.db or "
                 ".store.db: a cache file is named with the eight bytes of its item's identifier, "
                 "lowest first, in hexadecimal. The naming was worked out from the files. They are "
                 "blank when no item in the index has that identifier; files with a 14-character name "
                 "(18 on three images) matched no item. Image shows the .img files, which held PNG or "
                 "JPEG data on the images checked. Most are small: the longest side was 200 pixels or "
                 "less on 119 of 252 and over 1,000 on one, so do not read one as the full picture. "
                 "Pictures of items of type com.apple.paymentsetupproduct are left out. File Modified "
                 "is the modification time the tool reads from the input for the file as a UTC time, "
                 "to the whole second, such as from a tar header or a zip entry's NTFS or extended "
                 "timestamp field. When the tool reads no UTC time, File Modified is blank and "
                 "Modified (no zone, as stored) shows the date and time the input holds, with no zone "
                 "conversion. That is the case for a FAT directory entry, an exFAT directory entry "
                 "(its stored UTC offset is not applied or shown here) and a zip entry with only its "
                 "DOS date and time. Both columns are blank when the input holds neither, and a "
                 "recorded time of 0 is treated as no time. For a folder or single-file input File "
                 "Modified is the time the operating system reports for that file on the examiner's "
                 "machine, including any conversion it applied, and whatever copied the file there may"
                 " have set it. The staged copy's own time is not reported. File Modified is not read "
                 "from the content of the cache file. A raw image of the Data volume alone is expected"
                 " to have mobile/ at its root, with no var folder in the path; the patterns start at "
                 "mobile/ to match that layout. It was checked against an extraction's path listing "
                 "with private/var removed, not on a raw image.",
        "paths": ('*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/Cache/*/*.txt',
                  '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/Cache/*/*.img',
                  '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/store.db',
                  '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/.store.db',
                  '*/mobile/Library/Spotlight/CoreSpotlight/*/index.spotlightV*/dbStr-*.map.*'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 100 rows",
            "dexter_ios18": "iOS 18.3.2 | 525 rows",
            "falken_ios26": "iOS 26.2.1 | 45 rows",
            "felix_ios17": "iOS 17.6.1 | 1 rows",
            "hc_ios18_7": "iOS 18.7.8 | 35 rows",
            "hc_ios26": "iOS 26.5.2 | 48 rows",
            "hc_ios27": "iOS 27.2 | 67 rows",
            "iphone11_ios17": "iOS 17.3 | 27 rows",
            "magnet_ios16": "iOS 16.1.1 | 6 rows",
            "iphone12_ios18": "iOS 18.7 | 147 rows",
        }
    }
}

import os
from datetime import datetime, timedelta, timezone
from scripts.artifacts.spotlightStore import CREATED, TITLE, index_name_of, is_wallet_offer, spotlight_records
from scripts.ilapfuncs import artifact_processor, check_in_media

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
def get_spotlightIndexCache(context):

    data_list = []
    source_paths = set()
    cached = {}

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(('.txt', '.img')) and os.path.isfile(file_found):
            relative = context.get_relative_path(file_found)
            cached[file_found] = (index_name_of(relative), os.path.basename(file_found)[:-4].lower())

    items = {}
    offers = set()
    if cached:
        wanted = set(cached.values())
        for index_name, record in spotlight_records(context, source_paths):
            key = (index_name, record.cache_name)
            if key in wanted and key not in items:
                items[key] = (record.time(*CREATED), record.app, record.text(*TITLE), record.text('_kMDItemExternalID'))
                if is_wallet_offer(record):
                    offers.add(key)

    for file_found, key in cached.items():
        if key in offers:
            continue
        source_paths.add(file_found)
        text_content = image = ''
        if file_found.endswith('.img'):
            image = check_in_media(file_found, 'Spotlight cached picture') or ''
        else:
            with open(file_found, 'r', encoding="utf-8", errors="replace") as text_file:
                text_content = text_file.read()
        modified, no_zone = _file_times(context.get_seeker(), file_found)
        created, app, title, item_id = items.get(key, ('', '', '', ''))
        data_list.append((_utc(modified), no_zone, created, app, title, text_content, image, item_id, key[0],
                          os.path.basename(os.path.dirname(file_found)), os.path.basename(file_found)))

    data_headers = (('File Modified', 'datetime'), 'Modified (no zone, as stored)', ('Item Created or Start', 'datetime'),
                    'App', 'Title', 'Text Content', ('Image', 'media'), 'Item ID', 'Index', 'Cache Folder', 'Filename')

    return data_headers, data_list, '\n'.join(sorted(source_paths))
