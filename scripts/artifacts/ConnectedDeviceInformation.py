"""
Origin product types and OS builds recorded for the objects of the Health store
healthdb_secure.sqlite, and the device_context table of healthdb.sqlite.
"""

__artifacts_v2__ = {
    "connected_device_info_device_history": {
        "name": "Health - Origin Product Types and OS Builds",
        "description": "Origin product types and OS builds recorded in the Health store's "
                       "data provenance rows, from data_provenances "
                       "joined to objects in healthdb_secure.sqlite, with the earliest and "
                       "latest objects.creation_date for each product type and OS build. The "
                       "Source ID column is one source id from that group and is not a "
                       "grouping key.",
        "author": "@SQLMcGee, Claude",
        'creation_date': '2025-01-30',
        'last_update_date': '2026-12-25',
        "requirements": "none",
        "category": "Device Information",
        "notes": ("Queries derived from research by Metadata Forensics, LLC; no published reference is "
                 "cited. Rows come from the recorded origin of Health objects. A row is not a pairing or "
                 "connection record: it shows that objects in this store name that product type and build "
                 "as their origin. The phone's own product type can be among the rows; on fsfull002_ios17 "
                 "all 8 rows have it. A matching product type does not show that it is the same device. "
                 "The two times are the earliest and latest objects.creation_date for the product type and"
                 " build, read as seconds from 2001-01-01 UTC, which rests on their range. They are not "
                 "the start and end of a connection or of use. Deleted sample records (objects.type 2) are"
                 " included, and their value may be a deletion time. On hickman_ios14 the latest time on 3"
                 " of 9 rows comes from one. For other records, whether the value is the insert on this "
                 "device or was carried in by sync is not established. Source ID is one source id from the"
                 " group and is not a grouping key: on felix_ios17 1 of 14 groups held more than one "
                 "source id, and on iphone11_ios17 7 of 15 did (up to 6). Provenances with product type "
                 "iPhone0,0 or UnknownDevice are left out, as are objects with a creation_date of 0 or "
                 "less. A product type and build with no objects is not reported (one on hc_ios26 and one "
                 "on otto_ios17). When every object of a product type and build has the same "
                 "creation_date, both columns show it: one row on belkactf6_tar (19 objects) and one on "
                 "felix_ios17 (1 object). Times are shown in whole seconds, so two equal times can also "
                 "differ by less than a second, as on one row each of fsfull002_ios17, hickman_ios15 and "
                 "iphone11_ios17. Device Model and OS Version are looked up by this tool from the product "
                 "type and build. The store also records an origin OS version, which Health - Provenances "
                 "shows and this artifact does not."),
        "paths": ('*Health/healthdb_secure.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows (healthdb_secure.sqlite is not a database)",
            "dexter_ios18": "iOS 18.3.2 | 6 rows",
            "felix_ios17": "iOS 17.6.1 | 14 rows",
            "fsfull002_ios17": "iOS 17.1 | 8 rows",
            "hc_ios18_7": "iOS 18.7.8 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 15 rows",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 5 rows",
            "abe_ios16": "iOS 16.5 | 7 rows",
            "felix23_ios16": "iOS 16.5 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 9 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 11 rows",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 8 rows",
            "hc_ios17_2": "iOS 17.2.1 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 2 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 2 rows",
            "falken_ios26": "iOS 26.2.1 | 3 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 4 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 4 rows",
        }
    },
    "connected_device_info_consolidated_connected_device_history": {
        "name": "Health - Origin Product Types",
        "description": "The Health store's data_provenances grouped by origin product type, "
                       "with the earliest and latest objects.creation_date recorded for each "
                       "product type in healthdb_secure.sqlite; devices of the same product "
                       "type are not told apart.",
        "author": "@SQLMcGee, Claude",
        'creation_date': '2025-01-30',
        'last_update_date': '2026-12-25',
        "requirements": "none",
        "category": "Device Information",
        "notes": ("Queries derived from research by Metadata Forensics, LLC; no published reference is "
                 "cited. Rows come from the recorded origin of Health objects, grouped by origin product "
                 "type. A row is not a pairing or connection record: it shows that objects in this store "
                 "name that product type as their origin. The phone's own product type can be among the "
                 "rows; on fsfull002_ios17 it is the only row. The two times are the earliest and latest "
                 "objects.creation_date for the product type, read as seconds from 2001-01-01 UTC, which "
                 "rests on their range. They are not the start and end of a connection or of use. Deleted "
                 "sample records (objects.type 2) are included, and their value may be a deletion time. "
                 "For other records, whether the value is the insert on this device or was carried in by "
                 "sync is not established. Times are shown in whole seconds, so two equal times can be one"
                 " creation_date or differ by less than a second. Device Model is looked up by this tool "
                 "from the product type. Provenances with product type iPhone0,0 or UnknownDevice are left"
                 " out, as are objects with a creation_date of 1 or less, and devices of the same product "
                 "type are not told apart."),
        "paths": ('*Health/healthdb_secure.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows (healthdb_secure.sqlite is not a database)",
            "dexter_ios18": "iOS 18.3.2 | 3 rows",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 5 rows",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 2 rows",
            "abe_ios16": "iOS 16.5 | 3 rows",
            "felix23_ios16": "iOS 16.5 | 3 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 4 rows",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 2 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
        }
    },
    "connected_device_information_current_device_info": {
        "name": "Health - Device Context",
        "description": "Rows of the device_context table of healthdb.sqlite, with each row's "
                       "product type, OS version and modified time, and the device model this "
                       "tool looks up from the product type.",
        "author": "@SQLMcGee, Claude",
        'creation_date': '2025-01-30',
        'last_update_date': '2026-12-25',
        "requirements": "none",
        "category": "Device Information",
        "notes": ("Queries derived from research by Metadata Forensics, LLC; no published reference is "
                 "cited. A row does not show that a separate device was connected. On 12 of the 16 "
                 "sample_data images with rows, the only row has the phone's own product type. On "
                 "iphone12_ios18 both rows have it. On adams_iphone12mini, hc_ios26 and "
                 "wilkerson_iphone16_ios26 one of the two rows has a different product type. Product Type "
                 "is the stored product_type_name. What sets Modified Time (date_modified) is not "
                 "established."),
        "paths": ('*Health/healthdb.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, \
    get_sqlite_db_records, does_table_exist_in_db, \
    convert_cocoa_core_data_ts_to_utc


@artifact_processor
def connected_device_info_device_history(context):
    """
    Origin product types and OS builds of the objects in 'healthdb_secure.sqlite',
    with the earliest and latest objects.creation_date of each pair.
    """

    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'healthdb_secure.sqlite')
    data_list = []

    query = '''
    SELECT
        MIN(objects.creation_date),
        MAX(objects.creation_date),
        data_provenances.origin_product_type,
        source_id,
        data_provenances.origin_build
    FROM objects
    LEFT OUTER JOIN data_provenances ON objects.provenance ''' +\
        '''= data_provenances.ROWID
    WHERE data_provenances.origin_product_type != "iPhone0,0" AND ''' +\
        '''data_provenances.origin_product_type != "UnknownDevice"
    AND objects.creation_date > 0
    GROUP BY origin_product_type, origin_build
    ORDER BY creation_date;
    '''

    data_headers = (
        ('Earliest Record Added or Deleted', 'datetime'),
        ('Latest Record Added or Deleted', 'datetime'),
        'Origin Product Type', 'Device Model', 'Source ID', 'Origin Build',
        'OS Version')

    db_records = get_sqlite_db_records(source_path, query)

    for record in db_records:
        start_timestamp = convert_cocoa_core_data_ts_to_utc(record[0])
        end_timestamp = convert_cocoa_core_data_ts_to_utc(record[1])
        device_model = context.lookup_metadata('apple_device_id_to_model', record[2])
        os_version = context.get_apple_os_version(record[4], record[2])
        data_list.append(
            (start_timestamp, end_timestamp, record[2], device_model,
             record[3], record[4], os_version))

    return data_headers, data_list, source_path


@artifact_processor
def connected_device_info_consolidated_connected_device_history(context):
    """
    Origin product types of the objects in 'healthdb_secure.sqlite', with the
    earliest and latest objects.creation_date of each.
    """

    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'healthdb_secure.sqlite')
    data_list = []

    query = '''
    SELECT
        MIN(objects.creation_date),
        MAX(objects.creation_date),
        data_provenances.origin_product_type
    FROM objects
    LEFT OUTER JOIN data_provenances ON objects.provenance = ''' +\
        '''data_provenances.ROWID
    WHERE data_provenances.origin_product_type != "UnknownDevice" and ''' +\
        '''data_provenances.origin_product_type != "iPhone0,0" AND ''' +\
        '''objects.creation_date > 1
    GROUP BY data_provenances.origin_product_type
    ORDER BY creation_date;
    '''

    data_headers = (
        ('Earliest Record Added or Deleted', 'datetime'),
        ('Latest Record Added or Deleted', 'datetime'),
        'Origin Product Type', 'Device Model')

    db_records = get_sqlite_db_records(source_path, query)

    for record in db_records:
        start_timestamp = convert_cocoa_core_data_ts_to_utc(record[0])
        end_timestamp = convert_cocoa_core_data_ts_to_utc(record[1])
        device_model = context.lookup_metadata('apple_device_id_to_model', record[2])
        data_list.append(
            (start_timestamp, end_timestamp, record[2], device_model))

    return data_headers, data_list, source_path


@artifact_processor
def connected_device_information_current_device_info(context):
    """
    Rows of the device_context table of 'healthdb.sqlite'.
    """

    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'healthdb.sqlite')
    data_list = []

    query = '''
    SELECT
        device_context.date_modified,
        device_context.product_type_name,
        device_context.currentOS_name || " " || ''' +\
            '''device_context.currentOS_version As "OS Version"
    From device_context;
    '''

    data_headers = (
        ('Modified Time', 'datetime'), 'Product Type', 'Device Model',
        'OS Version')

    if does_table_exist_in_db(source_path, 'device_context'):
        db_records = get_sqlite_db_records(source_path, query)
        for record in db_records:
            mod_timestamp = convert_cocoa_core_data_ts_to_utc(record[0])
            device_model = context.lookup_metadata('apple_device_id_to_model', record[1])
            data_list.append(
                (mod_timestamp, record[1], device_model, record[2]))

    return data_headers, data_list, source_path
