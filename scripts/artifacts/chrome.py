__artifacts_v2__ = {
    "chromeWebHistory": {
        "name": "Chromium - Web History",
        "description": "Parses web history from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/History*', '*/Edge/*/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*',
                  '*/Chromium/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "history",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 5 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119, Microsoft Edge 120.2210.126 | 14 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 5 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 45 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 21 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 160 rows",
            "hickman_ios15": "iOS 15.3.1 | Brave 1.50, Google Chrome 113.5672.69, Microsoft Edge 112.1722.64 | 16 rows",
        },
    },
    "chromeWebVisits": {
        "name": "Chromium - Web Visits",
        "description": "Parses web visits from Chromium Based Browsers",
        "author": "@stark4n6, @AlexisBrignoni, Claude",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Transition (As Stored) is visits.transition as stored, the signed 32-bit number, so it is "
                 "negative when the 0x80000000 bit is set. Transition Type names its low "
                 "byte, 0 through 10, and Qualifier(s) its qualifier bits, with the names in Chromium's "
                 "page_transition_types.h without the PAGE_TRANSITION_ prefix "
                 "(https://github.com/chromium/chromium/blob/23246e7a66e250e1221b9488c0ff3a44d83af097/ui/base/page_transition_types.h#L30-L162). "
                 "A low byte above 10 leaves Transition Type blank, and a set bit the list does not name "
                 "is left out of Qualifier(s); both can be read from Transition (As Stored). Value 6 is "
                 "shown as AUTO_TOPLEVEL, the header's name for it (line 76); releases before this change "
                 "showed it as START_PAGE. No iOS History file in the survey described below held a visit "
                 "with core type 6, so that name was checked only by the unit test in "
                 "test_chrome_web_visits_source.py. IS_REDIRECT_MASK is shown when either redirect bit is set."
                 " "
                 "Visit Source is read from the visit_source table. At Chromium commit c1fafc37, Chromium "
                 "writes a row there only for a visit whose source is not browsed "
                 "(https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/visit_database.cc#L427-L439) "
                 "and reads a visit with no row as browsed, source 1 (https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/visit_database.cc#L616-L617), "
                 "so a visit with no row is shown as BROWSED (no visit_source row). A stored integer is "
                 "shown as its name in Chromium's history_types.h without the SOURCE_ prefix, followed by "
                 "the number (https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/history_types.h#L50-L59); an integer not named there is shown as "
                 "unknown (n), and any other stored value is shown in Python's text form of it, blank for a NULL; only a text value is covered by the unit test. Chromium 139.0.7258.154 named 0 to 5 "
                 "(https://github.com/chromium/chromium/blob/9e0d6b2b47ffb17007b713429c9a302f9e43847f/components/history/core/browser/history_types.h#L49-L56) "
                 "and 140.0.7339.0 names 6, ACTOR, and 7, OS_MIGRATION_IMPORTED, as well "
                 "(https://github.com/chromium/chromium/blob/6f88d301153935f5ea3ad43fbbb4096ddfe25685/components/history/core/browser/history_types.h#L49-L58); "
                 "the build that first named them was not identified. A 6 or 7 written by a build from "
                 "before those names existed has no Chromium name. The artifact does not check which build "
                 "wrote a row and shows ACTOR (6) or OS_MIGRATION_IMPORTED (7) either way. The names and "
                 "the reading of a missing row as browsed are Chromium's; the sources of Edge, Brave and "
                 "the other Chromium-based browsers were not examined. Visit Source is "
                 "blank when a History file has no visit_source table. A direct SQLite survey found History "
                 "files by path in 11 iOS corpus images (18 files), and every one had the table, so that "
                 "case was exercised only by the unit test. The four iTunes backup images store files "
                 "under hashed names and were not searched. In that survey only two images had visit_source rows, "
                 "all SYNCED (0), which the header describes as synchronized from somewhere else: 22 of the "
                 "52 visits on magnet_ios16 and 15 of the 326 on wilkerson_iphone16_ios26. Chromium's header "
                 "says visits.originator_cache_guid is set only for synced visits originating from a "
                 "different machine "
                 "(https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/history_types.h#L161-L164); "
                 "on wilkerson_iphone16_ios26 it held a value on the 15 SYNCED visits and on none of the "
                 "other 311. On magnet_ios16 it was empty on every visit, so its 22 were not checked that "
                 "way. In the artifact runs on magnet_ios16, wilkerson_iphone16_ios26 and dexter_ios18, "
                 "every other row showed BROWSED (no visit_source row), and Visit Source held that one "
                 "value on all 470 rows of dexter_ios18."
                 " A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/History*', '*/Edge/*/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*',
                  '*/Chromium/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "world",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 17 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119, Microsoft Edge 120.2210.126 | 21 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 6 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 200 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 52 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 470 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | Google Chrome 155.8059.37 | 326 rows",
            "hickman_ios15": "iOS 15.3.1 | Brave 1.50, Google Chrome 113.5672.69, Microsoft Edge 112.1722.64 | 30 rows",
        },
    },
    "chromeWebSearch": {
        "name": "Chromium - Web Searches",
        "description": "Lists History URLs that contain 'search?q=' and shows the q value as the "
                       "search term. Search URLs of any other shape are not reported.",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/History*', '*/Edge/*/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*',
                  '*/Chromium/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119, Microsoft Edge 120.2210.126 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 1 row",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 7 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 57 rows",
            "hickman_ios15": "iOS 15.3.1 | Brave 1.50, Google Chrome 113.5672.69, Microsoft Edge 112.1722.64 | 3 rows",
        },
    },
    "chromeDownloads": {
        "name": "Chromium - Downloads",
        "description": "Parses downloads from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Browsers",
        "notes": "State, Danger Type and Interrupt Reason are labels this module assigns to the stored "
                 "integers, following Chromium's download_constants.h, download_danger_type.h and "
                 "download_interrupt_reason_values.h. A stored value the module has no label for is shown "
                 "as 'Unknown' followed by the stored number in parentheses. A blank Danger Type or "
                 "Interrupt Reason is a stored 0. State 3 is shown as "
                 "'Interrupted'; Chromium names it BUG_140687. Interrupt reason 13 is shown as 'Resume "
                 "Error'; Chromium names it FILE_TOO_SHORT. Chromium's comments say that for danger types "
                 "24 and 25 deep scanning identified sensitive content and will force the download to "
                 "GDrive (24) or OneDrive (25) if the safe browsing extension is installed. For interrupt "
                 "reason 51 the comment reads: local download blocked, for enterprise use, the download "
                 "will be redirected to cloud storage. The labels do not show that a file reached cloud "
                 "storage. No image in sample_data returned a download row, so this decode is not "
                 "exercised on a tested image. It was exercised on constructed rows only (states 1, 3, 4 "
                 "and an unlabelled value; danger types 0, 4, 18, 19, 23, 24, 25 and an unlabelled value; "
                 "interrupt reasons 0, 14, 15, 24, 51 and an unlabelled value). "
                 "Most labels follow the wording Hindsight uses for the same codes (Hindsight, "
                 "'pyhindsight/browsers/chrome.py', "
                 "https://github.com/RyanDFIR/hindsight/blob/45ab943668ca763d402d3015851e86927b18d463/pyhindsight/browsers/chrome.py#L5642-L5884). "
                 "Reference: Chromium, 'download_constants.h', "
                 "https://github.com/chromium/chromium/blob/5ce781396c48ee3f8cde48dcb51d16c0fd4546f1/components/history/core/browser/download_constants.h#L15-L55, "
                 "'download_danger_type.h', "
                 "https://github.com/chromium/chromium/blob/5ce781396c48ee3f8cde48dcb51d16c0fd4546f1/components/download/public/common/download_danger_type.h#L19-L118 "
                 "and 'download_interrupt_reason_values.h', "
                 "https://github.com/chromium/chromium/blob/5ce781396c48ee3f8cde48dcb51d16c0fd4546f1/components/download/public/common/download_interrupt_reason_values.h#L16-L148."
                 " A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/History*', '*/Edge/*/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*',
                  '*/Chromium/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 0 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 0 rows",
        },
    },
    "chromeKeywordSearchTerms": {
        "name": "Chromium - Keyword Search Terms",
        "description": "Parses keyword search terms from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/History*', '*/Edge/*/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*',
                  '*/Chromium/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Google Chrome 120.6099.119, Microsoft Edge 120.2210.126 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 1 row",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 7 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 75 rows",
            "hickman_ios15": "iOS 15.3.1 | Google Chrome 113.5672.69, Microsoft Edge 112.1722.64 | 2 rows",
        },
    },
    "chromeAutofillEntries": {
        "name": "Chromium - Autofill Entries",
        "description": "Parses autofill entries from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Web Data*', '*/Edge/*/Web Data*', '*/app_sbrowser/Default/Web Data*', '*/app_opera/Web Data*',
                  '*/Chromium/Default/Web Data*'),
        "output_types": "standard",
        "artifact_icon": "forms",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 0 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 9 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 21 rows",
            "hickman_ios15": "iOS 15.3.1 | Google Chrome 113.5672.69 | 4 rows",
        },
    },
    "chromeAutofillProfiles": {
        "name": "Chromium - Autofill Profiles",
        "description": "Addresses Chrome and other Chromium-based browsers hold for autofill: name, company, street, city, state, zip code, country, email and phone, with the modified and last used times and the use count",
        "author": "@stark4n6, @AlexisBrignoni, Claude",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-11-04",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Chromium has kept saved addresses in three table layouts, and every layout a database holds is read, one row per address. Up to schema version 112 an address is a row of autofill_profiles, with its names, emails and phones in autofill_profile_names, autofill_profile_emails and autofill_profile_phones under the same guid. Version 113 moved addresses saved on the device to local_addresses, and account addresses sat in contact_info from version 107; both keep their values in a type token table (local_addresses_type_tokens, contact_info_type_tokens) of field type and value (Reference: Chromium, 'address_autofill_table.cc', https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L975 and https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L1009-L1050). Version 134 merged the two into addresses and address_type_tokens and added a record_type column (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L1094-L1105). A layout is read when its tables exist, and a column an older schema lacks is read as empty. Date Modified and Date Last Used are date_modified and use_date, seconds since 1970-01-01 UTC: Chromium writes them with base::Time::ToTimeT (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L379-L396) and reads the autofill_profiles columns with FromTimeT (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L166-L181). A zero is shown blank. Use Count is use_count as stored. Field values are mapped by Chromium's FieldType numbers: First Name is NAME_FIRST (3), Middle Name NAME_MIDDLE (4), Last Name NAME_LAST (5), Email EMAIL_ADDRESS (9), Phone Number PHONE_HOME_WHOLE_NUMBER (14), Company Name COMPANY_NAME (60), Address ADDRESS_HOME_STREET_ADDRESS (77), City ADDRESS_HOME_CITY (33), State ADDRESS_HOME_STATE (34), Zip Code ADDRESS_HOME_ZIP (35), Full Name NAME_FULL (7) and Country ADDRESS_HOME_COUNTRY (36), which holds the stored country code (Reference: Chromium, 'field_types.h', https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/field_types.h#L141-L231 and https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/field_types.h#L171-L175). field_types.h says the list is kept in step with the Autofill server and lists retired numbers as deprecated (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/field_types.h#L22-L26, https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/field_types.h#L159-L161), so the same map is used for every schema version. autofill_profiles keeps the same values in named columns, mapped to the field types Chromium reads them as (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L166-L181, https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L190-L206, https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L304-L307, https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L321-L324); honorific_prefix and full_name_with_honorific_prefix are named NAME_HONORIFIC_PREFIX and NAME_FULL_WITH_HONORIFIC_PREFIX from their column names, the second shown as 'NAME_FULL_WITH_HONORIFIC_PREFIX (deprecated)', since the current source no longer reads them, and field_types.h marks 117 deprecated (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/field_types.h#L327). Other Values lists every other non-empty stored field value with its field type name, or 'type <n>' for a number this artifact does not name, so each stored name, email, phone and address value is reported once. Where a table holds more than one value for a guid and field type, the values are joined with '; '; that case was exercised on a constructed database only. A value stored as a BLOB is reported by its length and not decoded; no tested value was a BLOB. Record Type is record_type of addresses, named from AutofillProfile::RecordType (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/data_model/addresses/autofill_profile.h#L57-L100); local_addresses rows are reported as kLocalOrSyncable (0) and contact_info rows as one of the account types, the tables Chromium keeps those record types in (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L340-L352). Record Type is blank for autofill_profiles rows, which have no record type. Table names the table each row came from. Measured 2026-11-04 on every 'Web Data' file in the 35 registered iOS corpora, 21 copies on 12 of them: autofill_profiles was present in 8 copies on 4 corpora at schema versions 104 to 113 and held rows on hickman_ios15; addresses was present in 6 copies on 4 corpora at versions 141 to 151 and held a row on dexter_ios18, whose Record Type is kAccount (1); local_addresses (8 copies on 5 corpora, versions 113 to 128) and contact_info (14 copies on 7 corpora, versions 107 to 128) held no rows on any, so neither branch is exercised on an iOS image. Six of those copies, on abe_ios16, dexter_ios18, hc_ios17_2, hc_ios26, hexordia_ios1651 and iphone12_ios18, are the Google app's (com.google.GoogleMobile) Library/Application Support/Web Data, which these paths do not match; none held an address row. The local_addresses branch was run on the desktop Web Data files of windows11_arm_chromium_autofill_known_20261103 (fictional addresses saved in Chromium 110, Chromium 120, Google Chrome 157 and Microsoft Edge 156 on Windows 11) staged under iOS app container paths: 7 rows, 2 from autofill_profiles, 2 from local_addresses and 3 from addresses, and the 19 report columns this artifact shares with ALEAPP's Chrome Autofill - Profiles agreed with ALEAPP on the same files, Date Last Used as the same instant in a different stored form. The contact_info branch was exercised on a constructed database only. Other Values held NAME_LAST_SECOND on the dexter_ios18 and hickman_ios15 rows, and NAME_FULL_WITH_HONORIFIC_PREFIX on the hickman_ios15 rows. Middle Name held no value on dexter_ios18 and Company Name none on either image; Use Count held 1 and Date Modified equalled Date Last Used on all 7 known-data rows, where no address was filled into a form. Not read: server_addresses and server_address_metadata, which version 121 dropped (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L1072-L1077); autofill_profile_addresses and autofill_profile_birthdates; the *_status columns of autofill_profile_names, which Chromium reads as a verification status (https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc#L203), and the origin and disallow_settings_visible_updates columns of autofill_profiles; label, language_code and the verification_status and observations columns of the token tables; and the payment card, IBAN and bank account tables."
                 " A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Web Data*', '*/Edge/*/Web Data*', '*/app_sbrowser/Default/Web Data*', '*/app_opera/Web Data*',
                  '*/Chromium/Default/Web Data*'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 0 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | Google Chrome (com.google.chrome.ios) | 0 rows",
            "hc_ios26": "iOS 26.5.2 | Brave (com.brave.ios.browser) | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | Google Chrome 113.5672.69 | 2 rows",
        },
    },
    "chromeBookmarks": {
        "name": "Chromium - Bookmarks",
        "description": "Parses the Bookmarks, Bookmarks.bak and AccountBookmarks files of Chromium based browsers. Only entries "
                       "directly under each root folder are reported; entries inside sub-folders "
                       "are not.",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-31",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder."
                 " "
                 "Bookmarks and AccountBookmarks are the unencrypted bookmark file names in Chromium's "
                 "bookmark_constants.cc (kLocalOrSyncableBookmarksFileName and kAccountBookmarksFileName, "
                 "https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/bookmarks/common/bookmark_constants.cc#L13-L16). "
                 "The same file names encrypted bookmark files (lines 17 to 26), which this artifact does "
                 "not read. Each AccountBookmarks file that holds entries gets its own report, named "
                 "<Browser> - Account Bookmarks, and the Source "
                 "column of the combined report names the file of every row. Chrome iOS AccountBookmarks "
                 "files were read on iphone11_ios17, dexter_ios18 and otto_ios17. No Edge or Chromium "
                 "AccountBookmarks file matched on the images run (iphone11_ios17, dexter_ios18, "
                 "otto_ios17, hickman_ios15, hc_ios18_7), so those two paths are unexercised. Releases "
                 "through v2026.4.5 did not read AccountBookmarks.",
        "paths": ('*/Chrome/*/Bookmarks*', '*/Edge/*/Bookmarks*', '*/app_sbrowser/Default/Bookmarks*', '*/app_opera/Bookmarks*',
                  '*/Chromium/Default/Bookmarks*', '*/Chrome/*/AccountBookmarks*', '*/Edge/*/AccountBookmarks*',
                  '*/Chromium/Default/AccountBookmarks*'),
        "output_types": "standard",
        "artifact_icon": "bookmark",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 1 row",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119, Microsoft Edge 120.2210.126 | 4 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 0 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Google Chrome 113.5672.69, Microsoft Edge 112.1722.64 | 3 rows",
        },
    },
    "chromeCookies": {
        "name": "Chromium - Cookies",
        "description": "Parses Cookies from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus carries such a file, so that path was exercised against a "
                 "constructed composite and not against a tested image. No sample_data is recorded for this "
                 "artifact, so nothing here shows the Cookies read returning rows on an iOS image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Cookies*', '*/Edge/*/Cookies*', '*/app_sbrowser/Default/Cookies*', '*/app_opera/Cookies*', '*/Chromium/Default/Cookies*'),
        "output_types": "standard",
        "artifact_icon": "cookie",
    },
    "chromeLoginData": {
        "name": "Chromium - Login Data",
        "description": "Parses the logins table of Login Data and of Login Data For Account from "
                       "Chromium based browsers and from the Google app. Each browser and file name pair is reported as its "
                       "own table, so two profile folders of one browser that share a file name share "
                       "a table. In the combined table the Source column names the file a row came "
                       "from. The "
                       "Password column is the stored password_value after an AES-CBC decrypt with "
                       "a fixed key built into this module; whether iOS stores use that scheme is "
                       "not established here, so the column may not hold the password. Created "
                       "Time is date_created read as microseconds from 1601 or from 1970, "
                       "whichever gives the year closer to the year the tool is run.",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-11-04",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus "
                 "carries such a file, so that path was exercised against a constructed composite and not "
                 "against a tested image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile as Google, the CFBundleDisplayName of the Google app's Info.plist "
                 "on abe_ios16, dexter_ios18, hc_ios17_2, hc_ios26, hexordia_ios1651 and iphone12_ios18. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder."
                 " "
                 "Chromium names the file of its account store Login Data For Account and the file of its "
                 "profile store Login Data, and describes the account store as \"Gaia-account-scoped "
                 "storage\" and the profile store as \"profile (i.e. local) storage\" (Reference: Chromium "
                 "140.0.7339.122, components/password_manager/core/browser/: password_manager_constants.cc "
                 "lines 9-12 for the file names, password_store_factory_util.cc lines 47 and 56 for which "
                 "store uses which, and password_form.h lines 466-469 for the store descriptions, "
                 "https://chromium.googlesource.com/chromium/src/+/refs/tags/140.0.7339.122/components/"
                 "password_manager/core/browser/password_form.h). Both "
                 "files have the same logins columns on dexter_ios18 and iphone11_ios17, so one query reads "
                 "both. Among the registered iOS corpus images, Login Data For Account is present in a "
                 "browser profile folder the paths read on otto_ios17, dexter_ios18, iphone11_ios17 and "
                 "cookbook_ios1751 (Chrome) and on hc_ios18_7, iphone11_ios17 and hc_ios26 (Brave's "
                 "Chromium/Default). Of those browser profile files, only dexter_ios18 (4 rows) and "
                 "iphone11_ios17 (12 rows) have rows in it, all from Chrome, and on both images Login Data "
                 "has none. On dexter_ios18 "
                 "every password_value in Chrome's and in the Google app's Login Data For Account starts "
                 "with v10. The decrypt in this module gives an empty Password for the 4 Chrome rows and "
                 "for 3 of the 4 Google app rows; the fourth Google app row decrypts to a single "
                 "character, which is not shown to be the password. On iphone11_ios17 every row has Blacklisted by User set to 1 and an empty "
                 "Username and password_value. Releases through v2026.4.5 skipped Login Data For Account."
                 " "
                 "The last path reads the Login Data and Login Data For Account the Google app "
                 "(com.google.GoogleMobile) keeps directly under its Library/Application Support. Among the "
                 "registered iOS corpus images iLEAPP can read (the two iTunes backups are encrypted), that "
                 "path matches files only in the Google app's container, "
                 "on abe_ios16, dexter_ios18, hc_ios17_2, hc_ios26, hexordia_ios1651 and iphone12_ios18. "
                 "Only dexter_ios18 has rows there: 4 in Login Data For Account, whose origin_url, "
                 "username_value, signon_realm and date_created are the same as those of the 4 rows in "
                 "Chrome's Login Data For Account on that image, while password_value differs. The same "
                 "folder holds a Web Data, which chromeCreditCards and chromePaymentsCustomerData read and "
                 "the autofill artifacts here do not: of its autofill, autofill_profiles, contact_info, "
                 "local_addresses and addresses tables, each one present has no rows on any of those "
                 "images. It also holds "
                 "an Account Web Data, which chromeCreditCards and chromePaymentsCustomerData read; on "
                 "dexter_ios18 its masked_credit_cards and payments_customer_data tables have one row each. On four of "
                 "the images it holds an Affiliation Database, which no artifact reads. Releases through "
                 "v2026.4.5 did not read the Google app's Login Data files.",
        "paths": ('*/Chrome/*/Login Data*', '*/Edge/*/Login Data*', '*/app_sbrowser/Default/Login Data*', '*/app_opera/Login Data*', '*/Chromium/Default/Login Data*',
                  '*/Containers/Data/Application/*/Library/Application Support/Login Data*'),
        "output_types": "standard",
        "artifact_icon": "key",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119, Microsoft Edge 120.2210.126 | 12 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122, Google 388.0 | 8 rows",
            "cookbook_ios1751": "iOS 17.5.1 | Google Chrome 128.6613.92 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 0 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124, Google 269.0 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | Google Chrome 113.5672.69 | 12 rows",
            "hc_ios26": "iOS 26.5.2 | Brave Browser & Search Engine 1.91.1, Google 430.3 | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | Google 285.0 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | Google 295.0 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | Google 399.2 | 0 rows",
        },
    },
    "chromeTopSites": {
        "name": "Chromium - Top Sites",
        "description": "Parses Top Sites from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "The redirects column is absent from the version-5 Top Sites schema observed "
                 "on every corpus store checked (iOS 16.1.1-26.5.2); it is reported blank there."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Top Sites*', '*/Edge/*/Top Sites*', '*/app_sbrowser/Default/Top Sites*', '*/app_opera/Top Sites*', '*/Chromium/Default/Top Sites*'),
        "output_types": ['lava', 'tsv', 'html'],
        "artifact_icon": "star",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 1 row",
            "iphone11_ios17": "iOS 17.3 | Google Chrome 120.6099.119 | 1 row",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 0 rows",
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | Google Chrome (com.google.chrome.ios) | 0 rows",
            "hc_ios26": "iOS 26.5.2 | Brave (com.brave.ios.browser) | 7 rows",
            "hickman_ios15": "iOS 15.3.1 | Google Chrome 113.5672.69, Microsoft Edge 112.1722.64 | 2 rows",
        },
    },
    "chromeOfflinePages": {
        "name": "Chromium - Offline Pages",
        "description": "Parses Offline Pages from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus carries such a file, so that path was exercised against a "
                 "constructed composite and not against a tested image. No sample_data is recorded for this "
                 "artifact, so nothing here shows the Offline Pages read returning rows on an iOS image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Offline Pages/metadata/OfflinePages.db*', '*/Edge/*/Offline Pages/metadata/OfflinePages.db*',
                  '*/app_sbrowser/Default/Offline Pages/metadata/OfflinePages.db*',
                  '*/Chromium/Default/Offline Pages/metadata/OfflinePages.db*'),
        "output_types": "standard",
        "artifact_icon": "wifi-off",
    },
    "chromeMediaHistorySessions": {
        "name": "Chromium - Media History Sessions",
        "description": "Parses Media History Sessions from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus carries such a file, so that path was exercised against a "
                 "constructed composite and not against a tested image. No sample_data is recorded for this "
                 "artifact, so nothing here shows the Media History read returning rows on an iOS image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Media History*', '*/Edge/*/Media History*', '*/app_sbrowser/Default/Media History*',
                  '*/app_opera/Media History*', '*/Chromium/Default/Media History*'),
        "output_types": "standard",
        "artifact_icon": "movie",
    },
    "chromeMediaHistoryPlaybacks": {
        "name": "Chromium - Media History Playbacks",
        "description": "Parses Media History Playbacks from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus carries such a file, so that path was exercised against a "
                 "constructed composite and not against a tested image. No sample_data is recorded for this "
                 "artifact, so nothing here shows the Media History read returning rows on an iOS image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Media History*', '*/Edge/*/Media History*', '*/app_sbrowser/Default/Media History*',
                  '*/app_opera/Media History*', '*/Chromium/Default/Media History*'),
        "output_types": "standard",
        "artifact_icon": "player-play",
    },
    "chromeMediaHistoryOrigins": {
        "name": "Chromium - Media History Origins",
        "description": "Parses Media History Origins from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus carries such a file, so that path was exercised against a "
                 "constructed composite and not against a tested image. No sample_data is recorded for this "
                 "artifact, so nothing here shows the Media History read returning rows on an iOS image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Media History*', '*/Edge/*/Media History*', '*/app_sbrowser/Default/Media History*',
                  '*/app_opera/Media History*', '*/Chromium/Default/Media History*'),
        "output_types": "standard",
        "artifact_icon": "world",
    },
    "chromeNetworkActionPredictor": {
        "name": "Chromium - Network Action Predictor",
        "description": "Parses Network Action Predictor records from Chromium Based Browsers",
        "author": "@stark4n6",
        "creation_date": "2024-11-10",
        "last_update_date": "2026-10-26",
        "requirements": "none",
        "category": "Browsers",
        "notes": "A database that cannot be read is logged and skipped, so the other browsers on the device "
                 "are still reported. The case this covers is a file left beside a hot rollback journal, "
                 "which a read-only connection cannot roll back (Reference: SQLite, 'Result and Error "
                 "Codes', SQLITE_READONLY_ROLLBACK, https://www.sqlite.org/rescode.html#readonly_rollback). "
                 "No registered iOS corpus carries such a file, so that path was exercised against a "
                 "constructed composite and not against a tested image. No sample_data is recorded for this "
                 "artifact, so nothing here shows the Network Action Predictor read returning rows on an "
                 "iOS image."
                 " "
                 "Browser Name comes from the app container's bundle identifier: com.google.chrome.ios is "
                 "reported as Chrome, com.brave.ios.browser as Brave, com.microsoft.msedge as Edge and "
                 "com.google.GoogleMobile (the Google app) as Google. In "
                 "a full file system the identifier is read from the container's "
                 ".com.apple.mobile_container_manager.metadata.plist (MCMMetadataIdentifier). In an iTunes"
                 " backup it is the container folder name, which follows the seeker's backup layout. No "
                 "iTunes backup in the corpus was run for this case; it is covered by a unit test only "
                 "(admin/test/scripts/test_chrome_browser_name.py). Any other file is named from its path "
                 "inside the container, or inside the extraction when it is in no container, which is "
                 "tested for app_sbrowser (Browser), brave, microsoft (Edge), opera, chromium and chrome, "
                 "in that order; the first test that matches names the browser, and it is Unknown when "
                 "none matches. Folders above the extraction, such as the case folder, are never read. "
                 "Brave keeps its profile under Application Support/Chromium on hc_ios18_7, hc_ios26, "
                 "iphone11_ios17 and hickman_ios15, which releases v2026.1.0 through v2026.4.5 reported as"
                 " Chromium."
                 " "
                 "The paths read every profile folder under Chrome and under Edge, not only Default. On "
                 "dexter_ios18 Chrome's only profile is in a folder named by a UUID, and on hickman_ios15 "
                 "and iphone11_ios17 Edge keeps Microsoft/Edge/Default and Default-AAD. Default-AAD holds "
                 "History, Web Data and Login Data on both; each was read and gave no rows. These "
                 "artifacts in releases through v2026.4.5 read only Chrome/Default and no Edge folder.",
        "paths": ('*/Chrome/*/Network Action Predictor*', '*/Edge/*/Network Action Predictor*','*/app_sbrowser/Default/Network Action Predictor*',
                  '*/app_opera/Network Action Predictor*', '*/Chromium/Default/Network Action Predictor*'),
        "output_types": ['lava', 'tsv', 'html'],
        "artifact_icon": "trending-up",
    },
    "chromeVisitAnnotations": {
        "name": "Chromium - Visit Annotations",
        "description": "One row per visit named in the content_annotations, context_annotations or clusters_and_visits tables of Chromium History databases, with the search terms, tab and window, HTTP response code, and the time Chromium kept in the visit's task ID.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Browsers",
        "notes": ("Reads three tables of each History database that carry a visit ID, content_annotations, context_annotations and clusters_and_visits (CREATE TABLE statements in visit_annotations_database.cc lines 227 to 258, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/visit_annotations_database.cc#L227-L258, and 1559 to 1569), and gives one row per visit ID found in any of them. Visit Time is added when the visits table still holds a row with that ID, and the URL comes from the urls table when that row's URL is still there; Visits Row Present says whether the visits row exists, and is blank when the database has no visits table. Visit Time is visits.visit_time, microseconds since 1601-01-01 UTC (visit_database.cc line 401 and sql/statement.cc lines 69 to 71, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/sql/statement.cc#L69-L71); Chrome on iOS gives it the timestamp of the navigation entry the tab committed (history_tab_helper.mm lines 165 and 166, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/ios/chrome/browser/history/model/history_tab_helper.mm#L165-L166). Visits Row Present held Yes on all 986 rows of the images in sample_data, so URL Source was urls on every row. A visit ID with no visits row, and the two fallbacks for its URL (clusters_and_visits.normalized_url, then content_annotations.search_normalized_url), are exercised only by the unit test in test_chrome_visit_annotations.py. No image with cleaned history was tested; an iOS History database in which history was cleared, in Chrome or by another tool, while annotation rows survived would test these branches. Task ID Time is context_annotations.task_id read as microseconds since 1601-01-01 UTC. When a navigation finishes, Chrome on iOS gives the committed entry a task ID equal to that entry's timestamp since the time origin in microseconds (ios_task_tab_helper.mm lines 62 to 64, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/ios/chrome/browser/complex_tasks/model/ios_task_tab_helper.mm#L62-L64), and copies it into the visit's annotations only when it holds one for that entry (history_tab_helper.mm lines 145 to 157, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/ios/chrome/browser/history/model/history_tab_helper.mm#L145-L157); otherwise the column keeps its default of -1, which is shown blank. base::Time counts microseconds from 1601 (https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/base/time/time.h#L539). Of the 863 context_annotations rows on the images in sample_data, 587 held -1. Of the 276 rows with both times, Task ID Time was never later than Visit Time, was within one second of it on 269, and was up to about 100 seconds earlier (100.03 at most) on wilkerson_iphone16_ios26. Task ID Time is also blank for a visit with no context_annotations row, as on 76 of the 468 rows of dexter_ios18. Search Terms, Alternative Title and Password State are content_annotations columns, blank for a visit with no row there; Password State is named from url_row.h (https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/url_row.h#L240-L244). Only dexter_ios18 and wilkerson_iphone16_ios26 held content_annotations rows. Search Terms held a value on 180 of the 468 rows of dexter_ios18 and 195 of the 324 rows of wilkerson_iphone16_ios26, Alternative Title had no value on any row, and Password State held kUnknown (0) on every row that has one. Both are kept for when a store fills them: url_row.h describes alternative_title as an alternative page title for the visit and password_state as whether a password form was found on the page (lines 269 to 276), which can show that a page in the history held a password form. Foreground Duration (seconds) is total_foreground_duration and Seconds Since Last Visit to URL is duration_since_last_visit, both written in microseconds (visit_annotations_database.cc lines 361 to 365 and sql/statement.cc, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/sql/statement.cc#L344-L360) and divided by one million here. history_types.h records -1 second for the foreground duration when it was not recorded, and -1 second for the time since the last visit when the URL had no earlier visit or the history service did not answer in time, and caps that time at 30 days (https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/history_types.h#L1008-L1028); a negative value is shown blank. Foreground Duration (seconds) and Seconds Since Last Visit to URL had no value on any row of the images in sample_data; on wilkerson_iphone16_ios26, read directly with SQLite, all 277 context_annotations rows held -1 second in both. Page End Reason is named from page_end_reason.h (https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/page_load_metrics/common/page_end_reason.h#L17-L62). Page End Reason held END_NONE (0) on every row that has one; 0 is also the value history_types.h gives the field before it is set, so it does not show how a page ended. Response Code (as stored) is the HTTP status from the navigation's response headers, or 0 when it had none (history_tab_helper.mm lines 115 to 118 and 159, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/ios/chrome/browser/history/model/history_tab_helper.mm#L115-L118); 0 is also the column's default. It held 0, 200 and 401 on the images in sample_data. Tab ID and Window ID are Chromium session IDs (history_tab_helper.mm lines 138 to 143), shown as stored, and blank when -1. Cluster ID and Cluster Interaction State come from clusters_and_visits, the state named from history_types.h lines 1086 to 1093; that table's key is the cluster and visit pair, so a visit in several clusters lists each, separated by commas, with one state per cluster in the same order. Only wilkerson_iphone16_ios26 held clusters_and_visits rows: 3 visits in one cluster, all kDefault (0); Cluster ID and Cluster Interaction State had no value on any row of the other images. Not shown: browser_type, root_task_id, parent_task_id, the context and content flags, visibility_score, floc_protected_score, the cluster score and engagement_score, categories, entities, related_searches, page_topics_model_version, has_url_keyed_image, url_for_deduping, url_for_display and page_language; normalized_url and search_normalized_url are shown only when they supply the URL. The visited_links table is not read: Chrome on iOS passes no top-level or frame URL when it adds a visit (history_tab_helper.mm lines 175 to 179, https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/ios/chrome/browser/history/model/history_tab_helper.mm#L175-L179), and the table held no rows on six of the images in sample_data and did not exist on abe_ios16, hickman_ios15 and magnet_ios16. The source cited is Chromium's, at commit 4481a926e7a0232eef1826357fedf6ea61f945f2; the sources of Brave and Edge were not examined. Microsoft Edge's History databases held rows on hickman_ios15 and iphone11_ios17. Brave's History databases (Chromium/Default) on hc_ios18_7, hickman_ios15 and iphone11_ios17 had the three tables with no rows. Browser Name is named as in Chromium - Web History, and held Chrome on every row except the Edge rows of hickman_ios15 and iphone11_ios17. Source is the History database's path in the extraction. A History database that cannot be read is logged and skipped."),
        "paths": ('*/Chrome/*/History*', '*/Edge/*/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*',
                  '*/Chromium/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Google Chrome 114.5735.124 | 129 rows",
            "cookbook_ios1751": "iOS 17.5.1 | Google Chrome 128.6613.92 | 12 rows",
            "dexter_ios18": "iOS 18.3.2 | Google Chrome 140.7339.122 | 468 rows",
            "hc_ios18_7": "iOS 18.7.8 | Brave Browser & Search Engine 1.88 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Brave 1.50, Google Chrome 113.5672.69, Microsoft Edge 112.1722.64 | 14 rows",
            "iphone11_ios17": "iOS 17.3 | Brave Private Web Browser, VPN 1.61.1, Google Chrome 120.6099.119, Microsoft Edge 120.2210.126 | 9 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Chrome 108.5359.112 | 25 rows",
            "otto_ios17": "iOS 17.5.1 | Google Chrome 127.6533.107 | 5 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | Google Chrome 155.8059.37 | 324 rows",
        },
    },
}

import os
import plistlib
import urllib.parse
import json
import datetime
import re
import sqlite3

from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2

from scripts.artifact_report import ArtifactHtmlReport
from scripts.ilapfuncs import logfunc, get_next_unused_name, open_sqlite_db_readonly, does_column_exist_in_db, lava_process_artifact, lava_insert_sqlite_data, artifact_processor, convert_ts_human_to_utc
from scripts.context import Context


# Bundle identifiers recorded by the container manager (MCMMetadataIdentifier) on the iOS
# corpus images for apps whose Chromium stores these artifacts read, and the name each is
# reported as.
_BROWSER_IDENTIFIERS = {
    'com.google.chrome.ios': 'Chrome',
    'com.brave.ios.browser': 'Brave',
    'com.microsoft.msedge': 'Edge',
    'com.google.GoogleMobile': 'Google',
}
_CONTAINER = re.compile(r'(?:^|/)Containers/Data/Application/([^/]+)(?=/)')
_UUID = re.compile(r'^[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$')
_METADATA_NAME = '.com.apple.mobile_container_manager.metadata.plist'
_container_identifiers = {}


def _container_identifier(relative, container):
    """Return the MCMMetadataIdentifier of the container holding a file, or ''.

    In an iTunes backup the seeker names the container folder by bundle identifier
    (search_files.get_root_path_from_domain), so the folder name is the identifier.
    In a full file system it is a UUID and the identifier is read from the container's
    metadata plist, found through the seeker once per container.
    """
    if not _UUID.match(container):
        return container
    root = relative[:relative.index(container) + len(container)]
    key = (Context.get_data_folder(), root)
    if key not in _container_identifiers:
        identifier = ''
        try:
            found = Context.get_seeker().search(
                f'*/Containers/Data/Application/{container}/{_METADATA_NAME}')
        except ValueError:  # no seeker outside a run
            found = []
        for path in found:
            if Context.get_relative_path(str(path)).replace('\\', '/') != f'{root}/{_METADATA_NAME}':
                continue
            try:
                with open(path, 'rb') as handle:
                    value = plistlib.load(handle)
            except (OSError, plistlib.InvalidFileException, ValueError):
                continue
            if isinstance(value, dict) and isinstance(value.get('MCMMetadataIdentifier'), str):
                identifier = value['MCMMetadataIdentifier']
        _container_identifiers[key] = identifier
    return _container_identifiers[key]


def get_browser_name(file_name):
    """Name the browser that wrote a file from evidence inside the extraction only.

    The app container's bundle identifier decides when it is a known browser. Otherwise
    the folder names inside the container (or inside the extraction, for a file outside
    any container) are tested, never the examiner's own folders above the data folder.
    """
    relative = Context.get_relative_path(str(file_name)).replace('\\', '/')
    container = _CONTAINER.search(relative)
    if container:
        identifier = _container_identifier(relative, container.group(1))
        if identifier in _BROWSER_IDENTIFIERS:
            return _BROWSER_IDENTIFIERS[identifier]
        relative = relative[container.end():]

    name = relative.lower()
    if 'app_sbrowser' in name:
        return 'Browser'
    if 'brave' in name:
        return 'Brave'
    elif 'microsoft' in name:
        return 'Edge'
    elif 'opera' in name:
        return 'Opera'
    elif 'chromium' in name:
        return 'Chromium'
    elif 'chrome' in name:
        return 'Chrome'
    else:
        return 'Unknown'


def decrypt(ciphertxt, key=b"peanuts"):
    if re.match(rb"^v1[01]",ciphertxt):
        ciphertxt = ciphertxt[3:]
    salt = b"saltysalt"
    derived_key = PBKDF2(key, salt, 0x10, 1)
    iv = b" "*0x10
    cipher = AES.new(derived_key, AES.MODE_CBC, IV=iv)
    try:
        plaintxt_pad = cipher.decrypt(ciphertxt)
        plaintxt = plaintxt_pad[:-ord(plaintxt_pad[len(plaintxt_pad)-1:])]
    except ValueError as ex:
        logfunc('Exception while decrypting data: ' + str(ex))
        plaintxt = b''
    return plaintxt


def get_valid_date(d1, d2):
    '''Returns a valid date based on closest year to now'''
    # Since the dates in question will be hundreds of years apart, this should be easy
    if d1 == '': return d2
    if d2 == '': return d1

    year1 = int(d1[0:4])
    year2 = int(d2[0:4])

    today = datetime.datetime.today()
    diff1 = abs(today.year - year1)
    diff2 = abs(today.year - year2)

    if diff1 < diff2:
        return d1
    else:
        return d2


# Chromium components/history/core/browser/history_types.h, enum VisitSource.
_VISIT_SOURCES = {
    0: 'SYNCED', 1: 'BROWSED', 2: 'EXTENSION', 3: 'FIREFOX_IMPORTED', 4: 'IE_IMPORTED',
    5: 'SAFARI_IMPORTED', 6: 'ACTOR', 7: 'OS_MIGRATION_IMPORTED',
}


def _visit_source(has_table, source_row, source):
    """Visit Source as shown: '' without the table, BROWSED for a visit with no row."""
    if not has_table:
        return ''
    if source_row is None:
        return 'BROWSED (no visit_source row)'
    if isinstance(source, int) and not isinstance(source, bool):
        return f"{_VISIT_SOURCES.get(source, 'unknown')} ({source})"
    return '' if source is None else str(source)


def _has_table(file_found, table):
    db = open_sqlite_db_readonly(file_found)
    if db is None:
        return False
    try:
        return db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                          (table,)).fetchone() is not None
    except sqlite3.Error:
        return False
    finally:
        db.close()


def _read_rows(file_found, browser_name, label, query):
    '''Run one query against a Chromium database and return its rows.

    Returns None when the database cannot be read, so the caller skips that
    file instead of ending the whole artifact. Without this, one unreadable
    database raises out of the loop and every browser already collected on the
    device is dropped with it.

    The case seen in practice is a database left beside a hot rollback
    journal: SQLite has to write to replay and clear the journal, which a
    read-only handle cannot do. sqlite3.connect() is lazy, so that failure
    surfaces at the first statement rather than at the open, which is why the
    query and not just the open has to be guarded.
    '''
    db = open_sqlite_db_readonly(file_found)
    if db is None:
        return None
    try:
        cursor = db.cursor()
        cursor.execute(query)
        return cursor.fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Unable to read {browser_name} - {label} in {file_found}: {ex}')
        return None
    finally:
        db.close()


@artifact_processor
def chromeWebHistory(context):

    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []
    data_headers = ['Last Visit Time', 'URL', 'Title', 'Visit Count', 'Typed Count', 'ID', 'Hidden']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []
    
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'History':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)
            
        # Web History
        all_rows = _read_rows(file_found, browser_name, 'Web History', '''
        SELECT
        datetime(last_visit_time/1000000 + (strftime('%s','1601-01-01')),'unixepoch') AS LastVisitDate,
        url AS URL,
        title AS Title,
        visit_count AS VisitCount,
        typed_count AS TypedCount,
        id AS ID,
        CASE hidden
            WHEN 0 THEN ''
            WHEN 1 THEN 'Yes'
        END as Hidden
        FROM urls
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Web History'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9] # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []

            for row in all_rows:
                dt = convert_ts_human_to_utc(row[0])
                data_list.append((dt,row[1],row[2],row[3],row[4],row[5],row[6]))
            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeWebHistory"
            category = __artifacts_v2__[module_name]["category"]
            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Web History data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeWebVisits(context):

    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []
    data_headers = ['Visit Timestamp', 'URL', 'Title', 'Duration', 'Transition (As Stored)', 'Transition Type',
                    'Qualifier(s)', 'Visit Source', 'From Visit URL']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']
    
    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'History':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)
        has_source = _has_table(file_found, 'visit_source')
        source_columns = 'visit_source.id, visit_source.source' if has_source else 'NULL, NULL'
        source_join = 'LEFT JOIN visit_source ON visit_source.id = visits.id' if has_source else ''

        #Web Visits
        all_rows = _read_rows(file_found, browser_name, 'Web Visits', f'''
        SELECT
        datetime(visits.visit_time/1000000 + (strftime('%s','1601-01-01')),'unixepoch'),
        urls.url,
        urls.title,
        CASE visits.visit_duration
            WHEN 0 THEN ''
            ELSE strftime('%H:%M:%f', visits.visit_duration / 1000000.000,'unixepoch')
        END as Duration,
        CASE visits.transition & 0xff
            WHEN 0 THEN 'LINK'
            WHEN 1 THEN 'TYPED'
            WHEN 2 THEN 'AUTO_BOOKMARK'
            WHEN 3 THEN 'AUTO_SUBFRAME'
            WHEN 4 THEN 'MANUAL_SUBFRAME'
            WHEN 5 THEN 'GENERATED'
            WHEN 6 THEN 'AUTO_TOPLEVEL'
            WHEN 7 THEN 'FORM_SUBMIT'
            WHEN 8 THEN 'RELOAD'
            WHEN 9 THEN 'KEYWORD'
            WHEN 10 THEN 'KEYWORD_GENERATED'
            ELSE NULL
        END AS CoreTransitionType,
        trim((CASE WHEN visits.transition & 0x00800000 THEN 'BLOCKED, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x01000000 THEN 'FORWARD_BACK, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x02000000 THEN 'FROM_ADDRESS_BAR, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x04000000 THEN 'HOME_PAGE, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x08000000 THEN 'FROM_API, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x10000000 THEN 'CHAIN_START, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x20000000 THEN 'CHAIN_END, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x40000000 THEN 'CLIENT_REDIRECT, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x80000000 THEN 'SERVER_REDIRECT, ' ELSE '' END ||
        CASE WHEN visits.transition & 0xC0000000 THEN 'IS_REDIRECT_MASK, ' ELSE '' END),', ')
        AS Qualifiers,
        Query2.url AS FromURL,
        visits.transition AS RawTransition,
        {source_columns}
        FROM visits
        LEFT JOIN urls ON visits.url = urls.id
        LEFT JOIN (SELECT urls.url,urls.title,visits.visit_time,visits.id FROM visits LEFT JOIN urls ON visits.url = urls.id) Query2 ON visits.from_visit = Query2.id
        {source_join}
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Web Visits'
            report = ArtifactHtmlReport(report_name)
            #check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9] # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()

            data_list = []
            for row in all_rows:
                dt = convert_ts_human_to_utc(row[0])
                data_list.append((dt, row[1], row[2], row[3], row[7], row[4], row[5],
                                  _visit_source(has_source, row[8], row[9]), row[6]))
            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeWebVisits"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Web Visits data available')

    return all_data_headers, all_data, '\n'.join(report_files)

@artifact_processor
def chromeWebSearch(context):

    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Last Visit Time', 'Search Term', 'URL', 'Title', 'Visit Count']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']
    
    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'History':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        #Web Search
        all_rows = _read_rows(file_found, browser_name, 'Web Search', '''
        SELECT
            url,
            title,
            visit_count,
            datetime(last_visit_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        FROM urls
        WHERE url like '%search?q=%'
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Web Search'
            report = ArtifactHtmlReport(report_name)
            #check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9] # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()

            data_list = []
            for row in all_rows:
                dt = convert_ts_human_to_utc(row[3])
                search = row[0].split('search?q=')[1].split('&')[0]
                search = urllib.parse.unquote(search).replace('+', ' ')
                data_list.append((dt, search, row[0], row[1], row[2]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()
            
            # Generate LAVA output

            module_name = "chromeWebSearch"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Web Search Terms data available')

    return all_data_headers, all_data, '\n'.join(report_files)


# Labels for the stored downloads.state, danger_type and interrupt_reason integers. A value
# with no label is shown as Unknown (n); a NULL stays blank.
_DOWNLOAD_STATE_SQL = '''
        CASE state
            WHEN "0" THEN "In Progress"
            WHEN "1" THEN "Complete"
            WHEN "2" THEN "Canceled"
            WHEN "3" THEN "Interrupted"
            WHEN "4" THEN "Interrupted"
            ELSE 'Unknown (' || state || ')'
        END'''

_DOWNLOAD_DANGER_TYPE_SQL = '''
        CASE danger_type
            WHEN "0" THEN ""
            WHEN "1" THEN "Dangerous"
            WHEN "2" THEN "Dangerous URL"
            WHEN "3" THEN "Dangerous Content"
            WHEN "4" THEN "Content May Be Malicious"
            WHEN "5" THEN "Uncommon Content"
            WHEN "6" THEN "Dangerous But User Validated"
            WHEN "7" THEN "Dangerous Host"
            WHEN "8" THEN "Potentially Unwanted"
            WHEN "9" THEN "Allowlisted by Policy"
            WHEN "10" THEN "Pending Scan"
            WHEN "11" THEN "Blocked - Password Protected"
            WHEN "12" THEN "Blocked - Too Large"
            WHEN "13" THEN "Warning - Sensitive Content"
            WHEN "14" THEN "Blocked - Sensitive Content"
            WHEN "15" THEN "Safe - Deep Scanned"
            WHEN "16" THEN "Dangerous, But User Opened"
            WHEN "17" THEN "Prompt For Scanning"
            WHEN "18" THEN "Blocked - Unsupported Type"
            WHEN "19" THEN "Dangerous Account Compromise"
            WHEN "20" THEN "Deep Scan Failed"
            WHEN "21" THEN "Prompt For Local Password Scanning"
            WHEN "22" THEN "Pending Local Password Scan"
            WHEN "23" THEN "Blocked - Scan Failed"
            WHEN "24" THEN "Forced Save to Google Drive"
            WHEN "25" THEN "Forced Save to OneDrive"
            ELSE 'Unknown (' || danger_type || ')'
        END'''

_DOWNLOAD_INTERRUPT_REASON_SQL = '''
        CASE interrupt_reason
            WHEN "0" THEN ""
            WHEN "1" THEN "File Error"
            WHEN "2" THEN "Access Denied"
            WHEN "3" THEN "Disk Full"
            WHEN "5" THEN "Path Too Long"
            WHEN "6" THEN "File Too Large"
            WHEN "7" THEN "Virus"
            WHEN "10" THEN "Temporary Problem"
            WHEN "11" THEN "Blocked"
            WHEN "12" THEN "Security Check Failed"
            WHEN "13" THEN "Resume Error"
            WHEN "14" THEN "File Hash Mismatch"
            WHEN "15" THEN "File Same As Source"
            WHEN "20" THEN "Network Error"
            WHEN "21" THEN "Operation Timed Out"
            WHEN "22" THEN "Connection Lost"
            WHEN "23" THEN "Server Down"
            WHEN "24" THEN "Invalid Network Request"
            WHEN "30" THEN "Server Error"
            WHEN "31" THEN "Range Request Error"
            WHEN "32" THEN "Server Precondition Error"
            WHEN "33" THEN "Unable To Get File"
            WHEN "34" THEN "Server Unauthorized"
            WHEN "35" THEN "Server Certificate Problem"
            WHEN "36" THEN "Server Access Forbidden"
            WHEN "37" THEN "Server Unreachable"
            WHEN "38" THEN "Content Length Mismatch"
            WHEN "39" THEN "Cross Origin Redirect"
            WHEN "40" THEN "Canceled"
            WHEN "41" THEN "Browser Shutdown"
            WHEN "50" THEN "Browser Crashed"
            WHEN "51" THEN "Local Download Blocked"
            ELSE 'Unknown (' || interrupt_reason || ')'
        END'''


@artifact_processor
def chromeDownloads(context):

    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Start Time', 'End Time', 'Last Access Time', 'URL', 'Target Path', 'State', 'Danger Type',
                    'Interrupt Reason', 'Opened?', 'Received Bytes', 'Total Bytes']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    lava_data_headers[1] = (lava_data_headers[1], 'datetime')
    lava_data_headers[2] = (lava_data_headers[2], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']
    
    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'History':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        #Downloads
        # check for last_access_time column, an older version of chrome db (32) does not have it
        if does_column_exist_in_db(file_found, 'downloads', 'last_access_time') == True:
            last_access_time_query = '''
            CASE last_access_time 
                WHEN "0" 
                THEN "" 
                ELSE datetime(last_access_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
            END AS "Last Access Time"'''
        else:
            last_access_time_query = "'' as last_access_query"

        all_rows = _read_rows(file_found, browser_name, 'Downloads', f'''
        SELECT
        CASE start_time  
            WHEN "0" 
            THEN "" 
            ELSE datetime(start_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "Start Time", 
        CASE end_time 
            WHEN "0" 
            THEN "" 
            ELSE datetime(end_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "End Time", 
        {last_access_time_query},
        tab_url, 
        target_path, 
        {_DOWNLOAD_STATE_SQL},
        {_DOWNLOAD_DANGER_TYPE_SQL},
        {_DOWNLOAD_INTERRUPT_REASON_SQL},
        opened, 
        received_bytes, 
        total_bytes
        FROM downloads
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Downloads'
            report = ArtifactHtmlReport(report_name)
            #check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9] # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                data_list.append((row[0],row[1],row[2],row[3],row[4],row[5],row[6],row[7],row[8],row[9],row[10]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeDownloads"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Downloads data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeKeywordSearchTerms(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Last Visit Time','Term','URL']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']
    
    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'History':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        #Search Terms
        all_rows = _read_rows(file_found, browser_name, 'Keyword Search Terms', '''
        SELECT
            url_id,
            term,
            id,
            url,
            datetime(last_visit_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        FROM keyword_search_terms, urls
        WHERE url_id = id
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Keyword Search Terms'
            report = ArtifactHtmlReport(report_name)
            #check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9] # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                dt = convert_ts_human_to_utc(row[4])
                data_list.append((dt, row[1], row[3]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeKeywordSearchTerms"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Keyword Search Terms data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeAutofillEntries(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Date Created', 'Field', 'Value', 'Date Last Used', 'Count']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    lava_data_headers[3] = (lava_data_headers[3], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    module_name = "chromeAutofillEntries"
    category = __artifacts_v2__[module_name]["category"]
    
    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'Web Data':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue

        # One unreadable database must not end the artifact. See _read_rows for
        # why the query, and not just the open, has to be guarded.
        try:
            cursor = db.cursor()
            columns = [i[1] for i in cursor.execute('PRAGMA table_info(autofill)')]
            # Note: 'date_created' presence selects the modern autofill schema.
            modern_schema = 'date_created' in columns
            if modern_schema:
                cursor.execute('''
                select
                    datetime(date_created, 'unixepoch'),
                    name,
                    value,
                    datetime(date_last_used, 'unixepoch'),
                    count
                from autofill
                ''')
            else:
                cursor.execute('''
                select
                    datetime(autofill_dates.date_created, 'unixepoch'),
                    autofill.name,
                    autofill.value,
                    autofill.count
                from autofill
                join autofill_dates on autofill_dates.pair_id = autofill.pair_id
                ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} - Autofill - Entries in {file_found}: {ex}')
            continue
        finally:
            db.close()

        report_files.append(file_found)

        if modern_schema:
            if len(all_rows) > 0:
                report_name = f'{browser_name} - Autofill - Entries'
                report = ArtifactHtmlReport(report_name)
                # check for existing and get next name for report file, so report from another file does not get overwritten
                report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
                report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
                report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
                report.add_script()

                data_list = []
                for row in all_rows:
                    created_dt = convert_ts_human_to_utc(row[0])
                    last_used_dt = convert_ts_human_to_utc(row[3])
                    data_list.append((created_dt, row[1], row[2], last_used_dt, row[4]))

                report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
                report.end_artifact_report()

                # Generate LAVA output

                table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                               lava_data_headers, len(data_list),
                                                                               artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

                lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

                # Add browser name column to the data
                data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

                # Add current list to the combined list
                all_data.extend(data_list)

            else:
                logfunc(f'No {browser_name} - Autofill - Entries data available')

        else:
            if len(all_rows) > 0:
                report_name = f'{browser_name} - Autofill - Entries'
                report = ArtifactHtmlReport(report_name)
                # check for existing and get next name for report file, so report from another file does not get overwritten
                report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
                report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
                report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
                report.add_script()
                data_list = []
                for row in all_rows:
                    created_dt = convert_ts_human_to_utc(row[0])
                    data_list.append((created_dt, row[1], row[2], None, row[3]))

                report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
                report.end_artifact_report()

                # Generate LAVA output

                table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                               lava_data_headers, len(data_list),
                                                                               artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

                lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

                # Add browser name column to the data
                data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

                # Add current list to the combined list
                all_data.extend(data_list)

            else:
                logfunc(f'No {browser_name} - Autofill - Entries data available')

    return all_data_headers, all_data, '\n'.join(report_files)


# Chromium has kept saved addresses in three layouts, and each one a database holds
# is read: autofill_profiles with its autofill_profile_names, _emails and _phones side
# tables up to schema version 112; local_addresses and contact_info, each with a type
# token table, from 113 (contact_info from 107) to 133; and addresses with
# address_type_tokens from 134, which merged the two and added record_type.
# Reference: Chromium, 'address_autofill_table.cc',
# https://github.com/chromium/chromium/blob/33f34ef179f55596f6c2fc8a55878b7ccf6276e4/components/autofill/core/browser/webdata/addresses/address_autofill_table.cc
#
# FieldType values as Chromium stores them in the type column of the token tables:
# components/autofill/core/browser/field_types.h, same commit. Retired values are
# marked deprecated there and not given to another field, so the same map is used for
# every schema version; 117 is one, which older releases still wrote (line 327). Only
# the values an address can hold are named; any other value is reported as "type <n>".
CHROME_FIELD_TYPES = {
    3: 'NAME_FIRST', 4: 'NAME_MIDDLE', 5: 'NAME_LAST', 6: 'NAME_MIDDLE_INITIAL',
    7: 'NAME_FULL', 8: 'NAME_SUFFIX', 9: 'EMAIL_ADDRESS', 10: 'PHONE_HOME_NUMBER',
    11: 'PHONE_HOME_CITY_CODE', 12: 'PHONE_HOME_COUNTRY_CODE',
    13: 'PHONE_HOME_CITY_AND_NUMBER', 14: 'PHONE_HOME_WHOLE_NUMBER',
    30: 'ADDRESS_HOME_LINE1', 31: 'ADDRESS_HOME_LINE2', 32: 'ADDRESS_HOME_APT_NUM',
    33: 'ADDRESS_HOME_CITY', 34: 'ADDRESS_HOME_STATE', 35: 'ADDRESS_HOME_ZIP',
    36: 'ADDRESS_HOME_COUNTRY', 60: 'COMPANY_NAME', 77: 'ADDRESS_HOME_STREET_ADDRESS',
    79: 'ADDRESS_HOME_SORTING_CODE', 81: 'ADDRESS_HOME_DEPENDENT_LOCALITY',
    83: 'ADDRESS_HOME_LINE3', 103: 'ADDRESS_HOME_STREET_NAME',
    104: 'ADDRESS_HOME_HOUSE_NUMBER', 105: 'ADDRESS_HOME_SUBPREMISE',
    106: 'ADDRESS_HOME_OTHER_SUBUNIT', 107: 'NAME_LAST_FIRST', 108: 'NAME_LAST_CONJUNCTION',
    109: 'NAME_LAST_SECOND', 110: 'NAME_HONORIFIC_PREFIX', 114: 'ADDRESS_HOME_ADDRESS',
    115: 'ADDRESS_HOME_ADDRESS_WITH_NAME', 116: 'ADDRESS_HOME_FLOOR',
    117: 'NAME_FULL_WITH_HONORIFIC_PREFIX (deprecated)',
    121: 'PHONE_HOME_CITY_CODE_WITH_TRUNK_PREFIX',
    122: 'PHONE_HOME_CITY_AND_NUMBER_WITHOUT_TRUNK_PREFIX', 123: 'PHONE_HOME_NUMBER_PREFIX',
    124: 'PHONE_HOME_NUMBER_SUFFIX', 133: 'DELIVERY_INSTRUCTIONS', 135: 'ADDRESS_HOME_OVERFLOW',
    136: 'ADDRESS_HOME_LANDMARK', 140: 'ADDRESS_HOME_OVERFLOW_AND_LANDMARK',
    141: 'ADDRESS_HOME_ADMIN_LEVEL2', 142: 'ADDRESS_HOME_STREET_LOCATION',
    143: 'ADDRESS_HOME_BETWEEN_STREETS', 144: 'ADDRESS_HOME_BETWEEN_STREETS_OR_LANDMARK',
    145: 'ADDRESS_HOME_STREET_LOCATION_AND_LOCALITY',
    146: 'ADDRESS_HOME_STREET_LOCATION_AND_LANDMARK',
    150: 'ADDRESS_HOME_DEPENDENT_LOCALITY_AND_LANDMARK', 151: 'ADDRESS_HOME_BETWEEN_STREETS_1',
    152: 'ADDRESS_HOME_BETWEEN_STREETS_2', 153: 'ADDRESS_HOME_HOUSE_NUMBER_AND_APT',
    156: 'ADDRESS_HOME_APT', 157: 'ADDRESS_HOME_APT_TYPE', 163: 'ALTERNATIVE_FULL_NAME',
    164: 'ALTERNATIVE_GIVEN_NAME', 165: 'ALTERNATIVE_FAMILY_NAME', 201: 'ADDRESS_HOME_ZIP_PREFIX',
    202: 'ADDRESS_HOME_ZIP_SUFFIX', 207: 'ADDRESS_HOME_ZIP_AND_CITY',
}

# The field types given a column of their own, in the order the leading columns
# (First Name to Zip Code) and then Full Name and Country take them.
_CHROME_LEADING_TYPES = (3, 4, 5, 9, 14, 60, 77, 33, 34, 35)
_CHROME_TRAILING_TYPES = (7, 36)
_CHROME_SHOWN_TYPES = _CHROME_LEADING_TYPES + _CHROME_TRAILING_TYPES

# AutofillProfile::RecordType, components/autofill/core/browser/data_model/addresses/
# autofill_profile.h lines 57-100, same commit.
_CHROME_RECORD_TYPES = {0: 'kLocalOrSyncable', 1: 'kAccount', 2: 'kAccountHome',
                        3: 'kAccountWork', 4: 'kAccountNameEmail'}

# Metadata table, type token table and the record type its rows have. local_addresses
# holds kLocalOrSyncable profiles and contact_info the account ones
# (GetLegacyProfileMetadataTable, address_autofill_table.cc lines 340-352); addresses
# carries the record type in a column of its own.
CHROME_TOKEN_LAYOUTS = (
    ('addresses', 'address_type_tokens', None),
    ('local_addresses', 'local_addresses_type_tokens', 'kLocalOrSyncable (0)'),
    ('contact_info', 'contact_info_type_tokens', 'kAccount or kAccountHome or kAccountWork'),
)

# autofill_profiles columns and the field type Chromium reads each as
# (AddLegacyAutofillProfileDetailsFromStatement, address_autofill_table.cc lines
# 166-181), and the side tables read by guid with theirs (lines 190-206, 304-307,
# 321-324). honorific_prefix and full_name_with_honorific_prefix are named from their
# column names, since the current source no longer reads them.
_CHROME_LEGACY_PROFILE_COLUMNS = (
    ('company_name', 60), ('street_address', 77), ('dependent_locality', 81), ('city', 33),
    ('state', 34), ('zipcode', 35), ('sorting_code', 79), ('country_code', 36),
)
_CHROME_LEGACY_SIDE_TABLES = (
    ('autofill_profile_names', (('first_name', 3), ('middle_name', 4), ('last_name', 5),
                                ('full_name', 7), ('honorific_prefix', 110),
                                ('first_last_name', 107), ('conjunction_last_name', 108),
                                ('second_last_name', 109),
                                ('full_name_with_honorific_prefix', 117))),
    ('autofill_profile_emails', (('email', 9),)),
    ('autofill_profile_phones', (('number', 14),)),
)


def _chrome_seconds_to_utc(value):
    """Seconds since 1970-01-01 UTC as an aware datetime; a zero or empty value is blank."""
    if value in (None, 0, ''):
        return ''
    return datetime.datetime.fromtimestamp(int(value), datetime.timezone.utc)


def _chrome_table_columns(cursor, table):
    return [row[1] for row in cursor.execute(f'PRAGMA table_info("{table}")')]


def _chrome_value(value):
    """A stored value as text. A BLOB is reported by its length, not decoded."""
    if value is None:
        return ''
    if isinstance(value, bytes):
        return f'[{len(value)} bytes, not decoded]' if value else ''
    return str(value)


def _chrome_select(present, wanted):
    """A SELECT list naming each wanted column, NULL where the table lacks it."""
    return ', '.join(f'"{column}"' if column in present else 'NULL' for column in wanted)


def _chrome_address_row(date_modified, guid, use_date, use_count, fields, record_type, table):
    """One report row from a profile's {field type: [values]}.

    Values of a field type given no column of its own go to Other Values, so every
    stored field value is reported somewhere and none twice.
    """
    def joined(field_type):
        return '; '.join(fields.get(field_type, []))
    other = '; '.join(f'{CHROME_FIELD_TYPES.get(field_type, f"type {field_type}")}: {value}'
                      for field_type in sorted(fields) if field_type not in _CHROME_SHOWN_TYPES
                      for value in fields[field_type])
    return ((_chrome_seconds_to_utc(date_modified), guid)
            + tuple(joined(field_type) for field_type in _CHROME_LEADING_TYPES)
            + (_chrome_seconds_to_utc(use_date), use_count)
            + tuple(joined(field_type) for field_type in _CHROME_TRAILING_TYPES)
            + (other, record_type, table))


def _chrome_token_profiles(cursor, meta_table, token_table, record_type):
    """Read one metadata table and its type token table, one row per profile."""
    present = _chrome_table_columns(cursor, meta_table)
    if not present or not _chrome_table_columns(cursor, token_table):
        return []
    tokens = {}
    cursor.execute(f'SELECT guid, type, value FROM "{token_table}" ORDER BY guid, type')
    for guid, field_type, value in cursor.fetchall():
        text = _chrome_value(value)
        if text:
            tokens.setdefault(guid, {}).setdefault(field_type, []).append(text)
    columns = _chrome_select(present, ('guid', 'date_modified', 'use_date', 'use_count', 'record_type'))
    cursor.execute(f'SELECT {columns} FROM "{meta_table}"')
    rows = []
    for guid, date_modified, use_date, use_count, stored_type in cursor.fetchall():
        kind = record_type
        if kind is None:
            kind = '' if stored_type is None else \
                f'{_CHROME_RECORD_TYPES.get(stored_type, "unknown")} ({stored_type})'
        rows.append(_chrome_address_row(date_modified, guid, use_date, use_count,
                                        tokens.get(guid, {}), kind, meta_table))
    return rows


def _chrome_legacy_profiles(cursor):
    """Read the autofill_profiles layout, one row per profile.

    Chromium reads a profile from autofill_profiles and then looks up its name,
    email and phone by guid, so a profile with no row in one of those tables is
    still a profile, and a second row for the same guid is not a second profile.
    Every stored value is reported: more than one for a guid is joined with
    '; ' in rowid order. Columns a schema version lacks are read as empty.
    """
    present = _chrome_table_columns(cursor, 'autofill_profiles')
    if not present:
        return []
    side = {}
    for table, columns in _CHROME_LEGACY_SIDE_TABLES:
        side_present = _chrome_table_columns(cursor, table)
        wanted = [(column, field_type) for column, field_type in columns if column in side_present]
        if 'guid' not in side_present or not wanted:
            continue
        cursor.execute(f'SELECT guid, {", ".join(column for column, _ in wanted)} '
                       f'FROM "{table}" ORDER BY rowid')
        for record in cursor.fetchall():
            fields = side.setdefault(record[0], {})
            for (_column, field_type), value in zip(wanted, record[1:]):
                text = _chrome_value(value)
                if text:
                    fields.setdefault(field_type, []).append(text)
    profile_columns = [column for column, _ in _CHROME_LEGACY_PROFILE_COLUMNS]
    columns = _chrome_select(present, ['guid', 'date_modified', 'use_date', 'use_count'] + profile_columns)
    cursor.execute(f'SELECT {columns} FROM autofill_profiles')
    rows = []
    for record in cursor.fetchall():
        guid, date_modified, use_date, use_count = record[:4]
        fields = {field_type: list(values) for field_type, values in side.get(guid, {}).items()}
        for (_column, field_type), value in zip(_CHROME_LEGACY_PROFILE_COLUMNS, record[4:]):
            text = _chrome_value(value)
            if text:
                fields.setdefault(field_type, []).append(text)
        rows.append(_chrome_address_row(date_modified, guid, use_date, use_count, fields, '',
                                        'autofill_profiles'))
    return rows


@artifact_processor
def chromeAutofillProfiles(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Date Modified', 'GUID', 'First Name', 'Middle Name', 'Last Name', 'Email', 'Phone Number',
                    'Company Name', 'Address', 'City', 'State', 'Zip Code', 'Date Last Used', 'Use Count',
                    'Full Name', 'Country', 'Other Values', 'Record Type', 'Table']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'Web Data':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue

        # One unreadable database must not end the artifact. See _read_rows for
        # why the query, and not just the open, has to be guarded.
        try:
            cursor = db.cursor()
            data_list = _chrome_legacy_profiles(cursor)
            for meta_table, token_table, record_type in CHROME_TOKEN_LAYOUTS:
                data_list.extend(_chrome_token_profiles(cursor, meta_table, token_table, record_type))
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} - Autofill - Profiles in {file_found}: {ex}')
            continue
        finally:
            db.close()

        report_files.append(file_found)

        if len(data_list) > 0:
            report_name = f'{browser_name} - Autofill - Profiles'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeAutofillProfiles"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Autofill - Profiles data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeBookmarks(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Added Date', 'URL', 'Name', 'Parent', 'Type']

    lava_data_headers = data_headers.copy()

    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        file_path = os.path.basename(file_found)

        if file_path not in ('Bookmarks', 'Bookmarks.bak', 'AccountBookmarks'):  # skip -journal and other files
            continue

        report_files.append(file_found)

        browser_name = get_browser_name(file_found)
        report_label = f'{browser_name} - Account Bookmarks' if file_path == 'AccountBookmarks' else f'{browser_name} - Bookmarks'

        with open(file_found, "r", encoding="utf-8") as f:
            dataa = json.load(f)
        data_list = []
        for _x, y in dataa.items():
            children_items = list()
            if isinstance(y, dict):
                for _key, value in y.items():
                    if isinstance(value, dict):
                        for keyb, valueb in value.items():
                            if keyb == 'children':
                                if len(valueb) > 0:
                                    for index in range(len(valueb)):
                                        url = valueb[index].get('url', '')
                                        dateadd = valueb[index].get('date_added', 0)
                                        dateaddconv = datetime.datetime(1601, 1, 1) + datetime.timedelta(
                                            microseconds=int(dateadd))
                                        added_dt = dateaddconv
                                        name = valueb[index].get('name', '')
                                        typed = valueb[index].get('type', '')
                                        children_items.append((url, dateadd, dateaddconv, added_dt, name, typed))
                            if keyb == 'name' and len(children_items) > 0:
                                parent = valueb
                                for (url, _, _, added_dt, name, typed) in children_items:
                                    data_list.append((added_dt, url, name, parent, typed))
                                children_items = list()
        if len(data_list) > 0:
            report_name = report_label
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeBookmarks"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)
        else:
            logfunc(f'No {report_label} data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeCookies(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Last Access Date', 'Host', 'Name', 'Value', 'Created Date', 'Expiration Date', 'Path']

    lava_data_headers = data_headers.copy()

    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    lava_data_headers[4] = (lava_data_headers[4], 'datetime')
    lava_data_headers[5] = (lava_data_headers[5], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'Cookies':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        all_rows = _read_rows(file_found, browser_name, 'Cookies', '''
        SELECT
        CASE
            last_access_utc
            WHEN
                "0" 
            THEN
                "" 
            ELSE
                datetime(last_access_utc / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "last_access_utc", 
        host_key,
        name,
        value,
        CASE
            creation_utc 
            WHEN
                "0" 
            THEN
                "" 
            ELSE
                datetime(creation_utc / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "creation_utc", 
        CASE
            expires_utc 
            WHEN
                "0" 
            THEN
                "" 
            ELSE
                datetime(expires_utc / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "expires_utc", 
        path
        FROM
        cookies
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Cookies'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                last_accessed_dt = convert_ts_human_to_utc(row[0])
                created_dt = convert_ts_human_to_utc(row[4])
                expiration_dt = convert_ts_human_to_utc(row[5])
                data_list.append((last_accessed_dt, row[1], row[2], row[3], created_dt, expiration_dt, row[6]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeCookies"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Cookies data available')

    return all_data_headers, all_data, '\n'.join(report_files)

@artifact_processor
def chromeLoginData(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Created Time', 'Username', 'Password', 'Origin URL', 'Blacklisted by User']

    lava_data_headers = data_headers.copy()

    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        store_name = os.path.basename(file_found)
        if store_name not in ('Login Data', 'Login Data For Account'):  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        all_rows = _read_rows(file_found, browser_name, store_name, '''
        SELECT
        username_value,
        password_value,
        CASE date_created 
            WHEN "0" THEN "" 
            ELSE datetime(date_created / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
            END AS "date_created_win_epoch", 
        CASE date_created WHEN "0" THEN "" 
            ELSE datetime(date_created / 1000000 + (strftime('%s', '1970-01-01')), "unixepoch")
            END AS "date_created_unix_epoch",
        origin_url,
        blacklisted_by_user
        FROM logins
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - {store_name}'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                password = ''
                password_enc = row[1]
                if password_enc:
                    password = decrypt(password_enc).decode("utf-8", 'replace')
                valid_date = get_valid_date(row[2], row[3])
                data_list.append((valid_date, row[0], password, row[4], row[5]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeLoginData"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - {store_name} available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeTopSites(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['URL', 'Rank', 'Title', 'Redirects']

    lava_data_headers = data_headers.copy()

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'Top Sites':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        report_files.append(file_found)

        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        # The redirects column is absent from the version-5 Top Sites schema seen on
        # iOS 16-26 stores; selecting it unconditionally fails there and the error was
        # swallowed below, silently dropping every row.
        if does_column_exist_in_db(file_found, 'top_sites', 'redirects'):
            redirects_col = 'redirects'
        else:
            redirects_col = "'' as redirects"
        try:
            cursor.execute(f'''
            select
            url,
            url_rank,
            title,
            {redirects_col}
            FROM
            top_sites ORDER by url_rank asc
            ''')

            all_rows = cursor.fetchall()
            usageentries = len(all_rows)
        except sqlite3.Error:
            usageentries = 0

        if usageentries > 0:
            report_name = f'{browser_name} - Top Sites'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                data_list.append((row[0], row[1], row[2], row[3]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeTopSites"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Top Sites data available')

        db.close()

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeOfflinePages(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Creation Time', 'Last Access Time', 'Online URL', 'File Path', 'Title', 'Access Count', 
                    'File Size']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    lava_data_headers[1] = (lava_data_headers[1], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'OfflinePages.db':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)

        all_rows = _read_rows(file_found, browser_name, 'Offline Pages', '''
        SELECT
        datetime(creation_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch") as creation_time,
        datetime(last_access_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch") as last_access_time,
        online_url,
        file_path,
        title,
        access_count,
        file_size
        from offlinepages_v1
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Offline Pages'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                created_dt = convert_ts_human_to_utc(row[0])
                last_accessed_dt = convert_ts_human_to_utc(row[1])
                data_list.append((created_dt, last_accessed_dt, row[2], row[3], row[4], row[5], row[6]))
            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeOfflinePages"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)
            
        else:
            logfunc(f'No {browser_name} - Offline Pages data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeMediaHistorySessions(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Last Updated', 'Origin ID', 'URL', 'Position', 'Duration', 'Title', 'Artist', 'Album',
                    'Source Title']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('Media History'):
            continue  # Skip all other files

        browser_name = get_browser_name(file_found)

        all_rows = _read_rows(file_found, browser_name, 'Media History - Sessions', '''
        select
        datetime(last_updated_time_s-11644473600, 'unixepoch') as last_updated_time_s,
            origin_id,
            url,
            strftime('%H:%M:%S',position_ms/1000, 'unixepoch') as position_ms,
            strftime('%H:%M:%S',duration_ms/1000, 'unixepoch') as duration_ms,
            title,
            artist,
            album,
            source_title
        from playbackSession
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Media History - Sessions'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                last_update_dt = convert_ts_human_to_utc(row[0])
                data_list.append((last_update_dt, row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeMediaHistorySessions"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Media History - Sessions data available')

    return all_data_headers, all_data, '\n'.join(report_files)

@artifact_processor
def chromeMediaHistoryPlaybacks(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Last Updated', 'ID', 'Origin ID', 'URL', 'Watch Time', 'Has Audio', 'Has Video']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('Media History'):
            continue  # Skip all other files

        browser_name = get_browser_name(file_found)

        all_rows = _read_rows(file_found, browser_name, 'Media History - Playbacks', '''
        select
            datetime(last_updated_time_s-11644473600, 'unixepoch') as last_updated_time_s,
            id,
            origin_id,
            url,
            strftime('%H:%M:%S',watch_time_s, 'unixepoch') as watch_time_s,
            case has_audio
                when 0 then ''
                when 1 then 'Yes'
            end as has_audio,
            case has_video
                when 0 then ''
                when 1 then 'Yes'
            end as has_video
        from playback
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Media History - Playbacks'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                last_update_dt = convert_ts_human_to_utc(row[0])
                data_list.append((last_update_dt, row[1], row[2], row[3], row[4], row[5], row[6]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeMediaHistoryPlaybacks"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Media History - Playbacks data available')

    return all_data_headers, all_data, '\n'.join(report_files)

@artifact_processor
def chromeMediaHistoryOrigins(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['Last Updated', 'ID', 'Origin',  'Aggregate Watchtime']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('Media History'):
            continue  # Skip all other files

        browser_name = get_browser_name(file_found)

        all_rows = _read_rows(file_found, browser_name, 'Media History - Origins', '''
        select
            datetime(last_updated_time_s-11644473600, 'unixepoch') as last_updated_time_s,
            id,
            origin,
            cast(aggregate_watchtime_audio_video_s/86400 as integer) || ':' || strftime('%H:%M:%S', aggregate_watchtime_audio_video_s ,'unixepoch') as aggregate_watchtime_audio_video_s
        from origin
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Media History - Origins'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()
            data_list = []
            for row in all_rows:
                last_update_dt = convert_ts_human_to_utc(row[0])
                data_list.append((last_update_dt, row[1], row[2], row[3]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeMediaHistoryOrigins"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Media History - Origins data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def chromeNetworkActionPredictor(context):
    # all_data will be a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = ['User Text', 'URL', 'Number of Hits', 'Number of Misses']

    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')

    all_data_headers = lava_data_headers + ['Browser Name', 'Source']

    report_files = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('Network Action Predictor'):
            continue  # Skip all other files

        browser_name = get_browser_name(file_found)

        all_rows = _read_rows(file_found, browser_name, 'Network Action Predictor', '''
        select
        user_text,
        url,
        number_of_hits,
        number_of_misses
        from network_action_predictor
        ''')
        if all_rows is None:
            continue

        report_files.append(file_found)

        if len(all_rows) > 0:
            report_name = f'{browser_name} - Network Action Predictor'
            report = ArtifactHtmlReport(report_name)
            # check for existing and get next name for report file, so report from another file does not get overwritten
            report_path = os.path.join(context.get_report_folder(), f'{report_name}.temphtml')
            report_path = get_next_unused_name(report_path)[:-9]  # remove .temphtml
            report.start_artifact_report(context.get_report_folder(), os.path.basename(report_path))
            report.add_script()

            data_list = []
            for row in all_rows:
                data_list.append((row[0], row[1], row[2], row[3]))

            report.write_artifact_data_table(data_headers, data_list, Context.get_relative_path(file_found))
            report.end_artifact_report()

            # Generate LAVA output

            module_name = "chromeNetworkActionPredictor"
            category = __artifacts_v2__[module_name]["category"]

            table_name, object_columns, column_map = lava_process_artifact(category, module_name, report_name,
                                                                           lava_data_headers, len(data_list),
                                                                           artifact_icon=__artifacts_v2__[module_name].get("artifact_icon"))

            lava_insert_sqlite_data(table_name, data_list, object_columns, lava_data_headers, column_map)

            # Add browser name column to the data
            data_list = [row + (browser_name, Context.get_relative_path(file_found)) for row in data_list]

            # Add current list to the combined list
            all_data.extend(data_list)

        else:
            logfunc(f'No {browser_name} - Network Action Predictor data available')

    return all_data_headers, all_data, '\n'.join(report_files)


_WINDOWS_EPOCH = datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)

# components/history/core/browser/url_row.h, lines 240 to 244.
_PASSWORD_STATES = {0: 'kUnknown', 1: 'kNoPasswordField', 2: 'kHasPasswordField'}
# components/page_load_metrics/common/page_end_reason.h, lines 17 to 62.
_PAGE_END_REASONS = {
    0: 'END_NONE', 1: 'END_RELOAD', 2: 'END_FORWARD_BACK', 3: 'END_CLIENT_REDIRECT',
    4: 'END_NEW_NAVIGATION', 5: 'END_STOP', 6: 'END_CLOSE', 7: 'END_PROVISIONAL_LOAD_FAILED',
    8: 'END_RENDER_PROCESS_GONE', 9: 'END_OTHER', 10: 'END_HIDDEN',
    11: 'END_APP_ENTER_BACKGROUND',
}
# components/history/core/browser/history_types.h, lines 1086 to 1093.
_INTERACTION_STATES = {0: 'kDefault', 1: 'kHidden', 2: 'kDone'}

_CONTENT_COLUMNS = ('visit_id', 'search_terms', 'search_normalized_url', 'alternative_title',
                    'password_state')
_CONTEXT_COLUMNS = ('visit_id', 'task_id', 'total_foreground_duration',
                    'duration_since_last_visit', 'page_end_reason', 'response_code', 'tab_id',
                    'window_id')
_CLUSTER_VISIT_COLUMNS = ('visit_id', 'cluster_id', 'normalized_url', 'interaction_state')


def _table_columns(db, table):
    """The column names of `table`, or an empty set when it does not exist."""
    return {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}


def _select_list(present, wanted):
    """A SELECT list naming each wanted column, with NULL for any the table lacks."""
    return ', '.join(column if column in present else f'NULL AS {column}' for column in wanted)


def _enum_label(names, value):
    """'NAME (n)' for a stored enum value, 'unknown (n)' when the value is not in `names`."""
    if value is None or value == '':
        return ''
    try:
        number = int(value)
    except (TypeError, ValueError):
        return str(value)
    return f"{names.get(number, 'unknown')} ({number})"


def _chromium_time(value):
    """Microseconds since 1601-01-01 UTC as a datetime, '' for a missing, zero, negative or out of range value."""
    try:
        microseconds = int(value)
    except (TypeError, ValueError):
        return ''
    if microseconds <= 0:
        return ''
    try:
        return _WINDOWS_EPOCH + datetime.timedelta(microseconds=microseconds)
    except OverflowError:
        return ''


def _recorded_seconds(microseconds):
    """A TimeDelta column in seconds, blank for Chromium's -1 second 'not recorded' value.

    A value that is not an integer is returned as stored.
    """
    if microseconds is None or microseconds == '':
        return ''
    try:
        number = int(microseconds)
    except (TypeError, ValueError):
        return str(microseconds)
    return '' if number < 0 else number / 1_000_000


def _session_id(value):
    """A SessionID as stored, blank for the -1 the table defaults to."""
    if value is None or value == '':
        return ''
    try:
        return '' if int(value) == -1 else value
    except (TypeError, ValueError):
        return str(value)


def _rows_by_visit(db, table, wanted):
    present = _table_columns(db, table)
    if 'visit_id' not in present:
        return {}
    return {row[0]: row[1:] for row in
            db.execute(f'SELECT {_select_list(present, wanted)} FROM "{table}"')}


def _clusters_by_visit(db):
    """Visit ID to (cluster IDs, normalized URL, interaction states); a visit can be in several."""
    present = _table_columns(db, 'clusters_and_visits')
    if 'visit_id' not in present:
        return {}
    clusters = {}
    for visit_id, cluster_id, normalized_url, interaction in db.execute(
            f'SELECT {_select_list(present, _CLUSTER_VISIT_COLUMNS)} FROM clusters_and_visits '
            f'ORDER BY visit_id, cluster_id'):
        ids, url, states = clusters.setdefault(visit_id, ([], normalized_url, []))
        ids.append('' if cluster_id is None else str(cluster_id))
        states.append(_enum_label(_INTERACTION_STATES, interaction))
        if not url and normalized_url:
            clusters[visit_id] = (ids, normalized_url, states)
    return {visit_id: (', '.join(ids), url, ', '.join(states))
            for visit_id, (ids, url, states) in clusters.items()}


def read_visit_annotations(db):
    """One row per visit ID in the three annotation tables, or None when none of them exists."""
    if not (_table_columns(db, 'content_annotations') or _table_columns(db, 'context_annotations')
            or _table_columns(db, 'clusters_and_visits')):
        return None
    content = _rows_by_visit(db, 'content_annotations', _CONTENT_COLUMNS)
    context_rows = _rows_by_visit(db, 'context_annotations', _CONTEXT_COLUMNS)
    clustered = _clusters_by_visit(db)
    visit_ids = sorted(set(content) | set(context_rows) | set(clustered))
    if not visit_ids:
        return []
    has_visits = bool(_table_columns(db, 'visits'))
    visits = {}
    if has_visits:
        url_join = 'LEFT JOIN urls ON urls.id = visits.url' if _table_columns(db, 'urls') else ''
        url_column = 'urls.url' if url_join else 'NULL'
        visits = {row[0]: row[1:] for row in db.execute(
            f'SELECT visits.id, visits.visit_time, {url_column} FROM visits {url_join}')}
    rows = []
    for visit_id in visit_ids:
        search_terms, search_url, alternative_title, password_state = content.get(
            visit_id, (None,) * 4)
        (task_id, foreground, since_last, end_reason, response_code, tab_id,
         window_id) = context_rows.get(visit_id, (None,) * 7)
        cluster_ids, normalized_url, interaction = clustered.get(visit_id, (None,) * 3)
        visit_row = visits.get(visit_id)
        visit_time, url = visit_row if visit_row else (None, None)
        if url:
            url_source = 'urls'
        elif normalized_url:
            url, url_source = normalized_url, 'clusters_and_visits.normalized_url'
        elif search_url:
            url, url_source = search_url, 'content_annotations.search_normalized_url'
        else:
            url, url_source = '', ''
        if has_visits:
            present = 'Yes' if visit_row else 'No'
        else:
            present = ''
        rows.append((_chromium_time(visit_time), _chromium_time(task_id), url, url_source,
                     search_terms or '', alternative_title or '',
                     _enum_label(_PASSWORD_STATES, password_state),
                     _recorded_seconds(foreground), _recorded_seconds(since_last),
                     _enum_label(_PAGE_END_REASONS, end_reason),
                     '' if response_code is None else response_code,
                     _session_id(tab_id), _session_id(window_id), cluster_ids or '',
                     interaction or '', present, visit_id))
    return rows


def _history_store_rows(context, label, reader):
    """Rows from every History database the paths matched, with its browser and source."""
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) != 'History':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            rows = reader(db)
        except sqlite3.Error as ex:
            logfunc(f'{label}: could not read {context.get_relative_path(file_found)}: {ex}')
            continue
        finally:
            db.close()
        if rows is None:
            continue
        sources.append(file_found)
        source = context.get_relative_path(file_found)
        data_list.extend(row + (browser_name, source) for row in rows)
    return data_list, '\n'.join(sources)


@artifact_processor
def chromeVisitAnnotations(context):
    data_list, sources = _history_store_rows(context, 'Chromium - Visit Annotations',
                                             read_visit_annotations)
    data_headers = (('Visit Time', 'datetime'), ('Task ID Time', 'datetime'), 'URL',
                    'URL Source', 'Search Terms', 'Alternative Title', 'Password State',
                    'Foreground Duration (seconds)', 'Seconds Since Last Visit to URL',
                    'Page End Reason', 'Response Code (as stored)', 'Tab ID', 'Window ID',
                    'Cluster ID', 'Cluster Interaction State', 'Visits Row Present',
                    'Visit ID', 'Browser Name', 'Source')
    return data_headers, data_list, sources
