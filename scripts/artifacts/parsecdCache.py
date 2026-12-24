""" parsecdCache """
__artifacts_v2__ = {
    "parse_cd_cache": {
        "name": "ParseCD Cache",
        "description": (
            "Rows of the completion_cache_engagement table in an EngagedCompletions/Cache.db: "
            "the input, completion, transformed and score values and the engagement date, read "
            "as seconds since 2001. The rows come from the EngagedCompletions store; what an "
            "engagement record establishes, including whether a completion was selected or "
            "anything was opened, is not established"
        ),
        "author": "@JohnHyla, Claude",
        "creation_date": "2024-10-17",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "When more than one Cache.db is matched all are read, and the report names only "
                 "the last one as the source. Score is blank when the table has no score column, as on "
                 "ctf2020_ios12, hickman_ios13 and hickman_ios14. The origin, client, type, topic_data "
                 "and local_data columns, where the table has them, are not reported. Their meaning is "
                 "not established.",
        "paths": ("**/EngagedCompletions/Cache.db*"),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 19 rows",
            "dexter_ios18": "iOS 18.3.2 | group.com.apple.PegasusConfiguration | 1 row",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | group.com.apple.PegasusConfiguration | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | group.com.apple.PegasusConfiguration | 3 rows",
            "iphone14plus_ios18": "iOS 18.0 | group.com.apple.PegasusConfiguration | 1 row",
            "otto_ios17": "iOS 17.5.1 | 3 rows",
            "abe_ios16": "iOS 16.5 | 7 rows",
            "felix23_ios16": "iOS 16.5 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | 4 rows",
            "hickman_ios14": "iOS 14.3 | 2 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 8 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
        },
    }
}


from scripts.ilapfuncs import (
    artifact_processor,
    convert_cocoa_core_data_ts_to_utc,
    does_column_exist_in_db,
    get_sqlite_db_records,
)


@artifact_processor
def parse_cd_cache(context):
    """ see artifact description """
    data_list = []
    report_file = ""

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith(".db"):
            continue  # Skip all other files
        report_file = context.get_relative_path(file_found)
        score_column = "score"
        if not does_column_exist_in_db(file_found, "completion_cache_engagement", "score"):
            score_column = "NULL AS score"

        qry = f"""
            select
                engagement_date,
                input,
                completion,
                transformed,
                {score_column}
            from completion_cache_engagement
        """

        all_rows = get_sqlite_db_records(file_found, qry)

        for row in all_rows:
            timestamp = convert_cocoa_core_data_ts_to_utc(row[0])

            data_list.append((timestamp, row[1], row[2], row[3], row[4]))

    data_headers = (
        ("Engagement Date", "datetime"),
        "Input",
        "Completion",
        "Transformed",
        "Score",
    )

    return data_headers, data_list, report_file
