__artifacts_v2__ = {
    "duetNotifications": {
        "name": "DuetExpertCenter - Notifications",
        "description": "Rows of the notifications table in DuetExpertCenter's "
                       "notificationAndSuggestionDB.db, with the bundle ID recorded for each "
                       "notification, its urgency and delivery codes, the latest recorded "
                       "outcome and, where stored, the nextAppLaunchTimestamp value",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-28",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "On the 22 images listed in sample_data the notifications table has no "
                 "column for the title or body text; Notification Body Length is a number. "
                 "Urgency, Delivery Method, Delivery Reason and Latest Outcome are numeric "
                 "codes reported as stored; their meanings are not established here. Received "
                 "Mode, where filled, is UUID-shaped text reported as stored; what it "
                 "identifies is not established here. Next App Launch Timestamp is the "
                 "nextAppLaunchTimestamp column, present on the iOS 18.7.8 and iOS 26 images "
                 "and absent on the older ones, read like the other times as seconds since "
                 "2001-01-01 UTC. It is filled on 50 of 171, 41 of 130, 116 of 197, 92 of 462 "
                 "and 834 of 2338 rows on hc_ios18_7, hc_ios26, falken_ios26, "
                 "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26, and is later than the "
                 "received time on each. On those five images 626 of the filled rows (147 "
                 "distinct launch times) fall inside the period covered by the written start "
                 "records the Biome App.InFocus stream still held, and each matched a start "
                 "record for the same app to within 2 seconds. A value does not show that the "
                 "notification caused the launch: several notifications can carry the same "
                 "launch time. A blank does not show that the app was not opened afterwards: "
                 "on 681 blank rows received inside that period, App.InFocus holds a later "
                 "start of the same app. Notification Body Length is blank on every row of a "
                 "database that lacks the column (iOS 15, iOS 16 and the iOS 17 images up to "
                 "17.3), and on 1 of 120 rows on felix_ios17 and 83 of 443 on "
                 "iphone14plus_ios18_mvs2025, where the column exists. Received Mode, Raw "
                 "Identifier, Thread ID and Contact ID are blank where the database stores no "
                 "value. Not read: firstUI and mostRecentUI, numeric codes that are empty on "
                 "the two iOS 15 images and filled on nearly every row of the others, and on "
                 "the iOS 18 and iOS 26 images recordTimestamp, notificationID, the title, "
                 "subtitle and summary lengths, isDeterminedUrgentByModel, "
                 "numberOfNotificationsInStack, and the priority, summary and stack flags and "
                 "status codes.",
        "paths": ('*/mobile/Library/DuetExpertCenter/notificationAndSuggestionDB.db*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | 12396 rows",
            "iphone11_ios17": "iOS 17.3 | 3273 rows",
            "dexter_ios18": "iOS 18.3.2 | 3109 rows",
            "hc_ios18_7": "iOS 18.7.8 | 171 rows",
            "felix23_ios16": "iOS 16.5 | 543 rows",
            "fsfull002_ios17": "iOS 17.1 | 27 rows",
            "hickman_ios15": "iOS 15.3.1 | 708 rows",
            "jess_ios15": "iOS 15.0.2 | 80 rows",
            "magnet_ios16": "iOS 16.1.1 | 105 rows",
            "belkactf6_tar": "iOS 16.3 | 3 rows",
            "abe_ios16": "iOS 16.5 | 3333 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 247 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 220 rows",
            "hc_ios17_2": "iOS 17.2.1 | 850 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 70 rows",
            "felix_ios17": "iOS 17.6.1 | 120 rows",
            "iphone14plus_ios18": "iOS 18.0 | 70 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 443 rows",
            "falken_ios26": "iOS 26.2.1 | 197 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 462 rows",
            "hc_ios26": "iOS 26.5.2 | 130 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2338 rows",
        },
    },
    "duetNotificationSuggestions": {
        "name": "DuetExpertCenter - Notification Suggestions",
        "description": "Rows of the suggestions table in DuetExpertCenter's "
                       "notificationAndSuggestionDB.db, with the trigger notification UUID "
                       "and the latest outcome code as stored",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-28",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Suggestion Type, Scope and Latest Outcome are numeric codes reported as "
                 "stored; their meanings are not established here. The Trigger Notification "
                 "UUID is the suggestions.triggerNotificationUUID value; it can be compared "
                 "with the UUID column of the DuetExpertCenter - Notifications artifact. Not "
                 "every row names a notification that has a row there: 9 of 19 rows on "
                 "hc_ios17_2, 6 of 14 on dexter_ios18, 4 of 11 on iphone11_ios17 and 1 of 5 "
                 "on felix23_ios16 do not. The deliverySuggestion column, a binary value "
                 "stored on every row, is not decoded or reported. Shown Timestamp is blank "
                 "on every row of the 16 images listed in sample_data. Many rows can name the "
                 "same trigger notification: on wilkerson_iphone16_ios26 all 2378 do.",
        "paths": ('*/mobile/Library/DuetExpertCenter/notificationAndSuggestionDB.db*',),
        "output_types": "standard",
        "artifact_icon": "bulb",
        "sample_data": {
            "hc_ios18_7": "iOS 18.7.8 | 117 rows",
            "otto_ios17": "iOS 17.5.1 | 100 rows",
            "dexter_ios18": "iOS 18.3.2 | 14 rows",
            "iphone11_ios17": "iOS 17.3 | 11 rows",
            "felix23_ios16": "iOS 16.5 | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | 103 rows",
            "magnet_ios16": "iOS 16.1.1 | 7 rows",
            "abe_ios16": "iOS 16.5 | 597 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 71 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 22 rows",
            "hc_ios17_2": "iOS 17.2.1 | 19 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 4 rows",
            "falken_ios26": "iOS 26.2.1 | 11 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 206 rows",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2378 rows",
        },
    }
}

from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, \
    convert_cocoa_core_data_ts_to_utc, null_absent_columns


@artifact_processor
def duetNotifications(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'notificationAndSuggestionDB.db')
    data_list = []

    # Apple added columns to this table over time (notificationBodyLength is absent on some
    # iOS 17 builds), so a column the database lacks is read as NULL. Naming it regardless
    # would raise "no such column" and silently drop every row.
    query = '''
    SELECT
        receiveTimestamp,
        bundleId,
        isMessage,
        isGroupMessage,
        urgency,
        deliveryMethod,
        deliveryReason,
        latestOutcome,
        latestOutcomeTimestamp,
        isProminent,
        isActive,
        numExpansions,
        notificationBodyLength,
        threadId,
        contactId,
        receivedMode,
        rawIdentifier,
        uuid,
        nextAppLaunchTimestamp
    FROM notifications
    ORDER BY receiveTimestamp DESC
    '''

    for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
        received = convert_cocoa_core_data_ts_to_utc(record[0])
        outcome_ts = convert_cocoa_core_data_ts_to_utc(record[8]) if record[8] else ''

        next_launch = convert_cocoa_core_data_ts_to_utc(record[18]) if record[18] else ''

        data_list.append((received, outcome_ts, next_launch, *record[1:8], *record[9:18]))

    data_headers = (
        ('Received Timestamp', 'datetime'), ('Latest Outcome Timestamp', 'datetime'),
        ('Next App Launch Timestamp', 'datetime'), 'Bundle ID', 'Is Message', 'Is Group Message',
        'Urgency', 'Delivery Method', 'Delivery Reason', 'Latest Outcome',
        'Is Prominent', 'Is Active', 'Expansions',
        'Notification Body Length', 'Thread ID', 'Contact ID', 'Received Mode', 'Raw Identifier',
        'UUID')

    return data_headers, data_list, source_path


@artifact_processor
def duetNotificationSuggestions(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'notificationAndSuggestionDB.db')
    data_list = []

    query = '''
    SELECT
        createdTimestamp,
        shownTimestamp,
        suggestionType,
        scope,
        entityIdentifier,
        latestOutcome,
        latestOutcomeTimestamp,
        isActive,
        feedbackKey,
        triggerNotificationUUID,
        uuid
    FROM suggestions
    ORDER BY createdTimestamp DESC
    '''

    for record in get_sqlite_db_records(source_path, query):
        created = convert_cocoa_core_data_ts_to_utc(record[0])
        shown = convert_cocoa_core_data_ts_to_utc(record[1]) if record[1] else ''
        outcome_ts = convert_cocoa_core_data_ts_to_utc(record[6]) if record[6] else ''

        data_list.append((created, shown, outcome_ts, *record[2:6], *record[7:11]))

    data_headers = (
        ('Created Timestamp', 'datetime'), ('Shown Timestamp', 'datetime'),
        ('Latest Outcome Timestamp', 'datetime'), 'Suggestion Type',
        'Scope', 'Entity Identifier', 'Latest Outcome', 'Is Active', 'Feedback Key', 'Trigger Notification UUID', 'UUID')

    return data_headers, data_list, source_path
