__artifacts_v2__ = {
    "get_applePodcastsShows": {
        "name": "Apple Podcasts Shows",
        "description": "Extract Apple podcasts shows.",
        "author": "@stark4n6",
        "creation_date": "2021-07-21",
        "last_update_date": "2026-09-16",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Columns the store lacks are reported empty and named in the run log. ZMTPODCAST carried "
                 "all nine selected columns on the 13 registered images found to carry MTLibrary.sqlite "
                 "(iOS 13.3.1 through 26.5.2), so no such column has been observed for this artifact.",
        "paths": ('*/MTLibrary.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "microphone",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 243LU875E5.groups.com.apple.podcasts | 7 rows",
            "felix_ios17": "iOS 17.6.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 243LU875E5.groups.com.apple.podcasts | 6 rows",
            "iphone12_ios18": "iOS 18.7 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 243LU875E5.groups.com.apple.podcasts | 2 rows",
            "abe_ios16": "iOS 16.5 | 243LU875E5.groups.com.apple.podcasts | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 243LU875E5.groups.com.apple.podcasts | 6 rows",
            "hickman_ios14": "iOS 14.3 | 243LU875E5.groups.com.apple.podcasts | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
        }
    },
    "get_applePodcastsEpisodes": {
        "name": "Apple Podcasts Episodes",
        "description": "Extract Apple podcasts episodes.",
        "author": "@stark4n6",
        "creation_date": "2021-07-21",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Columns the store lacks are reported empty and named in the run log. ZMTEPISODE carried "
                 "all fourteen selected columns on the 13 registered images found to carry "
                 "MTLibrary.sqlite (iOS 13.3.1 through 26.5.2), and ZMTEPISODE.ZPODCAST was present on "
                 "the 7 images staged for this change. iLEAPP issue #2192 reports an iOS 27.0 "
                 "store whose ZMTEPISODE column list lacks ZDOWNLOADDATE, ZASSETURL, ZITUNESSUBTITLE and "
                 "ZDURATION and includes a ZCURRENTMEDIAENCLOSURE column that none of those 13 images has; "
                 "on such a store Download Date, Subtitle, Asset URL and Duration are empty. The column "
                 "list in that issue also shows a ZMTMEDIAENCLOSURE table with ZDOWNLOADDATE and "
                 "ZDURATION columns, which this artifact does not read. No iOS 27 image is registered: "
                 "that layout was exercised on a copy of the iOS 17.3 store with those four columns "
                 "(and their indexes) removed, which reported its 1,774 rows with the four columns "
                 "empty and every other column identical to the run on the unmodified store. "
                 "Show Title is the title of the ZMTPODCAST row the episode's ZPODCAST points to; on "
                 "dexter_ios18 and iphone11_ios17 every episode pointed to a show, and the episode's "
                 "ZPODCASTUUID matched that show's ZUUID on every row. "
                 "Import Date, Metadata Timestamp, Date Last Played, Play State Last Modified and "
                 "Download Date restate ZIMPORTDATE, ZMETADATATIMESTAMP, ZLASTDATEPLAYED, "
                 "ZPLAYSTATELASTMODIFIEDDATE and ZDOWNLOADDATE; what each marks is not established. "
                 "Import Date equals the episode's ZPUBDATE on 140 of 1,774 rows on "
                 "iphone11_ios17 and 174 of 1,200 on hickman_ios14, so it need not be when the "
                 "device imported the episode. A stored 0 in Import Date, Metadata Timestamp or "
                 "Download Date is shown blank (Download Date: 36 rows on dexter_ios18, 11 on iphone11_ios17, 2 on "
                 "hickman_ios14; Import Date: 1 row on hickman_ios14). Byte Size is ZBYTESIZE as "
                 "stored; it held 0 on 4,086 of 4,099 rows on dexter_ios18 and 1,758 of 1,774 on "
                 "iphone11_ios17, and 4,084 and 1,757 of those rows have a duration above 0, so a "
                 "0 does not show an empty file. Play State is ZPLAYSTATE as stored (0, 1 or 2 on the "
                 "tested images); what each code means is not established.",
        "paths": ('*/MTLibrary.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "headphones",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 243LU875E5.groups.com.apple.podcasts | 4099 rows",
            "felix_ios17": "iOS 17.6.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 243LU875E5.groups.com.apple.podcasts | 1774 rows",
            "iphone12_ios18": "iOS 18.7 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 243LU875E5.groups.com.apple.podcasts | 164 rows",
            "abe_ios16": "iOS 16.5 | 243LU875E5.groups.com.apple.podcasts | 150 rows",
            "hickman_ios13": "iOS 13.3.1 | 243LU875E5.groups.com.apple.podcasts | 1024 rows",
            "hickman_ios14": "iOS 14.3 | 243LU875E5.groups.com.apple.podcasts | 1200 rows",
            "hc_ios26": "iOS 26.5.2 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 243LU875E5.groups.com.apple.podcasts | 0 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    null_absent_columns, convert_cocoa_core_data_ts_to_utc

@artifact_processor
def get_applePodcastsShows(context):

    data_list = []
    data_headers = [
                ('Date Added', 'datetime'),
                ('Date Last Played', 'datetime'),
                ('Date Last Updated', 'datetime'),
                ('Date Downloaded', 'datetime'),
                'Author','Title',
                'Feed URL',
                'Description',
                'Web Page URL',
                'Source File']
    source_files = set()

    query = '''
        SELECT
        ZADDEDDATE,
        ZLASTDATEPLAYED,
        ZUPDATEDDATE,
        ZDOWNLOADEDDATE,
        ZAUTHOR,
        ZTITLE,
        ZFEEDURL,
        ZITEMDESCRIPTION,
        ZWEBPAGEURL
        FROM ZMTPODCAST
        '''

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.sqlite'):
            continue # Skip all other files

        source_files.add(file_found)

        for row in get_sqlite_db_records(file_found, null_absent_columns(file_found, query)):
            data_list.append((
                convert_cocoa_core_data_ts_to_utc(row['ZADDEDDATE']),
                convert_cocoa_core_data_ts_to_utc(row['ZLASTDATEPLAYED']),
                convert_cocoa_core_data_ts_to_utc(row['ZUPDATEDDATE']),
                convert_cocoa_core_data_ts_to_utc(row['ZDOWNLOADEDDATE']),
                row['ZAUTHOR'],
                row['ZTITLE'],
                row['ZFEEDURL'],
                row['ZITEMDESCRIPTION'],
                row['ZWEBPAGEURL'],
                context.get_relative_path(file_found)))

    return data_headers, data_list, '\n'.join(sorted(source_files))

@artifact_processor
def get_applePodcastsEpisodes(context):
    data_list = []
    data_headers = [
                ('Import Date', 'datetime'),
                ('Metadata Timestamp', 'datetime'),
                ('Date Last Played', 'datetime'),
                ('Play State Last Modified', 'datetime'),
                ('Download Date', 'datetime'),
                'Play Count',
                'Show Title',
                'Author',
                'Title',
                'Subtitle',
                'Asset URL',
                'Web Page URL',
                'Duration',
                'Byte Size',
                'Play State',
                'Source File']
    source_files = set()

    query = '''
        SELECT
        NULLIF(ZIMPORTDATE, 0) AS IMPORTDATE_NZ,
        CASE ZMETADATATIMESTAMP
            WHEN 0 THEN ''
            ELSE ZMETADATATIMESTAMP
        END AS ZMETADATATIMESTAMP,
        ZLASTDATEPLAYED,
        ZPLAYSTATELASTMODIFIEDDATE,
        NULLIF(ZDOWNLOADDATE, 0) AS DOWNLOADDATE_NZ,
        ZPLAYCOUNT,
        (SELECT ZMTPODCAST.ZTITLE FROM ZMTPODCAST
         WHERE ZMTPODCAST.Z_PK = ZMTEPISODE.ZPODCAST) AS SHOWTITLE,
        ZAUTHOR,
        ZTITLE,
        ZITUNESSUBTITLE,
        ZASSETURL,
        ZWEBPAGEURL,
        ZDURATION,
        ZBYTESIZE,
        ZPLAYSTATE
        FROM ZMTEPISODE
        ORDER BY ZMETADATATIMESTAMP, ZMTEPISODE.rowid
        '''

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('.sqlite'):
            continue # Skip all other files

        source_files.add(file_found)

        for row in get_sqlite_db_records(file_found, null_absent_columns(file_found, query)):
            data_list.append((
                convert_cocoa_core_data_ts_to_utc(row['IMPORTDATE_NZ']),
                convert_cocoa_core_data_ts_to_utc(row['ZMETADATATIMESTAMP']),
                convert_cocoa_core_data_ts_to_utc(row['ZLASTDATEPLAYED']),
                convert_cocoa_core_data_ts_to_utc(row['ZPLAYSTATELASTMODIFIEDDATE']),
                convert_cocoa_core_data_ts_to_utc(row['DOWNLOADDATE_NZ']),
                row['ZPLAYCOUNT'],
                row['SHOWTITLE'],
                row['ZAUTHOR'],
                row['ZTITLE'],
                row['ZITUNESSUBTITLE'],
                row['ZASSETURL'],
                row['ZWEBPAGEURL'],
                row['ZDURATION'],
                row['ZBYTESIZE'],
                row['ZPLAYSTATE'],
                context.get_relative_path(file_found)))

    return data_headers, data_list, '\n'.join(sorted(source_files))
