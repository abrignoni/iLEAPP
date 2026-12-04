__artifacts_v2__ = {
    'voicemail': {
        'name': 'Voicemail',
        'description': 'Extract voicemail',
        'author': '@JohannPLW - @AlexisBrignoni, Codex',
        'creation_date': '2023-09-30',
        'last_update_date': '2026-12-04',
        'requirements': "none",
        'category': 'Calls & Contacts',
        'notes': "Date is voicemail.date read as Unix seconds. On hc_ios17_2 (3 rows) and "
                 "felix23_ios16 (2 rows) each value fell 6 to 21 seconds before the modification "
                 "time in the zip's extended timestamp field for that row's <ROWID>.amr. "
                 "Trashed Date is voicemail.trashed_date read as seconds since 2001-01-01 (Cocoa). "
                 "The epoch is not sourced. It rests on one row, the only non-zero trashed_date on "
                 "hc_ios17_2, felix23_ios16 and ctf2020_ios12: it reads about 11 minutes after its "
                 "own Date that way and in 1992 as Unix seconds. A trashed_date of 0 or NULL is "
                 "left blank. ICCID receiver is map.account; its meaning is not sourced here. "
                 "flags is reported as stored without a "
                 "derived Deleted label. A. Hoog & K. Strzempka, 'iPhone and iOS Forensics' "
                 "(Syngress, 2011), lists 67 = old, 75 = deleted, 3 = recent; applicability to "
                 "the tested iOS versions is not established. With voicemail.db, a row's Audio File "
                 "and Transcript are the files named <ROWID>.amr and <ROWID>.transcript in the "
                 "folder that holds that voicemail.db. Only Library/Voicemail/voicemail.db is read. "
                 "On hc_ios17_2 and felix23_ios16 the per-account folders Library/Voicemail/A-<UUID>/ hold their own voicemail.db "
                 "and audio, whose file names matched that store's own ROWIDs on the tested images, "
                 "and are not reported when voicemail.db is present; on the 7 tested images "
                 "with voicemail rows, each of their 11 rows had a row in the top-level store with the "
                 "same remote_uid, date and sender. Without voicemail.db, audio files "
                 "are matched to transcripts by stem and metadata comes from the seeker's "
                 "FileInfo rather than database timestamps. That path has been run only "
                 "on a constructed tree, not on a registered sample.",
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
        }
    }
}

from pathlib import Path
from scripts.ilapfuncs import artifact_processor, \
    get_file_path, does_table_exist_in_db, get_sqlite_db_records, \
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
                ('Receiver', 'phonenumber'), 'ICCID receiver', 'Duration',
                ('Audio File', 'media'), 'Transcript',
                'Transcript confidence')
        else:
            query = '''
            SELECT
                voicemail.date,
                voicemail.sender,
                voicemail.callback_num,
                time(voicemail.duration, 'unixepoch'),
                voicemail.trashed_date, voicemail.flags,
                voicemail.ROWID
            FROM voicemail
            '''
            data_headers = (
                ('Date', 'datetime'), ('Trashed Date', 'datetime'), 'flags (as stored)', ('Sender', 'phonenumber'),
                ('Callback Number', 'phonenumber'), 'Duration',
                ('Audio File', 'media'), 'Transcript', 'Transcript confidence',)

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

            if table_map_exists:
                data_list.append(
                    (timestamp, trashed, flags, record[1], record[2], record[3], record[4],
                     media_item, transcription_string,
                     transcription_confidence))
            else:
                data_list.append(
                    (timestamp, trashed, flags, record[1], record[2], record[3],
                     media_item, transcription_string,
                     transcription_confidence))

    else:
        source_paths = []
        transcriptions_map = {}
        for transcript_path in extracted_transcript_files:
            t_id = Path(transcript_path).stem
            try:
                pl = get_plist_file_content(transcript_path)
                transcriptions_map[t_id] = pl
                source_paths.append(transcript_path)
            except (OSError, TypeError, ValueError):
                continue

        for audio_file_path in extracted_audio_files:
            file_name = Path(audio_file_path).name
            file_id = Path(audio_file_path).stem
            created = ''
            modified = ''
            try:
                if audio_file_path in seeker.file_infos:
                    created = convert_unix_ts_to_utc(seeker.file_infos[audio_file_path].creation_date)
                    modified = convert_unix_ts_to_utc(seeker.file_infos[audio_file_path].modification_date)
            except (KeyError, AttributeError, TypeError, ValueError):
                pass

            media_item = check_in_media(audio_file_path, file_name)
            transcript_data = transcriptions_map.get(file_id, {})
            transcription_string = transcript_data.get('transcriptionString', '')
            confidence = transcript_data.get('confidence', '')

            data_list.append((
                created,
                modified,
                file_name,
                media_item,
                transcription_string,
                confidence
            ))
            source_paths.append(audio_file_path)

        data_headers = (
            ('File Created', 'datetime'), ('File Modified', 'datetime'),
            'Audio Filename', ('Audio File', 'media'),
            'Transcript', 'Transcript confidence')
        source_file = '\n'.join(source_paths)

    return data_headers, data_list, source_file
