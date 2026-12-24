__artifacts_v2__ = {
    "get_spotlightIndexCache": {
        "name": "Spotlight Index Cache V2",
        "description": ("Text and pictures in the cache files of the CoreSpotlight index (folders named "
                 "index.spotlightV and a number), with the app, date and title of the index item each "
                 "belongs to, when found, and the modified time the tool reads from the input for each "
                 "file."),
        "author": '@snoop168, @AlexisBrignoni, Codex, Claude',
        "creation_date": "2025-10-09",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("App, Title, Item ID and Item Created or Start come from the index's store.db or "
                 ".store.db: a cache file is named with the index's own number for the item, in "
                 "hexadecimal. That number is not the Item ID shown. The naming was worked out from the "
                 "files. A 16-character name is read lowest byte first, a 15-character name the same way "
                 "with a leading zero added, and a 14-character name highest byte first. Read that way, a "
                 "14-character name matched an item in the same index on 40 of 54 files on nine images "
                 "(lowest: 5 of 11 on fsfull002_ios17), and a 15-character name on 3 of 4 files on three "
                 "images. The four columns are blank when the tool finds no item with that number in the "
                 "file's own index, which includes an index it could not read. On 5 files on "
                 "fsfull002_ios17 and 4 on hc_ios17_2 the number was only in the Priority index. Title and"
                 " Item Created or Start are also blank when the item holds no such value: on dexter_ios18"
                 " all 525 files matched an item, and Title was blank on 429 and Item Created or Start on "
                 "51. Item Created or Start is the item's content creation date, or its start date when it"
                 " has none, in UTC. What it means is up to the app that indexed the item; it is read from"
                 " the index item, not from the cache file. On the 550 Photos rows of dexter_ios18 and "
                 "iphone12_ios18 it was within a second of the asset's creation date in Photos.sqlite. "
                 "Text Content is the content of the .txt file. On dexter_ios18 and iphone12_ios18, 591 of"
                 " 594 text files belonged to items whose content type is a picture, so do not read it as "
                 "the body of a message or as text a person typed. How the text was produced is not "
                 "established. Image shows the .img files. Do not assume a cached picture is the full "
                 "picture: the longest side was 200 pixels or less on 43 of 57 on dexter_ios18 and 1 of "
                 "100 on abe_ios16. Text and pictures of items whose content type or kind is "
                 "com.apple.paymentsetupproduct are left out. Index is the CoreSpotlight folder the file "
                 "is in, without its NSFileProtection prefix. File Modified is the modification time the "
                 "tool reads from the input for the file as a UTC time, to the whole second, such as from "
                 "a tar header or a zip entry's NTFS or extended timestamp field. When the tool reads no "
                 "UTC time, File Modified is blank and Modified (no zone, as stored) shows the date and "
                 "time the input holds, with no zone conversion. That is the case for a FAT directory "
                 "entry, an exFAT directory entry (its stored UTC offset is not applied or shown here) and"
                 " a zip entry with only its DOS date and time. Both columns are blank when the input "
                 "holds neither, and a recorded time of 0 is treated as no time. For a folder or "
                 "single-file input File Modified is the time the operating system reports for that file "
                 "on the examiner's machine, including any conversion it applied, and whatever copied the "
                 "file there may have set it. The staged copy's own time is not reported. File Modified is"
                 " not read from the content of the cache file. A raw image of the Data volume alone is "
                 "expected to have mobile/ at its root, with no var folder in the path; the patterns start"
                 " at mobile/ to match that layout, which was not tested on such an image."),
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
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 35 rows",
            "hc_ios26": "iOS 26.5.2 | 48 rows",
            "iphone11_ios17": "iOS 17.3 | 27 rows",
            "magnet_ios16": "iOS 16.1.1 | 6 rows",
            "iphone12_ios18": "iOS 18.7 | 147 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 4 rows",
            "belkactf6_tar": "iOS 16.3 | 7 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 2 rows",
            "ctf2020_ios12": "iOS 12.4 | 325 rows",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 12 rows",
            "hc_ios17_2": "iOS 17.2.1 | 15 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 8 rows",
            "hickman_ios13": "iOS 13.3.1 | 26 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 170 rows",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 23 rows",
            "otto_ios17": "iOS 17.5.1 | 31 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 283 rows",
            "hickman_ios14": "iOS 14.3 | 20 rows",
            "hickman_ios15": "iOS 15.3.1 | 19 rows",
        }
    }
}

import os
import re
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


def _cache_name(stem):
    """The 16-character name of the item a cache file belongs to, from the file's name without its extension.

    A 15-character name has lost its leading zero, and a 14-character one holds the identifier
    highest byte first, with the zero top byte left out. Any other name is returned as it is.
    """
    if re.fullmatch('[0-9a-f]{15}', stem):
        return '0' + stem
    if re.fullmatch('[0-9a-f]{14}', stem):
        return bytes.fromhex(stem)[::-1].hex() + '00'
    return stem


@artifact_processor
def get_spotlightIndexCache(context):

    data_list = []
    source_paths = set()
    cached = {}

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(('.txt', '.img')) and os.path.isfile(file_found):
            relative = context.get_relative_path(file_found)
            cached[file_found] = (index_name_of(relative), _cache_name(os.path.basename(file_found)[:-4].lower()))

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
