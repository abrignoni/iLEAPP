__artifacts_v2__ = {
'Ph005_1AssetshavevalidlocationsPhDaPsql': {
'name': 'Ph005.1-Assets have valid locations-PhDaPsql',
'description': 'Parses basic asset row data from PhotoData-Photos.sqlite for assets whose ZASSET latitude or'
' ZEXTENDEDATTRIBUTES latitude holds a value other than -180.0 (iOS 11 to 13: ZGENERICASSET'
' latitude only), on iOS 11 through 27. The results contain one row per asset (ZASSET table, or'
" ZGENERICASSET on iOS 11 to 13). Each row's shifted and reverse location plists are exported to"
' the report folder and shown decoded.'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Codex, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '6.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains PhotoData-Photos.sqlite',
'category': 'Photos.sqlite',
'notes': 'On abe_ios16 and dexter_ios18 the only assets left out were those storing -180.0 (79 of 1,918'
' and 108 of 1,167). Neither library held a latitude of 0 or a negative latitude other than'
' -180.0.'
' The filter was latitude greater than 0 until 2026-10-04 and left out southern hemisphere'
' coordinates. It now leaves out only the stored value -180.0. Measured on the Photos.sqlite'
' libraries of 20 registered iOS zip extractions (iOS 12.4 to 26.5.2): every asset latitude was'
' either -180.0 or above 0, every ZEXTENDEDATTRIBUTES latitude was empty or above 0, and both'
' filters returned the same rows on each. No tested library held a latitude of 0 or a negative'
' latitude other than -180.0, so the listing of a southern hemisphere asset was shown on a'
' constructed copy only. A source for what -180.0 marks was not found. An asset with no'
' stored latitude is not listed.'
' The exported plist files are named from the asset file name and the asset row key (Z_PK), and'
' each is written fresh, so two assets with the same file name export to separate files. No'
" tested library was checked for assets sharing a file name. Value labels in this report are the module author's working"
' interpretations from testing. The module cites no source for them. Each label carries the stored'
' value, except the has_Plist and Empty-NULL labels, which only show whether the field holds a'
" value. Labels marked StillTesting are unconfirmed. zCldMast-Import Session ID reports"
" ZCLOUDMASTER.ZIMPORTSESSIONID. zAsset-UUID reports the asset table's ZUUID. These stored"
' values do not establish an AirDrop provenance link or equality with another database.' ' iOS 27.2 is read with the same query as iOS 26. No image in sample_data is iOS 27.',
'paths': ('*/PhotoData/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "map-pin",
'sample_data': {
'ctf2020_ios12': 'iOS 12.4 | 250 rows',
'dexter_ios18': 'iOS 18.3.2 | 1059 rows',
'felix_ios17': 'iOS 17.6.1 | 27 rows',
'fsfull002_ios17': 'iOS 17.1 | 15 rows',
'hc_ios18_7': 'iOS 18.7.8 | 18 rows',
'iphone11_ios17': 'iOS 17.3 | 175 rows',
'iphone12_ios18': 'iOS 18.7 | 2 rows',
'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
'otto_ios17': 'iOS 17.5.1 | 475 rows',
'abe_ios16': 'iOS 16.5 | 1839 rows',
'felix23_ios16': 'iOS 16.5 | 22 rows',
'hickman_ios13': 'iOS 13.3.1 | 4 rows',
'hickman_ios14': 'iOS 14.3 | 5 rows',
'jess_ios15': 'iOS 15.0.2 | 0 rows',
'magnet_ios16': 'iOS 16.1.1 | 77 rows',
}
},
'Ph005_2AssetshavevalidlocationsSyndPL': {
'name': 'Ph005.2-Assets have valid locations-SyndPL',
'description': 'Parses basic asset row data from Syndication.photoslibrary-database-Photos.sqlite for assets'
' whose ZASSET latitude or ZEXTENDEDATTRIBUTES latitude holds a value other than -180.0 (iOS 11'
' to 13: ZGENERICASSET latitude only), on iOS 11 through 27. The results for this'
' script will contain one row per ZASSET table Z_PK value.'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Codex, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '6.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains Syndication Photo Library Photos.sqlite',
'category': 'Photos.sqlite',
'notes': 'On abe_ios16 and dexter_ios18 the only Syndication assets left out were those storing -180.0 (30'
' of 39 and 21 of 34). Neither library held a latitude of 0 or a negative latitude other than'
" -180.0."
' The filter was latitude greater than 0 until 2026-10-04 and left out southern hemisphere'
' coordinates. It now leaves out only the stored value -180.0. Measured on the Photos.sqlite'
' libraries of 20 registered iOS zip extractions (iOS 12.4 to 26.5.2): every asset latitude was'
' either -180.0 or above 0, every ZEXTENDEDATTRIBUTES latitude was empty or above 0, and both'
' filters returned the same rows on each. No tested library held a latitude of 0 or a negative'
' latitude other than -180.0, so the listing of a southern hemisphere asset was shown on a'
' constructed copy only. A source for what -180.0 marks was not found. An asset with no'
' stored latitude is not listed.'
" Each row's shifted and reverse location plists are exported to the report folder and"
' shown decoded. The exported plist files are named from the asset file name and the asset row key'
' (Z_PK), and each is written fresh, so two assets with the same file name export to separate files.'
" No tested library was checked for assets sharing a file name. Value labels in this report are the module author's working"
' interpretations from testing. The module cites no source for them. Each label carries the stored'
' value, except the has_Plist and Empty-NULL labels, which only show whether the field holds a'
" value. Labels marked StillTesting are unconfirmed. zCldMast-Import Session ID reports"
" ZCLOUDMASTER.ZIMPORTSESSIONID. zAsset-UUID reports the asset table's ZUUID. These stored"
' values do not establish an AirDrop provenance link or equality with another database.' ' iOS 27.2 is read with the same query as iOS 26. No iOS 27 data was available that produces rows here, so the iOS 27 output has not been seen.',
'paths': ('*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "map-pin",
'sample_data': {
'dexter_ios18': 'iOS 18.3.2 | 13 rows',
'felix_ios17': 'iOS 17.6.1 | 6 rows',
'fsfull002_ios17': 'iOS 17.1 | 6 rows',
'hc_ios18_7': 'iOS 18.7.8 | 0 rows',
'iphone11_ios17': 'iOS 17.3 | 2 rows',
'iphone12_ios18': 'iOS 18.7 | 0 rows',
'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
'otto_ios17': 'iOS 17.5.1 | 7 rows',
'abe_ios16': 'iOS 16.5 | 9 rows',
'felix23_ios16': 'iOS 16.5 | 6 rows',
'jess_ios15': 'iOS 15.0.2 | 0 rows',
'magnet_ios16': 'iOS 16.1.1 | 0 rows',
}
},
'Ph005_3AssetshavevalidlocationsGenPlayPsql': {
'name': 'Ph005.3-Assets have valid locations-GenPlayPsql',
'description': 'Parses basic asset row data from GenPlay-Photos.sqlite for assets whose ZASSET latitude or'
' ZEXTENDEDATTRIBUTES latitude holds a value other than -180.0, on iOS 18 through 27. The'
' results for this script will contain one row per ZASSET table Z_PK value.'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Codex, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '2.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains Library GenPlay Photos.sqlite',
'category': 'Photos.sqlite',
'notes': 'On dexter_ios18 all 27 assets of this library stored latitude -180.0, so the artifact returned 0'
" rows."
' The filter was latitude greater than 0 until 2026-10-04 and left out southern hemisphere'
' coordinates. It now leaves out only the stored value -180.0. Measured on the Photos.sqlite'
' libraries of 20 registered iOS zip extractions (iOS 12.4 to 26.5.2): every asset latitude was'
' either -180.0 or above 0, every ZEXTENDEDATTRIBUTES latitude was empty or above 0, and both'
' filters returned the same rows on each. No tested library held a latitude of 0 or a negative'
' latitude other than -180.0, so the listing of a southern hemisphere asset was shown on a'
' constructed copy only. A source for what -180.0 marks was not found. An asset with no'
' stored latitude is not listed.'
" Each row's shifted and reverse location plists are exported to the report folder and shown"
' decoded. The exported plist files are named from the asset file name and the asset row key (Z_PK),'
' and each is written fresh, so two assets with the same file name export to separate files. No'
" tested library was checked for assets sharing a file name. Value labels in this report are the module author's working"
' interpretations from testing. The module cites no source for them. Each label carries the stored'
' value, except the has_Plist and Empty-NULL labels, which only show whether the field holds a'
" value. Labels marked StillTesting are unconfirmed. zCldMast-Import Session ID reports"
" ZCLOUDMASTER.ZIMPORTSESSIONID. zAsset-UUID reports the asset table's ZUUID. These stored"
' values do not establish an AirDrop provenance link or equality with another database.' ' iOS 27.2 is read with the same query as iOS 26. No iOS 27 sample of this library was available, so the iOS 27 path has not been run.',
'paths': ('*/mobile/Library/Photos/Libraries/Application/com.apple.GenerativePlayground/00000000-0000-0000-0000-000000000001.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "map-pin",
'sample_data': {
'dexter_ios18': 'iOS 18.3.2 | 0 rows',
}
}
}

import os
import plistlib
import nska_deserialize as nd
from packaging import version
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, null_absent_columns, logfunc, iOS, sanitize_file_name

def _export_name(filename, asset_pk):
    """Name an exported plist after the asset file name and the asset row key.

    The row key keeps two assets that share a file name, or an asset with no stored
    file name, from writing to one file. A separator or a character Windows does not
    take in a file name is replaced.
    """
    return sanitize_file_name(f"{'' if filename is None else filename}-zPK{asset_pk}")


@artifact_processor
def Ph005_1AssetshavevalidlocationsPhDaPsql(context):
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
        logfunc(f"Ph005.1 reads iOS 11 to 27. This extraction is iOS {iosversion}, so PhotoData-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("11")) & (version.parse(iosversion) < version.parse("13")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZGENERICASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE zAsset.ZLATITUDE != -180.0
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_geoplaceresult = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_geoplaceresult = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[10] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[4], row[14]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[10])

                with open(pathto, "rb") as fp:
                    plist = plistlib.load(fp)
                    for key, val in plist.items():
                        if key == "geoPlaceResult":
                            aaashiftedlocation_geoplaceresult = val

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[13] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[4], row[14]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[13])

                with open(pathto, "rb") as fp:
                    plist = plistlib.load(fp)
                    for key, val in plist.items():
                        if key == "geoPlaceResult":
                            aaareverselocation_geoplaceresult = val

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            aaashiftedlocation_geoplaceresult,
            row[11], row[12],
            aaareverselocation_geoplaceresult,
            row[14], row[15], row[16], row[17]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zAsset-Longitude-2',
        'zAsset-Directory-Path-3',
        'zAsset-Filename-4',
        'zAddAssetAttr- Original Filename-5',
        'zCldMast- Original Filename-6',
        'zCldMast-Import Session ID-7',
        'zAddAssetAttr-Shifted Location Valid-8',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-9',
        'zAddAssetAttr-Shifted Location Data-geoPlaceResult-10',
        'zAddAssetAttr-Reverse Location Is Valid-11',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-12',
        'zAddAssetAttr-Reverse Location Data-geoPlaceResult-13',
        'zAsset-zPK-14',
        'zAddAssetAttr-zPK-15',
        'zAsset-UUID-16',
        'zAddAssetAttr-Master Fingerprint-17')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("13")) & (version.parse(iosversion) < version.parse("14")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZGENERICASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE zAsset.ZLATITUDE != -180.0
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[10] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[4], row[20]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[10])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[4]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[4]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[13] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[4], row[20]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[13])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[4]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[4]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            aaashiftedlocation_postal_address,
            row[11], row[12],
            aaareverselocation_postal_address,
            row[14], row[15], row[16], row[17], row[18],
            row[19], row[20], row[21], row[22], row[23]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zAsset-Longitude-2',
        'zAsset-Directory-Path-3',
        'zAsset-Filename-4',
        'zAddAssetAttr- Original Filename-5',
        'zCldMast- Original Filename-6',
        'zCldMast-Import Session ID-7',
        'zAddAssetAttr-Shifted Location Valid-8',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-9',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-10',
        'zAddAssetAttr-Reverse Location Is Valid-11',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-12',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-13',
        'AAAzCldMastMedData-zOPT-14',
        'zAddAssetAttr-Media Metadata Type-15',
        'AAAzCldMastMedData-Data-16',
        'CldMasterzCldMastMedData-zOPT-17',
        'zCldMast-Media Metadata Type-18',
        'CMzCldMastMedData-Data-19',
        'zAsset-zPK-20',
        'zAddAssetAttr-zPK-21',
        'zAsset-UUID-22',
        'zAddAssetAttr-Master Fingerprint-23')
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
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        zExtAttr.ZLATITUDE AS 'zExtAttr-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zExtAttr.ZLONGITUDE AS 'zExtAttr-Longitude',
        CASE zAddAssetAttr.ZGPSHORIZONTALACCURACY
            WHEN -1.0 THEN '-1.0'
            ELSE zAddAssetAttr.ZGPSHORIZONTALACCURACY
        END AS 'zAddAssetAttr-GPS Horizontal Accuracy',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE (zAsset.ZLATITUDE != -180.0) OR
          (zExtAttr.ZLATITUDE != -180.0)
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[13] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[7], row[23]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[13])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[16] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[7], row[23]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[16])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12],
            aaashiftedlocation_postal_address,
            row[14], row[15],
            aaareverselocation_postal_address,
            row[17], row[18],
            row[19], row[20], row[21], row[22], row[23], row[24], row[25], row[26]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zExtAttr-Latitude-2',
        'zAsset-Longitude-3',
        'zExtAttr-Longitude-4',
        'zAddAssetAttr-GPS Horizontal Accuracy-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAddAssetAttr-Shifted Location Valid-11',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-12',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-13',
        'zAddAssetAttr-Reverse Location Is Valid-14',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-15',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-16',
        'AAAzCldMastMedData-zOPT-17',
        'zAddAssetAttr-Media Metadata Type-18',
        'AAAzCldMastMedData-Data-19',
        'CldMasterzCldMastMedData-zOPT-20',
        'zCldMast-Media Metadata Type-21',
        'CMzCldMastMedData-Data-22',
        'zAsset-zPK-23',
        'zAddAssetAttr-zPK-24',
        'zAsset-UUID-25',
        'zAddAssetAttr-Master Fingerprint-26')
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
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        zExtAttr.ZLATITUDE AS 'zExtAttr-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zExtAttr.ZLONGITUDE AS 'zExtAttr-Longitude',
        CASE zAddAssetAttr.ZGPSHORIZONTALACCURACY
            WHEN -1.0 THEN '-1.0'
            ELSE zAddAssetAttr.ZGPSHORIZONTALACCURACY
        END AS 'zAddAssetAttr-GPS Horizontal Accuracy',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE (zAsset.ZLATITUDE != -180.0) OR
          (zExtAttr.ZLATITUDE != -180.0)
        ORDER BY zAsset.ZDATECREATED, zAsset.rowid, zAddAssetAttr.rowid, zExtAttr.rowid, zCldMast.rowid, AAAzCldMastMedData.rowid, CMzCldMastMedData.rowid
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[14] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[14])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[17] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[17])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13],
            aaashiftedlocation_postal_address,
            row[15], row[16],
            aaareverselocation_postal_address,
            row[18], row[19], row[20], row[21], row[22], row[23], row[24], row[25],
            row[26], row[27]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zExtAttr-Latitude-2',
        'zAsset-Longitude-3',
        'zExtAttr-Longitude-4',
        'zAddAssetAttr-GPS Horizontal Accuracy-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAddAssetAttr- Syndication Identifier-SWY-11',
        'zAddAssetAttr-Shifted Location Valid-12',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-13',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-14',
        'zAddAssetAttr-Reverse Location Is Valid-15',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-16',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-17',
        'AAAzCldMastMedData-zOPT-18',
        'zAddAssetAttr-Media Metadata Type-19',
        'AAAzCldMastMedData-Data-20',
        'CldMasterzCldMastMedData-zOPT-21',
        'zCldMast-Media Metadata Type-22',
        'CMzCldMastMedData-Data-23',
        'zAsset-zPK-24',
        'zAddAssetAttr-zPK-25',
        'zAsset-UUID-26',
        'zAddAssetAttr-Master Fingerprint-27')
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
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        zExtAttr.ZLATITUDE AS 'zExtAttr-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zExtAttr.ZLONGITUDE AS 'zExtAttr-Longitude',
        CASE zAddAssetAttr.ZGPSHORIZONTALACCURACY
            WHEN -1.0 THEN '-1.0'
            ELSE zAddAssetAttr.ZGPSHORIZONTALACCURACY
        END AS 'zAddAssetAttr-GPS Horizontal Accuracy',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE (zAsset.ZLATITUDE != -180.0) OR
          (zExtAttr.ZLATITUDE != -180.0)
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[14] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[14])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[17] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[17])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13],
            aaashiftedlocation_postal_address,
            row[15], row[16],
            aaareverselocation_postal_address,
            row[18], row[19], row[20], row[21], row[22], row[23], row[24], row[25],
            row[26], row[27], row[28]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zExtAttr-Latitude-2',
        'zAsset-Longitude-3',
        'zExtAttr-Longitude-4',
        'zAddAssetAttr-GPS Horizontal Accuracy-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAddAssetAttr- Syndication Identifier-SWY-11',
        'zAddAssetAttr-Shifted Location Valid-12',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-13',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-14',
        'zAddAssetAttr-Reverse Location Is Valid-15',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-16',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-17',
        'AAAzCldMastMedData-zOPT-18',
        'zAddAssetAttr-Media Metadata Type-19',
        'AAAzCldMastMedData-Data-20',
        'CldMasterzCldMastMedData-zOPT-21',
        'zCldMast-Media Metadata Type-22',
        'CMzCldMastMedData-Data-23',
        'zAsset-zPK-24',
        'zAddAssetAttr-zPK-25',
        'zAsset-UUID-26',
        'zAddAssetAttr-Original Stable Hash-27',
        'zAddAssetAttr.Adjusted Stable Hash-28')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

@artifact_processor
def Ph005_2AssetshavevalidlocationsSyndPL(context):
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
        logfunc(f"Ph005.2 reads iOS 11 to 27. This extraction is iOS {iosversion}, so Syndication.photoslibrary was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("11")) & (version.parse(iosversion) < version.parse("13")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZGENERICASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE zAsset.ZLATITUDE != -180.0
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_geoplaceresult = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_geoplaceresult = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[10] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[4], row[14]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[10])

                with open(pathto, "rb") as fp:
                    plist = plistlib.load(fp)
                    for key, val in plist.items():
                        if key == "geoPlaceResult":
                            aaashiftedlocation_geoplaceresult = val

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[13] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[4], row[14]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[13])

                with open(pathto, "rb") as fp:
                    plist = plistlib.load(fp)
                    for key, val in plist.items():
                        if key == "geoPlaceResult":
                            aaareverselocation_geoplaceresult = val

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            aaashiftedlocation_geoplaceresult,
            row[11], row[12],
            aaareverselocation_geoplaceresult,
            row[14], row[15], row[16], row[17]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zAsset-Longitude-2',
        'zAsset-Directory-Path-3',
        'zAsset-Filename-4',
        'zAddAssetAttr- Original Filename-5',
        'zCldMast- Original Filename-6',
        'zCldMast-Import Session ID-7',
        'zAddAssetAttr-Shifted Location Valid-8',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-9',
        'zAddAssetAttr-Shifted Location Data-geoPlaceResult-10',
        'zAddAssetAttr-Reverse Location Is Valid-11',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-12',
        'zAddAssetAttr-Reverse Location Data-geoPlaceResult-13',
        'zAsset-zPK-14',
        'zAddAssetAttr-zPK-15',
        'zAsset-UUID-16',
        'zAddAssetAttr-Master Fingerprint-17')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("13")) & (version.parse(iosversion) < version.parse("14")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZGENERICASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE zAsset.ZLATITUDE != -180.0
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[10] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[4], row[20]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[10])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[4]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[4]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[13] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[4], row[20]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[13])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[4]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[4]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            aaashiftedlocation_postal_address,
            row[11], row[12],
            aaareverselocation_postal_address,
            row[14], row[15], row[16], row[17], row[18],
            row[19], row[20], row[21], row[22], row[23]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zAsset-Longitude-2',
        'zAsset-Directory-Path-3',
        'zAsset-Filename-4',
        'zAddAssetAttr- Original Filename-5',
        'zCldMast- Original Filename-6',
        'zCldMast-Import Session ID-7',
        'zAddAssetAttr-Shifted Location Valid-8',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-9',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-10',
        'zAddAssetAttr-Reverse Location Is Valid-11',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-12',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-13',
        'AAAzCldMastMedData-zOPT-14',
        'zAddAssetAttr-Media Metadata Type-15',
        'AAAzCldMastMedData-Data-16',
        'CldMasterzCldMastMedData-zOPT-17',
        'zCldMast-Media Metadata Type-18',
        'CMzCldMastMedData-Data-19',
        'zAsset-zPK-20',
        'zAddAssetAttr-zPK-21',
        'zAsset-UUID-22',
        'zAddAssetAttr-Master Fingerprint-23')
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
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        zExtAttr.ZLATITUDE AS 'zExtAttr-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zExtAttr.ZLONGITUDE AS 'zExtAttr-Longitude',
        CASE zAddAssetAttr.ZGPSHORIZONTALACCURACY
            WHEN -1.0 THEN '-1.0'
            ELSE zAddAssetAttr.ZGPSHORIZONTALACCURACY
        END AS 'zAddAssetAttr-GPS Horizontal Accuracy',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE (zAsset.ZLATITUDE != -180.0) OR
          (zExtAttr.ZLATITUDE != -180.0)
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[13] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[7], row[23]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[13])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[16] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[7], row[23]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[16])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12],
            aaashiftedlocation_postal_address,
            row[14], row[15],
            aaareverselocation_postal_address,
            row[17], row[18],
            row[19], row[20], row[21], row[22], row[23], row[24], row[25], row[26]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zExtAttr-Latitude-2',
        'zAsset-Longitude-3',
        'zExtAttr-Longitude-4',
        'zAddAssetAttr-GPS Horizontal Accuracy-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAddAssetAttr-Shifted Location Valid-11',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-12',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-13',
        'zAddAssetAttr-Reverse Location Is Valid-14',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-15',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-16',
        'AAAzCldMastMedData-zOPT-17',
        'zAddAssetAttr-Media Metadata Type-18',
        'AAAzCldMastMedData-Data-19',
        'CldMasterzCldMastMedData-zOPT-20',
        'zCldMast-Media Metadata Type-21',
        'CMzCldMastMedData-Data-22',
        'zAsset-zPK-23',
        'zAddAssetAttr-zPK-24',
        'zAsset-UUID-25',
        'zAddAssetAttr-Master Fingerprint-26')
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
        DateTime(zAsset.ZDATECREATED + 978307200, 'UNIXEPOCH') AS 'zAsset-Date Created',
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        zExtAttr.ZLATITUDE AS 'zExtAttr-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zExtAttr.ZLONGITUDE AS 'zExtAttr-Longitude',
        CASE zAddAssetAttr.ZGPSHORIZONTALACCURACY
            WHEN -1.0 THEN '-1.0'
            ELSE zAddAssetAttr.ZGPSHORIZONTALACCURACY
        END AS 'zAddAssetAttr-GPS Horizontal Accuracy',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE (zAsset.ZLATITUDE != -180.0) OR
          (zExtAttr.ZLATITUDE != -180.0)
        ORDER BY zAsset.ZDATECREATED, zAsset.rowid, zAddAssetAttr.rowid, zExtAttr.rowid, zCldMast.rowid, AAAzCldMastMedData.rowid, CMzCldMastMedData.rowid
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[14] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[14])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[17] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[17])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13],
            aaashiftedlocation_postal_address,
            row[15], row[16],
            aaareverselocation_postal_address,
            row[18], row[19], row[20], row[21], row[22], row[23], row[24], row[25],
            row[26], row[27]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zExtAttr-Latitude-2',
        'zAsset-Longitude-3',
        'zExtAttr-Longitude-4',
        'zAddAssetAttr-GPS Horizontal Accuracy-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAddAssetAttr- Syndication Identifier-SWY-11',
        'zAddAssetAttr-Shifted Location Valid-12',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-13',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-14',
        'zAddAssetAttr-Reverse Location Is Valid-15',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-16',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-17',
        'AAAzCldMastMedData-zOPT-18',
        'zAddAssetAttr-Media Metadata Type-19',
        'AAAzCldMastMedData-Data-20',
        'CldMasterzCldMastMedData-zOPT-21',
        'zCldMast-Media Metadata Type-22',
        'CMzCldMastMedData-Data-23',
        'zAsset-zPK-24',
        'zAddAssetAttr-zPK-25',
        'zAsset-UUID-26',
        'zAddAssetAttr-Master Fingerprint-27')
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
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        zExtAttr.ZLATITUDE AS 'zExtAttr-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zExtAttr.ZLONGITUDE AS 'zExtAttr-Longitude',
        CASE zAddAssetAttr.ZGPSHORIZONTALACCURACY
            WHEN -1.0 THEN '-1.0'
            ELSE zAddAssetAttr.ZGPSHORIZONTALACCURACY
        END AS 'zAddAssetAttr-GPS Horizontal Accuracy',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE (zAsset.ZLATITUDE != -180.0) OR
          (zExtAttr.ZLATITUDE != -180.0)
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[14] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[14])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[17] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[17])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13],
            aaashiftedlocation_postal_address,
            row[15], row[16],
            aaareverselocation_postal_address,
            row[18], row[19], row[20], row[21], row[22], row[23], row[24], row[25],
            row[26], row[27], row[28]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zExtAttr-Latitude-2',
        'zAsset-Longitude-3',
        'zExtAttr-Longitude-4',
        'zAddAssetAttr-GPS Horizontal Accuracy-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAddAssetAttr- Syndication Identifier-SWY-11',
        'zAddAssetAttr-Shifted Location Valid-12',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-13',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-14',
        'zAddAssetAttr-Reverse Location Is Valid-15',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-16',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-17',
        'AAAzCldMastMedData-zOPT-18',
        'zAddAssetAttr-Media Metadata Type-19',
        'AAAzCldMastMedData-Data-20',
        'CldMasterzCldMastMedData-zOPT-21',
        'zCldMast-Media Metadata Type-22',
        'CMzCldMastMedData-Data-23',
        'zAsset-zPK-24',
        'zAddAssetAttr-zPK-25',
        'zAsset-UUID-26',
        'zAddAssetAttr-Original Stable Hash-27',
        'zAddAssetAttr.Adjusted Stable Hash-28')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

@artifact_processor
def Ph005_3AssetshavevalidlocationsGenPlayPsql(context):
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
        logfunc(f"Ph005.3 reads iOS 18 to 27. This extraction is iOS {iosversion}, so GenPlay-Photos.sqlite was not queried by this artifact.")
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
        CASE zAsset.ZLATITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLATITUDE
        END AS 'zAsset-Latitude',
        zExtAttr.ZLATITUDE AS 'zExtAttr-Latitude',
        CASE zAsset.ZLONGITUDE
            WHEN -180.0 THEN '-180.0'
            ELSE zAsset.ZLONGITUDE
        END AS 'zAsset-Longitude',
        zExtAttr.ZLONGITUDE AS 'zExtAttr-Longitude',
        CASE zAddAssetAttr.ZGPSHORIZONTALACCURACY
            WHEN -1.0 THEN '-1.0'
            ELSE zAddAssetAttr.ZGPSHORIZONTALACCURACY
        END AS 'zAddAssetAttr-GPS Horizontal Accuracy',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        CASE zAddAssetAttr.ZSHIFTEDLOCATIONISVALID
            WHEN 0 THEN '0-Shifted Location Not Valid-0'
            WHEN 1 THEN '1-Shifted Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZSHIFTEDLOCATIONISVALID || ''
        END AS 'zAddAssetAttr-Shifted Location Valid',
        CASE
            WHEN zAddAssetAttr.ZSHIFTEDLOCATIONDATA > 0 THEN 'zAddAssetAttr-Shifted_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Shifted_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Shifted Location Data-HasDataIndicator',
        zAddAssetAttr.ZSHIFTEDLOCATIONDATA AS 'zAddAssetAttr-Shifted Location Data',
        CASE zAddAssetAttr.ZREVERSELOCATIONDATAISVALID
            WHEN 0 THEN '0-Reverse Location Not Valid-0'
            WHEN 1 THEN '1-Reverse Location Valid-1'
            ELSE 'Unknown-New-Value!: ' || zAddAssetAttr.ZREVERSELOCATIONDATAISVALID || ''
        END AS 'zAddAssetAttr-Reverse Location Is Valid',
        CASE
            WHEN zAddAssetAttr.ZREVERSELOCATIONDATA > 0 THEN 'zAddAssetAttr-Reverse_Location_Data_has_Plist'
            ELSE 'zAddAssetAttr-Reverse_Location_Data_Empty-NULL'
        END AS 'zAddAssetAttr-Reverse Location Data-HasDataIndicator',
        zAddAssetAttr.ZREVERSELOCATIONDATA AS 'zAddAssetAttr-Reverse Location Data',
        CASE AAAzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Cloud-1'
            WHEN 2 THEN '2-StillTesting-This Device-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || AAAzCldMastMedData.Z_OPT || ''
        END AS 'AAAzCldMastMedData-zOPT',
        zAddAssetAttr.ZMEDIAMETADATATYPE AS 'zAddAssetAttr-Media Metadata Type',
        CASE
            WHEN AAAzCldMastMedData.ZDATA > 0 THEN 'AAAzCldMastMedData-Data_has_Plist'
            ELSE 'AAAzCldMastMedData-Data_Empty-NULL'
        END AS 'AAAzCldMastMedData-Data',
        CASE CMzCldMastMedData.Z_OPT
            WHEN 1 THEN '1-StillTesting-Has_CldMastAsset-1'
            WHEN 2 THEN '2-StillTesting-Local_Asset-2'
            WHEN 3 THEN '3-StillTesting-Muted-3'
            WHEN 4 THEN '4-StillTesting-Unknown-4'
            WHEN 5 THEN '5-StillTesting-Unknown-5'
            ELSE 'Unknown-New-Value!: ' || CMzCldMastMedData.Z_OPT || ''
        END AS 'CldMasterzCldMastMedData-zOPT',
        zCldMast.ZMEDIAMETADATATYPE AS 'zCldMast-Media Metadata Type',		
        CASE
            WHEN CMzCldMastMedData.ZDATA > 0 THEN 'CMzCldMastMedData-Data_has_Plist'
            ELSE 'CMzCldMastMedData-Data_Empty-NULL'
        END AS 'CMzCldMastMedData-Data',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZEXTENDEDATTRIBUTES zExtAttr ON zExtAttr.Z_PK = zAsset.ZEXTENDEDATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA AAAzCldMastMedData ON
             AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA
            LEFT JOIN ZCLOUDMASTERMEDIAMETADATA CMzCldMastMedData ON
             CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA
        WHERE (zAsset.ZLATITUDE != -180.0) OR
          (zExtAttr.ZLATITUDE != -180.0)
        ORDER BY zAsset.ZDATECREATED
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            aaashiftedlocation_postal_address = ''
            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            aaareverselocation_postal_address = ''

            # zAddAssetAttr.ZSHIFTEDLOCATIONDATA-PLIST
            if row[14] is not None:
                pathto = os.path.join(report_folder, 'AAA_ShiftedLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[14])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaashiftedlocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            # zAddAssetAttr.ZREVERSELOCATIONDATA-PLIST
            if row[17] is not None:
                pathto = os.path.join(report_folder, 'AAA_ReverseLocationData' + _export_name(row[7], row[24]) + '.plist')
                with open(pathto, 'wb') as wf:
                    wf.write(row[17])

                with open(pathto, 'rb') as f:
                    try:
                        deserialized_plist = nd.deserialize_plist(f)
                        aaareverselocation_postal_address = deserialized_plist

                    except (KeyError, ValueError, TypeError) as ex:
                        if str(ex).find("does not contain an '$archiver' key") >= 0:
                            logfunc('plist was Not an NSKeyedArchive ' + str(row[7]))
                        else:
                            logfunc('Error reading exported plist from zAsset-Filename ' + str(row[7]))

            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13],
            aaashiftedlocation_postal_address,
            row[15], row[16],
            aaareverselocation_postal_address,
            row[18], row[19], row[20], row[21], row[22], row[23], row[24], row[25],
            row[26], row[27], row[28]))

        data_headers = (('zAsset-Date Created-0', 'datetime'),
        'zAsset-Latitude-1',
        'zExtAttr-Latitude-2',
        'zAsset-Longitude-3',
        'zExtAttr-Longitude-4',
        'zAddAssetAttr-GPS Horizontal Accuracy-5',
        'zAsset-Directory-Path-6',
        'zAsset-Filename-7',
        'zAddAssetAttr- Original Filename-8',
        'zCldMast- Original Filename-9',
        'zCldMast-Import Session ID-10',
        'zAddAssetAttr- Syndication Identifier-SWY-11',
        'zAddAssetAttr-Shifted Location Valid-12',
        'zAddAssetAttr-Shifted Location Data-HasDataIndicator-13',
        'zAddAssetAttr-Shifted Location Data-bplist_postal_address-14',
        'zAddAssetAttr-Reverse Location Is Valid-15',
        'zAddAssetAttr-Reverse Location Data-HasDataIndicator-16',
        'zAddAssetAttr-Reverse Location Data-bplist_postal_address-17',
        'AAAzCldMastMedData-zOPT-18',
        'zAddAssetAttr-Media Metadata Type-19',
        'AAAzCldMastMedData-Data-20',
        'CldMasterzCldMastMedData-zOPT-21',
        'zCldMast-Media Metadata Type-22',
        'CMzCldMastMedData-Data-23',
        'zAsset-zPK-24',
        'zAddAssetAttr-zPK-25',
        'zAsset-UUID-26',
        'zAddAssetAttr-Original Stable Hash-27',
        'zAddAssetAttr.Adjusted Stable Hash-28')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path