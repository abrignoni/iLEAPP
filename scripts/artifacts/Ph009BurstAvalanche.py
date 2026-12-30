__artifacts_v2__ = {
'Ph009_1BurstAvalanchePhDaPsql': {
'name': 'Ph009.1-Burst Avalanche-PhDaPsql',
'description': 'Parses basic asset row data from PhotoData-Photos.sqlite for assets whose ZAVALANCHEPICKTYPE or'
' ZCLOUDAVALANCHEPICKTYPE is above 0, on iOS 11 through 27. The results contain one row per asset'
' (ZASSET table, or ZGENERICASSET on iOS 11 to 13).'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-25',
'version': '6.0',
'date': '2026-05-26',
'reuirements': 'Acquisition that contains PhotoData-Photos.sqlite',
'category': 'Photos.sqlite',
'notes': ("Value labels in this report are the module author's working interpretations from "
                 "testing. The module cites no source for any of them, marked StillTesting or not. Each "
                 "label carries the stored value. A value with no label is shown as Unknown-New-Value! "
                 "with the stored number. The label for 0 (Single_Asset) is also in the cloud pick type "
                 "column of assets in bursts of several, on abe_ios16, felix23_ios16 and "
                 "wilkerson_iphone16_ios26, and the label for 4 (KeyImage) is on up to 23 assets of one "
                 "burst on abe_ios16. One asset there has the value 12, which has no label. It is not "
                 "established whether a value that a label calls Selected or Picked was set by the user or"
                 " by Photos. The module does not define LPL, PL or RT. The author's query repository uses"
                 " PL for Photo Library "
                 "(https://github.com/ScottKjr3347/iOS_Local_PL_Photos.sqlite_Queries/blob/860ea4c4ebf80a827bee5c4b639d848bf1350d7b/README.md?plain=1#L1)."
                 " What RT means is not established. Date Created is shown to the whole second, so frames "
                 "of one burst can show the same time. Assets with ZTRASHEDSTATE 1 are included. Trashed "
                 "State shows ZTRASHEDSTATE: 1 on 537 of the 948 rows on abe_ios16 and 0 on every row of "
                 "felix23_ios16, felix_ios17 and wilkerson_iphone16_ios26. A blank means the store holds "
                 "no value. A label with Visible in it does not mean the asset is outside the trash: one "
                 "row on abe_ios16 has Visibility State 0 and Trashed State 1. This report does not show "
                 "who or what set the trashed state. On iOS 16 and later Ph003.1 shows the share "
                 "participant recorded for it, when there is one. In the PhotoData stores of the 27 images"
                 " in sample_data, every asset with 1 has a trashed date and no asset with 0 has one. That"
                 " date is not shown here. Ph003.1 lists the assets with 1 and shows it. The burst "
                 "identifier (ZAVALANCHEUUID) is not shown, and an asset that has one but holds 0 in both "
                 "pick types is not listed. Rows have been seen on iOS 16, 17 and 26. The iOS 11 to 13 "
                 "query gave none on the two images tried. iOS 27 is read with the same query as iOS 26. "
                 "No iOS 27 image is in sample_data."),
'paths': ('*/PhotoData/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "stack-2",
'sample_data': {
'ctf2020_ios12': 'iOS 12.4 | 0 rows',
'dexter_ios18': 'iOS 18.3.2 | 0 rows',
'felix_ios17': 'iOS 17.6.1 | 3 rows',
'fsfull002_ios17': 'iOS 17.1 | 0 rows',
'hc_ios18_7': 'iOS 18.7.8 | 0 rows',
'iphone11_ios17': 'iOS 17.3 | 0 rows',
'iphone12_ios18': 'iOS 18.7 | 0 rows',
'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
'otto_ios17': 'iOS 17.5.1 | 0 rows',
'abe_ios16': 'iOS 16.5 | 948 rows',
'felix23_ios16': 'iOS 16.5 | 3 rows',
'hickman_ios13': 'iOS 13.3.1 | 0 rows',
'hickman_ios14': 'iOS 14.3 | 0 rows',
'mvs2021_ios14': 'iOS 14.4 | 0 rows',
'jess_ios15': 'iOS 15.0.2 | 0 rows',
'magnet_ios16': 'iOS 16.1.1 | 0 rows',
'hickman_ios15': 'iOS 15.3.1 | 0 rows',
'belkactf6_tar': 'iOS 16.3 | 0 rows',
'hexordia_ios1651': 'iOS 16.5.1 | 0 rows',
'adams_iphone12mini': 'iOS 17.1.1 | 0 rows',
'hc_ios17_2': 'iOS 17.2.1 | 0 rows',
'cookbook_ios1751': 'iOS 17.5.1 | 0 rows',
'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 0 rows',
'falken_ios26': 'iOS 26.2.1 | 0 rows',
'hill_iphone15pro_ios26': 'iOS 26.3.1 | 0 rows',
'hc_ios26': 'iOS 26.5.2 | 0 rows',
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 17 rows',
}
},
'Ph009_3BurstAvalancheGenPlayPsql': {
'name': 'Ph009.3-Burst Avalanche-GenPlayPsql',
'description': 'Parses basic asset row data from GenPlay-Photos.sqlite for assets whose ZAVALANCHEPICKTYPE or'
' ZCLOUDAVALANCHEPICKTYPE is above 0, on iOS 18 through 27. The results for this script will'
' contain one row per ZASSET table Z_PK value.'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-25',
'version': '2.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains Library GenPlay Photos.sqlite',
'category': 'Photos.sqlite',
'notes': ("Value labels in this report are the module author's working interpretations from "
                 "testing. The module cites no source for any of them, marked StillTesting or not. Each "
                 "label carries the stored value. A value with no label is shown as Unknown-New-Value! "
                 "with the stored number. It is not established whether a value that a label calls "
                 "Selected or Picked was set by the user or by Photos. The module does not define LPL, PL "
                 "or RT. The author's query repository uses PL for Photo Library "
                 "(https://github.com/ScottKjr3347/iOS_Local_PL_Photos.sqlite_Queries/blob/860ea4c4ebf80a827bee5c4b639d848bf1350d7b/README.md?plain=1#L1)."
                 " What RT means is not established. Date Created is shown to the whole second, so frames "
                 "of one burst can show the same time. Assets with ZTRASHEDSTATE 1 are included. Trashed "
                 "State shows ZTRASHEDSTATE, and a blank means the store holds no value. This report does "
                 "not show who or what set the trashed state. Ph003.3 shows the share participant recorded"
                 " for it, when there is one. The trashed date is not shown here. Ph003.3 lists the assets"
                 " with 1 and shows it. The burst identifier (ZAVALANCHEUUID) is not shown, and an asset "
                 "that has one but holds 0 in both pick types is not listed. Of 27 images run, two hold "
                 "this store (dexter_ios18 and wilkerson_iphone16_ios26), and neither gave rows."),
'paths': ('*/mobile/Library/Photos/Libraries/Application/com.apple.GenerativePlayground/00000000-0000-0000-0000-000000000001.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "stack-2",
'sample_data': {
'dexter_ios18': 'iOS 18.3.2 | 0 rows',
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 0 rows',
}
}
}

import os
from packaging import version
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, null_absent_columns, logfunc, iOS

@artifact_processor
def Ph009_1BurstAvalanchePhDaPsql(context):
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
        logfunc(f"Ph009.1 reads iOS 11 to 27. This extraction is iOS {iosversion}, so PhotoData-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("11")) & (version.parse(iosversion) < version.parse("14")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',      
        CASE zAsset.ZAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZAVALANCHEPICKTYPE || ''
        END AS 'zAsset-Avalanche_Pick_Type-BurstAsset',
        CASE zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE || ''
        END AS 'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset',
        CASE zAsset.ZVISIBILITYSTATE
            WHEN 0 THEN '0-Visible-PL-CameraRoll-0'
            WHEN 2 THEN '2-Not-Visible-PL-CameraRoll-2'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZVISIBILITYSTATE || ''
        END AS 'zAsset-Visibility State',
        CASE zAsset.ZTRASHEDSTATE
            WHEN 0 THEN '0-Asset Not In Trash-Recently Deleted-0'
            WHEN 1 THEN '1-Asset In Trash-Recently Deleted-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZTRASHEDSTATE || ''
        END AS 'zAsset-Trashed State-RecentlyDeleted',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',        
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZGENERICASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
       WHERE (zAsset.ZAVALANCHEPICKTYPE > 0) OR
          (zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE > 0)
        ORDER BY zAsset.ZDATECREATED    
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Avalanche_Pick_Type-BurstAsset-1',
        'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset-2',
        'zAsset-Visibility State-3',
        'zAsset-Trashed State-RecentlyDeleted-4',
        'zAsset-Directory-Path-5',
        'zAsset-Filename-6',
        'zAddAssetAttr- Original Filename-7',
        'zCldMast- Original Filename-8',
        'zCldMast-Import Session ID-9',
        'zAsset-zPK-10',
        'zAddAssetAttr-zPK-11',
        'zAsset-UUID-12',
        'zAddAssetAttr-Master Fingerprint-13')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("14")) & (version.parse(iosversion) < version.parse("18")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',      
        CASE zAsset.ZAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZAVALANCHEPICKTYPE || ''
        END AS 'zAsset-Avalanche_Pick_Type-BurstAsset',
        CASE zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE || ''
        END AS 'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset',
        CASE zAsset.ZVISIBILITYSTATE
            WHEN 0 THEN '0-Visible-PL-CameraRoll-0'
            WHEN 2 THEN '2-Not-Visible-PL-CameraRoll-2'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZVISIBILITYSTATE || ''
        END AS 'zAsset-Visibility State',
        CASE zAsset.ZTRASHEDSTATE
            WHEN 0 THEN '0-Asset Not In Trash-Recently Deleted-0'
            WHEN 1 THEN '1-Asset In Trash-Recently Deleted-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZTRASHEDSTATE || ''
        END AS 'zAsset-Trashed State-RecentlyDeleted',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',        
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAsset.ZAVALANCHEPICKTYPE > 0) OR
          (zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE > 0)
        ORDER BY zAsset.ZDATECREATED    
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Avalanche_Pick_Type-BurstAsset-1',
        'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset-2',
        'zAsset-Visibility State-3',
        'zAsset-Trashed State-RecentlyDeleted-4',
        'zAsset-Directory-Path-5',
        'zAsset-Filename-6',
        'zAddAssetAttr- Original Filename-7',
        'zCldMast- Original Filename-8',
        'zCldMast-Import Session ID-9',
        'zAsset-zPK-10',
        'zAddAssetAttr-zPK-11',
        'zAsset-UUID-12',
        'zAddAssetAttr-Master Fingerprint-13')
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
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZAVALANCHEKIND
            WHEN 0 THEN '0-No_Avalanche_Still_Testing-0'
            WHEN 1 THEN '1-Is_Avalanche_Still_Testing-1'	
            ELSE 'Unknown-New-Value!: ' || zAsset.ZAVALANCHEKIND || ''
        END AS 'zAsset-Avalanche_Kind',
        CASE zAsset.ZAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZAVALANCHEPICKTYPE || ''
        END AS 'zAsset-Avalanche_Pick_Type-BurstAsset',
        CASE zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE || ''
        END AS 'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset',
        CASE zAsset.ZVISIBILITYSTATE
            WHEN 0 THEN '0-Visible-PL-CameraRoll-0'
            WHEN 2 THEN '2-Not-Visible-PL-CameraRoll-2'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZVISIBILITYSTATE || ''
        END AS 'zAsset-Visibility State',
        CASE zAsset.ZTRASHEDSTATE
            WHEN 0 THEN '0-Asset Not In Trash-Recently Deleted-0'
            WHEN 1 THEN '1-Asset In Trash-Recently Deleted-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZTRASHEDSTATE || ''
        END AS 'zAsset-Trashed State-RecentlyDeleted',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',        
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAsset.ZAVALANCHEPICKTYPE > 0) OR
          (zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE > 0)
        ORDER BY zAsset.ZDATECREATED    
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Avalanche_Kind-1',
        'zAsset-Avalanche_Pick_Type-BurstAsset-2',
        'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset-3',
        'zAsset-Visibility State-4',
        'zAsset-Trashed State-RecentlyDeleted-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAsset-zPK-11',
        'zAddAssetAttr-zPK-12',
        'zAsset-UUID-13',
        'zAddAssetAttr-Original Stable Hash-14',
        'zAddAssetAttr.Adjusted Stable Hash-15')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

@artifact_processor
def Ph009_3BurstAvalancheGenPlayPsql(context):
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
        logfunc(f"Ph009.3 reads iOS 18 to 27. This extraction is iOS {iosversion}, so GenPlay-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZAVALANCHEKIND
            WHEN 0 THEN '0-No_Avalanche_Still_Testing-0'
            WHEN 1 THEN '1-Is_Avalanche_Still_Testing-1'	
            ELSE 'Unknown-New-Value!: ' || zAsset.ZAVALANCHEKIND || ''
        END AS 'zAsset-Avalanche_Kind',
        CASE zAsset.ZAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZAVALANCHEPICKTYPE || ''
        END AS 'zAsset-Avalanche_Pick_Type-BurstAsset',
        CASE zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE
            WHEN 0 THEN '0-NA-Single_Asset_Burst_UUID-0_RT'
            WHEN 2 THEN '2-Burst_Asset_Not_Selected-2_RT'
            WHEN 4 THEN '4-Burst_Asset_PhotosApp_Picked_KeyImage-4_RT'
            WHEN 8 THEN '8-Burst_Asset_Selected_for_LPL-8_RT'
            WHEN 16 THEN '16-Top_Burst_Asset_inStack_KeyImage-16_RT'
            WHEN 32 THEN '32-StillTesting-32_RT'
            WHEN 52 THEN '52-Burst_Asset_Visible_LPL-52'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE || ''
        END AS 'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset',
        CASE zAsset.ZVISIBILITYSTATE
            WHEN 0 THEN '0-Visible-PL-CameraRoll-0'
            WHEN 2 THEN '2-Not-Visible-PL-CameraRoll-2'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZVISIBILITYSTATE || ''
        END AS 'zAsset-Visibility State',
        CASE zAsset.ZTRASHEDSTATE
            WHEN 0 THEN '0-Asset Not In Trash-Recently Deleted-0'
            WHEN 1 THEN '1-Asset In Trash-Recently Deleted-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZTRASHEDSTATE || ''
        END AS 'zAsset-Trashed State-RecentlyDeleted',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',        
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAsset.ZAVALANCHEPICKTYPE > 0) OR
          (zAddAssetAttr.ZCLOUDAVALANCHEPICKTYPE > 0)
        ORDER BY zAsset.ZDATECREATED    
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Avalanche_Kind-1',
        'zAsset-Avalanche_Pick_Type-BurstAsset-2',
        'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset-3',
        'zAsset-Visibility State-4',
        'zAsset-Trashed State-RecentlyDeleted-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAsset-zPK-11',
        'zAddAssetAttr-zPK-12',
        'zAsset-UUID-13',
        'zAddAssetAttr-Original Stable Hash-14',
        'zAddAssetAttr.Adjusted Stable Hash-15')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path