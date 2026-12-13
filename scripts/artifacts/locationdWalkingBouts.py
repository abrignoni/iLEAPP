__artifacts_v2__ = {
    "locationdWalkingBouts": {
        "name": "Walking Bouts (locationd)",
        "description": "Rows of MobilityBoutMetricsHistory in locationd's cold_encryptedB.db: the start "
                       "and end of each walking bout with its step count and the walking speed, step "
                       "length, double support and walking asymmetry estimated for it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "On hc_ios17_2, iphone11_ios17 and fsfull002_ios17 the database was under "
                 "root/Library/Caches/locationd/; on the other 12 images it was under "
                 "mobile/Library/locationd/ColdStorage/. Both are read. Start Time and End Time are "
                 "startTime and endTime, Cocoa seconds converted to UTC; "
                 "the stored fraction of a second is dropped. On otto_ios17 and hill_iphone15pro_ios26"
                 " every bout that also exists in the Health database (healthdb_secure.sqlite) has "
                 "Health quantity samples with exactly the same start and end and an equal walking "
                 "speed, step length, double support and walking asymmetry (walking speed on 932 of "
                 "932 and 485 of 485 matched bouts), and on each image those samples came from a "
                 "single iPhone product type. On those bouts the four metrics are the Mobility metrics"
                 " Apple describes in Measuring Walking Quality Through iPhone Mobility Metrics (May "
                 "2022). Apple says the values reported in HealthKit are estimated from iPhone motion "
                 "sensors over bouts of valid walking on flat ground and are not present while running"
                 " or hiking uphill, and that walking speed is most accurate with the phone in a "
                 "pocket or on a belt. Health stores double support and asymmetry as fractions; this "
                 "table, and these columns, store them as 0 to 100. Walking Speed and Step Length "
                 "equal the Health values; Apple's paper gives these metrics in metres per second and "
                 "metres, the column units are taken from it, and the store names no unit. This table "
                 "holds more bouts than Health: on otto_ios17 932 of 3,539 bouts and on "
                 "hill_iphone15pro_ios26 485 of 1,677 had a matching Health walking speed sample, and "
                 "of the bouts with none 718 and 322 did not start inside any Health step sample. Each"
                 " metric has its own rejection status, reported as stored, except step length's, "
                 "which equalled the walking speed status on all 18,262 bouts of the images checked "
                 "and is not shown. Walking Speed Rejection Status and Double Support Rejection Status"
                 " were identical on both bouts of hc_ios26 and differed on 577 of the 18,262. Every "
                 "bout with a matching Health walking speed sample had walking speed status 0, but 296"
                 " bouts on otto_ios17 and 211 on hill_iphone15pro_ios26 with status 0 had no Health "
                 "walking speed sample, so the status does not show whether a bout reached Health. On "
                 "all 15 images Walking Speed, Step Length and Double Support were stored as 0 only on"
                 " bouts whose status for that metric was not 0. A stored 0 with a non-zero status is "
                 "left blank in all four metric columns; a non-zero value is shown whatever its "
                 "status, so read each value with its status. Walking Asymmetry 0 with status 0 is "
                 "shown: Health held 0 for such bouts on both images compared. Device Side (as stored)"
                 " held 0, 1 and 2 and Termination Reason (as stored) held 1, 2 and 4 on the images "
                 "checked; their meaning was not established. Termination Reason held 1 on every "
                 "row of cookbook_ios1751, falken_ios26, fsfull002_ios17, hc_ios26 and "
                 "iphone14plus_ios18. The first and last bout were 6 to 252 days apart on 14 images, and hc_ios26 held two bouts on one day. On otto_ios17 and "
                 "hill_iphone15pro_ios26 Health held older walking samples; the absence of bouts "
                 "before the first row does not show there was no walking. On 8 of the 15 images every"
                 " bout was only in the -wal file. Not reported: workoutType, which held 0 on every "
                 "row; the user's height and weight, which took one or two values per image; and the "
                 "remaining columns (gait metric count, invalid grade percentage, boundary type, mean "
                 "cycle time, segment rejection counts, entropy, Poincare and harmonicity measures, "
                 "the height and weight flags, recordID and systemFields). SmoothedGaitMetricsHistory "
                 "is not read: on otto_ios17 and hill_iphone15pro_ios26 its values did not equal "
                 "Health's. The VO2 max, heart rate recovery, stride calibration, elevation grade and "
                 "predicted walk distance tables each held rows on at most three of the 15 images and "
                 "are not read.",
        "paths": ('*/mobile/Library/locationd/ColdStorage/cold_encryptedB.db*',
                  '*/root/Library/Caches/locationd/cold_encryptedB.db*'),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | 3539 rows",
            "iphone11_ios17": "iOS 17.3 | 3118 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2388 rows",
            "dexter_ios18": "iOS 18.3.2 | 2108 rows",
            "iphone12_ios18": "iOS 18.7 | 1812 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1677 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1174 rows",
            "felix_ios17": "iOS 17.6.1 | 693 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 406 rows",
            "fsfull002_ios17": "iOS 17.1 | 370 rows",
            "falken_ios26": "iOS 26.2.1 | 340 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 275 rows",
            "hc_ios18_7": "iOS 18.7.8 | 273 rows",
            "iphone14plus_ios18": "iOS 18.0 | 87 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
        },
    }
}

from scripts.ilapfuncs import (artifact_processor, convert_cocoa_core_data_ts_to_utc,
                               does_table_exist_in_db, get_sqlite_db_records, logfunc)

_QUERY = '''
SELECT startTime, endTime, stepCount,
       walkingSpeed, walkingSpeedRejectionStatus,
       stepLength, stepLengthRejectionStatus,
       doubleSupportPercentage, doubleSupportPercentageRejectionStatus,
       asymmetryPercentage, asymmetryPercentageRejectionStatus,
       deviceSide, terminationReason
FROM MobilityBoutMetricsHistory
ORDER BY startTime, id
'''


def _utc(cocoa):
    return convert_cocoa_core_data_ts_to_utc(cocoa) if cocoa is not None and cocoa > 0 else None


def _metric(value, status):
    """The stored value, blank when it is 0 and the metric's own rejection status is not 0."""
    if value is None or (value == 0 and status not in (0, None)):
        return ''
    return value


def _stored(value):
    return '' if value is None else value


@artifact_processor
def locationdWalkingBouts(context):
    data_list, sources = [], []
    for path in sorted(context.get_files_found(), key=str):
        if not str(path).endswith('cold_encryptedB.db'):
            continue
        if not does_table_exist_in_db(path, 'MobilityBoutMetricsHistory'):
            logfunc(f'Walking bouts: no MobilityBoutMetricsHistory in {context.get_relative_path(path)}')
            continue
        sources.append(str(path))
        for row in get_sqlite_db_records(path, _QUERY):
            data_list.append((_utc(row[0]), _utc(row[1]), _stored(row[2]),
                              _metric(row[3], row[4]), _metric(row[5], row[6]),
                              _metric(row[7], row[8]), _metric(row[9], row[10]),
                              _stored(row[4]), _stored(row[8]), _stored(row[10]),
                              _stored(row[11]), _stored(row[12])))
    headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), ('Step Count', 'number'),
               ('Walking Speed (m/s)', 'number'), ('Step Length (m)', 'number'),
               ('Double Support (%)', 'number'), ('Walking Asymmetry (%)', 'number'),
               'Walking Speed Rejection Status (as stored)',
               'Double Support Rejection Status (as stored)',
               'Walking Asymmetry Rejection Status (as stored)',
               'Device Side (as stored)', 'Termination Reason (as stored)')
    return headers, data_list, '\n'.join(sources)
