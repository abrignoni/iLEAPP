__artifacts_v2__ = {
    "health_other_samples": {
        "name": "Health - Other Samples",
        "description": "Samples of healthdb_secure.sqlite that no artifact of health.py lists, each with the "
                       "reason it is not listed there",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "Health & Fitness",
        "notes": "health.py lists samples by data_type: 2, 3, 5, 70, 118, 173 and 256 entirely; 7, 8 and 12 "
                 "when they have a quantity, an object and a provenance; 63 when the category value is not "
                 "0 or 1 and the origin product is a Watch; and any sample that is a workout. Every other "
                 "sample is listed here, with the reason, so this list follows health.py and changes when "
                 "health.py selects more. Data Type Name is the name health.py gives the type, blank for a "
                 "type health.py does not read; the number is kept as stored. Times are UTC from the Cocoa "
                 "values; Source Name comes from healthdb.sqlite when it is present. A row records a sample "
                 "the database holds, not what the user did at the time. Checked on a public iOS 17.3 full "
                 "file system image (112,073 rows: 111,488 of types health.py does not read, 585 sleep rows "
                 "health.py leaves out); also seen on a private sample. The other reasons are covered by "
                 "synthetic tests only.",
        "paths": ('*/mobile/Library/Health/healthdb_secure.sqlite*', '*/mobile/Library/Health/healthdb.sqlite*'),
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | healthdb_secure.sqlite | 112,073 rows"
        },
        "output_types": "standard",
        "artifact_icon": "activity"
    },
}

from scripts.ilapfuncs import (artifact_processor, attach_sqlite_db_readonly, convert_cocoa_core_data_ts_to_utc,
                               does_table_exist_in_db, get_sqlite_db_records)

# The names health.py gives each data type it reads (artifact names and column headers).
TYPE_NAMES = {
    2: 'Height', 3: 'Weight', 5: 'Heart Rate', 7: 'Steps', 8: 'Walking + Running Distance', 9: 'Resting Energy',
    10: 'Active Energy', 12: 'Flights Climbed', 63: 'Sleep', 70: 'Watch Worn', 118: 'Resting Heart Rate',
    173: 'Headphone Audio Levels', 256: 'Wrist Temperature',
}

# 1 when an artifact of health.py lists the sample, mirroring its WHERE clauses and joins.
_LISTED = '''CASE
    WHEN s.data_type IN (2, 3, 5, 70, 118, 173, 256) THEN 1
    WHEN s.data_type IN (7, 8, 12) THEN q.data_id IS NOT NULL AND p.ROWID IS NOT NULL
    WHEN s.data_type = 63 THEN coalesce(c.value NOT IN (0, 1) AND p.origin_product_type LIKE '%Watch%', 0)
    ELSE 0 END'''

_REASON = '''CASE s.data_type
    WHEN 7 THEN 'Steps without a quantity, an object or a provenance'
    WHEN 8 THEN 'Distance without a quantity, an object or a provenance'
    WHEN 12 THEN 'Flights climbed without a quantity, an object or a provenance'
    WHEN 63 THEN CASE WHEN c.value NOT IN (0, 1) AND p.origin_product_type IS NULL
        THEN 'Sleep with no origin product stored'
        ELSE 'Sleep not from a Watch, or with category value 0, 1 or none' END
    ELSE 'Data type not read by health.py' END'''


_METADATA = '''(SELECT group_concat(k.key || '=' || coalesce(m.string_value, m.numerical_value, ''), ' | ')
         FROM metadata_values m JOIN metadata_keys k ON k.ROWID = m.key_id WHERE m.object_id = s.data_id)'''


def _query(source_name, has_workouts, has_metadata):
    workouts = 'EXISTS (SELECT 1 FROM workouts w WHERE w.data_id = s.data_id) OR ' if has_workouts else ''
    return f'''
    SELECT s.start_date, s.end_date, o.creation_date, s.data_type, {_REASON},
        q.quantity, q.original_quantity, u.unit_string, c.value, o.type, o.provenance, {source_name},
        {_METADATA if has_metadata else 'NULL'},
        s.data_id
    FROM samples s
    LEFT JOIN quantity_samples q ON q.data_id = s.data_id
    LEFT JOIN unit_strings u ON u.ROWID = q.original_unit
    LEFT JOIN category_samples c ON c.data_id = s.data_id
    LEFT JOIN objects o ON o.data_id = s.data_id
    LEFT JOIN data_provenances p ON p.ROWID = o.provenance
    {'LEFT JOIN healthdb.sources src ON src.ROWID = p.source_id' if source_name != 'NULL' else ''}
    WHERE NOT ({workouts}{_LISTED})
    ORDER BY s.start_date DESC, s.data_id
    '''


@artifact_processor
def health_other_samples(context):
    data_headers = (
        ('Start Time', 'datetime'), ('End Time', 'datetime'), ('Added', 'datetime'), 'Data ID', 'Provenance ID',
        'Data Type (as stored)', 'Data Type Name', 'Not in another artifact because', 'Quantity',
        'Original Quantity', 'Original Unit', 'Category Value (as stored)', 'Object Type (as stored)',
        'Source Name', 'Metadata')
    data_source = context.get_source_file_path('healthdb_secure.sqlite')
    if not data_source:
        return data_headers, [], ''
    healthdb = context.get_source_file_path('healthdb.sqlite')
    has_workouts = does_table_exist_in_db(data_source, 'workouts')
    has_metadata = all(does_table_exist_in_db(data_source, t) for t in ('metadata_values', 'metadata_keys'))
    if healthdb and does_table_exist_in_db(healthdb, 'sources'):
        records = get_sqlite_db_records(data_source, _query('src.name', has_workouts, has_metadata),
                                        attach_sqlite_db_readonly(healthdb, 'healthdb'))
        sources = [data_source, healthdb]
    else:
        records = get_sqlite_db_records(data_source, _query('NULL', has_workouts, has_metadata))
        sources = [data_source]
    data_list = []
    for r in records:
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(r[0]), convert_cocoa_core_data_ts_to_utc(r[1]),
            convert_cocoa_core_data_ts_to_utc(r[2]), r[13], r[10], r[3], TYPE_NAMES.get(r[3], ''), r[4],
            r[5], r[6], r[7], r[8], r[9], r[11], r[12]))
    return data_headers, data_list, '\n'.join(sources)
