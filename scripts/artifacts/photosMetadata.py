__artifacts_v2__ = {
    "photosMetadata": {
        "name": "Photos.sqlite Metadata",
        "description": 'Asset metadata from Photos.sqlite: timestamps, location/reverse-geocode, faces, '
                       'moments and fingerprints. Supported schemas: iOS 12-14 queries plus '
                       'ZIMPORTEDBYBUNDLEIDENTIFIER from iOS 15 onward; on iOS 14 and later the iOS 14 '
                       'query is run with columns the database lacks read as empty, and other columns '
                       'added after iOS 14 are not read (see the Ph* artifact series for current schemas). '
                       'A row is one asset, detected face and album combination, not one asset.',
        "author": "@abrignoni",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Last Share Recorded (may be unsent) is ZLASTSHAREDDATE. In Scott Koenig's tests on an iPhone X with iOS 14.7, a video placed in a message draft that was never sent also got this date, and some shares "
                 "left it blank. Library Record Modified is ZMODIFICATIONDATE of the asset record. In the same tests it changed after a description was added and after a favorite was set, and he reports that system actions and an adjustment also change it, so the date alone does not show that the file was changed (https://theforensicscooter.com/2022/05/02/photos-sqlite-query-documentation-notable-artifacts/). "
                 'Supported schemas: iOS 12-14 queries; on iOS 14 and later the iOS 14 query is run, '
                 'with columns the database lacks read as empty. The query is selected from '
                 'the iOS version read for the input; when none has been read, nothing is queried. A row is one combination of asset, detected face and album, so an '
                 'asset with several faces or in several albums has several rows. Faces and persons '
                 'are joined through ZDETECTEDFACE.ZASSET and ZDETECTEDFACE.ZPERSON where the table '
                 'has those columns, and through ZDETECTEDFACE.ZASSETFORFACE and '
                 'ZDETECTEDFACE.ZPERSONFORFACE where it has these instead; the Detected Face Asset and '
                 'Person columns hold whichever pair the library has. The Core Data model stored in '
                 'the library (Z_MODELCACHE) defines both pairs as to-one relationships from '
                 'DetectedFace to Asset and to Person; it was read on abe_ios16 (asset, person), '
                 'otto_ios17 and dexter_ios18 (assetForFace, personForFace). The second pair was the '
                 'one present on the eight tested iOS 17 and iOS 18 images (felix_ios17, '
                 'fsfull002_ios17, iphone11_ios17, otto_ios17, dexter_ios18, hc_ios18_7, '
                 'iphone12_ios18, iphone14plus_ios18) and the first on the four tested iOS 15 and iOS '
                 '16 images (jess_ios15, abe_ios16, felix23_ios16, magnet_ios16). On those twelve '
                 'images the row count equalled a separate count of asset, face and album combinations '
                 'made directly on the tables. Faces linked only through ZASSETFORTORSO or '
                 'ZASSETFORTEMPORALDETECTEDFACES are not joined. Creator Bundle ID reads '
                 'ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID and Imported by Bundle ID reads '
                 'ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER; whichever column a library '
                 'lacks is reported empty (on jess_ios15, 1 of 13 rows carries a value in Imported by '
                 'Bundle ID). On all twelve images Creator Bundle ID and Baldness are empty because '
                 'ZCREATORBUNDLEID and ZBALDTYPE are absent; on the four iOS 18 images Has '
                 'Adjustments?, Master Fingerprint and Adjusted Fingerprint are also empty because '
                 'ZHASADJUSTMENTS, ZMASTERFINGERPRINT and ZADJUSTEDFINGERPRINT are absent. Other '
                 'columns added after iOS 14 are not read here (see the Ph* artifact series for '
                 'current schemas). Reverse-location bplists are written to the report folder. '
                 'Horizontal Accuracy is ZADDITIONALASSETATTRIBUTES.ZGPSHORIZONTALACCURACY; its unit, and what '
                 'a stored -1 means, are not established here. '
                 'Saved Asset Type, Visibility State, Age Type Estimate, Gender, Glasses Type, Facial '
                 'Hair Type and Baldness hold the integers stored in ZSAVEDASSETTYPE, '
                 'ZVISIBILITYSTATE, ZAGETYPE, ZGENDERTYPE, ZGLASSESTYPE, ZFACIALHAIRTYPE and '
                 "ZBALDTYPE; this module assigns no meaning to them. Scott Koenig's query cited below "
                 'gives his labels for these values. The face attribute columns are values the store '
                 'holds, not facts about a person. Orientation values 1, 3, 6 and 8 are given labels '
                 "adapted from Scott Koenig's queries (his labels for those values are "
                 '1-Video-Default/Adjustment/Horizontal-Camera-(left)-1, '
                 '3-Horizontal-Camera-(right)-3, 6-Vertical-Camera-(top)-6 and '
                 '8-Vertical-Camera-(bottom)-8); the meaning of the values is not established here. In '
                 'the Orientation and Org Orientation columns other values are reported as stored '
                 '(ZORIENTATION and ZORIGINALORIENTATION). Reference: Scott Koenig, '
                 'iOS_Local_PL_Photos.sqlite_Queries, '
                 'https://github.com/ScottKjr3347/iOS_Local_PL_Photos.sqlite_Queries/blob/860ea4c4ebf80a827bee5c4b639d848bf1350d7b/iOS14/Previous_Queries/iOS14_LPL_Phsql_Large_Reference.txt '
                 '(the iOS 12 and iOS 13 queries are '
                 'iOS12/Previous_Queries/iOS12_LPL_Phsql_Large_Reference.txt and '
                 'iOS13/Previous_Queries/iOS13_LPL_Phsql_Large_Reference.txt at the same commit) and '
                 'https://theforensicscooter.com/2022/02/21/photos-sqlite-update/',
        "paths": ('*/mobile/Media/PhotoData/Photos.sqlite*',),
        "output_types": ["html", "tsv", "timeline", "lava", "kml"],
        "artifact_icon": "photo",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 381 rows",
            "dexter_ios18": "iOS 18.3.2 | 1,590 rows",
            "felix_ios17": "iOS 17.6.1 | 53 rows",
            "fsfull002_ios17": "iOS 17.1 | 98 rows",
            "hc_ios18_7": "iOS 18.7.8 | 40 rows",
            "iphone11_ios17": "iOS 17.3 | 691 rows",
            "iphone12_ios18": "iOS 18.7 | 7,644 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 709 rows",
            "abe_ios16": "iOS 16.5 | 2,280 rows",
            "felix23_ios16": "iOS 16.5 | 35 rows",
            "hickman_ios13": "iOS 13.3.1 | 70 rows",
            "hickman_ios14": "iOS 14.3 | 153 rows",
            "jess_ios15": "iOS 15.0.2 | 13 rows",
            "magnet_ios16": "iOS 16.1.1 | 101 rows",
        }
    }
}

import os
import re
import sqlite3

import nska_deserialize as nd
from packaging import version

from scripts.ilapfuncs import (artifact_processor, check_in_embedded_media, get_sqlite_db_records,
                               null_absent_columns,
                               iOS, logfunc, thumbnail_root)

_QUERY_IOS12 = """
        SELECT
        DateTime( ZGENERICASSET.ZDATECREATED + 978307200, 'UNIXEPOCH' ) AS 'DateCreated',
                        ZGENERICASSET.Z_PK AS 'GenericAsset_zpk',
                        ZGENERICASSET.ZADDITIONALATTRIBUTES AS 'AddAttributes_Key',
                        ZDETECTEDFACE.ZASSET AS 'DetectedFaceAsset',
                CASE
                                ZGENERICASSET.ZKIND
                                WHEN 0 THEN
                                'Photo'
                                WHEN 1 THEN
                                'Video'
                        END AS 'Kind',
        ZADDITIONALASSETATTRIBUTES.ZEXIFTIMESTAMPSTRING AS 'EXIFtimestamp',
        DateTime( ZADDITIONALASSETATTRIBUTES.ZSCENEANALYSISTIMESTAMP + 978307200, 'UNIXEPOCH' ) AS 'SceneAnalysisTimeStamp',
                        DateTime( ZGENERICASSET.ZADDEDDATE + 978307200, 'UNIXEPOCH' ) AS 'AddDate',
                        ZGENERICASSET.ZFILENAME AS 'FileName',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALFILENAME AS 'OriginalFilename',
         ZGENERICALBUM.ZTITLE AS 'AlbumTitle',
                        ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID AS 'CreatorBundleID',
                        ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'ImportedByBundleID',
                        ZADDITIONALASSETATTRIBUTES.ZEDITORBUNDLEID AS 'EditorBundleID',
                        ZGENERICASSET.ZDIRECTORY AS 'Directory',
                        ZGENERICASSET.ZUNIFORMTYPEIDENTIFIER AS 'UniformID',
                ZGENERICASSET.ZSAVEDASSETTYPE AS 'SavedAssetType',
                CASE
                          WHEN ZGENERICASSET.ZFACEAREAPOINTS > 0 THEN 'Yes'
                          ELSE 'NA'
                        END AS 'FaceDetectedinPhoto',
                        ZPERSON.ZDISPLAYNAME AS 'DisplayName',
                        ZPERSON.ZFULLNAME AS 'FullName',
                        ZPERSON.ZFACECOUNT AS 'FaceCount',
                        ZDETECTEDFACE.ZPERSON AS 'Person',
                        ZPERSON.ZCONTACTMATCHINGDICTIONARY AS 'ContactBlob',
                        ZPERSON.ZPERSONUUID as 'PersonUUID',
                        ZDETECTEDFACE.ZQUALITYMEASURE AS 'DetectedFaceQuality',
                ZDETECTEDFACE.ZAGETYPE AS 'AgeTypeEstimate',
                ZDETECTEDFACE.ZGENDERTYPE AS 'Gender',
                ZDETECTEDFACE.ZGLASSESTYPE AS 'GlassesType',
                ZDETECTEDFACE.ZFACIALHAIRTYPE AS 'FacialHairType',
                ZDETECTEDFACE.ZBALDTYPE AS 'Baldness',
                        ZGENERICASSET.ZORIGINALCOLORSPACE AS 'ColorSpace',
                        ZGENERICASSET.Zduration AS 'Duration',
                        ZGENERICASSET.Zvideocpdurationvalue AS 'VideoDuration',
               CASE
                                ZGENERICASSET.ZCOMPLETE
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Complete',
                ZGENERICASSET.ZVISIBILITYSTATE AS 'VisibilityState',
                CASE
                                ZGENERICASSET.ZFAVORITE
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Favorite',
                CASE
                                ZGENERICASSET.zhidden
                                WHEN 0 THEN
                                'Not_Hidden'
                                WHEN 1 THEN
                                'File_Hidden' ELSE ZGENERICASSET.zhidden
                        END AS 'Hidden_File',
                CASE
                                ZGENERICASSET.ZTRASHEDSTATE
                                WHEN 1 THEN
                                'In_Trash'
                                WHEN 0 THEN
                                'Not_In_Trash' ELSE ZGENERICASSET.ZTRASHEDSTATE
                        END AS 'TrashState',
                        DateTime( ZGENERICASSET.ZTRASHEDDATE + 978307200, 'UNIXEPOCH' ) AS 'FileTrashDate',
                        ZADDITIONALASSETATTRIBUTES.ZVIEWCOUNT AS 'ViewCount',
                        ZADDITIONALASSETATTRIBUTES.ZPLAYCOUNT AS 'PlayCount',
                        ZADDITIONALASSETATTRIBUTES.ZSHARECOUNT AS 'ShareCount',
                        DateTime( ZGENERICASSET.ZLASTSHAREDDATE + 978307200, 'UNIXEPOCH' ) AS 'LastSharedDate',
                        DateTime( ZGENERICASSET.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'FileModificationDate',
                CASE
                                ZGENERICASSET.ZHASADJUSTMENTS
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Has_Adjustments',
                        DateTime( ZGENERICASSET.ZADJUSTMENTTIMESTAMP + 978307200, 'UNIXEPOCH' ) AS 'AdjustmentsTimeStamp',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALFILESIZE AS 'OriginalFileSize',
                        ZGENERICASSET.ZHEIGHT AS 'File_Height',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALHEIGHT AS 'OrgFileHeight',
                        ZGENERICASSET.ZWIDTH AS 'File_Width',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALWIDTH AS 'OrgFileWidth',
                CASE
                                ZGENERICASSET.ZORIENTATION
                                WHEN 1 THEN
                                'Horizontal (left)'
                                WHEN 3 THEN
                                'Horizontal (right)'
                                WHEN 6 THEN
                                'Vertical (up)'
                                WHEN 8 THEN
                                'Vertical (down)' ELSE ZORIENTATION
                        END AS 'Orientation',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZORIGINALORIENTATION
                                WHEN 1 THEN
                                'Horizontal (left)'
                                WHEN 3 THEN
                                'Horizontal (right)'
                                WHEN 6 THEN
                                'Vertical (up)'
                                WHEN 8 THEN
                                'Vertical (down)' ELSE ZADDITIONALASSETATTRIBUTES.ZORIGINALORIENTATION
                        END AS 'Org_Orientation',
                        ZADDITIONALASSETATTRIBUTES.ZTIMEZONENAME AS 'TimeZoneName',
                        ZADDITIONALASSETATTRIBUTES.ZTIMEZONEOFFSET AS 'TimeZoneOffset',
                        ZGENERICASSET.ZLOCATIONDATA AS 'FileLocationData',
                CASE
                                ZGENERICASSET.ZLATITUDE
                                WHEN - 180.0 THEN
                                '' ELSE ZGENERICASSET.ZLATITUDE
                        END AS 'Latitude',
                CASE
                                ZGENERICASSET.ZLONGITUDE
                                WHEN - 180.0 THEN
                                '' ELSE ZGENERICASSET.ZLONGITUDE
                        END AS 'Longitude',
                        ZADDITIONALASSETATTRIBUTES.ZGPSHORIZONTALACCURACY AS 'HorizontalAccuracy',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZSHIFTEDLOCATIONISVALID
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'ShiftedLocationValid',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZREVERSELOCATIONDATAISVALID
                                WHEN 0 THEN
                                'No_Check_SceneAnalysis'
                                WHEN 1 THEN
                                'Yes_Check_SceneAnalysis'
                        END AS 'ReverseLocationDataIsValid',
                        ZADDITIONALASSETATTRIBUTES.ZREVERSELOCATIONDATA AS 'OrgFileReverseLocationData',
                        ZGENERICASSET.Zthumbnailindex AS 'ThumbnailIndex',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILWIDTH AS 'EmbeddedThumbnailWidth',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILHEIGHT AS 'EmbeddedThumbnailHeight',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILOFFSET AS 'EmbeddedThumbnailOffset',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILLENGTH AS 'EmbeddedThumbnailLenght',
                        ZGENERICASSET.ZMOMENT AS 'MomentPK',
                        DateTime( ZMOMENT.ZSTARTDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentStartDate',
                        DateTime( ZMOMENT.Zrepresentativedate + 978307200, 'UNIXEPOCH' ) AS 'MomentRepresentativeDate',
                        DateTime( ZMOMENT.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentModificationDate',
                        DateTime( ZMOMENT.ZENDDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentEndDate',
                        ZMOMENT.ZTITLE AS 'MomentTitle',
                CASE
                                ZMOMENT.Zapproximatelatitude
                                WHEN - 180.0 THEN
                                '' ELSE ZMOMENT.Zapproximatelatitude
                        END AS 'MomentApproxLatitude',
                CASE
                                ZMOMENT.Zapproximatelongitude
                                WHEN - 180.0 THEN
                                '' ELSE ZMOMENT.Zapproximatelongitude
                        END AS 'MomentApproxLongitude',
                        ZGENERICASSET.ZUUID AS 'UUID',
                        ZGENERICASSET.ZMEDIAGROUPUUID AS 'MediaGroupUUID',
                        ZGENERICASSET.ZCLOUDASSETGUID AS 'CloudAssetGUID',
                        ZADDITIONALASSETATTRIBUTES.ZPUBLICGLOBALUUID AS 'PublicGlobalUUID',
                        ZADDITIONALASSETATTRIBUTES.ZMASTERFINGERPRINT AS 'MasterFingerprint',
                        ZADDITIONALASSETATTRIBUTES.ZADJUSTEDFINGERPRINT AS 'AdjustedFingerprint'
                FROM
                        ZGENERICASSET
                        JOIN Z_PRIMARYKEY ON ZGENERICASSET.z_ent = Z_PRIMARYKEY.z_ent
                        LEFT JOIN ZMOMENT ON ZGENERICASSET.ZMOMENT = ZMOMENT.Z_PK
                        JOIN ZADDITIONALASSETATTRIBUTES ON ZGENERICASSET.ZADDITIONALATTRIBUTES = ZADDITIONALASSETATTRIBUTES.Z_PK
                        LEFT JOIN ZDETECTEDFACE ON ZADDITIONALASSETATTRIBUTES.ZASSET = ZDETECTEDFACE.ZASSET
                        LEFT JOIN ZPERSON ON ZPERSON.Z_PK = ZDETECTEDFACE.ZPERSON
        LEFT JOIN Z_23ASSETS ON ZGENERICASSET.Z_PK = Z_23ASSETS.Z_30ASSETS
        LEFT JOIN ZGENERICALBUM ON ZGENERICALBUM.Z_PK = Z_23ASSETS.Z_23ALBUMS

"""

_QUERY_IOS13 = """
        SELECT
        DateTime( ZGENERICASSET.ZDATECREATED + 978307200, 'UNIXEPOCH' ) AS 'DateCreated',
                        ZGENERICASSET.Z_PK AS 'GenericAsset_zpk',
                        ZGENERICASSET.ZADDITIONALATTRIBUTES AS 'AddAttributes_Key',
                        ZDETECTEDFACE.ZASSET AS 'DetectedFaceAsset',
                CASE
                                ZGENERICASSET.ZKIND
                                WHEN 0 THEN
                                'Photo'
                                WHEN 1 THEN
                                'Video'
                        END AS 'Kind',
        ZADDITIONALASSETATTRIBUTES.ZEXIFTIMESTAMPSTRING AS 'EXIFtimestamp',
        DateTime( ZADDITIONALASSETATTRIBUTES.ZSCENEANALYSISTIMESTAMP + 978307200, 'UNIXEPOCH' ) AS 'SceneAnalysisTimeStamp',
                        DateTime( ZGENERICASSET.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'AnalysisStateModificationDate',
                        DateTime( ZGENERICASSET.ZADDEDDATE + 978307200, 'UNIXEPOCH' ) AS 'AddDate',
                        ZGENERICASSET.ZFILENAME AS 'FileName',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALFILENAME AS 'OriginalFilename',
        ZGENERICALBUM.ZTITLE AS 'AlbumTitle',
                        ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID AS 'CreatorBundleID',
                        ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'ImportedByBundleID',
                        ZADDITIONALASSETATTRIBUTES.ZEDITORBUNDLEID AS 'EditorBundleID',
                        ZGENERICASSET.ZDIRECTORY AS 'Directory',
                        ZGENERICASSET.ZUNIFORMTYPEIDENTIFIER AS 'UniformID',
                ZGENERICASSET.ZSAVEDASSETTYPE AS 'SavedAssetType',
                CASE
                          WHEN ZGENERICASSET.ZFACEAREAPOINTS > 0 THEN 'Yes'
                          ELSE 'NA'
                        END AS 'FaceDetectedinPhoto',
                        ZPERSON.ZDISPLAYNAME AS 'DisplayName',
                        ZPERSON.ZFULLNAME AS 'FullName',
                        ZPERSON.ZFACECOUNT AS 'FaceCount',
                        ZDETECTEDFACE.ZPERSON AS 'Person',
                        ZPERSON.ZCONTACTMATCHINGDICTIONARY AS 'ContactBlob',
                        ZPERSON.ZPERSONUUID as 'PersonUUID',
                        ZDETECTEDFACE.ZQUALITYMEASURE AS 'DetectedFaceQuality',
                ZDETECTEDFACE.ZAGETYPE AS 'AgeTypeEstimate',
                ZDETECTEDFACE.ZGENDERTYPE AS 'Gender',
                ZDETECTEDFACE.ZGLASSESTYPE AS 'GlassesType',
                ZDETECTEDFACE.ZFACIALHAIRTYPE AS 'FacialHairType',
                ZDETECTEDFACE.ZBALDTYPE AS 'Baldness',
                        ZGENERICASSET.ZORIGINALCOLORSPACE AS 'ColorSpace',
                        ZGENERICASSET.Zduration AS 'Duration',
                        ZGENERICASSET.Zvideocpdurationvalue AS 'VideoDuration',
                CASE
                                ZGENERICASSET.ZCOMPLETE
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Complete',
                ZGENERICASSET.ZVISIBILITYSTATE AS 'VisibilityState',
                CASE
                                ZGENERICASSET.ZFAVORITE
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Favorite',
                CASE
                                ZGENERICASSET.zhidden
                                WHEN 0 THEN
                                'Not_Hidden'
                                WHEN 1 THEN
                                'File_Hidden' ELSE ZGENERICASSET.zhidden
                        END AS 'Hidden_File',
                CASE
                                ZGENERICASSET.ZTRASHEDSTATE
                                WHEN 1 THEN
                                'In_Trash'
                                WHEN 0 THEN
                                'Not_In_Trash' ELSE ZGENERICASSET.ZTRASHEDSTATE
                        END AS 'TrashState',
                        DateTime( ZGENERICASSET.ZTRASHEDDATE + 978307200, 'UNIXEPOCH' ) AS 'FileTrashDate',
                        ZADDITIONALASSETATTRIBUTES.ZVIEWCOUNT AS 'ViewCount',
                        ZADDITIONALASSETATTRIBUTES.ZPLAYCOUNT AS 'PlayCount',
                        ZADDITIONALASSETATTRIBUTES.ZSHARECOUNT AS 'ShareCount',
                        DateTime( ZGENERICASSET.ZLASTSHAREDDATE + 978307200, 'UNIXEPOCH' ) AS 'LastSharedDate',
                        DateTime( ZGENERICASSET.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'FileModificationDate',
                CASE
                                ZGENERICASSET.ZHASADJUSTMENTS
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Has_Adjustments',
                        DateTime( ZGENERICASSET.ZADJUSTMENTTIMESTAMP + 978307200, 'UNIXEPOCH' ) AS 'AdjustmentsTimeStamp',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALFILESIZE AS 'OriginalFileSize',
                        ZGENERICASSET.ZHEIGHT AS 'File_Height',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALHEIGHT AS 'OrgFileHeight',
                        ZGENERICASSET.ZWIDTH AS 'File_Width',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALWIDTH AS 'OrgFileWidth',
                CASE
                                ZGENERICASSET.ZORIENTATION
                                WHEN 1 THEN
                                'Horizontal (left)'
                                WHEN 3 THEN
                                'Horizontal (right)'
                                WHEN 6 THEN
                                'Vertical (up)'
                                WHEN 8 THEN
                                'Vertical (down)' ELSE ZORIENTATION
                        END AS 'Orientation',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZORIGINALORIENTATION
                                WHEN 1 THEN
                                'Horizontal (left)'
                                WHEN 3 THEN
                                'Horizontal (right)'
                                WHEN 6 THEN
                                'Vertical (up)'
                                WHEN 8 THEN
                                'Vertical (down)' ELSE ZADDITIONALASSETATTRIBUTES.ZORIGINALORIENTATION
                        END AS 'Org_Orientation',
                        ZADDITIONALASSETATTRIBUTES.ZTIMEZONENAME AS 'TimeZoneName',
                        ZADDITIONALASSETATTRIBUTES.ZTIMEZONEOFFSET AS 'TimeZoneOffset',
                        ZADDITIONALASSETATTRIBUTES.ZINFERREDTIMEZONEOFFSET AS 'InferredTimeZoneOffset',
                        ZGENERICASSET.ZLOCATIONDATA AS 'FileLocationData',
                CASE
                                ZGENERICASSET.ZLATITUDE
                                WHEN - 180.0 THEN
                                '' ELSE ZGENERICASSET.ZLATITUDE
                        END AS 'Latitude',
                CASE
                                ZGENERICASSET.ZLONGITUDE
                                WHEN - 180.0 THEN
                                '' ELSE ZGENERICASSET.ZLONGITUDE
                        END AS 'Longitude',
                        ZADDITIONALASSETATTRIBUTES.ZGPSHORIZONTALACCURACY AS 'HorizontalAccuracy',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZSHIFTEDLOCATIONISVALID
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'ShiftedLocationValid',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZREVERSELOCATIONDATAISVALID
                                WHEN 0 THEN
                                'No_Check_SceneAnalysis'
                                WHEN 1 THEN
                                'Yes_Check_SceneAnalysis'
                        END AS 'ReverseLocationDataIsValid',
                        ZADDITIONALASSETATTRIBUTES.ZREVERSELOCATIONDATA AS 'OrgFileReverseLocationData',
                        ZGENERICASSET.Zthumbnailindex AS 'ThumbnailIndex',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILWIDTH AS 'EmbeddedThumbnailWidth',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILHEIGHT AS 'EmbeddedThumbnailHeight',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILOFFSET AS 'EmbeddedThumbnailOffset',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILLENGTH AS 'EmbeddedThumbnailLenght',
                        ZGENERICASSET.ZMOMENT AS 'MomentPK',
                        DateTime( ZMOMENT.ZSTARTDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentStartDate',
                        DateTime( ZMOMENT.Zrepresentativedate + 978307200, 'UNIXEPOCH' ) AS 'MomentRepresentativeDate',
                        DateTime( ZMOMENT.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentModificationDate',
                        DateTime( ZMOMENT.ZENDDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentEndDate',
                        ZMOMENT.ZTITLE AS 'MomentTitle',
                CASE
                                ZMOMENT.Zapproximatelatitude
                                WHEN - 180.0 THEN
                                '' ELSE ZMOMENT.Zapproximatelatitude
                        END AS 'MomentApproxLatitude',
                CASE
                                ZMOMENT.Zapproximatelongitude
                                WHEN - 180.0 THEN
                                '' ELSE ZMOMENT.Zapproximatelongitude
                        END AS 'MomentApproxLongitude',
                        ZGENERICASSET.ZUUID AS 'UUID',
                        ZGENERICASSET.ZMEDIAGROUPUUID AS 'MediaGroupUUID',
                        ZGENERICASSET.ZCLOUDASSETGUID AS 'CloudAssetGUID',
                        ZADDITIONALASSETATTRIBUTES.ZPUBLICGLOBALUUID AS 'PublicGlobalUUID',
                        ZADDITIONALASSETATTRIBUTES.ZMASTERFINGERPRINT AS 'MasterFingerprint',
                        ZADDITIONALASSETATTRIBUTES.ZADJUSTEDFINGERPRINT AS 'AdjustedFingerprint'
                FROM
                        ZGENERICASSET
                        JOIN Z_PRIMARYKEY ON ZGENERICASSET.z_ent = Z_PRIMARYKEY.z_ent
                        LEFT JOIN ZMOMENT ON ZGENERICASSET.ZMOMENT = ZMOMENT.Z_PK
                        JOIN ZADDITIONALASSETATTRIBUTES ON ZGENERICASSET.ZADDITIONALATTRIBUTES = ZADDITIONALASSETATTRIBUTES.Z_PK
                        LEFT JOIN ZDETECTEDFACE ON ZADDITIONALASSETATTRIBUTES.ZASSET = ZDETECTEDFACE.ZASSET
                        LEFT JOIN ZPERSON ON ZPERSON.Z_PK = ZDETECTEDFACE.ZPERSON
        LEFT JOIN Z_26ASSETS ON ZGENERICASSET.Z_PK = Z_26ASSETS.Z_34ASSETS
        LEFT JOIN ZGENERICALBUM ON ZGENERICALBUM.Z_PK = Z_26ASSETS.Z_26ALBUMS
"""

_QUERY_IOS14 = """
        SELECT

                        DateTime( ZASSET.ZDATECREATED + 978307200, 'UNIXEPOCH' ) AS 'DateCreated',
                        ZASSET.Z_PK AS 'Asset_zpk',
                        ZASSET.ZADDITIONALATTRIBUTES AS 'AddAttributes_Key',
                        ZDETECTEDFACE.ZASSET AS 'DetectedFaceAsset',
                CASE
                                ZASSET.ZKIND
                                WHEN 0 THEN
                                'Photo'
                                WHEN 1 THEN
                                'Video'
                        END AS 'Kind',

        ZADDITIONALASSETATTRIBUTES.ZEXIFTIMESTAMPSTRING AS 'EXIFtimestamp',
        DateTime( ZADDITIONALASSETATTRIBUTES.ZSCENEANALYSISTIMESTAMP + 978307200, 'UNIXEPOCH' ) AS 'SceneAnalysisTimeStamp',
                        DateTime( ZASSET.ZANALYSISSTATEMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'AnalysisStateModificationDate',
                        DateTime( ZASSET.ZADDEDDATE + 978307200, 'UNIXEPOCH' ) AS 'AddDate',
                        ZASSET.ZFILENAME AS 'FileName',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALFILENAME AS 'OriginalFilename',
        ZGENERICALBUM.ZTITLE AS 'AlbumTitle',
                        ZADDITIONALASSETATTRIBUTES.ZCREATORBUNDLEID AS 'CreatorBundleID',
                        ZADDITIONALASSETATTRIBUTES.ZIMPORTEDBYBUNDLEIDENTIFIER AS 'ImportedByBundleID',
                        ZADDITIONALASSETATTRIBUTES.ZEDITORBUNDLEID AS 'EditorBundleID',
                        ZASSET.ZDIRECTORY AS 'Directory',
                        ZASSET.ZUNIFORMTYPEIDENTIFIER AS 'UniformID',
                ZASSET.ZSAVEDASSETTYPE AS 'SavedAssetType',
                CASE
                          WHEN ZASSET.ZFACEAREAPOINTS > 0 THEN 'Yes'
                          ELSE 'NA'
                        END AS 'FaceDetectedinPhoto',
                        ZPERSON.ZDISPLAYNAME AS 'DisplayName',
                        ZPERSON.ZFULLNAME AS 'FullName',
                        ZPERSON.ZFACECOUNT AS 'FaceCount',
                        ZDETECTEDFACE.ZPERSON AS 'Person',
                        ZPERSON.ZCONTACTMATCHINGDICTIONARY AS 'ContactBlob',
                        ZPERSON.ZPERSONUUID as 'PersonUUID',
                        ZDETECTEDFACE.ZQUALITYMEASURE AS 'DetectedFaceQuality',
                ZDETECTEDFACE.ZAGETYPE AS 'AgeTypeEstimate',
                ZDETECTEDFACE.ZGENDERTYPE AS 'Gender',
                ZDETECTEDFACE.ZGLASSESTYPE AS 'GlassesType',
                ZDETECTEDFACE.ZFACIALHAIRTYPE AS 'FacialHairType',
                ZDETECTEDFACE.ZBALDTYPE AS 'Baldness',
                        ZASSET.ZORIGINALCOLORSPACE AS 'ColorSpace',
                        ZASSET.Zduration AS 'Duration',
                        ZASSET.Zvideocpdurationvalue AS 'VideoDuration',
                CASE
                                ZASSET.ZCOMPLETE
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Complete',
                ZASSET.ZVISIBILITYSTATE AS 'VisibilityState',
                CASE
                                ZASSET.ZFAVORITE
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Favorite',
                CASE
                                ZASSET.zhidden
                                WHEN 0 THEN
                                'Not_Hidden'
                                WHEN 1 THEN
                                'File_Hidden' ELSE ZASSET.zhidden
                        END AS 'Hidden_File',
                CASE
                                ZASSET.ZTRASHEDSTATE
                                WHEN 1 THEN
                                'In_Trash'
                                WHEN 0 THEN
                                'Not_In_Trash' ELSE ZASSET.ZTRASHEDSTATE
                        END AS 'TrashState',
                        DateTime( ZASSET.ZTRASHEDDATE + 978307200, 'UNIXEPOCH' ) AS 'FileTrashDate',
                        ZADDITIONALASSETATTRIBUTES.ZVIEWCOUNT AS 'ViewCount',
                        ZADDITIONALASSETATTRIBUTES.ZPLAYCOUNT AS 'PlayCount',
                        ZADDITIONALASSETATTRIBUTES.ZSHARECOUNT AS 'ShareCount',
                        DateTime( ZASSET.ZLASTSHAREDDATE + 978307200, 'UNIXEPOCH' ) AS 'LastSharedDate',
                        DateTime( ZASSET.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'FileModificationDate',
                CASE
                                ZASSET.ZHASADJUSTMENTS
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'Has_Adjustments',
                        DateTime( ZASSET.ZADJUSTMENTTIMESTAMP + 978307200, 'UNIXEPOCH' ) AS 'AdjustmentsTimeStamp',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALFILESIZE AS 'OriginalFileSize',
                        ZASSET.ZHEIGHT AS 'File_Height',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALHEIGHT AS 'OrgFileHeight',
                        ZASSET.ZWIDTH AS 'File_Width',
                        ZADDITIONALASSETATTRIBUTES.ZORIGINALWIDTH AS 'OrgFileWidth',
                CASE
                                ZASSET.ZORIENTATION
                                WHEN 1 THEN
                                'Horizontal (left)'
                                WHEN 3 THEN
                                'Horizontal (right)'
                                WHEN 6 THEN
                                'Vertical (up)'
                                WHEN 8 THEN
                                'Vertical (down)' ELSE ZORIENTATION
                        END AS 'Orientation',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZORIGINALORIENTATION
                                WHEN 1 THEN
                                'Horizontal (left)'
                                WHEN 3 THEN
                                'Horizontal (right)'
                                WHEN 6 THEN
                                'Vertical (up)'
                                WHEN 8 THEN
                                'Vertical (down)' ELSE ZADDITIONALASSETATTRIBUTES.ZORIGINALORIENTATION
                        END AS 'Org_Orientation',
                        ZADDITIONALASSETATTRIBUTES.ZTIMEZONENAME AS 'TimeZoneName',
                        ZADDITIONALASSETATTRIBUTES.ZTIMEZONEOFFSET AS 'TimeZoneOffset',
                        ZADDITIONALASSETATTRIBUTES.ZINFERREDTIMEZONEOFFSET AS 'InferredTimeZoneOffset',
                        ZASSET.ZLOCATIONDATA AS 'FileLocationData',
                CASE
                                ZASSET.ZLATITUDE
                                WHEN - 180.0 THEN
                                '' ELSE ZASSET.ZLATITUDE
                        END AS 'Latitude',
                CASE
                                ZASSET.ZLONGITUDE
                                WHEN - 180.0 THEN
                                '' ELSE ZASSET.ZLONGITUDE
                        END AS 'Longitude',
                        ZADDITIONALASSETATTRIBUTES.ZGPSHORIZONTALACCURACY AS 'HorizontalAccuracy',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZSHIFTEDLOCATIONISVALID
                                WHEN 0 THEN
                                'No'
                                WHEN 1 THEN
                                'Yes'
                        END AS 'ShiftedLocationValid',
                CASE
                                ZADDITIONALASSETATTRIBUTES.ZREVERSELOCATIONDATAISVALID
                                WHEN 0 THEN
                                'No_Check_SceneAnalysis'
                                WHEN 1 THEN
                                'Yes_Check_SceneAnalysis'
                        END AS 'ReverseLocationDataIsValid',
                        ZADDITIONALASSETATTRIBUTES.ZREVERSELOCATIONDATA AS 'OrgFileReverseLocationData',
                        ZASSET.Zthumbnailindex AS 'ThumbnailIndex',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILWIDTH AS 'EmbeddedThumbnailWidth',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILHEIGHT AS 'EmbeddedThumbnailHeight',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILOFFSET AS 'EmbeddedThumbnailOffset',
                        ZADDITIONALASSETATTRIBUTES.ZEMBEDDEDTHUMBNAILLENGTH AS 'EmbeddedThumbnailLenght',
                        ZASSET.ZMOMENT AS 'MomentPK',
        ZMOMENT.ZTITLE AS 'MomentTitle',
                        DateTime( ZMOMENT.ZSTARTDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentStartDate',
                        DateTime( ZMOMENT.Zrepresentativedate + 978307200, 'UNIXEPOCH' ) AS 'MomentRepresentativeDate',
                        DateTime( ZMOMENT.ZMODIFICATIONDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentModificationDate',
                        DateTime( ZMOMENT.ZENDDATE + 978307200, 'UNIXEPOCH' ) AS 'MomentEndDate',
                CASE
                                ZMOMENT.ZTRASHEDSTATE
                                WHEN 1 THEN
                                'In_Trash'
                                WHEN 0 THEN
                                'Not_In_Trash' ELSE ZMOMENT.ZTRASHEDSTATE
                        END AS 'MomentTrashState',
                CASE
                                ZMOMENT.Zapproximatelatitude
                                WHEN - 180.0 THEN
                                '' ELSE ZMOMENT.Zapproximatelatitude
                        END AS 'MomentApproxLatitude',
                CASE
                                ZMOMENT.Zapproximatelongitude
                                WHEN - 180.0 THEN
                                '' ELSE ZMOMENT.Zapproximatelongitude
                        END AS 'MomentApproxLongitude',
                        ZASSET.ZUUID AS 'UUID',
                        ZASSET.ZMEDIAGROUPUUID AS 'MediaGroupUUID',
                        ZASSET.ZCLOUDASSETGUID AS 'CloudAssetGUID',
                        ZADDITIONALASSETATTRIBUTES.ZPUBLICGLOBALUUID AS 'PublicGlobalUUID',
                        ZADDITIONALASSETATTRIBUTES.ZMASTERFINGERPRINT AS 'MasterFingerprint',
                        ZADDITIONALASSETATTRIBUTES.ZADJUSTEDFINGERPRINT AS 'AdjustedFingerprint'
                FROM
                        ZASSET
                        LEFT JOIN ZMOMENT ON ZASSET.ZMOMENT = ZMOMENT.Z_PK
        JOIN ZADDITIONALASSETATTRIBUTES ON ZASSET.ZADDITIONALATTRIBUTES = ZADDITIONALASSETATTRIBUTES.Z_PK
                        LEFT JOIN ZDETECTEDFACE ON ZADDITIONALASSETATTRIBUTES.ZASSET = ZDETECTEDFACE.ZASSET
                        LEFT JOIN ZPERSON ON ZPERSON.Z_PK = ZDETECTEDFACE.ZPERSON
        LEFT JOIN Z_26ASSETS ON ZASSET.Z_PK = Z_26ASSETS.Z_3ASSETS
        LEFT JOIN ZGENERICALBUM ON ZGENERICALBUM.Z_PK = Z_26ASSETS.Z_26ALBUMS
"""

_HEADERS_IOS12 = (
    ('Thumbnail', 'media'), ('Timestamp', 'datetime'), ('Date Created', 'datetime'), 'Postal Address', 'Postal Subadmin Area',
    'Postal Sublocality',
    'Generic Asset ZPK', 'Add Attributes Key', 'Detected Face Asset', 'Kind', 'EXIF Timestamp',
    'Scene Analysis Timestamp', 'Add Date', 'Filename', 'Original Filename', 'Album Title',
    'Creator Bundle ID',
    'Imported by Bundle ID',
    'Editor Bundle ID', 'Directory', 'Uniform ID', 'Saved Asset Type', 'Face Detected in Photo',
    'Display Name',
    'Full Name', 'Face Count', 'Person', 'Contact Blob', 'Person UUID', 'Detected Face Quality',
    'Age Type Estimate', 'Gender', 'Glasses Type', 'Facial Hair Type', 'Baldness', 'Color Space',
    'Duration',
    'Video Duration', 'Complete', 'Visibility State', 'Favorite', 'Hidden File?', 'Trash State',
    'File Trash Date', 'View Count', 'Play Count', 'Share Count', 'Last Share Recorded (may be unsent)',
    'Library Record Modified',
    'Has Adjustments?', 'Adjustment Timestamp', 'Original File Size', 'File Height', 'Org File Height',
    'File Width', 'Org File Width', 'Orientation', 'Org Orientation', 'Timezone Name', 'Timezone Offset',
    'File Location Data', 'Latitude', 'Longitude', ('Horizontal Accuracy (as stored)', 'number'), 'Shifted Location Valid',
    'Reverse Location Data is Valid',
    'Org File Reverse Location Data', 'Thumbnail Index', 'Embedded Thumbnail Width',
    'Embedded Thumbnail Height', 'Embedded Thumbnail Offset', 'Embedded Thumbnail Length', 'Moment PK',
    'Moment Start Date', 'Moment Representative Date', 'Moment Modification Date', 'Moment End Date',
    'Moment Title', 'Moment Approx Latitude', 'Moment Approx Longitude', 'UUID', 'Media Group UUID',
    'Cloud Assets GUID', 'Public Global UUID', 'Master Fingerprint', 'Adjusted Fingerprint')

_HEADERS_IOS13 = (
    ('Thumbnail', 'media'), ('Timestamp', 'datetime'), ('Date Created', 'datetime'), 'Postal Address', 'Postal Subadmin Area',
    'Postal Sublocality',
    'Generic Asset ZPK', 'Add Attributes Key', 'Detected Face Asset', 'Kind', 'EXIF Timestamp',
    'Scene Analysis Timestamp', 'Analysis State Modified Date', 'Add Date', 'Filename', 'Original Filename',
    'Album Title', 'Creator Bundle ID', 'Imported by Bundle ID', 'Editor Bundle ID', 'Directory', 'Uniform ID', 'Saved Asset Type',
    'Face Detected in Photo', 'Display Name', 'Full Name', 'Face Count', 'Person', 'Contact Blob',
    'Person UUID', 'Detected Face Quality', 'Age Type Estimate', 'Gender', 'Glasses Type',
    'Facial Hair Type',
    'Baldness', 'Color Space', 'Duration', 'Video Duration', 'Complete', 'Visibility State', 'Favorite',
    'Hidden File?', 'Trash State', 'File Trash Date', 'View Count', 'Play Count', 'Share Count',
    'Last Share Recorded (may be unsent)', 'Library Record Modified', 'Has Adjustments?', 'Adjustment Timestamp',
    'Original File Size', 'File Height', 'Org File Height', 'File Width', 'Org File Width', 'Orientation',
    'Org Orientation', 'Timezone Name', 'Timezone Offset', 'Infered Timezone Offset', 'File Location Data',
    'Latitude', 'Longitude', ('Horizontal Accuracy (as stored)', 'number'), 'Shifted Location Valid', 'Reverse Location Data is Valid',
    'Org File Reverse Location Data', 'Thumbnail Index', 'Embedded Thumbnail Width',
    'Embedded Thumbnail Height', 'Embedded Thumbnail Offset', 'Embedded Thumbnail Lenght', 'Moment PK',
    'Moment Start Date', 'Moment Representative Date', 'Moment Modification Date', 'Moment End Date',
    'Moment Title', 'Moment Approx Latitude', 'Moment Approx Longitude', 'UUID', 'Media Group UUID',
    'Cloud Assest GUID', 'Public Global UUID', 'Master Fingetprint', 'Adjusted Fingerprint')

_HEADERS_IOS14 = (
    ('Timestamp', 'datetime'), ('Date Created', 'datetime'), 'Postal Address', 'Postal Subadmin Area', 'Postal Sublocality',
    'Asset ZPK',
    'Add Attributes Key', 'Detected Face Asset', 'Kind', 'EXIF Timestamp', 'Scene Analysis Timestamp',
    'Analysis State Modified Date', 'Add Date', 'Filename', 'Original Filename', 'Album Title',
    'Creator Bundle ID', 'Imported by Bundle ID', 'Editor Bundle ID', 'Directory', 'Uniform ID', 'Saved Asset Type',
    'Face Detected in Photo', 'Display Name', 'Full Name', 'Face Count', 'Person', 'Contact Blob',
    'Person UUID', 'Detected Face Quality', 'Age Type Estimate', 'Gender', 'Glasses Type',
    'Facial Hair Type',
    'Baldness', 'Color Space', 'Duration', 'Video Duration', 'Complete', 'Visibility State', 'Favorite',
    'Hidden File?', 'Trash State', 'File Trash Date', 'View Count', 'Play Count', 'Share Count',
    'Last Share Recorded (may be unsent)', 'Library Record Modified', 'Has Adjustments?', 'Adjustment Timestamp',
    'Original File Size', 'File Height', 'Org File Height', 'File Width', 'Org File Width', 'Orientation',
    'Org Orientation', 'Timezone Name', 'Timezone Offset', 'Infered Timezone Offset', 'File Location Data',
    'Latitude', 'Longitude', ('Horizontal Accuracy (as stored)', 'number'), 'Shifted Location Valid', 'Reverse Location Data is Valid',
    'Org File Reverse Location Data', 'Thumbnail Index', 'Embedded Thumbnail Width',
    'Embedded Thumbnail Height', 'Embedded Thumbnail Offset', 'Embedded Thumbnail Lenght', 'Moment PK',
    'Moment Title', 'Moment Start Date', 'Moment Representative Date', 'Moment Modification Date',
    'Moment End Date', 'Moment Trash State', 'Moment Approx Latitude', 'Moment Approx Longitude', 'UUID',
    'Media Group UUID', 'Cloud Assest GUID', 'Public Global UUID', 'Master Fingetprint',
    'Adjusted Fingerprint')



def _album_join(source_file):
    """Locate the album-to-asset join table for this library.

    Core Data names the join table and its two columns after entity numbers, and
    the numbering shifts between releases: Album is entity 26 on some libraries
    and 27 on others, because entities inserted ahead of it push it along. Read
    it from Z_PRIMARYKEY rather than assuming a number.

    Returns (table, album_column, asset_column) or None.
    """
    entities = {}
    try:
        for record in get_sqlite_db_records(source_file, 'SELECT Z_ENT, Z_NAME FROM Z_PRIMARYKEY'):
            entities[record[0]] = record[1]
        tables = get_sqlite_db_records(
            source_file,
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'Z\\_%ASSETS' ESCAPE '\\'")
    except sqlite3.Error:
        return None

    for record in tables:
        table = record[0]
        columns = {}
        for column in get_sqlite_db_records(source_file, f'PRAGMA table_info("{table}")'):
            match = re.fullmatch(r'Z_(\d+)(ALBUMS|ASSETS)', column[1])
            if match:
                columns[(entities.get(int(match.group(1))), match.group(2))] = column[1]
        album = next((columns[key] for key in (('Album', 'ALBUMS'), ('GenericAlbum', 'ALBUMS'))
                      if key in columns), None)
        asset = next((columns[key] for key in (('Asset', 'ASSETS'), ('GenericAsset', 'ASSETS'))
                      if key in columns), None)
        if album and asset:
            return table, album, asset
    return None


def _retarget_album_join(query, source_file):
    """Point the query's hardcoded Z_<n>ASSETS join at the names this file uses.

    Leaves the query untouched when the join cannot be resolved, so a library
    this does not recognise behaves exactly as before.
    """
    resolved = _album_join(source_file)
    if not resolved:
        return query
    table, album_column, asset_column = resolved
    match = re.search(r'JOIN (Z_\d+ASSETS) ON', query)
    if not match:
        return query
    current = match.group(1)
    if current == table:
        return query
    query = re.sub(rf'{current}\.Z_\d+ALBUMS', f'{table}.{album_column}', query)
    query = re.sub(rf'{current}\.Z_\d+ASSETS', f'{table}.{asset_column}', query)
    return query.replace(current, table)



def _retarget_face_join(query, source_file):
    """Point the query's ZDETECTEDFACE.ZASSET and ZDETECTEDFACE.ZPERSON at this file's names.

    The Core Data model in Z_MODELCACHE names the DetectedFace to-one
    relationships asset and person on the iOS 15 and 16 libraries read, and
    assetForFace and personForFace on the iOS 17 and 18 ones, so the columns
    are ZASSET and ZPERSON on the first and ZASSETFORFACE and ZPERSONFORFACE on
    the second. Each name is swapped only when the old column is absent and the
    new one is present.
    """
    try:
        columns = {record[1] for record in
                   get_sqlite_db_records(source_file, 'PRAGMA table_info("ZDETECTEDFACE")')}
    except sqlite3.Error:
        return query
    for old, new in (('ZASSET', 'ZASSETFORFACE'), ('ZPERSON', 'ZPERSONFORFACE')):
        if old not in columns and new in columns:
            query = re.sub(rf'ZDETECTEDFACE\.{old}\b', f'ZDETECTEDFACE.{new}', query)
    return query



def _postal(blob, report_folder, counter):
    """Write a reverse-location bplist and return (formatted, subadmin, sublocality)."""
    if blob is None:
        return '', '', ''
    pathto = os.path.join(report_folder, 'ReverseLocationData' + str(counter) + '.bplist')
    try:
        with open(pathto, 'wb') as wf:
            wf.write(blob)
        with open(pathto, 'rb') as f:
            dp = nd.deserialize_plist(f)
        addr = dp['postalAddress']
        return (addr.get('_formattedAddress', ''), addr.get('_subAdministrativeArea', ''),
                addr.get('_subLocality', ''))
    except (KeyError, ValueError, TypeError, OSError, nd.DeserializeError):
        return '', '', ''


def _thumbnail_ref(directory, filename, seeker, source_file):
    """Find the cached Photos thumbnail JPG and check it in as embedded media."""
    found = seeker.search(thumbnail_root + directory + '/' + filename + '/**.JPG', return_on_first_hit=True)
    if not found:
        return None
    try:
        with open(found, 'rb') as f:
            return check_in_embedded_media(source_file, f.read(), os.path.basename(str(found)))
    except OSError:
        return None


@artifact_processor
def photosMetadata(context):
    source_file = ''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith('.sqlite'):
            source_file = file_found
            break

    data_list = []
    if not source_file:
        return _HEADERS_IOS14, data_list, ''

    seeker = context.get_seeker()
    report_folder = context.get_report_folder()
    ios_version = iOS.get_version()
    if not ios_version:
        logfunc("No iOS version had been read when this artifact ran, Photos.sqlite was not queried")
        return _HEADERS_IOS14, data_list, context.get_relative_path(source_file)

    if version.parse(ios_version) >= version.parse("14"):
        headers, query, postal_idx, thumb_idx = _HEADERS_IOS14, _QUERY_IOS14, 63, None
    elif version.parse(ios_version) >= version.parse("13"):
        headers, query, postal_idx, thumb_idx = _HEADERS_IOS13, _QUERY_IOS13, 63, (15, 9)
    elif version.parse(ios_version) >= version.parse("12"):
        headers, query, postal_idx, thumb_idx = _HEADERS_IOS12, _QUERY_IOS12, 61, (14, 8)
    else:
        logfunc(f"Unsupported iOS version for Photos.sqlite metadata: {ios_version}")
        return _HEADERS_IOS14, data_list, context.get_relative_path(source_file)

    query = _retarget_album_join(query, source_file)
    query = _retarget_face_join(query, source_file)
    query = null_absent_columns(source_file, query)

    try:
        rows = get_sqlite_db_records(source_file, query)
    except sqlite3.Error as ex:
        logfunc(f'Error processing Photos.sqlite metadata: {ex}')
        return headers, data_list, context.get_relative_path(source_file)

    for counter, record in enumerate(rows):
        row = tuple(record)
        postal = _postal(row[postal_idx], report_folder, counter)
        prefix = (row[0], row[0]) + postal + row[1:]
        if thumb_idx is not None:
            thumb = _thumbnail_ref(row[thumb_idx[0]], row[thumb_idx[1]], seeker, source_file)
            data_list.append((thumb,) + prefix)
        else:
            data_list.append(prefix)

    return headers, data_list, context.get_relative_path(source_file)
