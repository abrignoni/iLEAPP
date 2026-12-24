__artifacts_v2__ = {
'Ph020_1AlbumRecordswithNADPhDaPsql': {
'name': 'Ph020.1-Album Records NAD-PhDaPsql',
'description': ("Reads the ZGENERICALBUM table of PhotoData-Photos.sqlite, without a filter, on iOS 11 "
                 "through 27. No asset data is parsed. Many rows are not user albums. The table also holds"
                 " Folder, ImportSession, DuplicateAlbum and FetchingAlbum rows, as named in the "
                 "Z_PRIMARYKEY table. Use 2-Non-Shared-Album-2 in the search to view Non-Shared Albums. "
                 "Use 1505-Shared-Album-1505 in the search to view Shared Albums. Search the Album Kind "
                 "column for 1509-SWY_Synced_Conversation_Media-1509 to list the rows whose ZKIND is 1509."
                 " The album kind labels come from the original parser by Scott Koenig and keep the stored"
                 " integer. The cited post says several kind values are not decoded. A kind this module "
                 "has no label for starts with Unknown-New-Value!, which does not mean it is new or "
                 "unusual. Ph021 and Ph022 give more data for kind 2, Ph023 and Ph024 for kind 1505, and "
                 "Ph025.1 for kind 1509. "
                 "https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/"),
'author': '@AlexisBrignoni, Codex, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '6.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains PhotoData-Photos.sqlite',
'category': 'Photos.sqlite',
'notes': ("Original parser and Photos.sqlite research credited to Scott Koenig. Start Date and End "
                 "Date are asset dates. They do not show when the album was made. On dexter_ios18 and "
                 "iphone12_ios18, where filled, they matched the first and last created date of the linked"
                 " assets that are not hidden for kinds 2 and 1510, and the first and last added date for "
                 "kind 1506. On abe_ios16, dexter_ios18 and otto_ios17, 4 rows whose linked assets are all"
                 " hidden have no dates. On ctf2020_ios12, 4 kind 2 rows with linked assets also have no "
                 "dates. The cached counts are stored values, not a count made by this artifact, and 0 "
                 "does not show that an album is empty. In 7 kind 2 and kind 1506 rows on abe_ios16, "
                 "dexter_ios18, iphone11_ios17 and otto_ios17 the Cached Count was lower than the number "
                 "of linked assets by the number of hidden ones. On hickman_ios14, 3 kind 1506 rows show 0"
                 " with one linked asset that is not hidden. iOS 27 is read with the same query as iOS 26."),
'paths': ('*/PhotoData/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "book",
'sample_data': {
'ctf2020_ios12': 'iOS 12.4 | 38 rows',
'dexter_ios18': 'iOS 18.3.2 | 87 rows',
'felix_ios17': 'iOS 17.6.1 | 47 rows',
'fsfull002_ios17': 'iOS 17.1 | 55 rows',
'hc_ios18_7': 'iOS 18.7.8 | 50 rows',
'iphone11_ios17': 'iOS 17.3 | 73 rows',
'iphone12_ios18': 'iOS 18.7 | 173 rows',
'iphone14plus_ios18': 'iOS 18.0 | 48 rows',
'otto_ios17': 'iOS 17.5.1 | 57 rows',
'abe_ios16': 'iOS 16.5 | 56 rows',
'felix23_ios16': 'iOS 16.5 | 46 rows',
'hickman_ios13': 'iOS 13.3.1 | 40 rows',
'hickman_ios14': 'iOS 14.3 | 48 rows',
'jess_ios15': 'iOS 15.0.2 | 41 rows',
'magnet_ios16': 'iOS 16.1.1 | 45 rows',
'adams_iphone12mini': 'iOS 17.1.1 | 45 rows',
'belkactf6_tar': 'iOS 16.3 | 46 rows',
'cookbook_ios1751': 'iOS 17.5.1 | 45 rows',
'falken_ios26': 'iOS 26.2.1 | 48 rows',
'hc_ios17_2': 'iOS 17.2.1 | 48 rows',
'hc_ios26': 'iOS 26.5.2 | 51 rows',
'hexordia_ios1651': 'iOS 16.5.1 | 45 rows',
'hill_iphone15pro_ios26': 'iOS 26.3.1 | 50 rows',
'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 49 rows',
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 67 rows',
'hickman_ios15': 'iOS 15.3.1 | 53 rows',
}
},
'Ph020_2AlbumRecordswithNADSyndPL': {
'name': 'Ph020.2-Album Records NAD-SyndPL',
'description': ("Reads the ZGENERICALBUM table of Syndication.photoslibrary-database-Photos.sqlite, "
                 "without a filter, on iOS 11 through 27. No asset data is parsed. Most rows are not "
                 "albums. The table also holds Conversation, Folder and FetchingAlbum rows, as named in "
                 "the Z_PRIMARYKEY table. Use 2-Non-Shared-Album-2 in the search to view Non-Shared "
                 "Albums. Use 1505-Shared-Album-1505 in the search to view Shared Albums. Search the Album"
                 " Kind column for 1509-SWY_Synced_Conversation_Media-1509 to list the rows whose ZKIND is"
                 " 1509. The album kind labels come from the original parser by Scott Koenig and keep the "
                 "stored integer. The cited post says several kind values are not decoded. A kind this "
                 "module has no label for starts with Unknown-New-Value!, which does not mean it is new or"
                 " unusual. Ph025.2 gives more data for kind 1509. "
                 "https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/"),
'author': '@AlexisBrignoni, Codex, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '6.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains Syndication Photo Library Photos.sqlite',
'category': 'Photos.sqlite',
'notes': ("Original parser and Photos.sqlite research credited to Scott Koenig. Import Session ID "
                 "is the stored ZIMPORTSESSIONID value. On the kind 1509 rows of dexter_ios18 and "
                 "iphone12_ios18 most values have the shape of a phone number, short code or email "
                 "address, and some are UUIDs. Whose address it is has not been established. What Start "
                 "Date and End Date record on kind 1509 rows is not established. On dexter_ios18 both "
                 "dates matched the first and last created and added dates of the linked assets on 5 of "
                 "the 10 rows that have dates, and not on the other 5. The cached counts are stored "
                 "values, and 0 does not show that a conversation has no assets: on dexter_ios18, 10 of 36"
                 " kind 1509 rows had linked assets and all 10 had a Cached Count of 0. iOS 27 is read "
                 "with the same query as iOS 26. The queries for iOS 11 to 14 have not been run on a real "
                 "store: the iOS 12, 13 and 14 images tested do not hold this library."),
'paths': ('*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "book",
'sample_data': {
'dexter_ios18': 'iOS 18.3.2 | 83 rows',
'felix_ios17': 'iOS 17.6.1 | 63 rows',
'fsfull002_ios17': 'iOS 17.1 | 94 rows',
'hc_ios18_7': 'iOS 18.7.8 | 73 rows',
'iphone11_ios17': 'iOS 17.3 | 79 rows',
'iphone12_ios18': 'iOS 18.7 | 58 rows',
'iphone14plus_ios18': 'iOS 18.0 | 52 rows',
'otto_ios17': 'iOS 17.5.1 | 65 rows',
'abe_ios16': 'iOS 16.5 | 65 rows',
'felix23_ios16': 'iOS 16.5 | 53 rows',
'jess_ios15': 'iOS 15.0.2 | 48 rows',
'magnet_ios16': 'iOS 16.1.1 | 45 rows',
'adams_iphone12mini': 'iOS 17.1.1 | 52 rows',
'belkactf6_tar': 'iOS 16.3 | 45 rows',
'cookbook_ios1751': 'iOS 17.5.1 | 51 rows',
'falken_ios26': 'iOS 26.2.1 | 58 rows',
'hc_ios17_2': 'iOS 17.2.1 | 59 rows',
'hc_ios26': 'iOS 26.5.2 | 83 rows',
'hexordia_ios1651': 'iOS 16.5.1 | 49 rows',
'hill_iphone15pro_ios26': 'iOS 26.3.1 | 60 rows',
'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 53 rows',
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 98 rows',
'hickman_ios15': 'iOS 15.3.1 | 56 rows',
}
},
'Ph020_3AlbumRecordswithNADGenPlayPsql': {
'name': 'Ph020.3-Album Records NAD-GenPlayPsql',
'description': 'Reads the ZGENERICALBUM table of GenPlay-Photos.sqlite, without a filter, on iOS 18 through 27.'
' On earlier iOS versions the artifact produces no rows and does not read the database. No asset'
' data is parsed. Some rows are not albums: the table also holds folders and other entities.'
' Use 2-Non-Shared-Album-2 in the search to view Non-Shared Albums. Use 1505-Shared-Album-1505 in'
' the search to view Shared Albums. Search the Album Kind column for'
' 1509-SWY_Synced_Conversation_Media-1509 to list the rows whose ZKIND is 1509.'
' The album kind labels come from the original parser by Scott Koenig and keep the stored integer.'
' The cited post says several kind values are not decoded. A kind this module has no label for'
' starts with Unknown-New-Value!, which does not mean it is new or unusual.'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/ (the post'
' describes the Ph20AlbumsNAD parser for the PhotoData and Syndication libraries; it does not cover'
' the GenerativePlayground library, which this artifact reads)',
'author': '@AlexisBrignoni, Codex, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '2.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains Library GenPlay Photos.sqlite',
'category': 'Photos.sqlite',
'notes': ("Original parser and Photos.sqlite research credited to Scott Koenig. The cached counts "
                 "are stored values, not a count made by this artifact. On dexter_ios18 and "
                 "wilkerson_iphone16_ios26 no row was kind 2, 1505 or 1509, no row had a linked asset, and"
                 " all rows in each store were created in the same second. iOS 27 is read with the same "
                 "query as iOS 26. No iOS 27 sample of this library was available, so the iOS 27 path has "
                 "not been run."),
'paths': ('*/mobile/Library/Photos/Libraries/Application/com.apple.GenerativePlayground/00000000-0000-0000-0000-000000000001.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "book",
'sample_data': {
'dexter_ios18': 'iOS 18.3.2 | 47 rows',
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 48 rows',
}
}
}

import os
from packaging import version
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, null_absent_columns, logfunc, iOS

@artifact_processor
def Ph020_1AlbumRecordswithNADPhDaPsql(context):
    files_found = context.get_files_found()
    report_folder = context.get_report_folder()
    source_path = ''
    for source_path in files_found:
        source_path = str(source_path)

        if source_path.endswith('.sqlite'):
            break

    if report_folder.endswith('-') or report_folder.endswith('\\'):
        report_folder = report_folder[:-1]
    iosversion = iOS.get_version()
    if not iosversion:
        logfunc("No iOS version had been read when this artifact ran, Photos.sqlite was not queried")
        return (), [], source_path
    if (version.parse(iosversion) <= version.parse("10.3.4")) or (version.parse(iosversion) >= version.parse("28")):
        logfunc(f"Ph020.1 reads iOS 11 to 27. This extraction is iOS {iosversion}, so PhotoData-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("11")) & (version.parse(iosversion) < version.parse("14")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT 
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',        
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZSTARTDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11]))

        data_headers = (('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("14")) & (version.parse(iosversion) < version.parse("15")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Creation Date',
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',
        zGenAlbum.ZCREATORBUNDLEID AS 'zGenAlbum-Creator Bundle Identifier',        
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZCREATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11], row[12], row[13]))

        data_headers = (('zGenAlbum-Creation Date', 'datetime'),
        ('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Creator Bundle Identifier',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("15")) & (version.parse(iosversion) < version.parse("18")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Creation Date',
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',
        zGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zGenAlbum-Imported by Bundle Identifier',       
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZCREATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11], row[12], row[13]))

        data_headers = (('zGenAlbum-Creation Date', 'datetime'),
        ('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Imported by Bundle Identifier',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Creation Date',
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',
        zGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zGenAlbum-Imported by Bundle Identifier',       
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZCREATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11], row[12], row[13]))

        data_headers = (('zGenAlbum-Creation Date', 'datetime'),
        ('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Imported by Bundle Identifier',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    logfunc(f"Ph020.1 reads iOS 11 to 27. This extraction is iOS {iosversion}, so PhotoData-Photos.sqlite was not queried by this artifact.")
    return (), [], source_path

@artifact_processor
def Ph020_2AlbumRecordswithNADSyndPL(context):
    files_found = context.get_files_found()
    report_folder = context.get_report_folder()
    source_path = ''
    for source_path in files_found:
        source_path = str(source_path)

        if source_path.endswith('.sqlite'):
            break

    if report_folder.endswith('/') or report_folder.endswith('\\'):
        report_folder = report_folder[:-1]
    iosversion = iOS.get_version()
    if not iosversion:
        logfunc("No iOS version had been read when this artifact ran, Photos.sqlite was not queried")
        return (), [], source_path
    if (version.parse(iosversion) <= version.parse("10.3.4")) or (version.parse(iosversion) >= version.parse("28")):
        logfunc(f"Ph020.2 reads iOS 11 to 27. This extraction is iOS {iosversion}, so Syndication.photoslibrary was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("11")) & (version.parse(iosversion) < version.parse("14")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT 
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',        
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZSTARTDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11]))

        data_headers = (('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("14")) & (version.parse(iosversion) < version.parse("15")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Creation Date',
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',
        zGenAlbum.ZCREATORBUNDLEID AS 'zGenAlbum-Creator Bundle Identifier',        
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZCREATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11], row[12], row[13]))

        data_headers = (('zGenAlbum-Creation Date', 'datetime'),
        ('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Creator Bundle Identifier',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("15")) & (version.parse(iosversion) < version.parse("18")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Creation Date',
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',
        zGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zGenAlbum-Imported by Bundle Identifier',       
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZCREATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11], row[12], row[13]))

        data_headers = (('zGenAlbum-Creation Date', 'datetime'),
        ('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Imported by Bundle Identifier',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Creation Date',
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',
        zGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zGenAlbum-Imported by Bundle Identifier',       
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZCREATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11], row[12], row[13]))

        data_headers = (('zGenAlbum-Creation Date', 'datetime'),
        ('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Imported by Bundle Identifier',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    logfunc(f"Ph020.2 reads iOS 11 to 27. This extraction is iOS {iosversion}, so Syndication.photoslibrary was not queried by this artifact.")
    return (), [], source_path

@artifact_processor
def Ph020_3AlbumRecordswithNADGenPlayPsql(context):
    files_found = context.get_files_found()
    report_folder = context.get_report_folder()
    source_path = ''
    for source_path in files_found:
        source_path = str(source_path)

        if source_path.endswith('.sqlite'):
            break

    if report_folder.endswith('-') or report_folder.endswith('\\'):
        report_folder = report_folder[:-1]
    iosversion = iOS.get_version()
    if not iosversion:
        logfunc("No iOS version had been read when this artifact ran, Photos.sqlite was not queried")
        return (), [], source_path
    if (version.parse(iosversion) <= version.parse("10.3.4")) or (version.parse(iosversion) >= version.parse("28")):
        logfunc(f"Ph020.3 reads iOS 18 to 27. This extraction is iOS {iosversion}, so GenPlay-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    elif (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Creation Date',
        DateTime(zGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Start Date',
        DateTime(zGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-End Date',
        CASE zGenAlbum.ZKIND
            WHEN 2 THEN '2-Non-Shared-Album-2'
            WHEN 1505 THEN '1505-Shared-Album-1505'
            WHEN 1506 THEN '1506-Import_Session_AssetsImportedatSameTime-1506_RT'
            WHEN 1508 THEN '1508-My_Projects_Album_CalendarCardEct_RT'
            WHEN 1509 THEN '1509-SWY_Synced_Conversation_Media-1509'
            WHEN 1510 THEN '1510-Duplicate_Album-Pending_Merge-1510'
            WHEN 3571 THEN '3571-Progress-Sync-3571'
            WHEN 3572 THEN '3572-Progress-OTA-Restore-3572'
            WHEN 3573 THEN '3573-Progress-FS-Import-3573'
            WHEN 3998 THEN '3998-Project Root Folder-3998'
            WHEN 3999 THEN '3999-Parent_Root_for_Generic_Album-3999'
            WHEN 4000 THEN '4000-Parent_is_Folder_on_Local_Device-4000'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZKIND || ''
        END AS 'zGenAlbum-Album Kind',
        zGenAlbum.ZTITLE AS 'zGenAlbum-Title-User&System Applied',
        zGenAlbum.ZIMPORTSESSIONID AS 'zGenAlbum- Import Session ID',
        zGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zGenAlbum-Imported by Bundle Identifier',       
        zGenAlbum.ZCACHEDPHOTOSCOUNT AS 'zGenAlbum-Cached Photos Count',
        zGenAlbum.ZCACHEDVIDEOSCOUNT AS 'zGenAlbum-Cached Videos Count',
        zGenAlbum.ZCACHEDCOUNT AS 'zGenAlbum-Cached Count',
        CASE zGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'zGenAlbum Not In Trash-0'
            WHEN 1 THEN 'zGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || zGenAlbum.ZTRASHEDSTATE || ''
        END AS 'zGenAlbum-Trashed State',
        DateTime(zGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zGenAlbum-Trash Date',
        zGenAlbum.ZUUID AS 'zGenAlbum-UUID-4TableStart',
        zGenAlbum.ZCLOUDGUID AS 'zGenAlbum-Cloud GUID-4TableStart'
        FROM ZGENERICALBUM zGenAlbum
        ORDER BY zGenAlbum.ZCREATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7],
            row[8], row[9], row[10], row[11], row[12], row[13]))

        data_headers = (('zGenAlbum-Creation Date', 'datetime'),
        ('zGenAlbum-Start Date', 'datetime'),
        ('zGenAlbum-End Date', 'datetime'),
        'zGenAlbum-Album Kind',
        'zGenAlbum-Title',
        'zGenAlbum-Import Session ID',
        'zGenAlbum-Imported by Bundle Identifier',
        'zGenAlbum-Cached Photos Count',
        'zGenAlbum-Cached Videos Count',
        'zGenAlbum-Cached Count',
        'zGenAlbum-Trashed State',
        ('zGenAlbum-Trash Date', 'datetime'),
        'zGenAlbum-UUID',
        'zGenAlbum-Cloud GUID')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    logfunc(f"Ph020.3 reads iOS 18 to 27. This extraction is iOS {iosversion}, so GenPlay-Photos.sqlite was not queried by this artifact.")
    return (), [], source_path