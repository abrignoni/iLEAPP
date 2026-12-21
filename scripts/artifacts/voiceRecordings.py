"""
Extracts Voice Memo recordings and metadata from iOS devices.
"""

__artifacts_v2__ = {
    "voice_memos": {
        "name": "Voice Memos",
        "description": "Extracts Voice Memo recordings and metadata.",
        "author": "@Anna-Mariya Mateyna - @Johann-PLW",
        "creation_date": "2020-12-21",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows are read from the ZCLOUDRECORDING table of CloudRecordings.db where that "
                 "file is present, otherwise from the ZRECORDING table of Recordings.db. Date and "
                 "time is ZDATE read as seconds since 2001-01-01 UTC (Cocoa time) and shown to "
                 "the whole second; which event it marks is not established. ZEVICTIONDATE is "
                 "shown under its stored name and read the same way. What event it marks is not "
                 "established. Duration is ZDURATION in seconds shown as HH:MM:SS; the fraction "
                 "of a second is dropped and a value of 24 hours or more wraps. Title is "
                 "ZCUSTOMLABELFORSORTING from CloudRecordings.db and ZCUSTOMLABEL from "
                 "Recordings.db. ZCLOUDRECORDING also has a ZCUSTOMLABEL column, which is not "
                 "shown. On otto_ios17 and iphone12_ios18 it held a date and time string on every "
                 "row and differed from ZCUSTOMLABELFORSORTING. A CloudRecordings.db without a "
                 "ZCUSTOMLABELFORSORTING column gives a blank Title; the tested ones held no "
                 "rows. The Recordings.db path gave no rows on any tested image. Folder is the "
                 "ZENCRYPTEDNAME of the linked ZFOLDER row, as stored. ZEVICTIONDATE and Folder "
                 "are read from CloudRecordings.db only. Local Path Status says whether the row "
                 "stores a ZPATH value; a stored path does not establish that the audio file is "
                 "in the extraction. Audio File is the staged file matched to ZPATH; a ZPATH that "
                 "is only a file name is matched by file name. When more than one "
                 "CloudRecordings.db is found, only the first is read. "
                 "EncryptedCloudRecordings.db is not read.",
        "paths": (
            "*/Recordings/*Recordings.db*",
            "*/Recordings/*.m4a",
            "*/Recordings/*.qta",
            ),
        "output_types": "standard",
        "artifact_icon": "microphone",
        "sample_data": {
            "fsfull002_ios17": "iOS 17.1 | 5 rows",
            "iphone12_ios18": "iOS 18.7 | com.apple.VoiceMemos | 3 rows",
            "otto_ios17": "iOS 17.5.1 | com.apple.VoiceMemos | 5 rows",
            "abe_ios16": "iOS 16.5 | 31 rows",
        }
    }
}

from scripts.ilapfuncs import (
    artifact_processor, get_file_path, get_sqlite_db_records, null_absent_columns,
    convert_cocoa_core_data_ts_to_utc, check_in_media, does_table_exist_in_db
)


@artifact_processor
def voice_memos(context):
    """See artifact description"""
    files_found = context.get_files_found()
    cloud_recordings_source_path = get_file_path(files_found, "CloudRecordings.db")
    recordings_source_path = get_file_path(files_found, "Recordings.db")

    source_path = ""
    query = ""
    data_list = []

    if cloud_recordings_source_path:
        source_path = cloud_recordings_source_path
        # Stores from before Voice Memos had folders have no ZFOLDER table to join.
        if does_table_exist_in_db(source_path, "ZFOLDER"):
            folder_name = "ZFOLDER.ZENCRYPTEDNAME AS FOLDER"
            folder_join = "LEFT JOIN ZFOLDER ON ZFOLDER.Z_PK = ZCLOUDRECORDING.ZFOLDER"
        else:
            folder_name = "NULL AS FOLDER"
            folder_join = ""
        query = f"""
        SELECT
            ZCLOUDRECORDING.ZDATE,
            ZCLOUDRECORDING.ZEVICTIONDATE,
            time(ZCLOUDRECORDING.ZDURATION, 'unixepoch') AS ZDURATION,
            ZCLOUDRECORDING.ZCUSTOMLABELFORSORTING,
            {folder_name},
            ZCLOUDRECORDING.ZPATH
        FROM ZCLOUDRECORDING
        {folder_join}
        """
    elif recordings_source_path:
        source_path = recordings_source_path
        query = """
        SELECT
            ZDATE,
            NULL AS ZEVICTIONDATE,
            time(ZDURATION, 'unixepoch') as ZDURATION,
            ZCUSTOMLABEL AS ZCUSTOMLABELFORSORTING,
            NULL AS FOLDER,
            ZPATH
        FROM ZRECORDING
        """

    if source_path:
        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for record in db_records:
            timestamp = convert_cocoa_core_data_ts_to_utc(record["ZDATE"])
            eviction_date = convert_cocoa_core_data_ts_to_utc(record["ZEVICTIONDATE"])
            if record["ZPATH"]:
                storage = "Local path recorded"
                audio_file = check_in_media(record["ZPATH"])
            else:
                storage = "No local path recorded"
                audio_file = ""
            data_list.append((timestamp, eviction_date, record["ZDURATION"],
                              record["ZCUSTOMLABELFORSORTING"], record["FOLDER"], storage,
                              audio_file))

    data_headers = (
        ("Date and time", "datetime"), ("ZEVICTIONDATE", "datetime"), "Duration", "Title", "Folder",
        "Local Path Status", ("Audio File", "media"))

    return data_headers, data_list, source_path
