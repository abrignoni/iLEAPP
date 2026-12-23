__artifacts_v2__ = {
    "keyboardLexicon": {
        "name": "Keyboard Dynamic Lexicon",
        "description": "Words stored in each dynamic-lexicon.dat file under "
                       "mobile/Library/Keyboard, one row per file. What the presence of a word in "
                       "the file means is not established. Keyboard Dated Words gives the words "
                       "that carry a date one row each.",
        "author": "@any333, Claude",
        "creation_date": "2023-05-24",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The words are joined with commas in the order the file stores them, and a word "
                 "can hold a comma of its own. The two layouts read are those of files that begin "
                 "DynamicDictionary-8 and DynamicDictionary-9, worked out from the files "
                 "themselves; no published description was found. On the images listed under "
                 "sample_data, every file read to the number of words its header gives. A file whose records cannot be read is named "
                 "in the log and searched for text instead: runs of three or more characters that "
                 "end at a zero byte, which can begin with characters that are not part of a word.",
        "paths": ('*/mobile/Library/Keyboard/*-dynamic.lm/dynamic-lexicon.dat',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "vocabulary",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "belkactf6_tar": "iOS 16.3 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "ctf2020_ios12": "iOS 12.4 | 2 rows",
            "felix23_ios16": "iOS 16.5 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 1 row",
        },
    },
    "keyboardDatedWords": {
        "name": "Keyboard Dated Words",
        "description": "Words that carry a date in each dynamic-lexicon.dat file, one row per "
                       "word, misspelled words included. On two images whose creator published a "
                       "log of activity, most of these dates fall within four minutes of a logged "
                       "action that includes the word. The rows do not show which application a word "
                       "was typed in.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "What the date records is not established. On hickman_ios13 and hickman_ios14, 57 of the "
                 "69 words are in the image creator's log, ignoring case. For 47 of the 57 the date is "
                 "within four minutes of a timed entry that includes the word; giving the words each "
                 "other's dates at random puts about 7 that close. The entries cover several "
                 "applications, including messages sent, notes created and files renamed. The nearest "
                 "entry is not always the first with that word, so the date is not shown to be when the "
                 "word was first typed. The date is read as seconds since 2001-01-01 in UTC. The "
                 "comparison with the log covers files that begin DynamicDictionary-9. Dates in "
                 "DynamicDictionary-8 files (ctf2020_ios12) are read the same way and were not compared "
                 "with known data. The date is stored as a 4-byte floating point number, which for dates "
                 "from 2018 to 2034 moves in steps of 64 seconds, so the seconds shown are not exact. "
                 "Words the file keeps without a date are listed only in Keyboard Dynamic Lexicon. The "
                 "rows are the words whose number in the file is 12582912 (hexadecimal C00000) or higher. "
                 "On the images listed under sample_data the lowest such number is 12582913, each of "
                 "these words has a date, and no other word has one. A word that is not here may still "
                 "have been typed. The other numbers stored with each word are not reported. Keyboard is "
                 "the name of the folder the file is in, and holds one value on every image listed under "
                 "sample_data except felix23_ios16. A file whose records cannot be read is named in the "
                 "log and gives no rows.",
        "paths": ('*/mobile/Library/Keyboard/*-dynamic.lm/dynamic-lexicon.dat',),
        "output_types": "standard",
        "artifact_icon": "vocabulary",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 59 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 14 rows",
            "belkactf6_tar": "iOS 16.3 | 4 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "ctf2020_ios12": "iOS 12.4 | 29 rows",
            "felix23_ios16": "iOS 16.5 | 24 rows",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | 16 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 26 rows",
            "hickman_ios13": "iOS 13.3.1 | 22 rows",
            "hickman_ios14": "iOS 14.3 | 47 rows",
            "hickman_ios15": "iOS 15.3.1 | 49 rows",
            "iphone11_ios17": "iOS 17.3 | 72 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 105 rows",
            "jess_ios15": "iOS 15.0.2 | 8 rows",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 37 rows",
        },
    },
    "keyboardAppUsage": {
        "name": "Keyboard Application Usage",
        "description": "Entries from app_usage_database.plist, one row per entry in each "
                       "application key's list. What an entry measures is not established, and a "
                       "row does not by itself show that the keyboard was used.",
        "author": "@any333, Claude",
        "creation_date": "2023-05-24",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The units and meanings of the stored fields are not established. startDate is a "
                 "plist date and only its date part is shown. It is at 00:00:00 UTC on all 1,109 "
                 "entries of the seven images with rows listed under sample_data; a value at "
                 "another time would show its date only. One application can have several entries "
                 "for one date. Application is the key each list is stored under. keyboardTimes "
                 "is a list, joined here with commas. It is empty on 920 of the 1,109 entries.",
        "paths": ('*/mobile/Library/Keyboard/app_usage_database.plist',),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "keyboard",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 112 rows",
            "felix23_ios16": "iOS 16.5 | 81 rows",
            "hc_ios17_2": "iOS 17.2.1 | 10 rows",
            "hickman_ios13": "iOS 13.3.1 | 475 rows",
            "hickman_ios14": "iOS 14.3 | 251 rows",
            "hickman_ios15": "iOS 15.3.1 | 158 rows",
            "jess_ios15": "iOS 15.0.2 | 22 rows",
        },
    },
    "keyboardUsageStats": {
        "name": "Keyboard Usage Stats",
        "description": "Key and value records from the usermodeldurablerecords table of "
                       "user_model_database.sqlite. What each key measures is not established; "
                       "values are reported as stored.",
        "author": "@any333, Claude",
        "creation_date": "2023-05-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The other records table in this database, usermodeltransientrecords, is "
                 "reported by Keyboard Typing Records. The schema gives no unit for either date. "
                 "Both are read as Unix seconds in UTC and shown to the second. Read that way, "
                 "the newest last_update_date in the two tables is within one second of the "
                 "modification time of the database file or its -wal file, as iLEAPP reads it "
                 "from the original archive, on 15 of the 24 images listed under Keyboard Typing "
                 "Records. On the other 9 it is not. An extraction tool can change file times. "
                 "On those 24 images creation_date equals last_update_date on 8 of 93 rows and is "
                 "later on none, and the journaled column, which is not reported, holds no value. "
                 "The iphone12_ios18 count is from an earlier run.",
        "paths": ('*/mobile/Library/Keyboard/user_model_database.sqlite*',),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "chart-bar",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 4 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 3 rows",
            "belkactf6_tar": "iOS 16.3 | 4 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 4 rows",
            "dexter_ios18": "iOS 18.3.2 | 4 rows",
            "falken_ios26": "iOS 26.2.1 | 4 rows",
            "felix23_ios16": "iOS 16.5 | 5 rows",
            "felix_ios17": "iOS 17.6.1 | 5 rows",
            "fsfull002_ios17": "iOS 17.1 | 4 rows",
            "hc_ios17_2": "iOS 17.2.1 | 4 rows",
            "hc_ios18_7": "iOS 18.7.8 | 4 rows",
            "hc_ios26": "iOS 26.5.2 | 4 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 3 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 4 rows",
            "hickman_ios15": "iOS 15.3.1 | 4 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | 4 rows",
            "iphone12_ios18": "iOS 18.7 | 4 rows",
            "iphone14plus_ios18": "iOS 18.0 | 5 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 3 rows",
            "jess_ios15": "iOS 15.0.2 | 3 rows",
            "magnet_ios16": "iOS 16.1.1 | 4 rows",
            "otto_ios17": "iOS 17.5.1 | 4 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 4 rows",
        },
    },
    "keyboardTypingRecords": {
        "name": "Keyboard Typing Records",
        "description": "Key and value records from the usermodeltransientrecords table of "
                       "user_model_database.sqlite, with the time each was last updated and the "
                       "keyboard language and layout stored with it. No application is named, and "
                       "what each key measures is not established.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Each row is a stored counter, not a typing event. Several records can share one time: "
                 "hickman_ios14 has 1,831 records at 109 stored times, shown as 64 different seconds. The "
                 "time is the record's last_update_date, read as Unix seconds in UTC and shown to the "
                 "second; the notes of Keyboard Usage Stats give the check on that unit. A stored time of "
                 "0 is shown empty. Secondary language, secondary region and layout name come from the "
                 "archive in the properties column, where None and Unknown are stored text. An empty cell "
                 "means the archive has no such key, as on hickman_ios13 and hickman_ios14, or is missing "
                 "or could not be read. The input language and region in the archive match Input Mode on "
                 "all 8,009 records of the 23 images with rows, so they are not reported. The other "
                 "archive keys not reported are keyboardType, userInterfaceIdiom, inputVariant, "
                 "testingParameters and keyboardConfiguration. The journaled column is not reported and "
                 "held no value on those images. Real Value is 0 on every image except hickman_ios13, "
                 "where it equals Value. On most images Real Value, Input Mode, Secondary Language, "
                 "Secondary Region and Layout Name each hold one value on every row."),
        "paths": ('*/mobile/Library/Keyboard/user_model_database.sqlite*',),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "keyboard",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 295 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 165 rows",
            "belkactf6_tar": "iOS 16.3 | 80 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 198 rows",
            "dexter_ios18": "iOS 18.3.2 | 283 rows",
            "falken_ios26": "iOS 26.2.1 | 168 rows",
            "felix23_ios16": "iOS 16.5 | 20 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 6 rows",
            "hc_ios17_2": "iOS 17.2.1 | 313 rows",
            "hc_ios18_7": "iOS 18.7.8 | 43 rows",
            "hc_ios26": "iOS 26.5.2 | 400 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 1303 rows",
            "hickman_ios13": "iOS 13.3.1 | 371 rows",
            "hickman_ios14": "iOS 14.3 | 1831 rows",
            "hickman_ios15": "iOS 15.3.1 | 442 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 172 rows",
            "iphone11_ios17": "iOS 17.3 | 1233 rows",
            "iphone14plus_ios18": "iOS 18.0 | 186 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 372 rows",
            "jess_ios15": "iOS 15.0.2 | 59 rows",
            "magnet_ios16": "iOS 16.1.1 | 12 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 54 rows",
        },
    },
    "keyboardVulgarWordUsage": {
        "name": "Keyboard Vulgar Word Usage",
        "description": "Words and usage values stored in the vword_usage table of "
                       "VulgarWordUsage.db, with the application and recipient identifiers stored "
                       "beside each word",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Column meanings come from the CREATE TABLE comments stored in the database: "
                 "app is 'app identifier', recipient is 'recipient identifier', vword is 'vulgar "
                 "word' and word_reading is 'the reading form of a word (relevant for Japanese)'. "
                 "The same comments give last_use_timestamp as 'last use timestamp (seconds since "
                 "the reference date)', read here as seconds since 2001-01-01 00:00:00 UTC. The "
                 "column defaults to 0, and 0 is shown as an empty cell. The table held 9 rows on 4 "
                 "of the images listed under sample_data. Word Reading and Journaled were empty on "
                 "all 9, and Recipient was empty on 5.",
        "paths": ("*/mobile/Library/Keyboard/VulgarWordUsage.db*",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "message-2",
        "sample_data": {
            "adams_iphone12mini": "iOS 17.1.1 | 2 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 5 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
        },
    },
    "keyboardAutocorrectionRejections": {
        "name": "Keyboard Autocorrection Rejections",
        "description": "Typed text and the corresponding autocorrection held in the "
                       "rejections table of AutocorrectionRejections.db, with the "
                       "stored rejection counts and timestamps",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Column meanings are quoted from the CREATE TABLE comments stored in the "
                 "database itself: 'typed' is 'originally typed by the user', 'correction' is the "
                 "'autocorrection performed or rejected', and 'performed_count' is 'hard "
                 "acceptances'. A row therefore does not by itself establish that the correction "
                 "was rejected rather than applied. The same schema documents both timestamp "
                 "columns as 'seconds since unix epoch'; each defaults to -1e10, and rows still "
                 "holding that default are reported as an empty cell rather than a date. The "
                 "schema does not define how a soft rejection differs from a hard one, so those "
                 "counts are reported as stored. Across the 15 images measured that hold the file "
                 "every populated row carried hard_rejections=1, soft_rejections=0, "
                 "performed_count=0 and journaled NULL, with last_soft_rejection at its default, "
                 "so the soft-rejection, acceptance and journaled paths are present in the schema "
                 "but unexercised by the tested data. The file was present on all 15 measured "
                 "filesystem extractions of iOS 17.1 and later and absent from all 10 tested "
                 "filesystem extractions of iOS 16.5.1 and earlier; that is an observation about "
                 "these images, not a statement about when the file was introduced. The schema "
                 "text was byte-identical across all 15, at properties.version 2. The "
                 "iphone12_ios18 count is from an earlier run and is not in these figures.",
        "paths": ("*/mobile/Library/Keyboard/AutocorrectionRejections.db*",),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "keyboard",
        "sample_data": {
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 2 rows",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 12 rows",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 5 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
            "abe_ios16": "iOS 16.5 | 0 rows (file not present)",
            "belkactf6_tar": "iOS 16.3 | 0 rows (file not present)",
            "ctf2020_ios12": "iOS 12.4 | 0 rows (file not present)",
            "felix23_ios16": "iOS 16.5 | 0 rows (file not present)",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows (file not present)",
            "hickman_ios13": "iOS 13.3.1 | 0 rows (file not present)",
            "hickman_ios14": "iOS 14.3 | 0 rows (file not present)",
            "hickman_ios15": "iOS 15.3.1 | 0 rows (file not present)",
            "jess_ios15": "iOS 15.0.2 | 0 rows (file not present)",
            "magnet_ios16": "iOS 16.1.1 | 0 rows (file not present)",
        },
    },
    "keyboardInlineCompletionRejections": {
        "name": "Keyboard Inline Completion Rejections",
        "description": "Typed text and the corresponding inline completion held in the "
                       "inline_completion_rejections table of "
                       "AutocorrectionRejections.db, with the stored rejection counts "
                       "and timestamps",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "A second table in the same database as the Keyboard Autocorrection Rejections "
                 "artifact, carrying the same columns. Its stored CREATE TABLE comments document "
                 "'typed' as 'originally typed by the user' and 'correction' as the 'completion "
                 "performed or rejected', so this table describes completions rather than "
                 "autocorrections and a row does not by itself establish that the completion was "
                 "rejected. Unlike the rejections table it carries no comment on "
                 "'performed_count', and its unique index covers 'correction' alone rather than "
                 "the typed/correction pair. Timestamps are documented in the schema as 'seconds "
                 "since unix epoch' and default to -1e10; rows still holding that default are "
                 "reported as an empty cell. The soft/hard distinction is not defined in the "
                 "schema, so those counts are reported as stored. Populated on 2 of the 15 images "
                 "measured that hold the file, one row each, every one carrying "
                 "hard_rejections=1, soft_rejections=0, performed_count=0 and journaled NULL. A "
                 "database without this table gives no rows. The iphone12_ios18 count is from an "
                 "earlier run and is not in these figures.",
        "paths": ("*/mobile/Library/Keyboard/AutocorrectionRejections.db*",),
        "output_types": ["html", "tsv", "lava", "timeline"],
        "artifact_icon": "keyboard",
        "sample_data": {
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 0 rows",
            "abe_ios16": "iOS 16.5 | 0 rows (file not present)",
            "belkactf6_tar": "iOS 16.3 | 0 rows (file not present)",
            "ctf2020_ios12": "iOS 12.4 | 0 rows (file not present)",
            "felix23_ios16": "iOS 16.5 | 0 rows (file not present)",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows (file not present)",
            "hickman_ios13": "iOS 13.3.1 | 0 rows (file not present)",
            "hickman_ios14": "iOS 14.3 | 0 rows (file not present)",
            "hickman_ios15": "iOS 15.3.1 | 0 rows (file not present)",
            "jess_ios15": "iOS 15.0.2 | 0 rows (file not present)",
            "magnet_ios16": "iOS 16.1.1 | 0 rows (file not present)",
        },
    },
}

import plistlib
import re
import struct
from datetime import datetime, timedelta, timezone
from os.path import basename, dirname

from scripts.ilapfuncs import (
    open_sqlite_db_readonly, convert_ts_human_to_utc, convert_unix_ts_to_utc,
    artifact_processor, does_table_exist_in_db, get_plist_content,
    get_sqlite_db_records, logfunc,
)

# Control characters, and bytes that are not UTF-8 (surrogateescape gives U+DC80 to U+DCFF).
_NOT_TEXT = r'\x00-\x1f\x7f-\x9f\udc80-\udcff'
# Only a run that a zero byte or the end of the file ends is reported.
_LEXICON_STRING = re.compile(f'[^{_NOT_TEXT}]{{3,}}(?=\\x00|\\Z)')
# Before some words stand a byte 0x01, an 'N' and three more bytes, which look like a stored value
# (not established). The last two can decode as one rare letter, so these bytes are left out.
_BYTES_BEFORE_WORD = re.compile(f'(?<=\\x01)N[ -@][^\\x00-\\x7f{_NOT_TEXT}]')


def _lexicon_strings(content):
    text = _BYTES_BEFORE_WORD.sub('\x01', content.decode('utf-8', 'surrogateescape'))
    return [found for found in _LEXICON_STRING.findall(text)
            if not found.startswith('DynamicDictionary-')]


# Word numbers from here up are the ones that come with a date.
_FIRST_DATED_WORD = 0xC00000
# How many numbers stand between a record's word number and its date.
_NUMBERS_BEFORE_DATE = {'DynamicDictionary-8': 3, 'DynamicDictionary-9': 4}
_LEXICON_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)
_LEXICON_ERRORS = (ValueError, IndexError, OverflowError, struct.error)


def _lexicon_number(content, position):
    """A number whose top two bits give its length: 1, 1, 2 or 4 bytes, big-endian."""
    length = (1, 1, 2, 4)[content[position] >> 6]
    stored = content[position:position + length]
    if len(stored) != length:
        raise ValueError('a number is cut short')
    mask = {1: 0x7F, 2: 0x3FFF, 4: 0x3FFFFFFF}[length]
    return int.from_bytes(stored, 'big') & mask, position + length


def _lexicon_words(content):
    """(word number, seconds since 2001 or 0, word) for every record of a dynamic-lexicon.dat.

    Each record starts where the one before ends, so one that cannot be read raises an error
    instead of guessing where the next begins.
    """
    end = content.index(0)
    name = content[:end].decode('ascii', 'replace')
    if name not in _NUMBERS_BEFORE_DATE:
        raise ValueError('its format is not one this artifact reads')
    count, = struct.unpack_from('>I', content, end + 1)
    position = end + 5
    words = []
    for _ in range(count):
        word_number, position = _lexicon_number(content, position)
        for _ in range(_NUMBERS_BEFORE_DATE[name]):
            _, position = _lexicon_number(content, position)
        seconds, = struct.unpack_from('>f', content, position)
        end = content.index(0, position + 4)
        words.append((word_number, seconds, content[position + 4:end].decode('utf-8')))
        position = end + 1
    return words


@artifact_processor
def keyboardLexicon(context):
    data_list = []
    files_found = context.get_files_found()
    for file_found in files_found:
        if file_found.endswith('dynamic-lexicon.dat'):
            with open(file_found, 'rb') as dat_file:
                content = dat_file.read()
            try:
                strings_list = [word for _, _, word in _lexicon_words(content)]
            except _LEXICON_ERRORS as ex:
                logfunc(f'Keyboard Dynamic Lexicon: the records of {context.get_relative_path(file_found)} '
                        f'could not be read, so it was searched for text ({type(ex).__name__}: {ex})')
                strings_list = _lexicon_strings(content)
            location_file_found = file_found.split("Keyboard/", 1)[1] if "Keyboard/" in file_found else file_found.split("Keyboard\\", 1)[1]
            data_list.append((','.join(strings_list), location_file_found))

    data_headers = ('Found Strings', 'File Location')
    return data_headers, data_list, dirname(files_found[0]).split('Keyboard', 1)[0] + 'Keyboard'

@artifact_processor
def keyboardDatedWords(context):
    data_list = []
    source_paths = []
    for file_found in context.get_files_found():
        if not file_found.endswith('dynamic-lexicon.dat'):
            continue
        source_paths.append(file_found)
        keyboard = basename(dirname(file_found))
        try:
            with open(file_found, 'rb') as dat_file:
                words = _lexicon_words(dat_file.read())
            rows = [(_LEXICON_EPOCH + timedelta(seconds=seconds) if seconds else '', word, keyboard)
                    for word_number, seconds, word in words if word_number >= _FIRST_DATED_WORD]
        except (OSError, *_LEXICON_ERRORS) as ex:
            logfunc(f'Keyboard Dated Words: {context.get_relative_path(file_found)} could not be '
                    f'read, so none of its words are reported ({type(ex).__name__}: {ex})')
            continue
        data_list.extend(rows)

    data_headers = (('Word Date (approximate)', 'datetime'), 'Word', 'Keyboard')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def keyboardAppUsage(context):
    data_list = []
    files_found = context.get_files_found()
    for file_found in files_found:
        if file_found.endswith('app_usage_database.plist'):
            with open(file_found, "rb") as plist_file:
                plist_content = plistlib.load(plist_file)
                for app in plist_content:
                    for entry in plist_content[app]:
                        # A plist date at midnight UTC on every entry seen, so a calendar date
                        start_date = str(entry.get('startDate', ''))[:10]
                        data_list.append((start_date, app, entry['appTime'], ', '.join(map(str, entry['keyboardTimes']))))  
                                                 
    data_headers = (('startDate (date part)', 'date'), 'Application (as stored)', 'appTime (as stored)', 'keyboardTimes (as stored)')
    return data_headers, data_list, files_found[0]

@artifact_processor
def keyboardUsageStats(context):
    data_list = []
    source_paths = set()
    files_found = context.get_files_found()
    for file_found in files_found:
        if file_found.endswith('user_model_database.sqlite'):
            source_paths.add(file_found)
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            cursor.execute('''
            SELECT
            datetime(creation_date,'unixepoch'),
            datetime(last_update_date,'unixepoch'),
            key,
            value
            FROM usermodeldurablerecords
            ''')
            
            for row in cursor.fetchall():
                create_ts = convert_ts_human_to_utc(row[0])
                update_ts = convert_ts_human_to_utc(row[1])
                data_list.append((create_ts, update_ts, row[2], row[3], context.get_relative_path(file_found)))
    
    data_headers = (('Creation Date', 'datetime'), ('Last Update Date', 'datetime'), 'Key', 'Data Value', 'Source File')
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def keyboardTypingRecords(context):
    data_headers = (
        ('Last Update Date', 'datetime'), 'Key', 'Value (as stored)',
        'Secondary Value (as stored)', 'Real Value (as stored)', 'Input Mode',
        'Secondary Language (as stored)', 'Secondary Region (as stored)',
        'Layout Name (as stored)',
    )
    data_list = []
    source_path = next(
        (str(path) for path in context.get_files_found()
         if str(path).endswith('user_model_database.sqlite')),
        '',
    )
    if not source_path:
        return data_headers, data_list, ''
    if not does_table_exist_in_db(source_path, 'usermodeltransientrecords'):
        return data_headers, data_list, source_path

    query = '''
        SELECT NULLIF(CAST(last_update_date AS INTEGER), 0) AS last_update,
               key, value, secondary_value, real_value, input_mode, properties
        FROM usermodeltransientrecords
        ORDER BY last_update_date, ROWID
    '''
    for row in get_sqlite_db_records(source_path, query):
        properties = get_plist_content(row['properties'])
        data_list.append((
            convert_unix_ts_to_utc(row['last_update']), row['key'], row['value'],
            row['secondary_value'], row['real_value'], row['input_mode'],
            properties.get('secondaryLanguage'), properties.get('secondaryRegion'),
            properties.get('layoutName')))
    return data_headers, data_list, source_path


@artifact_processor
def keyboardVulgarWordUsage(context):
    data_headers = (
        ("Last Used", "datetime"), "Record ID", "Application", "Recipient", "Vulgar Word",
        "Word Reading", "Usage Count", "Journaled",
    )
    data_list = []
    source_path = next(
        (str(path) for path in context.get_files_found()
         if str(path).endswith("VulgarWordUsage.db")),
        "",
    )
    if not source_path:
        return data_headers, data_list, ""
    if not does_table_exist_in_db(source_path, "vword_usage"):
        return data_headers, data_list, context.get_relative_path(source_path)

    query = """
        SELECT CASE WHEN last_use_timestamp > 0
                    THEN datetime(last_use_timestamp + 978307200, 'unixepoch') END,
               ROWID, app, recipient, vword, word_reading, usage_count,
               journaled
        FROM vword_usage
        ORDER BY last_use_timestamp
    """
    data_list.extend(tuple(row) for row in get_sqlite_db_records(source_path, query))
    return data_headers, data_list, context.get_relative_path(source_path)


# Both tables in AutocorrectionRejections.db carry identical columns, so one reader
# serves both artifacts. Column meanings come from the CREATE TABLE comments stored
# in the database; see the notes in each artifact block.
_REJECTION_HEADERS = (
    ("Last Hard Rejection", "datetime"),
    ("Last Soft Rejection", "datetime"),
    "Record ID",
    "Typed Text",
    "Correction",
    "Hard Rejections",
    "Soft Rejections",
    "Performed Count",
    "Journaled (as stored)",
)


def _autocorrection_rejection_rows(context, table_name):
    """Read one rejection table, guarding the sentinel timestamp default of -1e10."""
    data_list = []
    source_path = next(
        (str(path) for path in context.get_files_found()
         if str(path).endswith("AutocorrectionRejections.db")),
        "",
    )
    if not source_path:
        return _REJECTION_HEADERS, data_list, ""
    if not does_table_exist_in_db(source_path, table_name):
        return _REJECTION_HEADERS, data_list, context.get_relative_path(source_path)

    query = f"""
        SELECT CASE WHEN last_hard_rejection > 0
                    THEN datetime(last_hard_rejection, 'unixepoch') END,
               CASE WHEN last_soft_rejection > 0
                    THEN datetime(last_soft_rejection, 'unixepoch') END,
               ROWID, typed, correction,
               hard_rejections, soft_rejections, performed_count, journaled
        FROM {table_name}
        ORDER BY MAX(last_hard_rejection, last_soft_rejection)
    """
    data_list.extend(tuple(row) for row in get_sqlite_db_records(source_path, query))
    return _REJECTION_HEADERS, data_list, context.get_relative_path(source_path)


@artifact_processor
def keyboardAutocorrectionRejections(context):
    return _autocorrection_rejection_rows(context, "rejections")


@artifact_processor
def keyboardInlineCompletionRejections(context):
    return _autocorrection_rejection_rows(context, "inline_completion_rejections")
