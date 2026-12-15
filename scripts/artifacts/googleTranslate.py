__artifacts_v2__ = {
    "googleTranslateHistory": {
        "name": "Google Translate History",
        "description": "Rows of the history table of Google Translate's translate.db, with the "
                       "row's stored timestamp value converted to a date and time",
        "author": "Django Faiola (djangofaiola.blogspot.com), @AlexisBrignoni, Codex, Claude",
        "creation_date": "2024-05-30",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Productivity",
        "notes": "Timestamp is history.timestamp read as seconds since 1970 (UTC), and timestamp "
                 "(as stored) keeps the stored value. The unit is measured: on the 3 tested images "
                 "every value is a 10-digit integer, and on falken_ios26 the newest value equals "
                 "the modification time of translate.db to the second. What event the value "
                 "marks is not established.",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/translate.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "typography",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | Google Translate 8.14.691 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 5 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
        }
    },
    "googleTranslateStarred": {
        "name": "Google Translate Favorite Translations",
        "description": "Favorite translations from Google Translate App",
        "author": "Django Faiola (djangofaiola.blogspot.com)",
        "creation_date": "2024-05-30",
        "last_update_date": "2025-01-09",
        "requirements": "none",
        "category": "Productivity",
        "notes": "",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/translate.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "star",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | Google Translate 8.14.691 | 0 rows",
        }
    },
    "googleTranslateTts": {
        "name": "Google Translate Text-To-Speech",
        "description": "Text-To-Speech from Google Translate App",
        "author": "Django Faiola (djangofaiola.blogspot.com)",
        "creation_date": "2024-05-30",
        "last_update_date": "2025-01-09",
        "requirements": "none",
        "category": "Productivity",
        "notes": "",
        "paths": ('*/mobile/Containers/Data/Application/*/Documents/translate.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "volume-2",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | Google Translate 8.14.691 | 0 rows",
        },
        "html_columns": ['Audio']
    }
}

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from scripts.filetype import audio_match
from scripts.html_safe import safe_local_path
from scripts.ilapfuncs import artifact_processor, get_file_path, get_sqlite_db_records, does_table_exist_in_db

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
                audio_filename = f'audio_{record[0]}.{mimetype.extension}'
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
