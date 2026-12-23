__artifacts_v2__ = {
    'voicemail': {
        'name': 'Voicemail',
        'description': ("Voicemails recorded in voicemail.db with their audio and transcript files, or the audio "
                 "and transcript files alone when there is no Library/Voicemail/voicemail.db."),
        'author': '@JohannPLW - @AlexisBrignoni, Codex, Claude',
        'creation_date': '2023-09-30',
        'last_update_date': '2026-12-23',
        'requirements': "none",
        'category': 'Calls & Contacts',
        'notes': ("Date is voicemail.date read as Unix seconds. On ctf2020_ios12, dexter_ios18, "
                 "felix23_ios16, felix_ios17, hc_ios17_2, hc_ios18_7, hc_ios26, otto_ios17 and "
                 "wilkerson_iphone16_ios26 (22 rows, 21 with audio) the modification time the extraction "
                 "records for a row's <ROWID>.amr is 5 to 22 seconds after Date on 9 rows and 1 to 992 "
                 "days after it on 12. Which event Date marks is not established. On those 9 rows the gap "
                 "is shorter than the message, so Date should not be read as the start of the recording. "
                 "Trashed Date is voicemail.trashed_date read as seconds since 2001-01-01 (Cocoa). The "
                 "epoch is not sourced. It rests on the only non-zero value in those 22 rows, on "
                 "hc_ios17_2, which reads about 11 minutes after its own Date that way and in 1992 as Unix"
                 " seconds. A trashed_date of 0 or NULL is left blank. flags is reported as stored without"
                 " a derived Deleted label. A. Hoog & K. Strzempka, 'iPhone and iOS Forensics' (Syngress, "
                 "2011), lists 67 = old, 75 = deleted, 3 = recent; none of the three occurs in those 22 "
                 "rows. Account is map.account, joined on label. On eight of those images it holds 19 or "
                 "20 digits starting with 89, the shape of a SIM card number (ICCID); no source for its "
                 "meaning was found. A database with no map table gives Callback Number "
                 "(voicemail.callback_num) in its place. Of the nine images with rows that is "
                 "ctf2020_ios12, where it is NULL on all 5 rows. With a map table callback_num is not "
                 "reported; hc_ios18_7 and hc_ios26 each hold a value in it on their one row. A row's "
                 "audio and transcript are the files named <ROWID>.amr and <ROWID>.transcript beside "
                 "voicemail.db. An .amr there with no row in the database is not reported; ctf2020_ios12 "
                 "has one. Transcript and Transcript confidence are that file's transcriptionString and "
                 "confidence; its confidenceRating and its per-segment text, times and confidence are not "
                 "reported. The per-account folders Library/Voicemail/A-<UUID>/ can hold their own "
                 "voicemail.db and audio. That voicemail.db is never read, and the audio is not reported "
                 "when Library/Voicemail/voicemail.db is present. On dexter_ios18, felix23_ios16, "
                 "felix_ios17, hc_ios17_2, hc_ios18_7, hc_ios26 and otto_ios17 those databases hold 11 "
                 "rows, and each has a row in Library/Voicemail/voicemail.db with the same remote_uid, "
                 "date and sender. On the 23 images checked whose voicemail.db has a map table, it also "
                 "has a table named deleted, which is not read and held 0 rows. ctf2020_ios12 and "
                 "hickman_ios13 have neither table. Without Library/Voicemail/voicemail.db, each .amr file"
                 " gives a row, with the .transcript of the same number in the same folder. The "
                 "per-account folders are included, so one recording can be listed twice; a transcript "
                 "with no audio file is not reported. File Modified and File Created or Changed are the "
                 "times iLEAPP read from the input for the audio file, blank when it read none. For a tar "
                 "the second is blank. For a folder input both belong to the copy in that folder, and on "
                 "macOS and Linux the second is its inode change time. This path has been run only on "
                 "constructed trees."),
        'paths': (
            '*/mobile/Library/Voicemail/voicemail.db*',
            '*/mobile/Library/Voicemail/*.amr',
            '*/mobile/Library/Voicemail/*.transcript'),
        'output_types': 'standard',
        'artifact_icon': 'microphone',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | 5 rows',
            'dexter_ios18': 'iOS 18.3.2 | 1 row',
            'felix_ios17': 'iOS 17.6.1 | 5 rows',
            'fsfull002_ios17': 'iOS 17.1 | 0 rows',
            'hc_ios17_2': 'iOS 17.2.1 | 3 rows',
            'hc_ios18_7': 'iOS 18.7.8 | 1 row',
            'hc_ios26': 'iOS 26.5.2 | 1 row',
            'iphone11_ios17': 'iOS 17.3 | 0 rows',
            'iphone12_ios18': 'iOS 18.7 | 0 rows',
            'iphone14plus_ios18': 'iOS 18.0 | 0 rows',
            'otto_ios17': 'iOS 17.5.1 | 2 rows',
            'abe_ios16': 'iOS 16.5 | 0 rows',
            'felix23_ios16': 'iOS 16.5 | 2 rows',
            'hickman_ios13': 'iOS 13.3.1 | 0 rows',
            'hickman_ios14': 'iOS 14.3 | 0 rows',
            'jess_ios15': 'iOS 15.0.2 | 0 rows',
            'magnet_ios16': 'iOS 16.1.1 | 0 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 2 rows',
        }
    }
}

from pathlib import Path
from scripts.ilapfuncs import artifact_processor, \
    get_file_path, does_table_exist_in_db, does_column_exist_in_db, get_sqlite_db_records, \
    get_plist_file_content, check_in_media, convert_unix_ts_to_utc, \
    convert_cocoa_core_data_ts_to_utc


def _file_beside(paths, db_file, name):
    """The path named exactly `name` in the folder of `db_file`, or None.

    A suffix test takes 12.amr for row 2, and the per-account A-<UUID> folders
    number their own files."""
    db_dir = Path(db_file).parent
    return next((f for f in paths if Path(f).parent == db_dir and Path(f).name == name), None)


def _row_times(date, trashed_date):
    """date as Unix seconds and trashed_date as Cocoa seconds; 0 or NULL gives ''."""
    return (convert_unix_ts_to_utc(date) if date else '',
            convert_cocoa_core_data_ts_to_utc(trashed_date) if trashed_date else '')


@artifact_processor
def voicemail(context):
    files_found = context.get_files_found()
    seeker = context.get_seeker()
    db_file = get_file_path(files_found, 'voicemail.db')
    data_list = []

    # Filter out voicemail files (Audio and Transcripts)
    extracted_audio_files = [
        file_path for file_path in files_found
        if str(file_path).endswith('.amr')
    ]
    extracted_transcript_files = [
        file_path for file_path in files_found
        if str(file_path).endswith('.transcript')
    ]

    if db_file:
        source_file = db_file

        table_map_exists = does_table_exist_in_db(db_file, 'map')

        if table_map_exists:
            query = '''
            SELECT
                voicemail.date,
                voicemail.sender,
                voicemail.receiver,
                map.account,
                time(voicemail.duration, 'unixepoch'),
                voicemail.trashed_date, voicemail.flags,
                voicemail.ROWID
            FROM voicemail
            LEFT OUTER JOIN map ON voicemail.label = map.label
            '''
            data_headers = (
                ('Date', 'datetime'), ('Trashed Date', 'datetime'), 'flags (as stored)', ('Sender', 'phonenumber'),
                ('Receiver', 'phonenumber'), 'Account (map.account)', 'Duration',
                ('Audio File', 'media'), 'Transcript',
                'Transcript confidence')
        else:
            # a table with no receiver column must still give its rows
            receiver = 'voicemail.receiver' if does_column_exist_in_db(db_file, 'voicemail', 'receiver') else 'NULL'
            query = f'''
            SELECT
                voicemail.date,
                voicemail.sender,
                {receiver},
                voicemail.callback_num,
                time(voicemail.duration, 'unixepoch'),
                voicemail.trashed_date, voicemail.flags,
                voicemail.ROWID
            FROM voicemail
            '''
            data_headers = (
                ('Date', 'datetime'), ('Trashed Date', 'datetime'), 'flags (as stored)', ('Sender', 'phonenumber'),
                ('Receiver', 'phonenumber'), ('Callback Number', 'phonenumber'), 'Duration',
                ('Audio File', 'media'), 'Transcript', 'Transcript confidence')

        db_records = get_sqlite_db_records(db_file, query)

        for record in db_records:
            timestamp, trashed = _row_times(record[0], record[-3])
            flags = record[-2]
            row_id = record[-1]
            audio_name_target = f'{row_id}.amr'
            transcript_name_target = f'{row_id}.transcript'

            media_item = ""
            real_audio_path = _file_beside(extracted_audio_files, db_file, audio_name_target)

            if real_audio_path:
                media_item = check_in_media(real_audio_path, audio_name_target)

            transcript_file_path = _file_beside(extracted_transcript_files, db_file, transcript_name_target)
            transcript = {}
            if transcript_file_path:
                try:
                    transcript = get_plist_file_content(transcript_file_path)
                except (OSError, TypeError, ValueError):
                    transcript = {}

            transcription_string = transcript.get('transcriptionString', '')
            transcription_confidence = transcript.get('confidence', '')

            data_list.append(
                (timestamp, trashed, flags, record[1], record[2], record[3], record[4],
                 media_item, transcription_string,
                 transcription_confidence))

    else:
        source_paths = []
        transcriptions_map = {}
        for transcript_path in extracted_transcript_files:
            # keyed by folder too: each A-<UUID> folder numbers its own files
            t_id = Path(transcript_path).with_suffix('')
            try:
                pl = get_plist_file_content(transcript_path)
                transcriptions_map[t_id] = pl
                source_paths.append(transcript_path)
            except (OSError, TypeError, ValueError):
                continue

        for audio_file_path in extracted_audio_files:
            file_name = Path(audio_file_path).name
            file_id = Path(audio_file_path).with_suffix('')
            created = ''
            modified = ''
            try:
                if audio_file_path in seeker.file_infos:
                    # 0 is the seekers' value for a time the input does not record
                    created = convert_unix_ts_to_utc(seeker.file_infos[audio_file_path].creation_date) or ''
                    modified = convert_unix_ts_to_utc(seeker.file_infos[audio_file_path].modification_date) or ''
            except (KeyError, AttributeError, TypeError, ValueError):
                pass

            media_item = check_in_media(audio_file_path, file_name)
            transcript_data = transcriptions_map.get(file_id, {})
            transcription_string = transcript_data.get('transcriptionString', '')
            confidence = transcript_data.get('confidence', '')

            data_list.append((
                modified,
                created,
                file_name,
                media_item,
                transcription_string,
                confidence
            ))
            source_paths.append(audio_file_path)

        data_headers = (
            ('File Modified', 'datetime'), ('File Created or Changed', 'datetime'),
            'Audio Filename', ('Audio File', 'media'),
            'Transcript', 'Transcript confidence')
        source_file = '\n'.join(source_paths)

    return data_headers, data_list, source_file
