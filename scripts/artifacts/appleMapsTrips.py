__artifacts_v2__ = {
    "appleMapsTrips": {
        "name": "Apple Maps Trips (routined)",
        "description": "Examines the ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO and "
                       "ZRTLEARNEDLOCATIONOFINTERESTVISITMO tables from the routined (Significant "
                       "Locations) cache, not the Apple Maps app. The Google Maps Link column "
                       "holds the origin and destination coordinates as text, written by this "
                       "module from the joined visit rows; it is not a stored value. Reference: "
                       "Ian Whiffin, 'Locations, Locations, Locations', "
                       "https://doubleblak.com/blogPost.php?k=Locations",
        "author": "ogmini, Claude",
        "creation_date": "2026-03-04",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Origin Uncertainty and Destination Uncertainty are ZLOCATIONHORIZONTALUNCERTAINTY of the"
                 " joined visit rows, as stored. A table without that column is read from "
                 "ZLOCATIONUNCERTAINTY, as on hickman_ios13 (iOS 13.3.1). The unit is not established "
                 "here. A cell is blank when no visit row joins or no value is stored. "
                 "ZPREDOMINANTMOTIONACTIVITYTYPE is shown as stored, and what its values mean is not "
                 "established. The post named in the description says '4 appears to be car whereas 1 "
                 "appears to be walking', but on abe_ios16 15 of the 18 trips with value 1 cover more than"
                 " 50 km at more than 200 km/h, averaged over the straight line between the two places. A "
                 "start or end time stored as a negative number is shown blank. On each of the 20 images "
                 "in sample_data that have trips, the trip that ends first has the start -63114076800, "
                 "which is Foundation's Date.distantPast "
                 "(https://github.com/swiftlang/swift-foundation/blob/d113ddb6afeda3ca33ee8ad4a113ecd2b9c51371/Sources/FoundationEssentials/Date.swift#L161),"
                 " and names an origin visit that has no row in Local.sqlite. On the images in sample_data"
                 " the trips come from Local.sqlite. Cloud-V2.sqlite keeps trips in another table, "
                 "ZRTLEARNEDTRANSITIONMO. Routined Learned Trips (Cloud-V2.sqlite) reports them and says "
                 "which have the same start and end as a trip here."),
        "paths": ('*/Library/Caches/com.apple.routined/Local.sqlite*',
                  '*/Library/Caches/com.apple.routined/Cloud-V2.sqlite*'),
        "output_types": ["html", "tsv", "lava"],
        "html_columns": ["Google Maps Link"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows, Local.sqlite is not a readable database",
            "dexter_ios18": "iOS 18.3.2 | 206 rows",
            "felix_ios17": "iOS 17.6.1 | 45 rows",
            "fsfull002_ios17": "iOS 17.1 | 25 rows",
            "hc_ios18_7": "iOS 18.7.8 | 22 rows",
            "iphone11_ios17": "iOS 17.3 | 155 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 242 rows",
            "abe_ios16": "iOS 16.5 | 370 rows",
            "felix23_ios16": "iOS 16.5 | 28 rows",
            "hickman_ios13": "iOS 13.3.1 | 13 rows",
            "hickman_ios14": "iOS 14.3 | 81 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 23 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 15 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 12 rows",
            "hc_ios17_2": "iOS 17.2.1 | 79 rows",
            "hc_ios26": "iOS 26.5.2 | 40 rows",
            "hickman_ios15": "iOS 15.3.1 | 112 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 81 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 23 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 179 rows",
        }
    },
    "appleMapsSignificantLocations": {
        "name": "Significant Locations Visits (routined)",
        "description": "Significant Location visits from the routined caches "
                       "(ZRTLEARNEDLOCATIONOFINTERESTVISITMO in Local.sqlite and Cloud-V2.sqlite), "
                       "with entry and exit times, coordinates and uncertainty; "
                       "the Google Maps Link column repeats the coordinates as text and is not a stored value.",
        "author": "ogmini, Claude",
        "creation_date": "2026-03-04",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("On the images in sample_data the rows come from Local.sqlite, and this table is empty in"
                 " every Cloud-V2.sqlite found there. Cloud-V2.sqlite keeps visits in ZRTLEARNEDVISITMO, "
                 "which can hold visits not shown here: 60 on abe_ios16, 60 on otto_ios17 and 10 on "
                 "jess_ios15 (no rows here). Routined Learned Visits (Cloud-V2.sqlite) reports that table."
                 " Uncertainty is ZLOCATIONHORIZONTALUNCERTAINTY as stored, or ZLOCATIONUNCERTAINTY when "
                 "the table has no such column, as on hickman_ios13 (iOS 13.3.1). Its unit is not "
                 "established here. Entry DateTime and Exit DateTime are ZENTRYDATE and ZEXITDATE. Created"
                 " Datetime is ZCREATIONDATE, and the event it marks is not established. On every visit on"
                 " the images in sample_data it is at or after the exit time, so it should not be read as "
                 "a visit time."),
        "paths": ('*/Library/Caches/com.apple.routined/Local.sqlite*',
                  '*/Library/Caches/com.apple.routined/Cloud-V2.sqlite*'),
        "output_types": ["html", "tsv", "lava", "kml"],
        "html_columns": ["Google Maps Link"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows, Local.sqlite is not a readable database",
            "dexter_ios18": "iOS 18.3.2 | 206 rows",
            "felix_ios17": "iOS 17.6.1 | 45 rows",
            "fsfull002_ios17": "iOS 17.1 | 25 rows",
            "hc_ios18_7": "iOS 18.7.8 | 22 rows",
            "iphone11_ios17": "iOS 17.3 | 155 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 242 rows",
            "abe_ios16": "iOS 16.5 | 370 rows",
            "felix23_ios16": "iOS 16.5 | 28 rows",
            "hickman_ios13": "iOS 13.3.1 | 13 rows",
            "hickman_ios14": "iOS 14.3 | 81 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 23 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 15 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 12 rows",
            "hc_ios17_2": "iOS 17.2.1 | 79 rows",
            "hc_ios26": "iOS 26.5.2 | 40 rows",
            "hickman_ios15": "iOS 15.3.1 | 112 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 81 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 23 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 179 rows",
        }
    },
    "appleMapsSignificantLocationsVisits": {
        "name": "Significant Locations (routined)",
        "description": ("Learned places (ZRTLEARNEDPLACEMO) and ZRTLEARNEDLOCATIONOFINTERESTMO records from the "
                 "routined caches, one row each. For the second kind only the coordinates and the creation"
                 " date are reported. The two kinds are not joined to each other and one place can have a "
                 "row of each kind, so the row count is not a count of places. Each ZRTLEARNEDPLACEMO row "
                 "is joined to the map item its ZMAPITEM value names (ZRTMAPITEMMO.Z_PK), which gives the "
                 "name, category and coordinates, and to that map item's address row. Device Model is the "
                 "model of the device record a learned place names, which need not be the phone examined. "
                 "Created DateTime is the ZCREATIONDATE or ZPLACECREATIONDATE value of the record, and the"
                 " event it marks is not established. The Google Maps Link column repeats the coordinates "
                 "as text and is not a stored value."),
        "author": "ogmini, Claude",
        "creation_date": "2026-03-04",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Every learned place is reported. One with no map item row has no name, category, address"
                 " or coordinates here, only its creation date and, when stored, the device model, and one"
                 " whose map item has no address row has blank address columns. On abe_ios16 and "
                 "otto_ios17 the learned place rows came from Cloud-V2.sqlite (211 and 161) and the "
                 "ZRTLEARNEDLOCATIONOFINTERESTMO rows from Local.sqlite (191 and 140). Device Model is the"
                 " ZDEVICEMODEL value, as stored, of the device record the learned place names. That "
                 "record can be another device's (on otto_ios17 the 161 places are split 84 and 77 between"
                 " two iPhone models), so a row does not by itself show that this phone was there. It does"
                 " not show that the device named was there either: 66 of the 1,018 learned places on the "
                 "images in sample_data have no visit row in the store. This report does not say which "
                 "record is the phone examined. Several device records can hold one model. On "
                 "hickman_ios15 the learned places name three records of the same model. Device Model is "
                 "blank on the 15 learned places on dexter_ios18, felix_ios17 and wilkerson_iphone16_ios26"
                 " that name no device record, and on every ZRTLEARNEDLOCATIONOFINTERESTMO row, because "
                 "that table has no device column. Created DateTime should not be read as a visit time: "
                 "191 of 191 ZRTLEARNEDLOCATIONOFINTERESTMO records on abe_ios16 and 118 of 119 on "
                 "dexter_ios18 were created after the first visit linked to them had ended. "
                 "ZRTLEARNEDLOCATIONOFINTERESTMO stores more than this report shows. On every image in "
                 "sample_data with such rows it also holds an uncertainty and an expiration date. On "
                 "hc_ios26 and wilkerson_iphone16_ios26 it also holds a map item name and address values. "
                 "A blank name or address on those rows does not mean that none is stored. Category is "
                 "blank on the iOS 13 to 16 images in sample_data because ZRTMAPITEMMO has no ZCATEGORY "
                 "column there."),
        "paths": ('*/Library/Caches/com.apple.routined/Local.sqlite*',
                  '*/Library/Caches/com.apple.routined/Cloud-V2.sqlite*'),
        "output_types": ["html", "tsv", "lava", "kml"],
        "html_columns": ["Google Maps Link"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows, Local.sqlite is not a readable database",
            "dexter_ios18": "iOS 18.3.2 | 253 rows",
            "felix_ios17": "iOS 17.6.1 | 50 rows",
            "fsfull002_ios17": "iOS 17.1 | 9 rows",
            "hc_ios18_7": "iOS 18.7.8 | 19 rows",
            "iphone11_ios17": "iOS 17.3 | 160 rows",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 301 rows",
            "abe_ios16": "iOS 16.5 | 402 rows",
            "felix23_ios16": "iOS 16.5 | 22 rows",
            "hickman_ios13": "iOS 13.3.1 | 13 rows",
            "hickman_ios14": "iOS 14.3 | 43 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 26 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 19 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 2 rows",
            "falken_ios26": "iOS 26.2.1 | 11 rows",
            "hc_ios17_2": "iOS 17.2.1 | 40 rows",
            "hc_ios26": "iOS 26.5.2 | 39 rows",
            "hickman_ios15": "iOS 15.3.1 | 63 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 118 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 26 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 240 rows",
        }
    }
}

import sqlite3

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc, null_absent_columns
from scripts.html_safe import esc

def _uncertainty_column(path):
    """The visit table's uncertainty column. iOS 13.3.1 has it under the second name only."""
    columns = [row[0] for row in get_sqlite_db_records(
        path, "SELECT name FROM pragma_table_info('ZRTLEARNEDLOCATIONOFINTERESTVISITMO')")]
    first, second = 'ZLOCATIONHORIZONTALUNCERTAINTY', 'ZLOCATIONUNCERTAINTY'
    return second if second in columns and first not in columns else first

def get_google_map_link(latitude_value, longitude_value):
    """Return the coordinates as escaped text.

    This was a live google.com/maps anchor. A report links to nothing outside its own
    folder, so the coordinates are reported as the data they are; an examiner who
    wants a map pastes them into one deliberately.
    """
    if latitude_value is None or longitude_value is None:
        return ""

    return f"{esc(latitude_value)}, {esc(longitude_value)}"

def get_google_dir_link(o_latitude_value, o_longitude_value, d_latitude_value, d_longitude_value):
    """Return the origin and destination as escaped text.

    Formerly a google.com/maps directions anchor; see get_google_map_link().
    """
    if o_latitude_value is None or o_longitude_value is None or d_latitude_value is None or d_longitude_value is None:
        return ""

    origin = f"{esc(o_latitude_value)}, {esc(o_longitude_value)}"
    destination = f"{esc(d_latitude_value)}, {esc(d_longitude_value)}"

    return f"From {origin} to {destination}"

@artifact_processor
def appleMapsTrips(context):
    files_found = context.get_files_found()

    LocalDB = '' 
    LocalDB_found = []

    data_list = []
    
    for file_found in files_found:
        file_found = str(file_found)
        
        if file_found.endswith('.sqlite'):   # skip -wal/-shm/-journal sidecar files
            LocalDB_found.append(str(file_found))
        
    for i in range(len(LocalDB_found)):
        LocalDB = LocalDB_found[i]
        
        uncertainty = _uncertainty_column(LocalDB)
        all_rows = get_sqlite_db_records(LocalDB, null_absent_columns(LocalDB, f'''
        SELECT 
        CASE 
            WHEN trip.ZSTARTDATE < 0 THEN NULL 
            ELSE datetime(trip.ZSTARTDATE + 978307200, 'unixepoch') END as StartDateTime, 
        CASE 
            WHEN trip.ZSTOPDATE < 0 THEN NULL 
            ELSE  datetime(trip.ZSTOPDATE + 978307200, 'unixepoch') END as EndDateTime, 
        orig.ZLOCATIONLATITUDE as OriginLatitude, orig.ZLOCATIONLONGITUDE as OriginLongitude, dest.ZLOCATIONLATITUDE as DestinationLatitude, dest.ZLOCATIONLONGITUDE as DestinationLongitude,
        orig.{uncertainty} as OriginUncertainty, dest.{uncertainty} as DestinationUncertainty,
        trip.ZPREDOMINANTMOTIONACTIVITYTYPE
        FROM ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO as trip LEFT OUTER JOIN
        ZRTLEARNEDLOCATIONOFINTERESTVISITMO as orig
        on trip.ZVISITIDENTIFIERORIGIN = orig.ZIDENTIFIER LEFT OUTER JOIN
        ZRTLEARNEDLOCATIONOFINTERESTVISITMO as dest
        on trip.ZVISITIDENTIFIERDESTINATION = dest.ZIDENTIFIER
        '''))
        for row in all_rows:
            row = list(row)

            link = get_google_dir_link(row[2], row[3], row[4], row[5])
            data_list.append((row[0], row[1], row[2], row[3], row[6], row[4], row[5], row[7], row[8], link,
                              context.get_relative_path(LocalDB)))

    data_headers = (('Start DateTime', 'datetime'), ('End DateTime', 'datetime'), ('Origin Latitude', 'latitude'), ('Origin Longitude', 'longitude'), ('Origin Uncertainty', 'number'), ('Destination Latitude', 'latitude'), ('Destination Longitude', 'longitude'), ('Destination Uncertainty', 'number'), 'ZPREDOMINANTMOTIONACTIVITYTYPE', 'Google Maps Link','Source File')
    return data_headers, data_list, '\n'.join(LocalDB_found)

@artifact_processor
def appleMapsSignificantLocationsVisits(context):
    files_found = context.get_files_found()

    LocalDB = '' 
    LocalDB_found = []

    data_list = []
    
    for file_found in files_found:
        file_found = str(file_found)
        
        if file_found.endswith('.sqlite'):   # skip -wal/-shm/-journal sidecar files
            LocalDB_found.append(str(file_found))
        
    for i in range(len(LocalDB_found)):
        LocalDB = LocalDB_found[i]
        
        # Read on its own, so a missing or damaged device table costs no place.
        models = {}
        try:
            models.update(get_sqlite_db_records(LocalDB, 'SELECT Z_PK, ZDEVICEMODEL FROM ZRTDEVICEMO'))
        except sqlite3.DatabaseError as ex:
            logfunc(f'{context.get_relative_path(LocalDB)}: device records could not be read in full: {ex}')

        all_rows = get_sqlite_db_records(LocalDB, null_absent_columns(LocalDB, '''
        SELECT m.ZNAME, m.ZCATEGORY,
            NULLIF(TRIM(COALESCE(a.ZSUBTHOROUGHFARE, '') || ' ' || COALESCE(a.ZTHOROUGHFARE, '')), '') as Address, a.ZLOCALITY, a.ZADMINISTRATIVEAREA, a.ZADMINISTRATIVEAREACODE, 
            a.ZCOUNTRY, a.ZPOSTALCODE, a.ZSUBLOCALITY, a.ZAREASOFINTEREST, m.ZLATITUDE, m.ZLONGITUDE, 
            datetime(p.ZCREATIONDATE + 978307200, 'unixepoch') as CreationDateTime, p.ZDEVICE
        FROM ZRTLEARNEDPLACEMO as p LEFT JOIN
        ZRTMAPITEMMO as m on m.Z_PK = p.ZMAPITEM LEFT JOIN
        ZRTADDRESSMO as a on a.ZMAPITEM = p.ZMAPITEM
        '''))
        for row in all_rows:
            row = list(row)

            data_list.append((row[0],row[1],row[2],row[3],row[4],row[5],row[6],row[7],row[8],row[9],row[10],row[11], get_google_map_link(row[10], row[11]),row[12],models.get(row[13]),context.get_relative_path(LocalDB)))

        all_rows = get_sqlite_db_records(LocalDB, null_absent_columns(LocalDB, '''
        SELECT NULL,NULL,NULL,NULL, NULL, NULL, NULL, NULL, NULL, NULL, p.ZLOCATIONLATITUDE, p.ZLOCATIONLONGITUDE, 
            datetime(p.ZPLACECREATIONDATE + 978307200, 'unixepoch') as CreationDateTime
        FROM ZRTLEARNEDLOCATIONOFINTERESTMO as p
        '''))
        for row in all_rows:
            row = list(row)

            data_list.append((row[0],row[1],row[2],row[3],row[4],row[5],row[6],row[7],row[8],row[9],row[10],row[11], get_google_map_link(row[10], row[11]),row[12],None,context.get_relative_path(LocalDB)))

    data_headers = ('Significant Location Name', 'Category', 'Address','City', 'State', 'State-Abbrev',  'Country', 'Zip Code', 'ZSUBLOCALITY', 'ZAREASOFINTEREST', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Google Maps Link', ('Created DateTime','datetime'), 'Device Model (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(LocalDB_found)

@artifact_processor
def appleMapsSignificantLocations(context):
    files_found = context.get_files_found()

    LocalDB = '' 
    LocalDB_found = []

    data_list = []
    
    for file_found in files_found:
        file_found = str(file_found)
        
        if file_found.endswith('.sqlite'):   # skip -wal/-shm/-journal sidecar files
            LocalDB_found.append(str(file_found))
        
    for i in range(len(LocalDB_found)):
        LocalDB = LocalDB_found[i]
        
        uncertainty = _uncertainty_column(LocalDB)
        all_rows = get_sqlite_db_records(LocalDB, null_absent_columns(LocalDB, f'''
        SELECT  datetime(ZENTRYDATE + 978307200, 'unixepoch') as EntryDate,  
                datetime(ZEXITDATE + 978307200, 'unixepoch') as ExitDate, 
                datetime(ZCREATIONDATE + 978307200, 'unixepoch') as CreatedDateTime, 
                ZLOCATIONLATITUDE, ZLOCATIONLONGITUDE, {uncertainty}  
        FROM ZRTLEARNEDLOCATIONOFINTERESTVISITMO
        '''))
        for row in all_rows:
            row = list(row)

            data_list.append((row[0],row[1],row[2],row[3],row[4],row[5], get_google_map_link(row[3], row[4]), context.get_relative_path(LocalDB)))

    data_headers = (('Entry DateTime','datetime'), ('Exit DateTime','datetime'), ('Created Datetime','datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Uncertainty', 'Google Maps Link', 'Source File')
    return data_headers, data_list, '\n'.join(LocalDB_found)