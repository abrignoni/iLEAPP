__artifacts_v2__ = {
    "voiceTriggers": {
        "name": "Voice-Triggers",
        "description": "Audio files and their JSON metadata from "
                       "Library/VoiceTrigger/SAT/*/td/audio. On the tested images "
                       "grainedDate, where present, is a date with no time. What it records "
                       "is not established.",
        "author": "@Anna-Mariya Mateyna, @AlexisBrignoni, Codex",
        "creation_date": "2020-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Where present, the grainedDate value is stored as eight digits (YYYYMMDD) with "
                 "no time and is shown as YYYY-MM-DD; a value that does not parse that way is "
                 "shown as stored. A file with no grainedDate key gives a blank date, as 5 of the "
                 "6 files on hickman_ios13 do. It is a date, not an instant, and what it records "
                 "is not established. Product Type is the productType value as stored. It is not "
                 "established that it names the examined device: otto_ios17 holds two different "
                 "values. Training Type is the trainingType value as stored; the values seen on "
                 "the tested images are explicit and implicit, and what they stand for is not "
                 "established here. Utterance Wav Path is the utteranceWav value as stored, a "
                 "path recorded in the JSON; what it points to is not established. Audio File is "
                 "the .wav with the same file name found beside the JSON. It is not looked up "
                 "from the utteranceWav path, which can name a different folder. The JSON also "
                 "holds productVersion and, on some files, buildVersion, triggerSource, "
                 "audioInputSource, handheld, containsPayload and otherSourceProfileMatch. These "
                 "are not shown. meta_version.json is not read.",
        "paths": ('*/Library/VoiceTrigger/SAT/*/td/audio/*.json', '*/Library/VoiceTrigger/SAT/*/td/audio/*.wav'),
        "output_types": "standard",
        "artifact_icon": "microphone",
        "sample_data": {
            "cookbook_ios1751": "iOS 17.5.1 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 5 rows",
            "felix_ios17": "iOS 17.6.1 | 10 rows",
            "iphone11_ios17": "iOS 17.3 | 5 rows",
            "otto_ios17": "iOS 17.5.1 | 9 rows",
            "abe_ios16": "iOS 16.5 | 5 rows",
            "felix23_ios16": "iOS 16.5 | 10 rows",
            "hickman_ios13": "iOS 13.3.1 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "hickman_ios15": "iOS 15.3.1 | 5 rows",
        }
    }
}

import json
import datetime
import os

from scripts.ilapfuncs import (
    artifact_processor,
    logfunc,
    check_in_media
)


def format_time(date_time_str):
    try:
        return datetime.datetime.strptime(date_time_str, '%Y%m%d').strftime('%Y-%m-%d')
    except (TypeError, ValueError):
        return date_time_str


@artifact_processor
def voiceTriggers(context):
    files_found = context.get_files_found()

    data_list = []
    json_files = [str(f) for f in files_found if str(f).endswith('.json') and 'meta_version.json' not in str(f)]

    for info_file in json_files:
        wav_file_path = info_file.replace('.json', '.wav')
        audio_id = None
        if os.path.exists(wav_file_path):
            audio_id = check_in_media(wav_file_path)

        try:
            with open(info_file, "rb") as file:
                fl = json.load(file)
                if 'grainedDate' in fl:
                    creation_date = format_time(fl['grainedDate'])
                else:
                    creation_date = ''

                data_list.append((
                    creation_date,
                    fl.get('productType', ''),
                    fl.get('trainingType', ''),
                    fl.get('utteranceWav', ''),
                    audio_id,
                    context.get_relative_path(info_file)
                ))

        except (OSError, TypeError, ValueError, KeyError) as e:
            logfunc(f"Error processing {info_file}: {e}")

    data_headers = (
        'Date (grainedDate, no time or zone)',
        'Product Type',
        'Training Type',
        'Utterance Wav Path',
        ('Audio File', 'media'),
        'Source File'
    )

    source_path = json_files[0] if json_files else ''

    return data_headers, data_list, source_path
