""" See notes below """

__artifacts_v2__ = {
    "photos_migration": {
        "name": "Migrations",
        "description": "Parses migration records from the Photos.sqlite database",
        'author': '@AlexisBrignoni, Codex, Claude',
        'creation_date': '2023-08-01',
        'last_update_date': '2026-12-22',
        "requirements": "none",
        "category": "Device Information",
        'notes': ("Reports the ZMIGRATIONHISTORY records of Photos.sqlite. The query is adapted from Scott "
                 "Koenig's migration history query "
                 "(https://github.com/ScottKjr3347/iOS_Local_PL_Photos.sqlite_Queries/blob/860ea4c4ebf80a827bee5c4b639d848bf1350d7b/iOS14/Previous_Queries/iOS14_LPL_Phsql_MigrationHistory.txt)."
                 " Timestamp (ZMIGRATIONDATE) and Initial Sync Date (ZINITIALSYNCDATE) are read as Core "
                 "Data seconds since 2001, in UTC. On 10 of the listed images the records store an Initial"
                 " Sync Date. It equals initialSyncDate in PhotoData/CPL/syncstatus.plist to the second, "
                 "and every record that has one holds the same date, whichever device the record names. On"
                 " 15 of the listed images the records store a Device Unique ID. The ID of the newest "
                 "record equals UniqueDeviceID in the phone's activation_record.plist. On otto_ios17 and "
                 "hc_ios26 earlier records hold a different ID and Hardware Model. On hc_ios26 that ID is "
                 "the one of the phone imaged as hc_ios18_7. On otto_ios17 the other device was not "
                 "available to compare. That the library came from the other device is an inference, and "
                 "these columns do not say how. Hardware Model and Device Unique ID are ZHARDWAREMODEL and"
                 " ZDEVICEUNIQUEID as stored. A blank ID does not show which device wrote the record. CPL "
                 "Enabled (as stored) is ZCPLENABLED. What it and Initial Sync Date record is not "
                 "established here. On hc_ios17_2 a record with no Device Unique ID holds 0 although its "
                 "Timestamp is later than the Initial Sync Date on the newest record, so do not read 0 on "
                 "such a record as a setting being off. Origin, Force Rebuild Reason, Source Model "
                 "Version, Model Version and ZMIGRATIONTYPE are also as stored. The cited query labels "
                 "ZMIGRATIONTYPE and Origin values, some of them as still being tested. Those labels are "
                 "not applied, and what the values mean is not established here. OS Version is not stored:"
                 " it is looked up from OS Build in iLEAPP's build table without the device type, so it "
                 "lists every platform that shares the build, and it is blank when the build is not in the"
                 " table. A blank cell in another column is a stored NULL or a column this database does "
                 "not have; the run log names the absent columns. iphone12_ios18 was not checked for these"
                 " statements. Not reported: Z_PK, Z_ENT, Z_OPT, ZFRAMEWORKUUID and ZGLOBALKEYVALUES (a "
                 "binary property list on some records). Original artifact contribution: @JohnHyla; "
                 "migration query research: Scott Koenig."),
        "paths": ('*/PhotoData/Photos.sqlite*',),
        "output_types": "standard",
        'artifact_icon': "chevrons-up",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 5 rows",
            "abe_ios16": "iOS 16.5 | 3 rows",
            "felix23_ios16": "iOS 16.5 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 3 rows",
            "hc_ios17_2": "iOS 17.2.1 | 3 rows",
            "hc_ios26": "iOS 26.5.2 | 6 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 3 rows",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, does_table_exist_in_db, logfunc, get_sqlite_db_records, null_absent_columns, \
    convert_cocoa_core_data_ts_to_utc


@artifact_processor
def photos_migration(context):
    """ See artifact description """
    data_source = get_file_path(context.get_files_found(), "Photos.sqlite")
    data_list = []

    query = """
        SELECT zMigrationHistory.ZMIGRATIONDATE,
          zMigrationHistory.ZINITIALSYNCDATE,
          zMigrationHistory.ZINDEX AS 'zMigrationHistory-Index',
          zMigrationHistory.ZMIGRATIONTYPE AS 'zMigrationHistory-Migration Type',
          zMigrationHistory.ZFORCEREBUILDREASON AS 'zMigrationHistory-Force Rebuild Reason',
          zMigrationHistory.ZSOURCEMODELVERSION AS 'zMigrationHistory-Source Model Version',
          zMigrationHistory.ZMODELVERSION AS 'zMigrationHistory-Model Version',
          zMigrationHistory.ZOSVERSION AS 'zMigrationHistory-OSVersion-BuildfromDB',
          zMigrationHistory.ZORIGIN AS 'zMigrationHistory-Origin',
          zMigrationHistory.ZSTOREUUID AS 'zMigrationHistory-Store UUID',
          zMigrationHistory.ZHARDWAREMODEL,
          zMigrationHistory.ZDEVICEUNIQUEID,
          zMigrationHistory.ZCPLENABLED
        FROM ZMIGRATIONHISTORY zMigrationHistory
        ORDER BY zMigrationHistory.ZMIGRATIONDATE
    """

    data_headers = (
        ('Timestamp', 'datetime'), ('Initial Sync Date', 'datetime'), 'Migration Index',
        'ZMIGRATIONTYPE (as stored)', 'Force Rebuild Reason', 'Source Model Version', 'Model Version',
        'OS Build', 'OS Version', 'Hardware Model', 'Device Unique ID', 'CPL Enabled (as stored)', 'Origin',
        'Store UUID')

    if does_table_exist_in_db(data_source, 'ZMIGRATIONHISTORY'):
        db_records = get_sqlite_db_records(data_source, null_absent_columns(data_source, query))
    else:
        # This release does not carry the table, so there is nothing to read.
        # Absence here is not evidence the feature was unused, only that this
        # schema does not hold it.
        logfunc(f'Photos migration: {data_source} has no ZMIGRATIONHISTORY table; no rows reported')
        db_records = []

    for record in db_records:
        data_list.append((convert_cocoa_core_data_ts_to_utc(record[0]), convert_cocoa_core_data_ts_to_utc(record[1]),
                          record[2], record[3], record[4], record[5], record[6], record[7],
                          context.get_apple_os_version(record[7]), record[10], record[11], record[12],
                          record[8], record[9]))

    return data_headers, data_list, data_source
