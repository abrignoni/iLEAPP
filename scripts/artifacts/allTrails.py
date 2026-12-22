__artifacts_v2__ = {
    "allTrailsTrailDetails": {
        "name": "AllTrails - Trail Details",
        "description": "Trail records stored in the AllTrails app database, with each trail's "
                       "location, rating, length and difficulty.",
        "author": "@stark4n6",
        "creation_date": "2022-04-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "Each row is a trail record the app stored, with the location record linked to "
                 "that trail. A row does not show that the user viewed, saved or visited the "
                 "trail, and the coordinates are the trail's and not a position of the device. "
                 "Recorded activities are in AllTrails - Recordings. A trail is listed only when "
                 "it has a location record, a park area record and an activity statistics record. "
                 "It is listed once per combination of park area and activity statistics record; "
                 "every tested trail had one of each. The trail record's own times are not reported. The "
                 "Trail Difficulty labels (1 Easy, 3 Moderate, 5 Hard) are assigned by this module "
                 "and their source is not recorded; other values are shown as stored. Value 5 did "
                 "not occur on the tested images. Postal Code was empty on every tested row.",
        "paths": ('*/Documents/AllTrails.sqlite*'),
        "output_types": ["html", "tsv", "lava", "kml"],
        "artifact_icon": "map",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | AllTrails: Hike, Bike & Run 18.8.0 | 1 row",
            "jess_ios15": "iOS 15.0.2 | AllTrails: Hike, Bike & Run 14.3.1 | 50 rows",
        }
    },
    "allTrailsUserInfo": {
        "name": "AllTrails - User Info",
        "description": "The AllTrails user record that is linked to the app's profile record, with "
                       "the profile's email and the user record's location.",
        "author": "@stark4n6",
        "creation_date": "2022-04-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "Only a user record that has both a linked profile record and a linked location "
                 "record is listed. The user table also holds records that are not linked to the "
                 "profile, and they are not reported: 14 of 15 on iphone11_ios17, of which 13 carry "
                 "the same remote ID as the profile's user and 1 is another user, and 41 of 42 on "
                 "jess_ios15, across 19 other remote IDs. Creation Timestamp is ZUSER.ZCREATIONTIME, "
                 "shown in UTC. On iphone11_ios17 every user record with the profile's remote ID "
                 "stores the same value, so it is not the time each local record was written. Which "
                 "event it marks is not established. The location columns come from the location "
                 "record linked to the user. What that location represents is not established, and "
                 "nothing shows it is a recorded position of the device.",
        "paths": ('*/Documents/AllTrails.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | AllTrails: Hike, Bike & Run 18.8.0 | 1 row",
            "jess_ios15": "iOS 15.0.2 | AllTrails: Hike, Bike & Run 14.3.1 | 1 row",
        }
    },
    "allTrailsRecordings": {
        "name": "AllTrails - Recordings",
        "description": "Activities recorded in AllTrails (track records), with start, stop, distance, "
                       "duration and whether the recording is linked to the app's profile.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "One row per ZTRACK record. A row does not show that the activity was recorded on "
                 "this device. Whether the app also stores recordings synced from the account is not "
                 "established. Recording Start and Recording Stop are the earliest "
                 "ZDATETIMESTART and the latest ZDATETIMESTOP of the track's segments, in UTC. They "
                 "are empty when the segments store none, as on jess_ios15. First Point Time and "
                 "Last Point Time are the times stored with the track points, read as described in "
                 "AllTrails - Track Points, and are empty when the points carry none, as on "
                 "iphone11_ios17. On iphone11_ios17 two geotagged photos in the phone's own library, "
                 "one for each of two recordings, were taken within about a meter of the recorded "
                 "path and between its start and stop when these are read as UTC. The map record's creation time is not reported, because it is not "
                 "one kind of time: on iphone11_ios17 it was exactly 4 or 5 hours before the start, "
                 "and on jess_ios15 it fell seconds after the last point in UTC. Linked To Profile is "
                 "Yes when the recording's map record points to the app's profile record "
                 "(ZMAP.ZPROFILE) or its user has the same remote ID as the profile, No when it "
                 "points to another profile or user, and Not recorded when the map names no profile and its "
                 "user has no remote ID, or the track has no map record. All seven tested recordings "
                 "are Yes. "
                 "It does not show who carried the device. The database can also hold track maps of "
                 "other users with no track record (10 on jess_ios15); those are not listed. "
                 "Distance is in meters: on the seven tested recordings the length of the decoded "
                 "path was within 1 percent of it. Average Speed is distance over moving time, in "
                 "meters per second, on the same seven. Elevation, calories, maximum speed and map "
                 "photos are not reported.",
        "paths": ('*/Documents/AllTrails.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | AllTrails: Hike, Bike & Run 18.8.0 | 6 rows",
            "jess_ios15": "iOS 15.0.2 | AllTrails: Hike, Bike & Run 14.3.1 | 1 row",
        }
    },
    "allTrailsTrackPoints": {
        "name": "AllTrails - Track Points",
        "description": "Coordinates of the activities recorded in AllTrails, in stored order (segment, "
                       "then position in the segment), with a time for each point where the app "
                       "stored one.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "One row per point of a track segment (ZLINETIMEDSEGMENT.ZPOINTSDATA, an encoded "
                 "polyline with five decimal places). Track ID matches the same column in AllTrails - "
                 "Recordings. Point Time is filled only where the segment also stores "
                 "ZNDIMENSIONALDATA and every coordinate in it equals the one in ZPOINTSDATA; it "
                 "is the fourth of the six values stored per point, read as Unix time in hundredths "
                 "of a second and shown as UTC. That layout is worked out from the data and not from "
                 "AllTrails documentation: on jess_ios15 the 620 times all rise and span 3,133 "
                 "seconds against a stored total time of 3,142, and the last one is 12 seconds before "
                 "the creation time of the recording's map record. No second source shows that the "
                 "stored value is UTC and not the device's local clock. A point with no Point Time "
                 "has no time shown for it; the recording's start and stop are in AllTrails - "
                 "Recordings and no time is worked out from them. The stored fraction of a second is "
                 "not shown. Segment and Point are counts made by this module, starting at 1, in "
                 "stored order. The segment table "
                 "has elevation columns (ZINDEXEDELEVATIONDATA holds data on iphone11_ios17) and the "
                 "point data on jess_ios15 holds other values. Their scale and meaning are not "
                 "established, so they are not reported. Linked To Profile is "
                 "explained in AllTrails - Recordings. In the KML each point's description gives its "
                 "Recording Name when it has one, its Track ID, Segment and Point. A point with no "
                 "Point Time is named by its Recording Name, or by its Track ID when the recording "
                 "has no name. Two recordings can share a name, and the Track ID tells them apart.",
        "paths": ('*/Documents/AllTrails.sqlite*',),
        "output_types": "all",
        "kml_columns": ("Recording Name", "Track ID", "Segment", "Point"),
        "artifact_icon": "map-pin",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | AllTrails: Hike, Bike & Run 18.8.0 | 5682 rows",
            "jess_ios15": "iOS 15.0.2 | AllTrails: Hike, Bike & Run 14.3.1 | 620 rows",
        }
    }
}

from scripts.ilapfuncs import (artifact_processor, get_file_path, get_sqlite_db_records, logfunc,
                               convert_cocoa_core_data_ts_to_utc, convert_unix_ts_to_utc)

@artifact_processor
def allTrailsTrailDetails(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "AllTrails.sqlite")
    data_list = []

    query = '''
    SELECT 
        ZTRAIL.ZNAME,
        ZTRAIL.ZROUTETYPENAME,
        CASE ZACTIVITYSTATS.ZDIFFICULTY
            WHEN 1 THEN 'Easy'
            WHEN 3 THEN 'Moderate'
            WHEN 5 THEN 'Hard'
            ELSE ZACTIVITYSTATS.ZDIFFICULTY
        END,
        ZTRAIL.ZRATING,
        ZTRAIL.ZREVIEWCOUNT,
        ZTRAIL.ZLENGTH AS "Length (Meters)",
        ZTRAIL.ZELEVATIONGAIN AS "Elevation Gain (Meters)",
        ZLOCATION.ZLATITUDE,
        ZLOCATION.ZLONGITUDE,
        ZLOCATION.ZCITY,
        ZLOCATION.ZREGION,
        ZLOCATION.ZREGIONNAME,
        ZLOCATION.ZPOSTALCODE,
        ZLOCATION.ZCOUNTRY,
        ZLOCATION.ZCOUNTRYNAME,
        ZPARKAREA.ZNAME AS "Park Area Name"
    FROM ZLOCATION
    JOIN ZTRAIL ON ZLOCATION.Z_PK = ZTRAIL.ZLOCATION
    JOIN ZPARKAREA ON ZTRAIL.Z_PK = ZPARKAREA.ZTRAIL
    JOIN ZACTIVITYSTATS ON ZTRAIL.Z_PK = ZACTIVITYSTATS.ZTRAIL
    '''

    data_headers = (
        'Trail Name', 
        'Route Type', 
        'Trail Difficulty', 
        'Rating',
        'Review Count',
        'Length (Meters)', 
        'Elevation Gain (Meters)', 
        'Latitude', 
        'Longitude', 
        'City', 
        'State/Region', 
        'State/Region Name', 
        'Postal Code', 
        'Country', 
        'Country Name', 
        'Park Area Name'
        )
    
    data_list = list( get_sqlite_db_records(source_path, query) )

    return data_headers, data_list, source_path


@artifact_processor
def allTrailsUserInfo(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, "AllTrails.sqlite")
    data_list = []

    query = '''
    SELECT 
        ZUSER.ZCREATIONTIME,
        ZUSER.ZFIRSTNAME,
        ZUSER.ZLASTNAME,
        ZUSER.ZUSERNAME,
        ZPROFILE.ZEMAIL,
        ZUSER.ZREFERRALLINK,
        ZLOCATION.ZLATITUDE,
        ZLOCATION.ZLONGITUDE,
        ZLOCATION.ZCITY,
        ZLOCATION.ZREGION,
        ZLOCATION.ZREGIONNAME,
        ZLOCATION.ZCOUNTRY,
        ZLOCATION.ZCOUNTRYNAME,
        ZLOCATION.ZPOSTALCODE
    FROM ZUSER
    INNER JOIN ZPROFILE ON ZUSER.Z_PK = ZPROFILE.ZUSER
    INNER JOIN ZLOCATION ON ZUSER.ZLOCATION = ZLOCATION.Z_PK
    '''

    data_headers = (
        ('Creation Timestamp', 'datetime'), 
        'First Name', 
        'Last Name', 
        'User Name', 
        'Email', 
        'Referral Link', 
        'Latitude', 
        'Longitude', 
        'City', 
        'Region', 
        'Region Name', 
        'Country', 
        'Country Name', 
        'Postal Code'
        )

    db_records = get_sqlite_db_records(source_path, query)    

    for record in db_records:
        creation_timestamp = convert_cocoa_core_data_ts_to_utc(record[0])
        data_list.append(
            (creation_timestamp, record[1], record[2], record[3], record[4], record[5], record[6], 
             record[7], record[8], record[9], record[10], record[11], record[12], record[13])
        )

    return data_headers, data_list, source_path


def _decode_deltas(text, width):
    """Running totals of an encoded polyline string holding width values per point.

    The string is the polyline format Google documents: each number is a delta, zigzag encoded
    in groups of five bits, each stored as a character 63 above its value. Raises ValueError
    when the string ends inside a number or a point, or holds a character outside the format.
    """
    points = []
    totals = [0] * width
    column = shift = number = 0
    for character in text:
        group = ord(character) - 63
        if not 0 <= group < 64:
            raise ValueError('character outside the polyline format')
        number |= (group & 0x1f) << shift
        if group & 0x20:
            shift += 5
            continue
        totals[column] += ~(number >> 1) if number & 1 else number >> 1
        shift = number = 0
        column += 1
        if column == width:
            points.append(tuple(totals))
            column = 0
    if shift or column:
        raise ValueError('the encoded points end early')
    return points


def _segment_points(track_id, points_data, dimensions_data):
    """(Unix time or None, latitude, longitude) for each point of a segment."""
    try:
        points = _decode_deltas(points_data or '', 2)
    except ValueError as ex:
        logfunc(f'AllTrails: a segment of track {track_id} was not decoded: {ex}')
        return []
    times = [None] * len(points)
    if dimensions_data:
        try:
            dimensions = _decode_deltas(dimensions_data, 6)
        except ValueError as ex:
            dimensions = []
            logfunc(f'AllTrails: the point times of track {track_id} were not decoded: {ex}')
        if [values[:2] for values in dimensions] == points:
            times = [values[3] // 100 for values in dimensions]
        elif dimensions:
            logfunc(f'AllTrails: the point times of track {track_id} are not shown, their '
                    'coordinates differ from the track points')
    return [(time, latitude / 1e5, longitude / 1e5)
            for time, (latitude, longitude) in zip(times, points)]


def _track_segments(source_path):
    """Segment points by track primary key, each track's segments in their stored order."""
    segments = {}
    for track_id, points_data, dimensions_data in get_sqlite_db_records(source_path, '''
            SELECT ZTRACK, ZPOINTSDATA, ZNDIMENSIONALDATA
            FROM ZLINETIMEDSEGMENT
            ORDER BY ZTRACK, ZSEQUENCENUM, Z_PK'''):
        segments.setdefault(track_id, []).append(
            _segment_points(track_id, points_data, dimensions_data))
    return segments


# A NULL on either side of a comparison is not a match, so a map that names no profile and no
# user is neither Yes nor No.
_TRACK_QUERY = '''
    SELECT
        ZTRACK.Z_PK,
        MIN(ZLINETIMEDSEGMENT.ZDATETIMESTART),
        MAX(ZLINETIMEDSEGMENT.ZDATETIMESTOP),
        COALESCE(ZMAP.ZNAME, ZTRACK.ZNAME),
        (SELECT ZUID FROM ZATTRIBUTE WHERE ZATTRIBUTE.Z_PK = ZMAP.ZACTIVITY),
        ZTRACK.ZDISTANCETOTAL,
        ZTRACK.ZTIMETOTAL,
        ZTRACK.ZTIMEMOVING,
        ZTRACK.ZSPEEDAVERAGE,
        CASE
            WHEN ZMAP.ZPROFILE IN (SELECT Z_PK FROM ZPROFILE)
                OR ZUSER.ZREMOTEID IN (SELECT ZREMOTEID FROM ZPROFILE WHERE ZREMOTEID IS NOT NULL)
                THEN 'Yes'
            WHEN ZMAP.ZPROFILE IS NULL AND ZUSER.ZREMOTEID IS NULL THEN 'Not recorded'
            ELSE 'No'
        END,
        ZUSER.ZUSERNAME
    FROM ZTRACK
    LEFT JOIN ZMAP ON ZTRACK.ZMAP = ZMAP.Z_PK
    LEFT JOIN ZUSER ON ZMAP.ZUSER = ZUSER.Z_PK
    LEFT JOIN ZLINETIMEDSEGMENT ON ZLINETIMEDSEGMENT.ZTRACK = ZTRACK.Z_PK
    GROUP BY ZTRACK.Z_PK
'''


@artifact_processor
def allTrailsRecordings(context):
    data_headers = (
        ('Recording Start', 'datetime'),
        ('Recording Stop', 'datetime'),
        ('First Point Time', 'datetime'),
        ('Last Point Time', 'datetime'),
        'Recording Name',
        'Activity',
        'Distance (Meters)',
        'Total Time (Seconds)',
        'Moving Time (Seconds)',
        'Average Speed (Meters per Second)',
        'Track Points',
        'Linked To Profile',
        'Map User Name',
        'Track ID'
        )
    data_list = []
    source_path = get_file_path(context.get_files_found(), "AllTrails.sqlite")
    if not source_path:
        return data_headers, data_list, ''

    segments = _track_segments(source_path)
    for row in get_sqlite_db_records(source_path, _TRACK_QUERY):
        points = [point for segment in segments.get(row[0], []) for point in segment]
        times = [point[0] for point in points if point[0] is not None]
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(row[1]),
            convert_cocoa_core_data_ts_to_utc(row[2]),
            convert_unix_ts_to_utc(min(times)) if times else '',
            convert_unix_ts_to_utc(max(times)) if times else '',
            *row[3:9], len(points), row[9], row[10], row[0]))

    return data_headers, data_list, source_path


@artifact_processor
def allTrailsTrackPoints(context):
    # Point Time stays the only datetime column: the KML labels each point with the first
    # datetime in its row, and a recording's start is not the time of its points.
    data_headers = (
        ('Point Time', 'datetime'),
        'Latitude',
        'Longitude',
        'Recording Name',
        'Track ID',
        'Segment',
        'Point',
        'Linked To Profile'
        )
    data_list = []
    source_path = get_file_path(context.get_files_found(), "AllTrails.sqlite")
    if not source_path:
        return data_headers, data_list, ''

    segments = _track_segments(source_path)
    for row in get_sqlite_db_records(source_path, _TRACK_QUERY):
        for segment_number, segment in enumerate(segments.get(row[0], []), 1):
            for point_number, (time, latitude, longitude) in enumerate(segment, 1):
                data_list.append((
                    convert_unix_ts_to_utc(time) if time is not None else '',
                    latitude, longitude, row[3], row[0], segment_number, point_number, row[9]))

    return data_headers, data_list, source_path
