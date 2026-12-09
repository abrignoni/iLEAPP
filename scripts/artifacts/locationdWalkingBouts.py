__artifacts_v2__ = {
    "locationdWalkingBouts": {
        "name": "Walking Bouts (locationd ColdStorage)",
        "description": "Rows of MobilityBoutMetricsHistory in locationd's cold_encryptedB.db: the start "
                       "and end of each walking bout with its step count and the walking speed, step "
                       "length, double support and walking asymmetry estimated for it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-09",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "Start Time and End Time are startTime and endTime, Cocoa seconds converted to "
                 "UTC; the stored fraction of a second is dropped. The four metrics are the Mobility metrics Apple describes in Measuring "
                 "Walking Quality Through iPhone Mobility Metrics (May 2022): estimated from "
                 "iPhone motion sensors over bouts of valid walking on flat ground, not while "
                 "running or walking uphill, most accurate with the phone in a pocket or on a "
                 "belt. On otto_ios17 and hill_iphone15pro_ios26 every bout's walking speed, step "
                 "length, double support and walking asymmetry that also exists in the Health "
                 "database (healthdb_secure.sqlite) is a Health quantity sample with the same "
                 "start and end and an equal value (walking speed on 932 of 932 and 486 of 490 "
                 "matched samples), and on each image every such sample came from a single iPhone "
                 "product type. Health stores double support and asymmetry as fractions; this table, and "
                 "these columns, store them as 0 to 100. Units of Walking Speed (metres per "
                 "second) and Step Length (metres) follow from that equality. This table holds "
                 "more bouts than Health: on otto_ios17 932 of 3,539 bouts had a matching Health "
                 "sample and on hill_iphone15pro_ios26 486 of 1,677, and of the bouts with no "
                 "match 718 and 322 did not start inside any Health step sample. Each metric has "
                 "its own rejection status, reported as stored, except step length's, which equalled "
                 "the walking speed status on all 13,713 bouts of the images checked and is not "
                 "shown. Walking Speed Rejection Status and Double Support Rejection Status were "
                 "identical on both bouts of hc_ios26 and differed on 436 of the 13,713. Every bout with a matching Health "
                 "sample had walking speed status 0, but 296 bouts on otto_ios17 and 210 on "
                 "hill_iphone15pro_ios26 with status 0 had none, so the status does not show "
                 "whether a bout reached Health. On all 13 images Walking Speed, Step Length and "
                 "Double Support were stored as 0 only on bouts whose status for "
                 "that metric was not 0, and a stored 0 with a non-zero status is left blank in "
                 "these columns; Walking Asymmetry 0 with status 0 is a real value and is shown. "
                 "Device Side (as stored) held 0, 1 and 2 and Termination Reason (as stored) held "
                 "1, 2 and 4 on the images checked; their meaning was not established. The table "
                 "held 6 to 94 days of bouts on the images checked (one day on hc_ios26), and on "
                 "otto_ios17 and hill_iphone15pro_ios26 Health held older walking samples, so no bout before the first row is not a "
                 "finding. On 7 of the 13 images every bout was only in the -wal file. Not "
                 "reported: workoutType, which held 0 on every row; the user's height and weight, "
                 "which repeat on every row; and the gait algorithm's internal values (segment "
                 "rejection counts, entropy, Poincare and harmonicity measures). The other tables "
                 "in the file are not read: SmoothedGaitMetricsHistory (its values did not equal "
                 "Health's), VO2 max, heart rate recovery, stride calibration, elevation grade and "
                 "predicted walk distance, which held rows on at most two public images.",
        "paths": ('*/mobile/Library/locationd/ColdStorage/cold_encryptedB.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | 3539 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2388 rows",
            "dexter_ios18": "iOS 18.3.2 | 2108 rows",
            "iphone12_ios18": "iOS 18.7 | 1812 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1677 rows",
            "felix_ios17": "iOS 17.6.1 | 693 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 406 rows",
            "falken_ios26": "iOS 26.2.1 | 340 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 275 rows",
            "hc_ios18_7": "iOS 18.7.8 | 273 rows",
            "hc_ios27": "iOS 27.2 | 113 rows",
            "iphone14plus_ios18": "iOS 18.0 | 87 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows (no file matched)",
            "iphone11_ios17": "iOS 17.3 | 0 rows (no file matched)",
            "fsfull002_ios17": "iOS 17.1 | 0 rows (no file matched)",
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
