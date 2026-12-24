__artifacts_v2__ = {
    "intelligencePlatformBehaviors": {
        "name": "Intelligence Platform Knowledge Graph - Behaviors",
        "description": "A timestamped log of behavior events held in behaviors.db under "
                       "IntelligencePlatform. Each row has a category this parser derives from "
                       "the stored behaviorType number, an identifier as stored and a time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-23",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Each row is a record of the behaviorEventsExtended table. Timestamp is stored as seconds"
                 " since 2001-01-01 UTC; the fraction of a second is not shown. Of the images tested, 10 "
                 "(iOS 16.5 to 17.6.1) hold behaviors.db and only iphone11_ios17 (iOS 17.3) and hc_ios17_2"
                 " (iOS 17.2.1) hold rows in this table; the counts below come from those two. All but 1 "
                 "of 216 AppLaunch rows fell within one second of the start of an app usage record for the"
                 " same app in knowledgeC.db. Every AppIntent and DeviceLocked row fell within one second "
                 "of the start or end of an app intent or lock state record there, compared by time alone."
                 " The times of the other categories were not compared. The stored behaviorType is a "
                 "number. Category is the part of the table name after histogramKey_, for the table at "
                 "that position when the histogramKey tables are counted in the order the database lists "
                 "them. The data supports 12 of these labels, because every identifier logged under the "
                 "number is in that table and in no other: AppLaunch, AppIntent, POICategory, "
                 "UserFocusComputedMode, CarPlay, DeviceLocked, MicrolocationVisit, AirplaneMode, "
                 "WiFiEvent, ChargingEvent, LOIVisit and PersonInteraction. Six others had no rows, so "
                 "their labels would rest on position alone: SemanticLocation, BluetoothEvent, LinkAction,"
                 " HomeKitAccessoryEvent, PhotosPersonInteraction and EntityInteraction. Numbers 19, 20 "
                 "and 21 have no table and are shown as behaviorType and the number. They are 29,476 of "
                 "the 30,817 rows; their identifiers read Enter or Exit and a 64-bit number whose meaning "
                 "is not established. The identifier is reported as stored. For AppLaunch it is a bundle "
                 "id. For WiFiEvent it is Connect or Disconnect and a network name: the name was in "
                 "com.apple.wifi.known-networks.plist on all 251 rows. For PersonInteraction it was blank "
                 "on 113 of 120 rows and otherwise a short prefix and a number whose meaning is not "
                 "established. Seconds Since Previous Event is not counted from the row above. On all "
                 "23,949 rows that hold a value it was the time since the last earlier event with the same"
                 " behaviorType and identifier. It is blank on 6,868 rows, which have no earlier event of "
                 "that kind. A row does not by itself show that a person performed the action. The "
                 "histogram, behaviorPopularity and person interaction mechanism tables in the same file "
                 "are not read. behaviors.db is named, without a description of its contents, in 0x11 "
                 "Forensics and Consulting, 'That is one smart Apple', "
                 "https://0x11forensicssc.com/f/that-is-one-smart-apple, 2026-07-21. The reading of the "
                 "tables given here is this parser's own."),
        "paths": (
            '*/mobile/Library/IntelligencePlatform/behaviors.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 5631 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 25186 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
        },
    },
}

from scripts.ilapfuncs import artifact_processor, get_file_path, \
    open_sqlite_db_readonly, convert_cocoa_core_data_ts_to_utc, does_table_exist_in_db


def _category_map(cur):
    """Return {behaviorType: category label}. The behaviorType code is the 1-based
    position of the category in the ordered histogramKey_<name> tables shipped in the
    database. The identifiers logged under 12 codes on iphone11_ios17, and under 9 of
    them on hc_ios17_2, are in the table at that position and in no other. A category
    whose table is empty is named by position alone. Codes past the last table are left
    unmapped."""
    tables = [row[0] for row in cur.execute(
        "select name from sqlite_master where type='table' "
        "and name like 'histogramKey\\_%' escape '\\' order by rowid")]
    return {index + 1: table[len("histogramKey_"):]
            for index, table in enumerate(tables)}


@artifact_processor
def intelligencePlatformBehaviors(context):
    files_found = context.get_files_found()
    db_path = get_file_path(files_found, "behaviors.db")
    data_list = []
    source_path = context.get_relative_path(db_path) if db_path else ''
    if db_path and does_table_exist_in_db(db_path, "behaviorEventsExtended"):
        db = open_sqlite_db_readonly(db_path)
        if db is not None:
            cur = db.cursor()
            mapping = _category_map(cur)
            for behavior_type, identifier, timestamp, gap in cur.execute(
                    "select behaviorType, behaviorIdentifier, timestamp, "
                    "timeSincePreviousEvent from behaviorEventsExtended order by timestamp"):
                category = mapping.get(behavior_type, f'behaviorType {behavior_type}')
                data_list.append((
                    convert_cocoa_core_data_ts_to_utc(timestamp) if timestamp else '',
                    category,
                    identifier,
                    round(gap, 3) if gap is not None else ''))
            db.close()

    data_headers = (
        ('Timestamp', 'datetime'),
        'Category',
        'Identifier (as stored)',
        'Seconds Since Previous Event')
    return data_headers, data_list, source_path
