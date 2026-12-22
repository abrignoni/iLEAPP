__artifacts_v2__ = {
    "SMS_Missing_ROWIDs": {
        "name": "SMS - Missing ROWIDs",
        "description": "Lists the gaps in the ROWID sequence of the message table in sms.db: the size of each gap and the date, guid and ROWID of the live rows before and after it. A gap is a run of ROWID values absent from the table. It does not by itself establish that a message was deleted.",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2023-03-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Number of Missing ROWIDs is the size of the gap: the count of ROWID values absent "
                 "between the two rows. When the lowest live ROWID is above 1, one row reports "
                 "how many values are absent below it, counted from 1. Its Previous cells are blank. A final row compares the table "
                 "using its greatest live ROWID record with the message entry in sqlite_sequence. "
                 "Only a positive sequence difference is reported. In that row ROWID is the "
                 "sqlite_sequence value, not a live row, so Next Row Date is blank and guid holds the text "
                 "'No next row at Time of Extraction'. An empty message table gives no row. Previous Row "
                 "Date and Next Row Date are the message.date values of the live rows on each side of the "
                 "gap, in UTC, cut to whole seconds. ROWID order is not always date order, so they do not "
                 "bound when the absent rows were written or removed: on dexter_ios18, 17 of the 52 gaps "
                 "between live rows have a Previous Row Date later than the Next Row Date. This query was the "
                 "product of research completed by @SQLMcGee (James McGee), Metadata Forensics, LLC, for "
                 "'Lagging for the Win', published by Belkasoft "
                 "https://belkasoft.com/lagging-for-win",
        "paths": ("*SMS/sms*"),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 16 rows",
            "dexter_ios18": "iOS 18.3.2 | 53 rows",
            "felix_ios17": "iOS 17.6.1 | 10 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3 rows",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 30 rows",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, convert_cocoa_core_data_ts_to_utc

@artifact_processor
def SMS_Missing_ROWIDs(context):
    """ See artifact description """
    data_source = context.get_source_file_path('sms.db')
    
    data_list = []
    
    query = '''
	WITH LastROWID AS (
        SELECT seq AS last_rowid
        FROM sqlite_sequence
        WHERE sqlite_sequence.name = 'message'
    )
    SELECT * FROM (
	    SELECT * FROM (
	        SELECT 
	        LAG(message.date,1) OVER (ORDER BY ROWID) AS "Previous Row Date",
            message.date AS "Next Row Date",
			LAG (guid,1) OVER (ORDER BY ROWID) AS "Previous guid", 
            guid AS "guid", 
			LAG (ROWID,1) OVER (ORDER BY ROWID) AS "Previous ROWID", 
	        ROWID AS "ROWID", 
	        (ROWID - (LAG (ROWID,1,0) OVER (ORDER BY ROWID)) - 1) AS "Number of Missing Rows" 
	        FROM message) list
	        WHERE "Number of Missing Rows" > 0

			UNION ALL

            SELECT
                last_live.date AS "Previous Row Date",
                NULL AS "Next Row Date",
                last_live.guid AS "Previous guid",
                'No next row at Time of Extraction' AS "guid",
                last_live.live_rowid AS "Previous ROWID",
                (SELECT last_rowid FROM LastROWID) AS "ROWID",
                ((SELECT last_rowid FROM LastROWID) - last_live.live_rowid) AS "Number of Missing Rows"
            FROM (
                SELECT date, guid, ROWID AS live_rowid
                FROM message
                ORDER BY ROWID DESC
                LIMIT 1
            ) AS last_live
            WHERE ((SELECT last_rowid FROM LastROWID) - last_live.live_rowid) > 0)
        WHERE "ROWID" IS NOT NULL;'''
    
    data_headers = (('Previous Row Date', 'datetime'), ('Next Row Date', 'datetime'), 'Previous guid', 'guid', 'Previous ROWID', 'ROWID', 'Number of Missing ROWIDs')

    db_records = get_sqlite_db_records(data_source, query)
    
    def fix_ts(val):
        if not isinstance(val, (int, float)):
            return val
            
        digits = len(str(abs(int(val))))

        if digits > 17:
            val = val / 1e9

        elif digits > 14: 
            val = val / 1e6

        return convert_cocoa_core_data_ts_to_utc(val)
    
    for record in db_records:
        start_raw = record[0]
        end_raw   = record[1]

        start_timestamp = fix_ts(start_raw)
        end_timestamp   = fix_ts(end_raw)

        data_list.append(
            (start_timestamp, end_timestamp, record[2], record[3], record[4], record[5], record[6])
        )
    
    return data_headers, data_list, data_source
