__artifacts_v2__ = {
    "get_AWESearch": {
        "name": "TikTok - Search History",
        "description": "Search keywords and their stored times from files whose names start with "
                       "AWESearchHistory in a Documents/search_history/history_words "
                       "folder, attributed to TikTok.",
        "author": "@gforce4n6",
        "creation_date": "2023-02-25",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "The files are attributed to TikTok by their folder and name. The module matches on "
                 "the path only and does not check which app owns the container. In "
                 "an iTunes backup the Source File path names the app's bundle ID. In a full file "
                 "system extraction it names the container by a GUID, so confirm the owning app "
                 "from that container's own records. A file holds a list of entries, "
                 "as on abe_ios16 and otto_ios17, or keeps them under a historyList key, as on "
                 "dexter_ios18 and iphone12_ios18. Only keyword and time are reported. The other "
                 "keys of the entries in the second form, and its badMusicList list (empty on those "
                 "two images), are not. Keyword is the value of the "
                 "keyword key as stored. Time is the value of the time key stored with it, read "
                 "as seconds since 2001-01-01 UTC. On abe_ios16 and otto_ios17 the newest entry's "
                 "time is within a second of the file's modification time. On dexter_ios18 and "
                 "iphone12_ios18 the file was modified about 26 days and 32 hours after the newest "
                 "entry, so those two do not test the reading. Which event the time "
                 "marks (the first search for the keyword, the latest repeat of it, or other) is "
                 "not established. The stored time has a fraction of a second, and the report "
                 "shows whole seconds.",
        "paths": ('*/Documents/search_history/history_words/AWESearchHistory*',),
        "output_types": "standard",
        "artifact_icon": "brand-tiktok",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | TikTok 35.6.0 | 6 rows",
            "dexter_ios18": "iOS 18.3.2 | TikTok - Videos, Shop & LIVE 41.8.0 | 3 rows",
            "iphone12_ios18": "iOS 18.7 | TikTok - Videos, Shop & LIVE 42.7.0 | 4 rows",
            "abe_ios16": "iOS 16.5 | TikTok 30.0.0 | 8 rows",
        },
    }
}

import os

from scripts.ilapfuncs import convert_cocoa_core_data_ts_to_utc, get_plist_file_content ,artifact_processor

@artifact_processor
def get_AWESearch(context):
    data_list = []
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        source_dirs.add(os.path.dirname(file_found))

        pl = get_plist_file_content(file_found)
        # Older TikTok versions store a list of search entries at the root;
        # newer versions wrap the same entries in a dict under 'historyList'.
        if isinstance(pl, dict):
            entries = pl.get('historyList') or []
        else:
            entries = pl or []
        for x in entries:
            if not isinstance(x, dict):
                continue
            kword = (x['keyword'])
            cocoatime = (x['time'])
            timestamp = convert_cocoa_core_data_ts_to_utc(cocoatime)
            data_list.append((timestamp, kword, context.get_relative_path(file_found)))
            
    data_headers = (('Time', 'datetime'), 'Keyword', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_dirs))


