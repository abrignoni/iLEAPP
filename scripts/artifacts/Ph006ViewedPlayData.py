__artifacts_v2__ = {
'Ph006_1ViewandPlayDataPhDaPsql': {
'name': 'Ph006.1-View and Play Data-PhDaPsql',
'description': 'Parses basic asset row data from PhotoData-Photos.sqlite for assets whose ZPENDINGVIEWCOUNT,'
' ZVIEWCOUNT, ZPENDINGPLAYCOUNT or ZPLAYCOUNT is above 0, or (iOS 16 and later) whose'
' ZLASTVIEWEDDATE is above 0, on iOS 11 through 27. Counts are reported as stored; what increments'
' them is not established here. From iOS 16 the Last Viewed Date column'
' (ZADDITIONALASSETATTRIBUTES.ZLASTVIEWEDDATE) is shown. The results contain one row per asset that'
' meets these conditions (ZASSET table, or ZGENERICASSET on iOS 11 to 13).'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '6.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains PhotoData-Photos.sqlite',
'category': 'Photos.sqlite',
'notes': 'Date columns are stored as seconds since 2001-01-01 UTC. The module converts them to UTC, to the whole second.'
' What sets the Last Viewed Date is not established here. It can be blank on a row whose view or'
' play count is above 0, so a blank date does not show that the asset was never viewed. Some'
' iOS 16 databases, such as those of magnet_ios16 (iOS 16.1.1) and belkactf6_tar (iOS 16.3), do not'
' have that column, and then the date is blank on every row.'
' On iOS 16.6 and later a row with a blank Last Viewed Date has no time in the first column and is not'
' placed on the LAVA timeline.'
' View_Presentation (ZVIEWPRESENTATION, iOS 18 and later) is shown as stored. What its values mean'
' is not established. The module does not check the Shared with You (SWY) meaning that the Syndication'
' Identifier header names. iOS 27 is read with the same query as iOS 18 and iOS 26. No image in'
' sample_data is iOS 11 or iOS 27.',
'paths': ('*/PhotoData/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "eye",
'sample_data': {
'ctf2020_ios12': 'iOS 12.4 | 46 rows',
'dexter_ios18': 'iOS 18.3.2 | 342 rows',
'felix_ios17': 'iOS 17.6.1 | 17 rows',
'fsfull002_ios17': 'iOS 17.1 | 29 rows',
'hc_ios18_7': 'iOS 18.7.8 | 16 rows',
'iphone11_ios17': 'iOS 17.3 | 259 rows',
'iphone12_ios18': 'iOS 18.7 | 50 rows',
'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
'otto_ios17': 'iOS 17.5.1 | 93 rows',
'abe_ios16': 'iOS 16.5 | 163 rows',
'felix23_ios16': 'iOS 16.5 | 15 rows',
'hickman_ios13': 'iOS 13.3.1 | 44 rows',
'hickman_ios14': 'iOS 14.3 | 67 rows',
'jess_ios15': 'iOS 15.0.2 | 0 rows',
'magnet_ios16': 'iOS 16.1.1 | 0 rows',
'hickman_ios15': 'iOS 15.3.1 | 94 rows',
'belkactf6_tar': 'iOS 16.3 | 11 rows',
'hexordia_ios1651': 'iOS 16.5.1 | 16 rows',
'adams_iphone12mini': 'iOS 17.1.1 | 24 rows',
'hc_ios17_2': 'iOS 17.2.1 | 15 rows',
'cookbook_ios1751': 'iOS 17.5.1 | 12 rows',
'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 2 rows',
'falken_ios26': 'iOS 26.2.1 | 12 rows',
'hill_iphone15pro_ios26': 'iOS 26.3.1 | 74 rows',
'hc_ios26': 'iOS 26.5.2 | 16 rows',
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 132 rows',
}
},
'Ph006_2ViewandPlayDataSyndPL': {
'name': 'Ph006.2-View and Play Data-SyndPL',
'description': 'Parses asset rows from Syndication.photoslibrary/database/Photos.sqlite whose'
' ZPENDINGVIEWCOUNT, ZVIEWCOUNT, ZPENDINGPLAYCOUNT or ZPLAYCOUNT is above 0, or (iOS 16 and later)'
' whose ZLASTVIEWEDDATE is above 0, on iOS 11 through 27. Counts are reported as stored;'
' what increments them is not established here. From iOS 16 the Last Viewed Date column'
' (ZADDITIONALASSETATTRIBUTES.ZLASTVIEWEDDATE) is shown. The results contain one row per asset that'
' meets these conditions (ZASSET table, or ZGENERICASSET on iOS 11 to 13).'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '1.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains Syndication Photo Library Photos.sqlite',
'category': 'Photos.sqlite',
'notes': 'No image in sample_data produced a row. Date columns are stored as seconds since 2001-01-01 UTC.'
' The module converts them to UTC, to the whole second. What sets the Last Viewed Date is not established here.'
' A blank date does not show that the asset was never viewed. Some iOS 16 databases do not have that'
' column, and then the date is blank on every row.'
' On iOS 16.6 and later a row with a blank Last Viewed Date has no time in the first column and is not'
' placed on the LAVA timeline.'
' View_Presentation (ZVIEWPRESENTATION, iOS 18 and later) is shown as stored. What its values mean'
' is not established. The module does not check the Shared with You (SWY) meaning that the Syndication'
' Identifier header names. iOS 27 is read with the same query as iOS 18 and iOS 26. No image in'
' sample_data is iOS 11 to 14 or iOS 27.',
'paths': ('*/mobile/Library/Photos/Libraries/Syndication.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "eye",
'sample_data': {
'dexter_ios18': 'iOS 18.3.2 | 0 rows',
'iphone11_ios17': 'iOS 17.3 | 0 rows',
'abe_ios16': 'iOS 16.5 | 0 rows',
'jess_ios15': 'iOS 15.0.2 | 0 rows',
'hickman_ios15': 'iOS 15.3.1 | 0 rows',
'magnet_ios16': 'iOS 16.1.1 | 0 rows',
'belkactf6_tar': 'iOS 16.3 | 0 rows',
'felix23_ios16': 'iOS 16.5 | 0 rows',
'hexordia_ios1651': 'iOS 16.5.1 | 0 rows',
'fsfull002_ios17': 'iOS 17.1 | 0 rows',
'adams_iphone12mini': 'iOS 17.1.1 | 0 rows',
'hc_ios17_2': 'iOS 17.2.1 | 0 rows',
'cookbook_ios1751': 'iOS 17.5.1 | 0 rows',
'otto_ios17': 'iOS 17.5.1 | 0 rows',
'felix_ios17': 'iOS 17.6.1 | 0 rows',
'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
'iphone14plus_ios18_mvs2025': 'iOS 18.0 | 0 rows',
'iphone12_ios18': 'iOS 18.7 | 0 rows',
'hc_ios18_7': 'iOS 18.7.8 | 0 rows',
'falken_ios26': 'iOS 26.2.1 | 0 rows',
'hill_iphone15pro_ios26': 'iOS 26.3.1 | 0 rows',
'hc_ios26': 'iOS 26.5.2 | 0 rows',
'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 0 rows',
}
},
'Ph006_3ViewandPlayDataGenPlayPsql': {
'name': 'Ph006.3-View and Play Data-GenPlayPsql',
'description': 'Parses basic asset row data from Photos.sqlite in the com.apple.GenerativePlayground photo'
' library for assets whose ZPENDINGVIEWCOUNT, ZVIEWCOUNT, ZPENDINGPLAYCOUNT, ZPLAYCOUNT or'
' ZLASTVIEWEDDATE is above 0, on iOS 18 through 27. Counts are reported as stored; what increments'
' them is not established here. The Last Viewed Date column'
' (ZADDITIONALASSETATTRIBUTES.ZLASTVIEWEDDATE) is shown. The results contain one row per ZASSET'
' asset that meets these conditions.'
' https://theforensicscooter.com/2024/05/18/ileapp-parsers-photos-sqlite-queries/',
'author': 'Scott Koenig, @AlexisBrignoni, Claude',
'creation_date': '2026-05-28',
'last_update_date': '2026-12-24',
'version': '2.0',
'date': '2026-05-26',
'requirements': 'Acquisition that contains Library GenPlay Photos.sqlite',
'category': 'Photos.sqlite',
'notes': 'No image in sample_data produced a row. Date columns are stored as seconds since 2001-01-01 UTC.'
' The module converts them to UTC, to the whole second. What sets the Last Viewed Date is not established here.'
' A blank date does not show that the asset was never viewed. A row with a blank Last Viewed Date has'
' no time in the first column and is not placed on the LAVA timeline. View_Presentation'
' (ZVIEWPRESENTATION) is shown as stored. What its values mean is not established. The module does not'
' check the Shared with You (SWY) meaning that the Syndication Identifier header names. iOS 27 is read'
' with the same query as iOS 18 and iOS 26. No image in sample_data is iOS 27.',
'paths': ('*/mobile/Library/Photos/Libraries/Application/com.apple.GenerativePlayground/00000000-0000-0000-0000-000000000001.photoslibrary/database/Photos.sqlite*',),
"output_types": ["standard", "tsv", "none"],
"artifact_icon": "eye",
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
def Ph006_1ViewandPlayDataPhDaPsql(context):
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
        logfunc(f"Ph006.1 reads iOS 11 to 27. This extraction is iOS {iosversion}, so PhotoData-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("11")) & (version.parse(iosversion) < version.parse("13")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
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
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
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
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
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
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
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
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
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
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("15")) & (version.parse(iosversion) < version.parse("16")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAddAssetAttr- Syndication Identifier-SWY',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("16")) & (version.parse(iosversion) < version.parse("16.6")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAddAssetAttr.ZLASTVIEWEDDATE + 978307200, 'UNIXEPOCH') AS 'zAddAssetAttr-Last Viewed Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZLASTVIEWEDDATE > 0) OR (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZVIEWCOUNT > 0) OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAddAssetAttr-Last Viewed Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAddAssetAttr- Syndication Identifier-SWY',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("16.6")) & (version.parse(iosversion) < version.parse("18")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAddAssetAttr.ZLASTVIEWEDDATE + 978307200, 'UNIXEPOCH') AS 'zAddAssetAttr-Last Viewed Date',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',        
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZLASTVIEWEDDATE > 0) OR (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZVIEWCOUNT > 0) OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16]))

        data_headers = (('zAddAssetAttr-Last Viewed Date-0', 'datetime'),
        ('zAsset-Modification Date-1', 'datetime'),
        ('zAsset-Analysis State Modification Date-2', 'datetime'),
        'zAddAssetAttr- Pending View Count-3',
        'zAddAssetAttr- View Count-4',
        'zAddAssetAttr- Pending Play Count-5',
        'zAddAssetAttr- Play Count-6',
        'zAsset-Directory-Path-7',
        'zAsset-Filename-8',
        'zAddAssetAttr- Original Filename-9',
        'zCldMast- Original Filename-10',
        'zCldMast-Import Session ID-11',
        'zAddAssetAttr- Syndication Identifier-SWY-12',
        'zAsset-zPK-13',
        'zAddAssetAttr-zPK-14',
        'zAsset-UUID-15',
        'zAddAssetAttr-Master Fingerprint-16')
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
        DateTime(zAddAssetAttr.ZLASTVIEWEDDATE + 978307200, 'UNIXEPOCH') AS 'zAddAssetAttr-Last Viewed Date',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',        
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',
        zAddAssetAttr.ZVIEWPRESENTATION AS 'zAddAssetAttr.View_Presentation',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZLASTVIEWEDDATE > 0) OR (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZVIEWCOUNT > 0) OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18]))

        data_headers = (('zAddAssetAttr-Last Viewed Date-0', 'datetime'),
        ('zAsset-Modification Date-1', 'datetime'),
        ('zAsset-Analysis State Modification Date-2', 'datetime'),
        'zAddAssetAttr- Pending View Count-3',
        'zAddAssetAttr- View Count-4',
        'zAddAssetAttr- Pending Play Count-5',
        'zAddAssetAttr- Play Count-6',
        'zAddAssetAttr.View_Presentation-7',
        'zAsset-Directory-Path-8',
        'zAsset-Filename-9',
        'zAddAssetAttr- Original Filename-10',
        'zCldMast- Original Filename-11',
        'zCldMast-Import Session ID-12',
        'zAddAssetAttr- Syndication Identifier-SWY-13',
        'zAsset-zPK-14',
        'zAddAssetAttr-zPK-15',
        'zAsset-UUID-16',
        'zAddAssetAttr-Original Stable Hash-17',
        'zAddAssetAttr.Adjusted Stable Hash-18')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path

@artifact_processor
def Ph006_2ViewandPlayDataSyndPL(context):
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
        logfunc(f"Ph006.2 reads iOS 11 to 27. This extraction is iOS {iosversion}, so Syndication.photoslibrary was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("11")) & (version.parse(iosversion) < version.parse("13")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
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
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("13")) & (version.parse(iosversion) < version.parse("14")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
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
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("14")) & (version.parse(iosversion) < version.parse("15")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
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
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("15")) & (version.parse(iosversion) < version.parse("16")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0) OR (zAddAssetAttr.ZVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAddAssetAttr- Syndication Identifier-SWY',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("16")) & (version.parse(iosversion) < version.parse("16.6")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',
        DateTime(zAddAssetAttr.ZLASTVIEWEDDATE + 978307200, 'UNIXEPOCH') AS 'zAddAssetAttr-Last Viewed Date',
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZLASTVIEWEDDATE > 0) OR (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZVIEWCOUNT > 0) OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16]))

        data_headers = (('zAsset-Modification Date', 'datetime'),
        ('zAddAssetAttr-Last Viewed Date', 'datetime'),
        ('zAsset-Analysis State Modification Date', 'datetime'),
        'zAddAssetAttr- Pending View Count',
        'zAddAssetAttr- View Count',
        'zAddAssetAttr- Pending Play Count',
        'zAddAssetAttr- Play Count',
        'zAsset-Directory-Path',
        'zAsset-Filename',
        'zAddAssetAttr- Original Filename',
        'zCldMast- Original Filename',
        'zCldMast-Import Session ID',
        'zAddAssetAttr- Syndication Identifier-SWY',
        'zAsset-zPK',
        'zAddAssetAttr-zPK',
        'zAsset-UUID',
        'zAddAssetAttr-Master Fingerprint')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("16.6")) & (version.parse(iosversion) < version.parse("18")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAddAssetAttr.ZLASTVIEWEDDATE + 978307200, 'UNIXEPOCH') AS 'zAddAssetAttr-Last Viewed Date',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',        
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',        
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZMASTERFINGERPRINT AS 'zAddAssetAttr-Master Fingerprint'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZLASTVIEWEDDATE > 0) OR (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZVIEWCOUNT > 0) OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16]))

        data_headers = (('zAddAssetAttr-Last Viewed Date-0', 'datetime'),
        ('zAsset-Modification Date-1', 'datetime'),
        ('zAsset-Analysis State Modification Date-2', 'datetime'),
        'zAddAssetAttr- Pending View Count-3',
        'zAddAssetAttr- View Count-4',
        'zAddAssetAttr- Pending Play Count-5',
        'zAddAssetAttr- Play Count-6',
        'zAsset-Directory-Path-7',
        'zAsset-Filename-8',
        'zAddAssetAttr- Original Filename-9',
        'zCldMast- Original Filename-10',
        'zCldMast-Import Session ID-11',
        'zAddAssetAttr- Syndication Identifier-SWY-12',
        'zAsset-zPK-13',
        'zAddAssetAttr-zPK-14',
        'zAsset-UUID-15',
        'zAddAssetAttr-Master Fingerprint-16')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, data_list, source_path

    elif (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAddAssetAttr.ZLASTVIEWEDDATE + 978307200, 'UNIXEPOCH') AS 'zAddAssetAttr-Last Viewed Date',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',        
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',
        zAddAssetAttr.ZVIEWPRESENTATION AS 'zAddAssetAttr.View_Presentation',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZLASTVIEWEDDATE > 0) OR (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZVIEWCOUNT > 0) OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18]))

        data_headers = (('zAddAssetAttr-Last Viewed Date-0', 'datetime'),
        ('zAsset-Modification Date-1', 'datetime'),
        ('zAsset-Analysis State Modification Date-2', 'datetime'),
        'zAddAssetAttr- Pending View Count-3',
        'zAddAssetAttr- View Count-4',
        'zAddAssetAttr- Pending Play Count-5',
        'zAddAssetAttr- Play Count-6',
        'zAddAssetAttr.View_Presentation-7',
        'zAsset-Directory-Path-8',
        'zAsset-Filename-9',
        'zAddAssetAttr- Original Filename-10',
        'zCldMast- Original Filename-11',
        'zCldMast-Import Session ID-12',
        'zAddAssetAttr- Syndication Identifier-SWY-13',
        'zAsset-zPK-14',
        'zAddAssetAttr-zPK-15',
        'zAsset-UUID-16',
        'zAddAssetAttr-Original Stable Hash-17',
        'zAddAssetAttr.Adjusted Stable Hash-18')
        data_list = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))

        return data_headers, data_list, source_path

@artifact_processor
def Ph006_3ViewandPlayDataGenPlayPsql(context):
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
        logfunc(f"Ph006.3 reads iOS 18 to 27. This extraction is iOS {iosversion}, so GenPlay-Photos.sqlite was not queried by this artifact.")
        return (), [], source_path
    if (version.parse(iosversion) >= version.parse("18")) & (version.parse(iosversion) < version.parse("28")):
        source_path = get_file_path(files_found,"Photos.sqlite")
        if source_path is None or not os.path.exists(source_path):
            logfunc(f"Photos.sqlite not found for iOS version {iosversion}")
            return (), [], source_path
        data_list = []

        query = '''
        SELECT
        DateTime(zAddAssetAttr.ZLASTVIEWEDDATE + 978307200, 'UNIXEPOCH') AS 'zAddAssetAttr-Last Viewed Date',
        DateTime(zAsset.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS 'zAsset-Modification Date',        
        DateTime(zAsset.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH') AS
         'zAsset-Analysis State Modification Date',
        zAddAssetAttr.ZPENDINGVIEWCOUNT AS 'zAddAssetAttr- Pending View Count',
        zAddAssetAttr.ZVIEWCOUNT AS 'zAddAssetAttr- View Count',
        zAddAssetAttr.ZPENDINGPLAYCOUNT AS 'zAddAssetAttr- Pending Play Count',
        zAddAssetAttr.ZPLAYCOUNT AS 'zAddAssetAttr- Play Count',
        zAddAssetAttr.ZVIEWPRESENTATION AS 'zAddAssetAttr.View_Presentation',
        zAsset.ZDIRECTORY AS 'zAsset-Directory-Path',
        zAsset.ZFILENAME AS 'zAsset-Filename',
        zAddAssetAttr.ZORIGINALFILENAME AS 'zAddAssetAttr- Original Filename',
        zCldMast.ZORIGINALFILENAME AS 'zCldMast- Original Filename',
        zCldMast.ZIMPORTSESSIONID AS 'zCldMast-Import Session ID',
        zAddAssetAttr.ZSYNDICATIONIDENTIFIER AS 'zAddAssetAttr- Syndication Identifier-SWY',
        zAsset.Z_PK AS 'zAsset-zPK',
        zAddAssetAttr.Z_PK AS 'zAddAssetAttr-zPK',
        zAsset.ZUUID AS 'zAsset-UUID',
        zAddAssetAttr.ZORIGINALSTABLEHASH AS 'zAddAssetAttr-Original Stable Hash',
        zAddAssetAttr.ZADJUSTEDSTABLEHASH AS 'zAddAssetAttr.Adjusted Stable Hash'
        FROM ZASSET zAsset
            LEFT JOIN ZADDITIONALASSETATTRIBUTES zAddAssetAttr ON zAddAssetAttr.Z_PK = zAsset.ZADDITIONALATTRIBUTES
            LEFT JOIN ZCLOUDMASTER zCldMast ON zAsset.ZMASTER = zCldMast.Z_PK
        WHERE (zAddAssetAttr.ZLASTVIEWEDDATE > 0) OR (zAddAssetAttr.ZPENDINGVIEWCOUNT > 0)
         OR (zAddAssetAttr.ZVIEWCOUNT > 0) OR (zAddAssetAttr.ZPENDINGPLAYCOUNT > 0) OR (zAddAssetAttr.ZPLAYCOUNT > 0)
        ORDER BY zAsset.ZMODIFICATIONDATE
        '''

        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for row in db_records:
            data_list.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
            row[10], row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18]))

        data_headers = (('zAddAssetAttr-Last Viewed Date-0', 'datetime'),
        ('zAsset-Modification Date-1', 'datetime'),
        ('zAsset-Analysis State Modification Date-2', 'datetime'),
        'zAddAssetAttr- Pending View Count-3',
        'zAddAssetAttr- View Count-4',
        'zAddAssetAttr- Pending Play Count-5',
        'zAddAssetAttr- Play Count-6',
        'zAddAssetAttr.View_Presentation-7',
        'zAsset-Directory-Path-8',
        'zAsset-Filename-9',
        'zAddAssetAttr- Original Filename-10',
        'zCldMast- Original Filename-11',
        'zCldMast-Import Session ID-12',
        'zAddAssetAttr- Syndication Identifier-SWY-13',
        'zAsset-zPK-14',
        'zAddAssetAttr-zPK-15',
        'zAsset-UUID-16',
        'zAddAssetAttr-Original Stable Hash-17',
        'zAddAssetAttr.Adjusted Stable Hash-18')
# data_list = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

        return data_headers, data_list, source_path