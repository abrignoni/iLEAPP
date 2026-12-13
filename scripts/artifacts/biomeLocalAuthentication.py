__artifacts_v2__ = {
    "get_biomeLocalAuthenticationEvaluations": {
        "name": "Biome - Local Authentication Evaluations",
        "description": "Authentication evaluation records from the "
                       "LocalAuthentication.Interactive.Evaluations biome stream: the policy and "
                       "result, the available, started, success and lockout flags stored for "
                       "biometry and for passcode, and the ratchet state and ratchet arming "
                       "state each record stores.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-18",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Biome",
        "notes": "One row per written record of the "
                 "LocalAuthentication.Interactive.Evaluations stream. Field names and numbers "
                 "come from BMLocalAuthenticationEvaluations and "
                 "BMLocalAuthenticationEvaluationsMechanism protoFields in "
                 "BiomeLibrary.framework, read on macOS 27.2.1 (26B131): 1 policy, 2 result, "
                 "3 biometry, 4 passcode, 5 ratchetState and 7 ratchetArmingState, and within "
                 "biometry and passcode 1 available, 2 started, 3 success, 4 lockout and 5 "
                 "generation. Ratchet State and Ratchet Arming State names come from "
                 "BMLocalAuthenticationEvaluationsRatchetStateAsString and "
                 "BMLocalAuthenticationEvaluationsRatchetArmingStateAsString in the same "
                 "framework, with the stored number kept beside the name. That the iOS writer "
                 "uses the same schema was not checked beyond the data: every written record "
                 "decoded to those fields. Policy and Result are reported as stored, as the "
                 "framework exports no names for them: across the four iOS 26 images Policy "
                 "held 0, 1, 2, 1004, 1007, 1013, 1026 and 1028, and Result held 0 or -9 on "
                 "hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 and 0 or -7 on hc_ios26 "
                 "and falken_ios26. The schema read from the framework has no field for the "
                 "app that asked for the evaluation, and no written record on the four images "
                 "held a text field. SEGB Timestamp is the SEGB record time; what it marks "
                 "was not checked against another record. Offset is the byte offset in the "
                 "SEGB file where the record's entry starts; on the four images, all SEGB "
                 "version 2, the record data begins 8 bytes later, after the entry header. On "
                 "all four images Passcode Available held Yes, and Biometry Lockout and "
                 "Passcode Lockout No, on every row, and Passcode Started and Passcode "
                 "Success are identical on every row. Biometry Available held Yes on every "
                 "row of hill_iphone15pro_ios26 and wilkerson_iphone16_ios26 and No on every "
                 "row of hc_ios26 and falken_ios26, where Biometry Started and Biometry "
                 "Success are also No and Biometry Generation is not stored. Ratchet State "
                 "held one value per image: DisabledByConfiguration (7) on "
                 "hill_iphone15pro_ios26, Enabled (1) on wilkerson_iphone16_ios26 and "
                 "DisabledNoBiometry (4) on hc_ios26 and falken_ios26. Ratchet Arming State "
                 "held NotStarted (1) on every row except one on wilkerson_iphone16_ios26, "
                 "which held Ready (4). What a ratchet state means for the device is not "
                 "established here. Each of the four images has one file in the stream's "
                 "local folder, so SEGB File held one value on every row of an image. Records "
                 "the SEGB file marks deleted are not listed and their payloads are not "
                 "decoded: 39 on hill_iphone15pro_ios26, 152 on wilkerson_iphone16_ios26, 2 "
                 "on falken_ios26 and none on hc_ios26. The LocalAuthentication.UI.Dialogs "
                 "stream, which the framework defines with a bundleID field, has no folder on "
                 "the four images and is not read.",
        "paths": ('*/streams/*/LocalAuthentication.Interactive.Evaluations/local/*',),
        "output_types": "standard",
        "artifact_icon": "shield-lock",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 19 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 9 rows",
            "iphone11_ios17": "iOS 17.3 | 0 rows, no stream file",
            "falken_ios26": "iOS 26.2.1 | 53 rows",
            "hc_ios26": "iOS 26.5.2 | 32 rows",
        },
    }
}


import os
import struct
from datetime import timezone

from google.protobuf.message import DecodeError
from scripts import blackboxprotobuf
from scripts.ccl_segb.ccl_segb import read_segb_file
from scripts.ccl_segb.ccl_segb_common import EntryState
from scripts.ilapfuncs import artifact_processor, logfunc

_DECODE_ERRORS = (DecodeError, struct.error, KeyError, ValueError, TypeError, IndexError)
# Field names and numbers from BMLocalAuthenticationEvaluations and
# BMLocalAuthenticationEvaluationsMechanism protoFields, and state names from
# BMLocalAuthenticationEvaluationsRatchetStateAsString and
# BMLocalAuthenticationEvaluationsRatchetArmingStateAsString, read from BiomeLibrary.framework
# on macOS 27.2.1 (26B131).
_RATCHET = {0: 'Unknown', 1: 'Enabled', 2: 'EnabledStrictMode', 3: 'DisabledIneligibleDevice',
            4: 'DisabledNoBiometry', 5: 'DisabledNoPasscode', 6: 'DisabledRatchetCollapsed',
            7: 'DisabledByConfiguration', 8: 'DisabledForOtherReason'}
_ARMING = {0: 'Unknown', 1: 'NotStarted', 2: 'WaitingForCoolOff',
           3: 'WaitingForSecondAuthentication', 4: 'Ready', 5: 'Collapsed'}
_MECHANISM = (('1', 'Available'), ('2', 'Started'), ('3', 'Success'), ('4', 'Lockout'))


def _named(names, value):
    if not isinstance(value, int):
        return ''
    return f'{names[value]} ({value})' if value in names else f'Unknown value ({value})'


def _flag(value):
    if value is None:
        return ''
    return 'Yes' if value else 'No'


def _mechanism(message, number):
    mechanism = message.get(number)
    if not isinstance(mechanism, dict):
        return ('',) * (len(_MECHANISM) + 1)
    return tuple(_flag(mechanism.get(key)) for key, _ in _MECHANISM) + (
        '' if mechanism.get('5') is None else mechanism.get('5'),)


@artifact_processor
def get_biomeLocalAuthenticationEvaluations(context):
    data_list, source_dirs = [], set()
    for found in sorted(str(path) for path in context.get_files_found()):
        name = os.path.basename(found)
        if name.startswith('.') or not os.path.isfile(found):
            continue
        if '/tombstone/' in context.get_relative_path(found).replace('\\', '/'):
            continue
        source_dirs.add(os.path.dirname(found))
        for record in read_segb_file(found):
            if record.state != EntryState.Written:
                continue
            try:
                message, _ = blackboxprotobuf.decode_message(record.data)
            except _DECODE_ERRORS as error:
                logfunc(f'Local Authentication: could not decode record at offset '
                        f'{record.data_start_offset} in {name}: {error}')
                continue
            data_list.append((
                record.timestamp1.replace(tzinfo=timezone.utc),
                '' if message.get('1') is None else message.get('1'),
                '' if message.get('2') is None else message.get('2'),
                *_mechanism(message, '3'),
                *_mechanism(message, '4'),
                _named(_RATCHET, message.get('5')),
                _named(_ARMING, message.get('7')),
                name,
                record.data_start_offset,
            ))
    data_headers = (
        ('SEGB Timestamp', 'datetime'), 'Policy (as stored)', 'Result (as stored)',
        'Biometry Available', 'Biometry Started', 'Biometry Success', 'Biometry Lockout',
        'Biometry Generation (as stored)', 'Passcode Available', 'Passcode Started',
        'Passcode Success', 'Passcode Lockout', 'Passcode Generation (as stored)',
        'Ratchet State', 'Ratchet Arming State', 'SEGB File', 'Offset')
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
