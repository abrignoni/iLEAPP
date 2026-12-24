__artifacts_v2__ = {
    "chrome_session_tabs": {
        "name": "Chromium Session Tabs - Navigation Entries",
        "description": "Pages held in the tab restore file of a Chromium browser, with the "
                       "address, page title and timestamp the browser stored for each entry, and "
                       "the tab it belongs to.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-04",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Browsers",
        "notes": ("Read from the Sessions/Tabs_<number> files a Chromium browser writes under "
                 "Library/Application Support, with iLEAPP's scripts/snss_parser.py. The pattern carries "
                 "no bundle name because an app's data container is named by an identifier, so the Browser"
                 " column reports the vendor and browser folders the file sits under and the same pattern "
                 "covers Chrome and Edge.\nChromium's source describes the service that writes this file as"
                 " keeping the most recently closed tabs and windows "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_service.h#L37-L43),"
                 " so a row means the page was in the back and forward list of a tab that was recorded "
                 "when it was closed. It does not show that the page was open when the device was seized. "
                 "When a closed item is reopened Chromium writes a kCommandRestoredEntry record, which "
                 "this artifact does not read "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_service_impl.cc#L846-L858);"
                 " no tested file held one.\nOne row per navigation entry, taken from the command Chromium "
                 "calls kCommandUpdateTabNavigation. An entry that cannot be read as far as its transition"
                 " type is skipped; one that ends after that is reported with the unread fields blank. Tab"
                 " ID and Index identify the tab and the position of the entry in that tab's back and "
                 "forward list. The rows with one Tab ID can be only part of that list: Chromium writes at"
                 " most 6 entries before the selected one and collects at most 7 after it "
                 "(gMaxPersistNavigationCount, "
                 "https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/session_constants.cc#L26,"
                 " "
                 "https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_service_helper.cc#L97-L99"
                 " and "
                 "https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_service_impl.cc#L1008-L1018)."
                 " Chromium's restore service also holds at most 25 closed items in its list (kMaxEntries,"
                 " "
                 "https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_service_helper.h#L69-L70),"
                 " and the file is rewritten from that list from time to time "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_service_impl.cc#L764-L773),"
                 " so the file is not a full history. Between rewrites the file can hold more than 25. "
                 "These statements come from Chromium's source. Edge's own code was not checked. The rows "
                 "were not compared with the browser's History database.\nTimestamp is the entry's stored "
                 "time, microseconds since 1601 in UTC. Chromium's iOS source sets it when a navigation "
                 "completes, which includes a reload "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/ios/web/public/navigation/navigation_item.h#L120-L122),"
                 " and also when it creates an entry for a page already in the web view's back and forward"
                 " list "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/ios/web/navigation/navigation_manager_impl.mm#L1570-L1595)."
                 " It is therefore not necessarily when the page was opened: on dexter_ios18 the three "
                 "entries of one tab carry times within 21 microseconds of each other.\nTransition Type (as"
                 " stored) and Referrer Policy (as stored) are integers Chromium defines and are reported "
                 "as stored. The field order is set by WriteToPickle "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/serialized_navigation_entry.cc#L116-L171)."
                 " The format also carries an HTTP status, an original request URL, a post data flag, a "
                 "user agent override flag and a page state blob. On all 50 entries of dexter_ios18, "
                 "hickman_ios15, iphone11_ios17 and wilkerson_iphone16_ios26 those were empty, zero or "
                 "false, which is why they are not reported here. The 6 Edge entries are each four bytes "
                 "longer than Chromium's format. The four bytes left at the end are zero. What they mean "
                 "is not established."),
        "paths": ('*/Library/Application Support/*/Sessions/Tabs_*',),
        "output_types": "standard",
        "artifact_icon": "browser",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 7 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 6 rows",
            "iphone11_ios17": "iOS 17.3 | 6 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 31 rows",
        },
    },
    "chrome_session_tab_state": {
        "name": "Chromium Session Tabs - Tab State",
        "description": "The tabs recorded in the tab restore file of a Chromium browser: the position "
                       "of each tab's selected entry and the timestamp stored for the tab.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-04",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Browsers",
        "notes": ("Read from the same Tabs_<number> files, from the command Chromium calls "
                 "kCommandSelectedNavigationInTab: a tab id, the selected navigation index and a "
                 "timestamp, microseconds since 1601 in UTC. The timestamp belongs to the tab, not to a "
                 "page. Chromium's source describes it as the time the tab was closed and says it is not "
                 "always set "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_types.h#L71-L74);"
                 " a zero is reported blank. One row per record that decodes; a record that does not "
                 "decode is skipped.\nSelected Index is the position of the selected entry among the "
                 "entries written for that tab, counted from zero. It is not the Index column of the "
                 "navigation entries artifact: Chromium writes the number of entries kept before the "
                 "selected one "
                 "(https://github.com/chromium/chromium/blob/c0a4e90e444306fce9f8493d05d1717dcab52504/components/sessions/core/tab_restore_service_impl.cc#L1008-L1023),"
                 " while Index is the position in the tab's full list. The two agree only when the first "
                 "entry written has Index 0. On wilkerson_iphone16_ios26 they differ on 2 of 7 tabs. To "
                 "find the selected entry, sort the rows with the same Tab ID and Source File by Index and"
                 " count from zero. An entry that could not be read has no row, and the log does not say "
                 "so; in that case the count can point to the wrong entry. These statements come from "
                 "Chromium's source. Edge's own code was not checked. No Tab ID was in more than one file "
                 "on the tested images. Browser reports the vendor and browser folders the file sits "
                 "under."),
        "paths": ('*/Library/Application Support/*/Sessions/Tabs_*',),
        "output_types": "standard",
        "artifact_icon": "browser-check",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 3 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 7 rows",
        },
    },
}

import datetime
import os
import re

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.snss_parser import SNSSError, read_navigation_entries, read_selected_navigations

_CHROMIUM_EPOCH = datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)
# Library/Application Support/<vendor>/<browser>/<profile>/Sessions/Tabs_<n>
_BROWSER = re.compile(r'/Library/Application Support/([^/]+)/([^/]+)/', re.I)


def _chromium_time(value):
    """Microseconds since 1601 as an aware UTC datetime; 0 and empty are reported as blank."""
    if value in (None, '', 0):
        return ''
    try:
        return _CHROMIUM_EPOCH + datetime.timedelta(microseconds=int(value))
    except (TypeError, ValueError, OverflowError):
        return ''


def _browser(path):
    """The vendor and browser folders the file sits under, so one pattern still attributes a row."""
    match = _BROWSER.search(path.replace('\\', '/'))
    if not match:
        return ''
    return f'{match.group(1)}/{match.group(2)}'


def _tab_files(context):
    for file_found in sorted(context.get_files_found()):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        if not os.path.basename(file_found).startswith('Tabs_'):
            continue
        yield file_found


@artifact_processor
def chrome_session_tabs(context):
    data_headers = (
        ('Timestamp', 'datetime'),
        'Browser',
        'Tab ID',
        'Index',
        'URL',
        'Title',
        'Transition Type (as stored)',
        'Referrer URL',
        'Referrer Policy (as stored)',
        'Source File',
    )
    data_list = []
    sources = []

    for file_found in _tab_files(context):
        try:
            entries = read_navigation_entries(file_found)
        except (SNSSError, OSError) as error:
            logfunc(f'Chromium Session Tabs: could not read {os.path.basename(file_found)}: {error}')
            continue
        browser = _browser(file_found)
        relative = context.get_relative_path(file_found)
        for entry in entries:
            data_list.append((
                _chromium_time(entry['timestamp']),
                browser,
                entry['tab_id'],
                entry['index'],
                entry['url'],
                entry['title'],
                entry['transition_type'] if entry['transition_type'] is not None else '',
                entry['referrer_url'],
                entry['referrer_policy'] if entry['referrer_policy'] is not None else '',
                relative,
            ))
        if entries:
            sources.append(file_found)

    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def chrome_session_tab_state(context):
    data_headers = (
        ('Timestamp', 'datetime'),
        'Browser',
        'Tab ID',
        'Selected Index',
        'Source File',
    )
    data_list = []
    sources = []

    for file_found in _tab_files(context):
        try:
            records = read_selected_navigations(file_found)
        except (SNSSError, OSError) as error:
            logfunc(f'Chromium Session Tabs: could not read {os.path.basename(file_found)}: {error}')
            continue
        browser = _browser(file_found)
        relative = context.get_relative_path(file_found)
        for record in records:
            data_list.append((
                _chromium_time(record['timestamp']),
                browser,
                record['tab_id'],
                record['index'],
                relative,
            ))
        if records:
            sources.append(file_found)

    return data_headers, data_list, '\n'.join(sources)
