__artifacts_v2__ = {
'Ph025_1SWYConversationRecordswithNADPhDaPsql': {
'name': 'Ph025.1-SWY Conversation Records NAD-PhDaPsql',
'description': "Parses ZGENERICALBUM records of kind 1509 (Shared with You conversation albums) "
"found in PhotoData/Photos.sqlite. One row per album record: the query joins the asset "
"table and the album-asset table and groups on the album's Z_PK, so an album linked to "
"several assets is reported once. The only asset column reported is the conversation "
"key of a linked asset, which equals the album's Z_PK and is blank when no asset links "
"to the album. Queries exist for iOS 15 through 27; other versions return no rows. "
"https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/",
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-14',
'version': '6.0',
'date': '2026-05-27',
'requirements': 'Acquisition that contains PhotoData-Photos.sqlite',
'category': 'Photos.sqlite',
'notes': '' 'iOS 27.2 is read with the same query as iOS 26. No iOS 27 data was available that produces rows here, so the iOS 27 output has not been seen. On iOS 27 the join table and column names of the AlbumList, Asset, GenericAlbum and Album entities (Z_<n>ASSETS, Z_<n>ALBUMS, Z_<n>ALBUMLISTS) are renumbered by entity name from the Z_PRIMARYKEY table of the store before the query runs. The iOS 27.2 store numbers GenericAlbum and Album higher than iOS 26.5.2 does.',
'paths': ('*/PhotoData/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "message",
'sample_data': {
'ctf2020_ios12': 'iOS 12.4 | 0 rows',
'dexter_ios18': 'iOS 18.3.2 | 0 rows',
'felix_ios17': 'iOS 17.6.1 | 0 rows',
'fsfull002_ios17': 'iOS 17.1 | 0 rows',
'hc_ios18_7': 'iOS 18.7.8 | 0 rows',
'iphone11_ios17': 'iOS 17.3 | 0 rows',
'iphone12_ios18': 'iOS 18.7 | 0 rows',
'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
'otto_ios17': 'iOS 17.5.1 | 0 rows',
'abe_ios16': 'iOS 16.5 | 0 rows',
'felix23_ios16': 'iOS 16.5 | 0 rows',
'hickman_ios13': 'iOS 13.3.1 | 0 rows',
'hickman_ios14': 'iOS 14.3 | 0 rows',
'jess_ios15': 'iOS 15.0.2 | 0 rows',
'magnet_ios16': 'iOS 16.1.1 | 0 rows',
}
},
'Ph025_2SWYConversationRecordswithNADSyndPL': {
'name': 'Ph025.2-SWY Conversation Records NAD-SyndPL',
'description': "Parses ZGENERICALBUM records of kind 1509 (Shared with You conversation albums) "
"found in the Syndication.photoslibrary Photos.sqlite. One row per album record: the "
"query joins the asset table and the album-asset table and groups on the album's Z_PK, "
"so an album linked to several assets is reported once. The only asset column reported "
"is the conversation key of a linked asset, which equals the album's Z_PK and is blank "
"when no asset links to the album. Queries exist for iOS 15 through 27; other versions "
"return no rows. "
"https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/",
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-14',
'version': '5.0',
'date': '2026-05-27',
'requirements': 'Acquisition that contains Syndication Photo Library Photos.sqlite',
'category': 'Photos.sqlite',
'notes': '' 'iOS 27.2 is read with the same query as iOS 26; field mapped from a private sample. On iOS 27 the join table and column names of the AlbumList, Asset, GenericAlbum and Album entities (Z_<n>ASSETS, Z_<n>ALBUMS, Z_<n>ALBUMLISTS) are renumbered by entity name from the Z_PRIMARYKEY table of the store before the query runs. The iOS 27.2 store numbers GenericAlbum and Album higher than iOS 26.5.2 does.',
'paths': ('*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "message",
'sample_data': {
'dexter_ios18': 'iOS 18.3.2 | 36 rows',
'felix_ios17': 'iOS 17.6.1 | 17 rows',
'fsfull002_ios17': 'iOS 17.1 | 49 rows',
'hc_ios18_7': 'iOS 18.7.8 | 26 rows',
'iphone11_ios17': 'iOS 17.3 | 34 rows',
'iphone12_ios18': 'iOS 18.7 | 11 rows',
'iphone14plus_ios18': 'iOS 18.0 | 5 rows',
'otto_ios17': 'iOS 17.5.1 | 20 rows',
'abe_ios16': 'iOS 16.5 | 20 rows',
'felix23_ios16': 'iOS 16.5 | 8 rows',
'jess_ios15': 'iOS 15.0.2 | 7 rows',
'magnet_ios16': 'iOS 16.1.1 | 0 rows',
}
}
}

import os
from packaging import version
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, null_absent_columns, logfunc, iOS
from scripts.artifacts.Ph126iOS26REFforAssetAnalysis import renumber_photos_entities

@artifact_processor
def Ph025_1SWYConversationRecordswithNADPhDaPsql(context):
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
    if (version.parse(iosversion) <= version.parse("14.8.1")) or (version.parse(iosversion) >= version.parse("28")):
        logfunc(f"Ph025.1 reads iOS 15 to 27. This extraction is iOS {iosversion}, so PhotoData-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("15")) & (version.parse(iosversion) < version.parse("16")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_27ASSETS z27Assets ON z27Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_27ASSETS Albumsz27Assets ON Albumsz27Assets.Z_27ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_26ALBUMLISTS z26AlbumLists ON z26AlbumLists.Z_26ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z26AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18]))

        data_headers = (('SWYConverszGenAlbum-Creation Date', 'datetime'),
        ('SWYConverszGenAlbum-Start Date', 'datetime'),
        ('SWYConverszGenAlbum-End Date', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK',
        'SWYConverszGenAlbum- Import Session ID-SWY',
        'SWYzGenAlbum-Imported by Bundle Identifier',
        'SWYConverszGenAlbum-Album Kind',
        'SWYConverszGenAlbum-Cloud_Local_State',
        'SWYConverszGenAlbum- Syndicate',
        'SWYConverszGenAlbum-Sync Event Order Key',
        'SWYConverszGenAlbum-Pinned',
        'SWYConverszGenAlbum-Custom Sort Key',
        'SWYConverszGenAlbum-Custom Sort Ascending',
        'SWYConverszGenAlbum-Is Prototype',
        'SWYConverszGenAlbum-Project Document Type',
        'SWYConverszGenAlbum-Custom Query Type',
        'SWYConverszGenAlbum-Trashed State',
        ('SWYConverszGenAlbum-Trash Date', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("16")) & (version.parse(iosversion) < version.parse("17.6")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_28ASSETS z28Assets ON z28Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_28ASSETS Albumsz28Assets ON Albumsz28Assets.Z_28ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_27ALBUMLISTS z27AlbumLists ON z27AlbumLists.Z_27ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z27AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("17.6")) & (version.parse(iosversion) < version.parse("18")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_29ASSETS z29Assets ON z29Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_29ASSETS Albumsz29Assets ON Albumsz29Assets.Z_29ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_28ALBUMLISTS z28AlbumLists ON z28AlbumLists.Z_28ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z28AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("26")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_30ASSETS z30Assets ON z30Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_30ASSETS Albumsz30Assets ON Albumsz30Assets.Z_30ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_29ALBUMLISTS z29AlbumLists ON z29AlbumLists.Z_29ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z29AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("26")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_33ASSETS z33Assets ON z33Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_33ASSETS Albumsz33Assets ON Albumsz33Assets.Z_33ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_32ALBUMLISTS z32AlbumLists ON z32AlbumLists.Z_32ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z32AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, renumber_photos_entities(source_path, query, iosversion)))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, renumber_photos_entities(source_path, query, iosversion))))

        return data_headers, data_list, source_path

@artifact_processor
def Ph025_2SWYConversationRecordswithNADSyndPL(context):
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
    if (version.parse(iosversion) <= version.parse("14.8.1")) or (version.parse(iosversion) >= version.parse("28")):
        logfunc(f"Ph025.2 reads iOS 15 to 27. This extraction is iOS {iosversion}, so Syndication.photoslibrary was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("15")) & (version.parse(iosversion) < version.parse("16")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_27ASSETS z27Assets ON z27Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_27ASSETS Albumsz27Assets ON Albumsz27Assets.Z_27ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_26ALBUMLISTS z26AlbumLists ON z26AlbumLists.Z_26ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z26AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18]))

        data_headers = (('SWYConverszGenAlbum-Creation Date', 'datetime'),
        ('SWYConverszGenAlbum-Start Date', 'datetime'),
        ('SWYConverszGenAlbum-End Date', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK',
        'SWYConverszGenAlbum- Import Session ID-SWY',
        'SWYzGenAlbum-Imported by Bundle Identifier',
        'SWYConverszGenAlbum-Album Kind',
        'SWYConverszGenAlbum-Cloud_Local_State',
        'SWYConverszGenAlbum- Syndicate',
        'SWYConverszGenAlbum-Sync Event Order Key',
        'SWYConverszGenAlbum-Pinned',
        'SWYConverszGenAlbum-Custom Sort Key',
        'SWYConverszGenAlbum-Custom Sort Ascending',
        'SWYConverszGenAlbum-Is Prototype',
        'SWYConverszGenAlbum-Project Document Type',
        'SWYConverszGenAlbum-Custom Query Type',
        'SWYConverszGenAlbum-Trashed State',
        ('SWYConverszGenAlbum-Trash Date', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("16")) & (version.parse(iosversion) < version.parse("17.6")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_28ASSETS z28Assets ON z28Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_28ASSETS Albumsz28Assets ON Albumsz28Assets.Z_28ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_27ALBUMLISTS z27AlbumLists ON z27AlbumLists.Z_27ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z27AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("17.6")) & (version.parse(iosversion) < version.parse("18")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_29ASSETS z29Assets ON z29Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_29ASSETS Albumsz29Assets ON Albumsz29Assets.Z_29ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_28ALBUMLISTS z28AlbumLists ON z28AlbumLists.Z_28ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z28AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("26")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_30ASSETS z30Assets ON z30Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_30ASSETS Albumsz30Assets ON Albumsz30Assets.Z_30ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_29ALBUMLISTS z29AlbumLists ON z29AlbumLists.Z_29ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z29AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("26")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(SWYConverszGenAlbum.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Creation Date',
        DateTime(SWYConverszGenAlbum.ZSTARTDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Start Date',
        DateTime(SWYConverszGenAlbum.ZENDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-End Date',
        zAsset.ZCONVERSATION AS 'zAsset- Conversation= zGenAlbum_zPK',
        SWYConverszGenAlbum.ZIMPORTSESSIONID AS 'SWYConverszGenAlbum- Import Session ID-SWY',
        SWYConverszGenAlbum.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'SWYzGenAlbum-Imported by Bundle Identifier',
        CASE SWYConverszGenAlbum.ZKIND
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
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZKIND || ''
        END AS 'SWYConverszGenAlbum-Album Kind',
        CASE SWYConverszGenAlbum.ZCLOUDLOCALSTATE
            WHEN 0 THEN '0-iCldPhotos_ON=Asset_In_Shared_Album-Conv_or_iCldPhotos.sqlite-OFF=Generic_Album-0'
            WHEN 1 THEN '1-iCldPhotos.sqlite-ON=Asset_In_Generic_Album-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDLOCALSTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud_Local_State',
        CASE SWYConverszGenAlbum.ZSYNDICATE
            WHEN 1 THEN '1-SWYConverszGenAlbum-Syndicate - SWY-SyncedFile-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZSYNDICATE || ''
        END AS 'SWYConverszGenAlbum- Syndicate',
        SWYConverszGenAlbum.ZSYNCEVENTORDERKEY AS 'SWYConverszGenAlbum-Sync Event Order Key',
        CASE SWYConverszGenAlbum.ZISPINNED
            WHEN 0 THEN 'SWYConverszGenAlbum-Local Not Pinned-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Local Pinned-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPINNED || ''
        END AS 'SWYConverszGenAlbum-Pinned',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTKEY
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Manually-0_RT'
            WHEN 1 THEN '1-SWYConverszGenAlbum-CusSrtAsc0=Sorted_Newest_First-CusSrtAsc1=Sorted_Oldest_First-1-RT'
            WHEN 5 THEN '5-SWYConverszGenAlbum-Sorted_by_Title-5_RT'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTKEY || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Key',
        CASE SWYConverszGenAlbum.ZCUSTOMSORTASCENDING
            WHEN 0 THEN '0-SWYConverszGenAlbum-Sorted_Newest_First-0'
            WHEN 1 THEN '1-SWYConverszGenAlbum-Sorted_Oldest_First-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMSORTASCENDING || ''
        END AS 'SWYConverszGenAlbum-Custom Sort Ascending',
        CASE SWYConverszGenAlbum.ZISPROTOTYPE
            WHEN 0 THEN 'SWYConverszGenAlbum-Not Prototype-0'
            WHEN 1 THEN 'SWYConverszGenAlbum-Prototype-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZISPROTOTYPE || ''
        END AS 'SWYConverszGenAlbum-Is Prototype',
        CASE SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPROJECTDOCUMENTTYPE || ''
        END AS 'SWYConverszGenAlbum-Project Document Type',
        CASE SWYConverszGenAlbum.ZCUSTOMQUERYTYPE
            WHEN 0 THEN '0-StillTesting'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCUSTOMQUERYTYPE || ''
        END AS 'SWYConverszGenAlbum-Custom Query Type',
        CASE SWYConverszGenAlbum.ZTRASHEDSTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Not In Trash-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Album In Trash-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZTRASHEDSTATE || ''
        END AS 'SWYConverszGenAlbum-Trashed State',
        DateTime(SWYConverszGenAlbum.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'SWYConverszGenAlbum-Trash Date',
        CASE SWYConverszGenAlbum.ZCLOUDDELETESTATE
            WHEN 0 THEN 'SWYConverszGenAlbum Cloud Not Deleted-0'
            WHEN 1 THEN 'SWYConverszGenAlbum Cloud Album Deleted-1'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZCLOUDDELETESTATE || ''
        END AS 'SWYConverszGenAlbum-Cloud Delete State',
        CASE SWYConverszGenAlbum.ZPRIVACYSTATE
            WHEN 0 THEN '0-StillTesting GenAlbm-Privacy State-0'
            WHEN 1 THEN '1-StillTesting GenAlbm-Privacy State-1'
            WHEN 2 THEN '2-StillTesting GenAlbm-Privacy State-2'
            ELSE 'Unknown-New-Value!: ' || SWYConverszGenAlbum.ZPRIVACYSTATE || ''
        END AS 'SWYConverszGenAlbum-Privacy State'
        FROM ZGENERICALBUM SWYConverszGenAlbum
            LEFT JOIN ZGENERICALBUM ParentzGenAlbum ON ParentzGenAlbum.Z_PK = SWYConverszGenAlbum.ZPARENTFOLDER
            LEFT JOIN ZASSET zAsset ON zAsset.ZCONVERSATION = SWYConverszGenAlbum.Z_PK			
            LEFT JOIN Z_33ASSETS z33Assets ON z33Assets.Z_3ASSETS = zAsset.Z_PK
            LEFT JOIN Z_33ASSETS Albumsz33Assets ON Albumsz33Assets.Z_33ALBUMS = SWYConverszGenAlbum.Z_PK	
            LEFT JOIN Z_32ALBUMLISTS z32AlbumLists ON z32AlbumLists.Z_32ALBUMS = SWYConverszGenAlbum.Z_PK
            LEFT JOIN ZALBUMLIST zAlbumList ON zAlbumList.Z_PK = z32AlbumLists.Z_2ALBUMLISTS
            LEFT JOIN ZCLOUDSHAREDALBUMINVITATIONRECORD zCldShareAlbumInvRec ON SWYConverszGenAlbum.Z_PK
             = zCldShareAlbumInvRec.ZALBUM
        WHERE SWYConverszGenAlbum.ZKIND = 1509
        GROUP BY SWYConverszGenAlbum.Z_PK
        ORDER BY SWYConverszGenAlbum.ZCREATIONDATE        
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, renumber_photos_entities(source_path, query, iosversion)))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19]))

        data_headers = (('SWYConverszGenAlbum-Creation Date-0', 'datetime'),
        ('SWYConverszGenAlbum-Start Date-1', 'datetime'),
        ('SWYConverszGenAlbum-End Date-2', 'datetime'),
        'zAsset- Conversation= zGenAlbum_zPK-3',
        'SWYConverszGenAlbum- Import Session ID-SWY-4',
        'SWYzGenAlbum-Imported by Bundle Identifier-5',
        'SWYConverszGenAlbum-Album Kind-6',
        'SWYConverszGenAlbum-Cloud_Local_State-7',
        'SWYConverszGenAlbum- Syndicate-8',
        'SWYConverszGenAlbum-Sync Event Order Key-9',
        'SWYConverszGenAlbum-Pinned-10',
        'SWYConverszGenAlbum-Custom Sort Key-11',
        'SWYConverszGenAlbum-Custom Sort Ascending-12',
        'SWYConverszGenAlbum-Is Prototype-13',
        'SWYConverszGenAlbum-Project Document Type-14',
        'SWYConverszGenAlbum-Custom Query Type-15',
        'SWYConverszGenAlbum-Trashed State-16',
        ('SWYConverszGenAlbum-Trash Date-17', 'datetime'),
        'SWYConverszGenAlbum-Cloud Delete State-18',
        'SWYConverszGenAlbum-Privacy State-19')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, renumber_photos_entities(source_path, query, iosversion))))

        return data_headers, data_list, source_path
