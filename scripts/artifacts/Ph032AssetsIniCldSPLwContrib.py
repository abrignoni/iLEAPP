__artifacts_v2__ = {
'Ph032iCloudSPLAssetswithContributorPhDaPsql': {
'name': 'Ph032-iCloud SPL Assets with Contributor-PhDaPsql',
'description': "Parses Assets in iCloud Shared Photo Library with contributor information from the "
"PhotoData/Photos.sqlite ZASSET table, joined to ZSHARE, ZASSETCONTRIBUTOR and ZSHAREPARTICIPANT, for "
"assets whose Active Library Scope Participation State is 1. Queries exist for iOS 16 "
"through 27; other versions return no rows. Parses basic asset data and iCloud SPL "
"and contributor information. If you are attempting to match SPL count with results "
"please check hidden, trashed, and burst assets. "
"https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/",
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-25',
'version': '5.0',
'date': '2026-05-27',
'requirements': 'Acquisition that contains PhotoData-Photos.sqlite',
'category': 'Photos.sqlite',
'notes': ("Is Current User, Role, Participant, Email Address, Phone Number and Contributor Name "
                 "describe the asset's contributor, read through ZASSETCONTRIBUTOR. So does the "
                 "participant share entity column on iOS 16 and 17. Trashed by Participant is a separate "
                 "value and can point to a different participant. A participant with no contributed asset "
                 "is not listed: on dexter_ios18, 2 of the 3 stored participants appear. There, 801 of 864"
                 " rows have Is Current User 1 and 63 have 0, and each asset has one contributor record. "
                 "An asset with more than one would give one row for each. Contributor Name is the given "
                 "name and then the family name stored in ZSHAREPARTICIPANT.ZNAMECOMPONENTS, joined with a"
                 " space. If only one is stored, it is shown alone. A blank cell means no name was read; "
                 "it does not show that none was stored. It is filled on all 864 dexter_ios18 rows. How "
                 "the name got there is not established. The middle name, nickname, prefix, suffix and "
                 "phonetic name that ZNAMECOMPONENTS can hold are not shown; all are empty for the 3 "
                 "participants there. Only the first Photos.sqlite found under a PhotoData folder is read;"
                 " if an extraction holds more than one, the others are not reported here. The text labels"
                 " beside coded values are interpretations carried in the query. The research page linked "
                 "in the description does not list what each code means. A label containing StillTesting, "
                 "STILLTESTING or Still_Testing is marked in the query as still being tested. A code with "
                 "no label is shown as Unknown-New-Value! followed by the stored number. The stored number"
                 " is the value to rely on. Share Type starts with 0-Not_Shared on all 864 dexter_ios18 "
                 "rows, so that label does not mean the asset is outside the shared library. Date columns "
                 "are stored as seconds since 2001-01-01 UTC. The module converts them to UTC, to the "
                 "whole second. The EXIF string is shown as stored. On dexter_ios18 no stored string "
                 "carries a zone, and 30 of the 864 rows have no string. What sets the Modification Date "
                 "is not established. Shown to the whole second it has 74 distinct times on the 864 "
                 "dexter_ios18 rows. The stored values all differ. The sort token is shown as a date, and "
                 "a stored 0 is left blank. On dexter_ios18 it equals Date Created on all 864 rows. The "
                 "two can differ on other images. What the sort token marks is not established. The module"
                 " does not check the Shared with You (SWY) meaning that the Syndication Identifier header"
                 " names. Of the 21 images with iOS 16 to 26, only dexter_ios18 (iOS 18.3.2) returned "
                 "rows. The five images with iOS 12 to 15 are not queried. The iOS 16 and 17 queries "
                 "returned none on 12 images, so their output has not been seen. On those versions the "
                 "participant share entity column shows the stored entity number with the name the "
                 "Z_PRIMARYKEY table of the same store gives it, or the number alone when it gives none. "
                 "iOS 27.2 is read with the same query as iOS 26. Four iOS 26 images (26.2.1 to 26.5.2) "
                 "returned no rows, and output on iOS 26 and 27 has not been seen. ZASSET.ZISRECENTLYSAVED"
                 " is absent on hc_ios26 and wilkerson_iphone16_ios26 (iOS 26.5.2); that column would be "
                 "empty there. The iOS 27.2 store has no ZSHAREPARTICIPANT.ZROLE; that column is reported "
                 "empty. The store has ZCPLROLE, ZCPLPERMISSION and ZPARTICIPANTROLE, which this artifact "
                 "does not read; whether they hold the same values is not established."),
'paths': ('*/PhotoData/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "cloud-upload",
'sample_data': {
'ctf2020_ios12': 'iOS 12.4 | 0 rows',
'dexter_ios18': 'iOS 18.3.2 | 864 rows',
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
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 0 rows',
}
}
}

import os
from packaging import version
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, null_absent_columns, logfunc, iOS
from scripts.artifacts.Ph031iCloudSharePhotoLibraryNAD import _participant_names
from scripts.artifacts.Ph126iOS26REFforAssetAnalysis import name_photos_entities

@artifact_processor
def Ph032iCloudSPLAssetswithContributorPhDaPsql(context):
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
    if (version.parse(iosversion) < version.parse("16")) or (version.parse(iosversion) >= version.parse("28")):
        logfunc(f"Ph032 reads iOS 16 to 27. This extraction is iOS {iosversion}, so PhotoData-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("16")) & (version.parse(iosversion) < version.parse("17.6")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE
            WHEN 0 THEN '0-Asset-Not-In-Active-SPL-0'
            WHEN 1 THEN '1-Asset-In-Active-SPL-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE || ''
        END AS 'zAsset-Active Library Scope Participation State',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAsset.ZSYNDICATIONSTATE
            WHEN 0 THEN '0-PhDaPs-NA_or_SyndPs-Received-SWY_Synd_Asset-0'
            WHEN 1 THEN '1-SyndPs-Sent-SWY_Synd_Asset-1'
            WHEN 2 THEN '2-SyndPs-Manually-Saved_SWY_Synd_Asset-2'
            WHEN 3 THEN '3-SyndPs-STILLTESTING_Sent-SWY-3'
            WHEN 8 THEN '8-SyndPs-Linked_Asset_was_Visible_On-Device_User_Deleted_Link-8'
            WHEN 9 THEN '9-SyndPs-STILLTESTING_Sent_SWY-9'
            WHEN 10 THEN '10-SyndPs-Manually-Saved_SWY_Synd_Asset_User_Deleted_From_LPL-10'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZSYNDICATIONSTATE || ''
        END AS 'zAsset-Syndication State',
        CASE zAsset.ZBUNDLESCOPE
            WHEN 0 THEN '0-iCldPhtos-ON-AssetNotInSharedAlbum_or_iCldPhtos-OFF-AssetOnLocalDevice-0'
            WHEN 1 THEN '1-SharediCldLink_CldMastMomentAsset-1'
            WHEN 2 THEN '2-iCldPhtos-ON-AssetInCloudSharedAlbum-2'
            WHEN 3 THEN '3-iCldPhtos-ON-AssetIsInSWYConversation-3'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZBUNDLESCOPE || ''
        END AS 'zAsset-Bundle Scope',
        CASE zAddAssetAttr.ZIMPORTEDBY
            WHEN 0 THEN '0-Cloud-Other-0'
            WHEN 1 THEN '1-Native-Back-Camera-1'
            WHEN 2 THEN '2-Native-Front-Camera-2'
            WHEN 3 THEN '3-Third-Party-App-3'
            WHEN 4 THEN '4-StillTesting-4'
            WHEN 5 THEN '5-PhotoBooth_PL-Asset-5'
            WHEN 6 THEN '6-Third-Party-App-6'
            WHEN 7 THEN '7-iCloud_Share_Link-CMMAsset-7'
            WHEN 8 THEN '8-System-Package-App-8'
            WHEN 9 THEN '9-Native-App-9'
            WHEN 10 THEN '10-StillTesting-10'
            WHEN 11 THEN '11-StillTesting-11'
            WHEN 12 THEN '12-SWY_Syndication_PL-12'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZIMPORTEDBY || ''
        END AS 'zAddAssetAttr-Imported by',
        zExtAttr.ZCAMERAMAKE AS 'zExtAttr-Camera Make',
        zExtAttr.ZCAMERAMODEL AS 'zExtAttr-Camera Model',
        zAddAssetAttr.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zAddAssetAttr- Imported by Bundle Identifier',
        zAddAssetAttr.ZIMPORTEDBYDISPLAYNAME AS 'zAddAssetAttr- Imported By Display Name',
        CASE zAsset.ZVISIBILITYSTATE
            WHEN 0 THEN '0-Visible-PL-CameraRoll-0'
            WHEN 2 THEN '2-Not-Visible-PL-CameraRoll-2'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZVISIBILITYSTATE || ''
        END AS 'zAsset-Visibility State',
        CASE zAsset.ZSAVEDASSETTYPE
            WHEN 0 THEN '0-Saved-via-other-source-0'
            WHEN 1 THEN '1-StillTesting-1'
            WHEN 2 THEN '2-StillTesting-2'
            WHEN 3 THEN '3-PhDaPs-Asset_or_SyndPs-Asset_NoAuto-Display-3'
            WHEN 4 THEN '4-Photo-Cloud-Sharing-Data-Asset-4'
            WHEN 5 THEN '5-PhotoBooth_Photo-Library-Asset-5'
            WHEN 6 THEN '6-Cloud-Photo-Library-Asset-6'
            WHEN 7 THEN '7-StillTesting-7'
            WHEN 8 THEN '8-iCloudLink_CloudMasterMomentAsset-8'
            WHEN 12 THEN '12-SyndPs-SWY-Asset_Auto-Display_In_CameraRoll-12'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZSAVEDASSETTYPE || ''
        END AS 'zAsset-Saved Asset Type',
        CASE zAddAssetAttr.ZSHARETYPE
            WHEN 0 THEN '0-Not_Shared-or-Shared_via_Phy_Device_StillTesting-0'
            WHEN 1 THEN '1-Shared_via_iCldPhotos_Web-or-Other_Device_StillTesting-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHARETYPE || ''
        END AS 'zAddAssetAttr-Share Type',
        DateTime(NULLIF(zAsset.ZSORTTOKEN, 0) + 978307200, 'UNIXEPOCH') AS 'zAsset-SortToken',
        DateTime(zAsset.ZADDEDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Added Date',        
        DateTime(zCldMast.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zCldMast-Creation Date',
        zAddAssetAttr.ZTIMEZONENAME AS 'zAddAssetAttr-Time Zone Name',
        zAddAssetAttr.ZEXIFTIMESTAMPSTRING AS 'zAddAssetAttr-EXIF-String',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZLASTSHAREDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Last Shared Date',
        CASE zAsset.ZHIDDEN
            WHEN 0 THEN '0-Asset Not Hidden-0'
            WHEN 1 THEN '1-Asset Hidden-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZHIDDEN || ''
        END AS 'zAsset-Hidden',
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
        CASE zAsset.ZTRASHEDSTATE
            WHEN 0 THEN '0-Asset Not In Trash-Recently Deleted-0'
            WHEN 1 THEN '1-Asset In Trash-Recently Deleted-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZTRASHEDSTATE || ''
        END AS 'zAsset-Trashed State-RecentlyDeleted',
        DateTime(zAsset.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Trashed Date',
        zAsset.ZTRASHEDBYPARTICIPANT AS 'zAsset-Trashed by Participant= zShareParticipant_zPK',       
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint',
        zAddAssetAttr.ZADJUSTEDFINGERPRINT AS 'zAddAssetAttr.Adjusted Fingerprint',
        CASE SPLzSharePartic.ZISCURRENTUSER
            WHEN 0 THEN '0-Participant-Not_This_User-0'
            WHEN 1 THEN '1-Participant-Is_This_User-1'
            ELSE 'Unknown-New-Value!: ' || SPLzSharePartic.ZISCURRENTUSER || ''
        END AS 'SPLzSharePartic-Is Current User',
        CASE SPLzSharePartic.ZROLE
            WHEN 1 THEN '1-Participant-is-Owner-Role-1'
            WHEN 2 THEN '2-Participant-is-Invitee-Role-2'
            ELSE 'Unknown-New-Value!: ' || SPLzSharePartic.ZROLE || ''
        END AS 'SPLzSharePartic-Role',
        zAssetContrib.ZPARTICIPANT AS 'zAsstContrib-Participant= zSharePartic-zPK',
        SPLzSharePartic.ZEMAILADDRESS AS 'SPLzSharePartic-Email Address',
        SPLzSharePartic.ZPHONENUMBER AS 'SPLzSharePartic-Phone Number',        
        SPLzShare.ZTITLE AS 'SPLzShare-Title-SPL',
        SPLzShare.ZSHAREURL AS 'SPLzShare-Share URL-SPL',
        SPLzShare.ZSCOPEIDENTIFIER AS 'SPLzShare-Scope ID-SPL',
        DateTime(SPLzShare.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SPLzShare-Creation Date-SPL',
        DateTime(SPLzShare.ZEXPIRYDATE + 978307200, 'UNIXEPOCH') AS 'SPLzShare-Expiry Date-SPL',
        SPLzShare.ZCLOUDPHOTOCOUNT AS 'SPLzShare-Cloud Photo Count-SPL',
        SPLzShare.ZCOUNTOFASSETSADDEDBYCAMERASMARTSHARING AS 'SPLzShare-Assets AddedByCamera SmartSharing',
        SPLzShare.ZCLOUDVIDEOCOUNT AS 'SPLzShare-Cloud Video Count-SPL',
        IFNULL(SPLzSharePartic.Z54_SHARE || '-' || (SELECT Z_NAME FROM Z_PRIMARYKEY WHERE Z_ENT = SPLzSharePartic.Z54_SHARE), SPLzSharePartic.Z54_SHARE) AS 'SPLzSharePartic-z54SHARE',
        CASE SPLzShare.ZSTATUS
            WHEN 1 THEN '1-Active_Share-CMM_or_SPL-1'
            WHEN 3 THEN '3-SPL-Actively-Sharing-3'
            ELSE 'Unknown-New-Value!: ' || SPLzShare.ZSTATUS || ''
        END AS 'SPLzShare-Status',
        CASE SPLzShare.ZSCOPETYPE
            WHEN 2 THEN '2-iCloudLink-CMMoment-2'
            WHEN 4 THEN '4-iCld-Shared-Photo-Library-SPL-4'
            WHEN 5 THEN '5-SPL-Active-Participant-5'
            ELSE 'Unknown-New-Value!: ' || SPLzShare.ZSCOPETYPE || ''
        END AS 'SPLzShare-Scope Type',
        SPLzSharePartic.ZNAMECOMPONENTS AS 'SPLzSharePartic-Contributor Name'
        FROM ZASSET zAsset
          LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
          LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
          LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
          LEFT JOIN ZSHARE SPLzShare ON SPLzShare.Z_PK = zAsset.ZLIBRARYSCOPE
          LEFT JOIN ZASSETCONTRIBUTOR zAssetContrib ON zAssetContrib.Z3LIBRARYSCOPEASSETCONTRIBUTORS = zAsset.Z_PK
          LEFT JOIN ZSHAREPARTICIPANT SPLzSharePartic ON SPLzSharePartic.Z_PK = zAssetContrib.ZPARTICIPANT
        WHERE zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE = 1
        ORDER BY zAsset.ZDATECREATED     
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, name_photos_entities(source_path, query)))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19], row[20], row[21], row[22], row[23], row[24], row[25], row[26], row[27],
            row[28], row[29], row[30], row[31], row[32], row[33], row[34], row[35], row[36],
            row[37], row[38], row[39],
            ' '.join(filter(None, _participant_names(row[51]))),
            row[40], row[41], row[42], row[43], row[44], row[45],
            row[46], row[47], row[48], row[49], row[50]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Active Library Scope Participation State-1',
        'zAsset-zPK-2',
        'zAsset-Directory-Path-3',
        'zAsset-Filename-4',
        'zAddAssetAttr- Original Filename-5',
        'zCldMast- Original Filename-6',
        'zAddAssetAttr- Syndication Identifier-SWY-7',
        'zAsset-Syndication State-8',
        'zAsset-Bundle Scope-9',
        'zAddAssetAttr-Imported by-10',
        'zExtAttr-Camera Make-11',
        'zExtAttr-Camera Model-12',
        'zAddAssetAttr.Imported by Bundle Identifier-13',
        'zAddAssetAttr-Imported By Display Name-14',
        'zAsset-Visibility State-15',
        'zAsset-Saved Asset Type-16',
        'zAddAssetAttr-Share Type-17',
        ('zAsset-SortToken-18', 'datetime'),
        ('zAsset-Added Date-19', 'datetime'),
        ('zCldMast-Creation Date-20', 'datetime'),
        'zAddAssetAttr-Time Zone Name-21',
        'zAddAssetAttr-EXIF-String-22',
        ('zAsset-Modification Date-23', 'datetime'),
        ('zAsset-Last Shared Date-24', 'datetime'),
        'zAsset-Hidden-25',
        'zAsset-Avalanche_Pick_Type-BurstAsset-26',
        'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset-27',
        'zAsset-Trashed State-RecentlyDeleted-28',
        ('zAsset-Trashed Date-29', 'datetime'),
        'zAsset-Trashed by Participant= zShareParticipant_zPK-30',
        'zAddAssetAttr-zPK-31',
        'zAsset-UUID-32',
        'zAddAssetAttr-Master Fingerprint-33',
        'zAddAssetAttr.Adjusted Fingerprint-34',
        'SPLzSharePartic-Is Current User-35',
        'SPLzSharePartic-Role-36',
        'zAsstContrib-Participant= zSharePartic-zPK-37',
        'SPLzSharePartic-Email Address-38',
        'SPLzSharePartic-Phone Number-39',
        'SPLzSharePartic-Contributor Name',
        'SPLzShare-Title-SPL-40',
        'SPLzShare-Share URL-SPL-41',
        'SPLzShare-Scope ID-SPL-42',
        ('SPLzShare-Creation Date-SPL-43', 'datetime'),
        ('SPLzShare-Expiry Date-SPL-44', 'datetime'),
        'SPLzShare-Cloud Photo Count-SPL-45',
        'SPLzShare-Assets AddedByCamera SmartSharing-46',
        'SPLzShare-Cloud Video Count-SPL-47',
        'SPLzSharePartic-z54SHARE-48',
        'SPLzShare-Status-49',
        'SPLzShare-Scope Type-50')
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
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE
            WHEN 0 THEN '0-Asset-Not-In-Active-SPL-0'
            WHEN 1 THEN '1-Asset-In-Active-SPL-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE || ''
        END AS 'zAsset-Active Library Scope Participation State',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAsset.ZSYNDICATIONSTATE
            WHEN 0 THEN '0-PhDaPs-NA_or_SyndPs-Received-SWY_Synd_Asset-0'
            WHEN 1 THEN '1-SyndPs-Sent-SWY_Synd_Asset-1'
            WHEN 2 THEN '2-SyndPs-Manually-Saved_SWY_Synd_Asset-2'
            WHEN 3 THEN '3-SyndPs-STILLTESTING_Sent-SWY-3'
            WHEN 8 THEN '8-SyndPs-Linked_Asset_was_Visible_On-Device_User_Deleted_Link-8'
            WHEN 9 THEN '9-SyndPs-STILLTESTING_Sent_SWY-9'
            WHEN 10 THEN '10-SyndPs-Manually-Saved_SWY_Synd_Asset_User_Deleted_From_LPL-10'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZSYNDICATIONSTATE || ''
        END AS 'zAsset-Syndication State',
        CASE zAsset.ZBUNDLESCOPE
            WHEN 0 THEN '0-iCldPhtos-ON-AssetNotInSharedAlbum_or_iCldPhtos-OFF-AssetOnLocalDevice-0'
            WHEN 1 THEN '1-SharediCldLink_CldMastMomentAsset-1'
            WHEN 2 THEN '2-iCldPhtos-ON-AssetInCloudSharedAlbum-2'
            WHEN 3 THEN '3-iCldPhtos-ON-AssetIsInSWYConversation-3'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZBUNDLESCOPE || ''
        END AS 'zAsset-Bundle Scope',
        CASE zAddAssetAttr.ZIMPORTEDBY
            WHEN 0 THEN '0-Cloud-Other-0'
            WHEN 1 THEN '1-Native-Back-Camera-1'
            WHEN 2 THEN '2-Native-Front-Camera-2'
            WHEN 3 THEN '3-Third-Party-App-3'
            WHEN 4 THEN '4-StillTesting-4'
            WHEN 5 THEN '5-PhotoBooth_PL-Asset-5'
            WHEN 6 THEN '6-Third-Party-App-6'
            WHEN 7 THEN '7-iCloud_Share_Link-CMMAsset-7'
            WHEN 8 THEN '8-System-Package-App-8'
            WHEN 9 THEN '9-Native-App-9'
            WHEN 10 THEN '10-StillTesting-10'
            WHEN 11 THEN '11-StillTesting-11'
            WHEN 12 THEN '12-SWY_Syndication_PL-12'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZIMPORTEDBY || ''
        END AS 'zAddAssetAttr-Imported by',
        zExtAttr.ZCAMERAMAKE AS 'zExtAttr-Camera Make',
        zExtAttr.ZCAMERAMODEL AS 'zExtAttr-Camera Model',
        zAddAssetAttr.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zAddAssetAttr- Imported by Bundle Identifier',
        zAddAssetAttr.ZIMPORTEDBYDISPLAYNAME AS 'zAddAssetAttr- Imported By Display Name',
        CASE zAsset.ZVISIBILITYSTATE
            WHEN 0 THEN '0-Visible-PL-CameraRoll-0'
            WHEN 2 THEN '2-Not-Visible-PL-CameraRoll-2'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZVISIBILITYSTATE || ''
        END AS 'zAsset-Visibility State',
        CASE zAsset.ZSAVEDASSETTYPE
            WHEN 0 THEN '0-Saved-via-other-source-0'
            WHEN 1 THEN '1-StillTesting-1'
            WHEN 2 THEN '2-StillTesting-2'
            WHEN 3 THEN '3-PhDaPs-Asset_or_SyndPs-Asset_NoAuto-Display-3'
            WHEN 4 THEN '4-Photo-Cloud-Sharing-Data-Asset-4'
            WHEN 5 THEN '5-PhotoBooth_Photo-Library-Asset-5'
            WHEN 6 THEN '6-Cloud-Photo-Library-Asset-6'
            WHEN 7 THEN '7-StillTesting-7'
            WHEN 8 THEN '8-iCloudLink_CloudMasterMomentAsset-8'
            WHEN 12 THEN '12-SyndPs-SWY-Asset_Auto-Display_In_CameraRoll-12'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZSAVEDASSETTYPE || ''
        END AS 'zAsset-Saved Asset Type',
        CASE zAddAssetAttr.ZSHARETYPE
            WHEN 0 THEN '0-Not_Shared-or-Shared_via_Phy_Device_StillTesting-0'
            WHEN 1 THEN '1-Shared_via_iCldPhotos_Web-or-Other_Device_StillTesting-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHARETYPE || ''
        END AS 'zAddAssetAttr-Share Type',
        DateTime(NULLIF(zAsset.ZSORTTOKEN, 0) + 978307200, 'UNIXEPOCH') AS 'zAsset-SortToken',
        DateTime(zAsset.ZADDEDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Added Date',        
        DateTime(zCldMast.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zCldMast-Creation Date',
        zAddAssetAttr.ZTIMEZONENAME AS 'zAddAssetAttr-Time Zone Name',
        zAddAssetAttr.ZEXIFTIMESTAMPSTRING AS 'zAddAssetAttr-EXIF-String',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZLASTSHAREDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Last Shared Date',
        CASE zAsset.ZHIDDEN
            WHEN 0 THEN '0-Asset Not Hidden-0'
            WHEN 1 THEN '1-Asset Hidden-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZHIDDEN || ''
        END AS 'zAsset-Hidden',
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
        CASE zAsset.ZTRASHEDSTATE
            WHEN 0 THEN '0-Asset Not In Trash-Recently Deleted-0'
            WHEN 1 THEN '1-Asset In Trash-Recently Deleted-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZTRASHEDSTATE || ''
        END AS 'zAsset-Trashed State-RecentlyDeleted',
        DateTime(zAsset.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Trashed Date',
        zAsset.ZTRASHEDBYPARTICIPANT AS 'zAsset-Trashed by Participant= zShareParticipant_zPK',       
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint',
        zAddAssetAttr.ZADJUSTEDFINGERPRINT AS 'zAddAssetAttr.Adjusted Fingerprint',
        CASE SPLzSharePartic.ZISCURRENTUSER
            WHEN 0 THEN '0-Participant-Not_This_User-0'
            WHEN 1 THEN '1-Participant-Is_This_User-1'
            ELSE 'Unknown-New-Value!: ' || SPLzSharePartic.ZISCURRENTUSER || ''
        END AS 'SPLzSharePartic-Is Current User',
        CASE SPLzSharePartic.ZROLE
            WHEN 1 THEN '1-Participant-is-Owner-Role-1'
            WHEN 2 THEN '2-Participant-is-Invitee-Role-2'
            ELSE 'Unknown-New-Value!: ' || SPLzSharePartic.ZROLE || ''
        END AS 'SPLzSharePartic-Role',
        zAssetContrib.ZPARTICIPANT AS 'zAsstContrib-Participant= zSharePartic-zPK',
        SPLzSharePartic.ZEMAILADDRESS AS 'SPLzSharePartic-Email Address',
        SPLzSharePartic.ZPHONENUMBER AS 'SPLzSharePartic-Phone Number',        
        SPLzShare.ZTITLE AS 'SPLzShare-Title-SPL',
        SPLzShare.ZSHAREURL AS 'SPLzShare-Share URL-SPL',
        SPLzShare.ZSCOPEIDENTIFIER AS 'SPLzShare-Scope ID-SPL',
        DateTime(SPLzShare.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SPLzShare-Creation Date-SPL',
        DateTime(SPLzShare.ZEXPIRYDATE + 978307200, 'UNIXEPOCH') AS 'SPLzShare-Expiry Date-SPL',
        SPLzShare.ZCLOUDPHOTOCOUNT AS 'SPLzShare-Cloud Photo Count-SPL',
        SPLzShare.ZCOUNTOFASSETSADDEDBYCAMERASMARTSHARING AS 'SPLzShare-Assets AddedByCamera SmartSharing',
        SPLzShare.ZCLOUDVIDEOCOUNT AS 'SPLzShare-Cloud Video Count-SPL',
        IFNULL(SPLzSharePartic.Z55_SHARE || '-' || (SELECT Z_NAME FROM Z_PRIMARYKEY WHERE Z_ENT = SPLzSharePartic.Z55_SHARE), SPLzSharePartic.Z55_SHARE) AS 'SPLzSharePartic-z55SHARE',
        CASE SPLzShare.ZSTATUS
            WHEN 1 THEN '1-Active_Share-CMM_or_SPL-1'
            WHEN 3 THEN '3-SPL-Actively-Sharing-3'
            ELSE 'Unknown-New-Value!: ' || SPLzShare.ZSTATUS || ''
        END AS 'SPLzShare-Status',
        CASE SPLzShare.ZSCOPETYPE
            WHEN 2 THEN '2-iCloudLink-CMMoment-2'
            WHEN 4 THEN '4-iCld-Shared-Photo-Library-SPL-4'
            WHEN 5 THEN '5-SPL-Active-Participant-5'
            ELSE 'Unknown-New-Value!: ' || SPLzShare.ZSCOPETYPE || ''
        END AS 'SPLzShare-Scope Type',
        SPLzSharePartic.ZNAMECOMPONENTS AS 'SPLzSharePartic-Contributor Name'
        FROM ZASSET zAsset
          LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
          LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
          LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
          LEFT JOIN ZSHARE SPLzShare ON SPLzShare.Z_PK = zAsset.ZLIBRARYSCOPE
          LEFT JOIN ZASSETCONTRIBUTOR zAssetContrib ON zAssetContrib.Z3LIBRARYSCOPEASSETCONTRIBUTORS = zAsset.Z_PK
          LEFT JOIN ZSHAREPARTICIPANT SPLzSharePartic ON SPLzSharePartic.Z_PK = zAssetContrib.ZPARTICIPANT
        WHERE zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE = 1
        ORDER BY zAsset.ZDATECREATED     
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, name_photos_entities(source_path, query)))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19], row[20], row[21], row[22], row[23], row[24], row[25], row[26], row[27],
            row[28], row[29], row[30], row[31], row[32], row[33], row[34], row[35], row[36],
            row[37], row[38], row[39],
            ' '.join(filter(None, _participant_names(row[51]))),
            row[40], row[41], row[42], row[43], row[44], row[45],
            row[46], row[47], row[48], row[49], row[50]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Active Library Scope Participation State-1',
        'zAsset-zPK-2',
        'zAsset-Directory-Path-3',
        'zAsset-Filename-4',
        'zAddAssetAttr- Original Filename-5',
        'zCldMast- Original Filename-6',
        'zAddAssetAttr- Syndication Identifier-SWY-7',
        'zAsset-Syndication State-8',
        'zAsset-Bundle Scope-9',
        'zAddAssetAttr-Imported by-10',
        'zExtAttr-Camera Make-11',
        'zExtAttr-Camera Model-12',
        'zAddAssetAttr.Imported by Bundle Identifier-13',
        'zAddAssetAttr-Imported By Display Name-14',
        'zAsset-Visibility State-15',
        'zAsset-Saved Asset Type-16',
        'zAddAssetAttr-Share Type-17',
        ('zAsset-SortToken-18', 'datetime'),
        ('zAsset-Added Date-19', 'datetime'),
        ('zCldMast-Creation Date-20', 'datetime'),
        'zAddAssetAttr-Time Zone Name-21',
        'zAddAssetAttr-EXIF-String-22',
        ('zAsset-Modification Date-23', 'datetime'),
        ('zAsset-Last Shared Date-24', 'datetime'),
        'zAsset-Hidden-25',
        'zAsset-Avalanche_Pick_Type-BurstAsset-26',
        'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset-27',
        'zAsset-Trashed State-RecentlyDeleted-28',
        ('zAsset-Trashed Date-29', 'datetime'),
        'zAsset-Trashed by Participant= zShareParticipant_zPK-30',
        'zAddAssetAttr-zPK-31',
        'zAsset-UUID-32',
        'zAddAssetAttr-Master Fingerprint-33',
        'zAddAssetAttr.Adjusted Fingerprint-34',
        'SPLzSharePartic-Is Current User-35',
        'SPLzSharePartic-Role-36',
        'zAsstContrib-Participant= zSharePartic-zPK-37',
        'SPLzSharePartic-Email Address-38',
        'SPLzSharePartic-Phone Number-39',
        'SPLzSharePartic-Contributor Name',
        'SPLzShare-Title-SPL-40',
        'SPLzShare-Share URL-SPL-41',
        'SPLzShare-Scope ID-SPL-42',
        ('SPLzShare-Creation Date-SPL-43', 'datetime'),
        ('SPLzShare-Expiry Date-SPL-44', 'datetime'),
        'SPLzShare-Cloud Photo Count-SPL-45',
        'SPLzShare-Assets AddedByCamera SmartSharing-46',
        'SPLzShare-Cloud Video Count-SPL-47',
        'SPLzSharePartic-z55SHARE-48',
        'SPLzShare-Status-49',
        'SPLzShare-Scope Type-50')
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
        CASE zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE
            WHEN 0 THEN '0-Asset-Not-In-Active-SPL-0'
            WHEN 1 THEN '1-Asset-In-Active-SPL-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE || ''
        END AS 'zAsset-Active Library Scope Participation State',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAsset.ZSYNDICATIONSTATE
            WHEN 0 THEN '0-PhDaPs-NA_or_SyndPs-Received-SWY_Synd_Asset-0'
            WHEN 1 THEN '1-SyndPs-Sent-SWY_Synd_Asset-1'
            WHEN 2 THEN '2-SyndPs-Manually-Saved_SWY_Synd_Asset-2'
            WHEN 3 THEN '3-SyndPs-STILLTESTING_Sent-SWY-3'
            WHEN 8 THEN '8-SyndPs-Linked_Asset_was_Visible_On-Device_User_Deleted_Link-8'
            WHEN 9 THEN '9-SyndPs-STILLTESTING_Sent_SWY-9'
            WHEN 10 THEN '10-SyndPs-Manually-Saved_SWY_Synd_Asset_User_Deleted_From_LPL-10'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZSYNDICATIONSTATE || ''
        END AS 'zAsset-Syndication State',
        CASE zAsset.ZBUNDLESCOPE
            WHEN 0 THEN '0-iCldPhtos-ON-AssetNotInSharedAlbum_or_iCldPhtos-OFF-AssetOnLocalDevice-0'
            WHEN 1 THEN '1-SharediCldLink_CldMastMomentAsset-1'
            WHEN 2 THEN '2-iCldPhtos-ON-AssetInCloudSharedAlbum-2'
            WHEN 3 THEN '3-iCldPhtos-ON-AssetIsInSWYConversation-3'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZBUNDLESCOPE || ''
        END AS 'zAsset-Bundle Scope',
        CASE zAddAssetAttr.ZIMPORTEDBY
            WHEN 0 THEN '0-Cloud-Other-0'
            WHEN 1 THEN '1-Native-Back-Camera-1'
            WHEN 2 THEN '2-Native-Front-Camera-2'
            WHEN 3 THEN '3-Third-Party-App-3'
            WHEN 4 THEN '4-StillTesting-4'
            WHEN 5 THEN '5-PhotoBooth_PL-Asset-5'
            WHEN 6 THEN '6-Third-Party-App-6'
            WHEN 7 THEN '7-iCloud_Share_Link-CMMAsset-7'
            WHEN 8 THEN '8-System-Package-App-8'
            WHEN 9 THEN '9-Native-App-9'
            WHEN 10 THEN '10-StillTesting-10'
            WHEN 11 THEN '11-StillTesting-11'
            WHEN 12 THEN '12-SWY_Syndication_PL-12'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZIMPORTEDBY || ''
        END AS 'zAddAssetAttr-Imported by',
        zExtAttr.ZCAMERAMAKE AS 'zExtAttr-Camera Make',
        zExtAttr.ZCAMERAMODEL AS 'zExtAttr-Camera Model',
        zAddAssetAttr.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'zAddAssetAttr- Imported by Bundle Identifier',
        zAddAssetAttr.ZIMPORTEDBYDISPLAYNAME AS 'zAddAssetAttr- Imported By Display Name',
        CASE zAsset.ZVISIBILITYSTATE
            WHEN 0 THEN '0-Visible-PL-CameraRoll-0'
            WHEN 2 THEN '2-Not-Visible-PL-CameraRoll-2'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZVISIBILITYSTATE || ''
        END AS 'zAsset-Visibility State',
        CASE zAsset.ZISRECENTLYSAVED
            WHEN 0 THEN '0-Not_Recently_Saved-0'
            WHEN 1 THEN '1-Recently_Saved-1'	
            ELSE 'Unknown-New-Value!: ' || zAsset.ZISRECENTLYSAVED || ''
        END AS 'zAsset-Is_Recently_Saved',
        CASE zAsset.ZSAVEDASSETTYPE
            WHEN 0 THEN '0-Saved-via-other-source-0'
            WHEN 1 THEN '1-StillTesting-1'
            WHEN 2 THEN '2-StillTesting-2'
            WHEN 3 THEN '3-PhDaPs-Asset_or_SyndPs-Asset_NoAuto-Display-3'
            WHEN 4 THEN '4-Photo-Cloud-Sharing-Data-Asset-4'
            WHEN 5 THEN '5-PhotoBooth_Photo-Library-Asset-5'
            WHEN 6 THEN '6-Cloud-Photo-Library-Asset-6'
            WHEN 7 THEN '7-StillTesting-7'
            WHEN 8 THEN '8-iCloudLink_CloudMasterMomentAsset-8'
            WHEN 12 THEN '12-SyndPs-SWY-Asset_Auto-Display_In_CameraRoll-12'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZSAVEDASSETTYPE || ''
        END AS 'zAsset-Saved Asset Type',
        CASE zAddAssetAttr.ZSHARETYPE
            WHEN 0 THEN '0-Not_Shared-or-Shared_via_Phy_Device_StillTesting-0'
            WHEN 1 THEN '1-Shared_via_iCldPhotos_Web-or-Other_Device_StillTesting-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHARETYPE || ''
        END AS 'zAddAssetAttr-Share Type',
        DateTime(NULLIF(zAsset.ZSORTTOKEN, 0) + 978307200, 'UNIXEPOCH') AS 'zAsset-SortToken',
        DateTime(zAsset.ZADDEDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Added Date',        
        DateTime(zCldMast.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'zCldMast-Creation Date',
        zAddAssetAttr.ZTIMEZONENAME AS 'zAddAssetAttr-Time Zone Name',
        zAddAssetAttr.ZEXIFTIMESTAMPSTRING AS 'zAddAssetAttr-EXIF-String',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZLASTSHAREDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Last Shared Date',
        CASE zAsset.ZISDETECTEDSCREENSHOT
            WHEN 0 THEN '0-Not_Screenshot-0'
            WHEN 1 THEN '1-Screenshot-1'	
            ELSE 'Unknown-New-Value!: ' || zAsset.ZISDETECTEDSCREENSHOT || ''
        END AS 'zAsset-Is_Detected_Screenshot',
        CASE zAsset.ZHIDDEN
            WHEN 0 THEN '0-Asset Not Hidden-0'
            WHEN 1 THEN '1-Asset Hidden-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZHIDDEN || ''
        END AS 'zAsset-Hidden',
        CASE zAsset.ZADJUSTMENTSSTATE
            WHEN 0 THEN '0-No-Adjustments-0'
            WHEN 2 THEN '2-Adjusted-PhotosAppEdit-2'
            WHEN 3 THEN '3-Adjusted-Camera-lens-3'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZADJUSTMENTSSTATE || ''
        END AS 'zAsset-Adjustments_State',
        CASE zAsset.ZAVALANCHEKIND
            WHEN 0 THEN '0-No_Avalanche iOS18_Still_Testing-0'
            WHEN 1 THEN '1-Is_Avalanche iOS18_Still_Testing-1'	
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
        CASE zAsset.ZTRASHEDSTATE
            WHEN 0 THEN '0-Asset Not In Trash-Recently Deleted-0'
            WHEN 1 THEN '1-Asset In Trash-Recently Deleted-1'
            ELSE 'Unknown-New-Value!: ' || zAsset.ZTRASHEDSTATE || ''
        END AS 'zAsset-Trashed State-RecentlyDeleted',
        DateTime(zAsset.ZTRASHEDDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Trashed Date',
        zAsset.ZTRASHEDBYPARTICIPANT AS 'zAsset-Trashed by Participant= zShareParticipant_zPK',        
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash',
        CASE SPLzSharePartic.ZISCURRENTUSER
            WHEN 0 THEN '0-Participant-Not_This_User-0'
            WHEN 1 THEN '1-Participant-Is_This_User-1'
            ELSE 'Unknown-New-Value!: ' || SPLzSharePartic.ZISCURRENTUSER || ''
        END AS 'SPLzSharePartic-Is Current User',
        CASE SPLzSharePartic.ZROLE
            WHEN 1 THEN '1-Participant-is-Owner-Role-1'
            WHEN 2 THEN '2-Participant-is-Invitee-Role-2'
            ELSE 'Unknown-New-Value!: ' || SPLzSharePartic.ZROLE || ''
        END AS 'SPLzSharePartic-Role',
        zAssetContrib.ZPARTICIPANT AS 'zAsstContrib-Participant= zSharePartic-zPK',
        SPLzSharePartic.ZEMAILADDRESS AS 'SPLzSharePartic-Email Address',
        SPLzSharePartic.ZPHONENUMBER AS 'SPLzSharePartic-Phone Number',        
        SPLzShare.ZTITLE AS 'SPLzShare-Title-SPL',
        SPLzShare.ZSHAREURL AS 'SPLzShare-Share URL-SPL',
        SPLzShare.ZSCOPEIDENTIFIER AS 'SPLzShare-Scope ID-SPL',
        DateTime(SPLzShare.ZCREATIONDATE + 978307200, 'UNIXEPOCH') AS 'SPLzShare-Creation Date-SPL',
        DateTime(SPLzShare.ZEXPIRYDATE + 978307200, 'UNIXEPOCH') AS 'SPLzShare-Expiry Date-SPL',
        SPLzShare.ZCLOUDPHOTOCOUNT AS 'SPLzShare-Cloud Photo Count-SPL',
        SPLzShare.ZCOUNTOFASSETSADDEDBYCAMERASMARTSHARING AS 'SPLzShare-Assets AddedByCamera SmartSharing',
        SPLzShare.ZCLOUDVIDEOCOUNT AS 'SPLzShare-Cloud Video Count-SPL',        
        CASE zExtAttr.ZGENERATIVEAITYPE
            WHEN 0 THEN '0-Gen_AI_Type_Not_Detected-0'
            WHEN 1 THEN '1-GenPlayground_or_3rdPrty_GenAI-1'
            WHEN 2 THEN '2-CleanUp-SafetyFilter-2'
            ELSE 'Unknown-New-Value!: ' || zExtAttr.ZGENERATIVEAITYPE || ''
        END AS 'zExtAttr-Generative_AI_Type',
        zExtAttr.ZCREDIT AS 'zExtAttr-Credit',
        SPLzSharePartic.ZNAMECOMPONENTS AS 'SPLzSharePartic-Contributor Name'
        FROM ZASSET zAsset
          LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
          LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
          LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
          LEFT JOIN ZSHARE SPLzShare ON SPLzShare.Z_PK = zAsset.ZLIBRARYSCOPE
          LEFT JOIN ZASSETCONTRIBUTOR zAssetContrib ON zAssetContrib.Z3LIBRARYSCOPEASSETCONTRIBUTORS = zAsset.Z_PK
          LEFT JOIN ZSHAREPARTICIPANT SPLzSharePartic ON SPLzSharePartic.Z_PK = zAssetContrib.ZPARTICIPANT
        WHERE zAsset.ZACTIVELIBRARYSCOPEPARTICIPATIONSTATE = 1
        ORDER BY zAsset.ZDATECREATED     
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19], row[20], row[21], row[22], row[23], row[24], row[25], row[26], row[27],
            row[28], row[29], row[30], row[31], row[32], row[33], row[34], row[35], row[36],
            row[37], row[38], row[39], row[40], row[41], row[42], row[43],
            ' '.join(filter(None, _participant_names(row[54]))),
            row[44], row[45],
            row[46], row[47], row[48], row[49], row[50], row[51], row[52], row[53]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Active Library Scope Participation State-1',
        'zAsset-zPK-2',
        'zAsset-Directory-Path-3',
        'zAsset-Filename-4',
        'zAddAssetAttr- Original Filename-5',
        'zCldMast- Original Filename-6',
        'zAddAssetAttr- Syndication Identifier-SWY-7',
        'zAsset-Syndication State-8',
        'zAsset-Bundle Scope-9',
        'zAddAssetAttr-Imported by-10',
        'zExtAttr-Camera Make-11',
        'zExtAttr-Camera Model-12',
        'zAddAssetAttr- Imported by Bundle Identifier-13',
        'zAddAssetAttr- Imported By Display Name-14',
        'zAsset-Visibility State-15',
        'zAsset-Is_Recently_Saved-16',
        'zAsset-Saved Asset Type-17',
        'zAddAssetAttr-Share Type-18',
        ('zAsset-SortToken-19', 'datetime'),
        ('zAsset-Added Date-20', 'datetime'),
        ('zCldMast-Creation Date-21', 'datetime'),
        'zAddAssetAttr-Time Zone Name-22',
        'zAddAssetAttr-EXIF-String-23',
        ('zAsset-Modification Date-24', 'datetime'),
        ('zAsset-Last Shared Date-25', 'datetime'),
        'zAsset-Is_Detected_Screenshot-26',
        'zAsset-Hidden-27',
        'zAsset-Adjustments_State-28',
        'zAsset-Avalanche_Kind-29',
        'zAsset-Avalanche_Pick_Type-BurstAsset-30',
        'zAddAssetAttr-Cloud_Avalanche_Pick_Type-BurstAsset-31',
        'zAsset-Trashed State-RecentlyDeleted-32',
        ('zAsset-Trashed Date-33', 'datetime'),
        'zAsset-Trashed by Participant= zShareParticipant_zPK-34',
        'zAddAssetAttr-zPK-35',
        'zAsset-UUID-36',
        'zAddAssetAttr-Original Stable Hash-37',
        'zAddAssetAttr.Adjusted Stable Hash-38',
        'SPLzSharePartic-Is Current User-39',
        'SPLzSharePartic-Role-40',
        'zAsstContrib-Participant= zSharePartic-zPK-41',
        'SPLzSharePartic-Email Address-42',
        'SPLzSharePartic-Phone Number-43',
        'SPLzSharePartic-Contributor Name',
        'SPLzShare-Title-SPL-44',
        'SPLzShare-Share URL-SPL-45',
        'SPLzShare-Scope ID-SPL-46',
        ('SPLzShare-Creation Date-SPL-47', 'datetime'),
        ('SPLzShare-Expiry Date-SPL-48', 'datetime'),
        'SPLzShare-Cloud Photo Count-SPL-49',
        'SPLzShare-Assets AddedByCamera SmartSharing-50',
        'SPLzShare-Cloud Video Count-SPL-51',
        'zExtAttr-Generative_AI_Type-52',
        'zExtAttr-Credit-53')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path
