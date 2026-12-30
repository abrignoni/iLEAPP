__artifacts_v2__ = {
    "googleTranslateHistory": {
        "name": "Google Translate History",
        "description": "Rows of the history table of Google Translate's translate.db, with the "
                       "row's stored timestamp value converted to a date and time",
        "author": "Django Faiola (djangofaiola.blogspot.com), @AlexisBrignoni, Codex, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Productivity",
        "notes": ("Timestamp is history.timestamp read as seconds since 1970 (UTC), and timestamp (as "
                 "stored) keeps the stored value. The unit is supported by another recorded time: the "
                 "oldest value is 9 seconds after GRWUniversalMetricsFirstLaunchDateKey, a date in the "
                 "app's own com.google.Translate.plist, on otto_ios17, 21 seconds after it on falken_ios26"
                 " and 35 seconds after it on adams_iphone12mini. What event the value marks is not "
                 "established. Starred is True when history.star is 1 and False for any other stored "
                 "value, including NULL. history.star was 0 on all 8 rows of the three images, so a True "
                 "value has not been seen. The history columns dictionary, definitions, "
                 "translationattributes and languagecodescheme are not reported; dictionary held text on 1"
                 " of the 5 rows on adams_iphone12mini. Only the first translate.db found is read."),
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/translate.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "typography",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | Google Translate 8.14.691 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | Google Translate 10.3.314 | 5 rows",
            "falken_ios26": "iOS 26.2.1 | Google Translate 10.3.314 | 2 rows",
        }
    },
    "googleTranslateStarred": {
        "name": "Google Translate Favorite Translations",
        "description": "Rows of the starred table of Google Translate's translate.db",
        "author": "Django Faiola (djangofaiola.blogspot.com), Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Productivity",
        "notes": ("The table is named starred; Favorite in this report's name is not a term read from the "
                 "database. On adams_iphone12mini, falken_ios26 and otto_ios17 the table has no column "
                 "named as a time. Its columns dictionary, definitions, displayindex, "
                 "translationattributes and languagecodescheme are not reported. The table was present "
                 "with no rows on adams_iphone12mini, falken_ios26 and otto_ios17, so this report has not "
                 "been compared with a stored row. Only the first translate.db found is read."),
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/translate.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "star",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | Google Translate 8.14.691 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | Google Translate 10.3.314 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | Google Translate 10.3.314 | 0 rows",
        }
    },
    "googleTranslateTts": {
        "name": "Google Translate Text-To-Speech",
        "description": "Rows of the tts table of Google Translate's translate.db: language, text "
                       "and stored audio",
        "author": "Django Faiola (djangofaiola.blogspot.com), Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Productivity",
        "notes": ("translate.db had no tts table on adams_iphone12mini, falken_ios26 and otto_ios17, so "
                 "this report has not been compared with a stored row. When the stored bytes match a known"
                 " audio type, the audio is written to a file in the _HTML/Productivity folder of the "
                 "report. The HTML report shows a player. The TSV and LAVA outputs show the file's path "
                 "relative to the _HTML folder. A blank Audio cell means the row has no audio or its bytes"
                 " were not recognized, so check tts.audio in translate.db. Only the first translate.db "
                 "found is read."),
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/translate.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "volume-2",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | Google Translate 8.14.691 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | Google Translate 10.3.314 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | Google Translate 10.3.314 | 0 rows",
        },
        "html_columns": ['Audio']
    }
}

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from scripts.filetype import audio_match
from scripts.html_safe import safe_local_path
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, does_table_exist_in_db, \
    sanitize_file_name

@artifact_processor
def googleTranslateHistory(context):
    source_path = get_file_path(context.get_files_found(), "translate.db")
    data_list = []

    query = '''
    SELECT
        ROWID AS "_id",
        timestamp AS "timestamp",
        (sourcelanguage || '->' || targetlanguage) AS "fromToLang",
        sourcetext,
        targettext,
        star,
        romanization
    FROM history
    '''

    data_headers = (
        ('Timestamp', 'datetime'),
        'timestamp (as stored)',
        'Language', 
        'Source text', 
        'Target text', 
        'Starred', 
        'Romanization', 
        'Location') 

    db_records = get_sqlite_db_records(source_path, query)

    for record in db_records:
        timestamp = '' if record[1] is None else str(record[1])
        converted = ''
        if isinstance(record[1], int) and not isinstance(record[1], bool):
            try:
                converted = datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=record[1])
            except OverflowError:
                converted = ''
        starred = record[5] == 1  # starred
        location = f'history (ROWID: {record[0]})'  # location

        data_list.append((converted, timestamp, record[2], record[3], record[4], starred, record[6], location))
    
    return data_headers, data_list, source_path


@artifact_processor
def googleTranslateStarred(context):
    source_path = get_file_path(context.get_files_found(), "translate.db")
    data_list = []

    query = '''
    SELECT
        ROWID AS "_id",
        (sourcelanguage || '->' || targetlanguage) AS "fromToLang",
        sourcetext,
        targettext,
        romanization
    FROM starred
    '''

    data_headers = ('Language', 'Source text', 'Target text', 'Romanization', 'Location')

    db_records = get_sqlite_db_records(source_path, query)

    for record in db_records:
        location = f'starred (ROWID: {record[0]})'  # location

        data_list.append((record[1], record[2], record[3], record[4], location))

    return data_headers, data_list, source_path


@artifact_processor
def googleTranslateTts(context):
    report_folder = context.get_report_folder()
    source_path = get_file_path(context.get_files_found(), "translate.db")
    data_list = []
    data_list_html = []

    if not does_table_exist_in_db(source_path, 'tts'):
        return (), data_list, source_path

    query = '''
    SELECT
        ROWID AS "_id",
        language,
        text,
        audio
    FROM tts
    '''

    data_headers = ('Language', 'Text', 'Audio', 'Location') 

    db_records = get_sqlite_db_records(source_path, query)

    for record in db_records:
        # audio
        audio_html = ''
        audio_ref = ''
        audio = record[3]
        if bool(audio):
            mimetype = audio_match(audio)
            if bool(mimetype):
                Path(f'{report_folder}').mkdir(parents=True, exist_ok=True)
                audio_filename = sanitize_file_name(f'audio_{record[0]}.{mimetype.extension}')
                audio_path = os.path.join(report_folder, audio_filename)
                with open(audio_path, "wb") as audio_file:
                    audio_file.write(audio)
                # Report-relative path to the audio written beside the report.
                # safe_local_path() percent-encodes it and refuses anything that
                # would leave the report folder.
                audio_ref = Path(report_folder).name + '/' + audio_filename
                audio_path_html = safe_local_path(audio_ref)
                audio_html = f'<audio controls><source src="{audio_path_html}" type="audio/ogg"><source src="{audio_path_html}" type="audio/mpeg">Your browser does not support the audio element.</audio>'

        location = f'tts (ROWID: {record[0]})'  # location

        data_list.append((record[1], record[2], audio_ref, location))
        data_list_html.append((record[1], record[2], audio_html, location))

    return data_headers, (data_list, data_list_html), source_path
