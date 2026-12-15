""" batteryBDC """
__artifacts_v2__ = {
    "battery_bdc": {
        "name": "Battery Data Collection (BDC)",
        "description": "Battery state rows (charge, capacity, charging, temperature, current, voltage) from "
                       "Battery Data Collection (BDC) SBC logs, one row per CSV row",
        "author": "@stark4n6, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-03-18",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per CSV data row of each BDC_SBC file. Timestamp is the stored TimeStamp text read as UTC; TimeStamp (as stored) keeps the text, which carries no zone. The zone is measured, not sourced: of 959 BDC files with a zone-less TimeStamp on 15 corpus images, 135 files on all 15 images have a last row within 6 seconds of the file\'s modification time read as UTC, and only 4 files, on otto_ios17 and felix_ios17, sit within two minutes of a whole-hour offset of 1 to 14 hours (three at 12 hours, one at 9). On felix23_ios16, whose /private/var/db/timezone/localtime link names US/Pacific, the one file with a last row near its modification time is within 3 seconds of it read as UTC, where Pacific time would put it 7 or 8 hours off. Text in another form leaves Timestamp blank. "
                 "Temperature scale: the stored "
                 "Temperature value is read as centi-Celsius (Celsius x 100). On the 29,767 rows of the "
                 "12 tested images, dividing by 100 gives 3.4 to 48.8 C, while the x 1000 scale the "
                 "reference below states would give 0.3 to 4.9 C; the scale is this measurement, not a "
                 "source. Each file's header row is read: TimeStamp, CurrentCapacity, IsCharging, "
                 "Temperature, Amperage, Voltage and StateOfCharge are taken from the column carrying "
                 "that exact name, and from positions 1, 3, 4, 5, 6, 8 and 9 (counting from 1) when the "
                 "header does not carry the name; on the tested images every file carried all seven "
                 "names. StateOfCharge (as stored) and CurrentCapacity (as stored) are those fields as "
                 "written; the reference reads them as the capacity the phone shows and the raw "
                 "capacity, which no Apple source consulted here confirms. Watts is read from the column "
                 "named Watts, else from position 19; on the tested images only the 19-column files (82 "
                 "files on 3 images) carried it, and Watts is empty on every row of the 9-, 13-, 16- and "
                 "18-column files. Data rows too short to hold those "
                 "columns are skipped and the run log, not the report, records each one; no row was skipped on the tested images. The mA and mV units on Amperage and Voltage are the reference's; no Apple source consulted here confirms them. Reference: "
                 "Kevin Pagano, 'BDC - More Battery Temps & Charging Stats for iOS', "
                 "https://www.stark4n6.com/2026/03/bdc-more-battery-temps-charging-stats.html",
        "paths": ('*/Battery/BDC/BDC_SBC_*.csv', '*/BatteryBDC/BDC_SBC_*.csv'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 2942 rows",
            "felix_ios17": "iOS 17.6.1 | 1479 rows",
            "fsfull002_ios17": "iOS 17.1 | 1744 rows",
            "hc_ios18_7": "iOS 18.7.8 | 3069 rows",
            "iphone11_ios17": "iOS 17.3 | 7599 rows",
            "iphone12_ios18": "iOS 18.7 | 688 rows",
            "iphone14plus_ios18": "iOS 18.0 | 393 rows",
            "otto_ios17": "iOS 17.5.1 | 3121 rows",
            "abe_ios16": "iOS 16.5 | 5221 rows",
            "felix23_ios16": "iOS 16.5 | 2154 rows",
            "jess_ios15": "iOS 15.0.2 | 550 rows",
            "magnet_ios16": "iOS 16.1.1 | 807 rows",
        }
    },
    "battery_bdc_once": {
        "name": "Battery Data Collection (BDC) - Once",
        "description": "ChemID, AlgoChemID, EEEE, YWW, DesignCapacity and GasGaugeFirmwareVersion from BDC_Once logs, one row per CSV row",
        "author": "@stark4n6, @ChrisJr404, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamp is the stored TimeStamp text read as UTC; TimeStamp (as stored) keeps the text, which carries no zone. The zone is measured, not sourced: of 959 BDC files with a zone-less TimeStamp on 15 corpus images, 135 files on all 15 images have a last row within 6 seconds of the file\'s modification time read as UTC, and only 4 files, on otto_ios17 and felix_ios17, sit within two minutes of a whole-hour offset of 1 to 14 hours (three at 12 hours, one at 9). On felix23_ios16, whose /private/var/db/timezone/localtime link names US/Pacific, the one file with a last row near its modification time is within 3 seconds of it read as UTC, where Pacific time would put it 7 or 8 hours off. Text in another form leaves Timestamp blank. "
                 "One row per CSV data row; each of the 14 BDC_Once files on the 12 tested images held "
                 "one data row. When the file is written is not sourced here. GasGaugeFirmwareVersion is "
                 "present in the files whose header carries it. Design Capacity is reported as stored; "
                 "its unit is not sourced here. Columns are read by header name, so a file without a column still parses and that column is empty (1 of the 14 tested files had no GasGaugeFirmwareVersion).",
        "paths": ('*/Battery/BDC/BDC_Once_*.csv', '*/BatteryBDC/BDC_Once_*.csv'),
        "output_types": "standard",
        "artifact_icon": "battery",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 2 rows",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
        },
    },
    "battery_bdc_daily": {
        "name": "Battery Data Collection (BDC) - Daily",
        "description": "Battery health rows (capacity, cycle count, maximum capacity percent) from BDC_Daily "
                       "logs, one row per CSV row",
        "author": "@stark4n6, @ChrisJr404, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamp is the stored TimeStamp text read as UTC; TimeStamp (as stored) keeps the text, which carries no zone. The zone is measured, not sourced: of 959 BDC files with a zone-less TimeStamp on 15 corpus images, 135 files on all 15 images have a last row within 6 seconds of the file\'s modification time read as UTC, and only 4 files, on otto_ios17 and felix_ios17, sit within two minutes of a whole-hour offset of 1 to 14 hours (three at 12 hours, one at 9). On felix23_ios16, whose /private/var/db/timezone/localtime link names US/Pacific, the one file with a last row near its modification time is within 3 seconds of it read as UTC, where Pacific time would put it 7 or 8 hours off. Text in another form leaves Timestamp blank. "
                 "One row per CSV data row. Despite the file name, rows are not one per day: on the 12 "
                 "tested images most dates carry two rows and some one. Qmax0, NominalChargeCapacity, "
                 "MaxCapacityPercent and ChargingVoltage are reported as stored; their units are not "
                 "sourced here. MaxCapacityPercent is read where the header carries it (files on 7 of "
                 "the 12 tested images) and is empty in files without it; whether it is the Maximum "
                 "Capacity shown in Settings is not sourced here. TimeAtHighSoc is left as its raw hex "
                 "token; its encoding is not established. Columns are read by header name.",
        "paths": ('*/Battery/BDC/BDC_Daily_*.csv', '*/BatteryBDC/BDC_Daily_*.csv'),
        "output_types": "standard",
        "artifact_icon": "battery",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 247 rows",
            "felix_ios17": "iOS 17.6.1 | 163 rows",
            "fsfull002_ios17": "iOS 17.1 | 206 rows",
            "hc_ios18_7": "iOS 18.7.8 | 288 rows",
            "iphone11_ios17": "iOS 17.3 | 601 rows",
            "iphone12_ios18": "iOS 18.7 | 51 rows",
            "iphone14plus_ios18": "iOS 18.0 | 53 rows",
            "otto_ios17": "iOS 17.5.1 | 132 rows",
            "abe_ios16": "iOS 16.5 | 260 rows",
            "felix23_ios16": "iOS 16.5 | 256 rows",
            "jess_ios15": "iOS 15.0.2 | 60 rows",
            "magnet_ios16": "iOS 16.1.1 | 96 rows",
        },
    },
    "battery_bdc_weekly": {
        "name": "Battery Data Collection (BDC) - Weekly",
        "description": "RaTableRaw0, TotalOperatingTime and gas gauge firmware version from "
                       "BDC_Weekly logs, reported as stored",
        "author": "@stark4n6, @ChrisJr404, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamp is the stored TimeStamp text read as UTC; TimeStamp (as stored) keeps the text, which carries no zone. The zone is measured, not sourced: of 959 BDC files with a zone-less TimeStamp on 15 corpus images, 135 files on all 15 images have a last row within 6 seconds of the file\'s modification time read as UTC, and only 4 files, on otto_ios17 and felix_ios17, sit within two minutes of a whole-hour offset of 1 to 14 hours (three at 12 hours, one at 9). On felix23_ios16, whose /private/var/db/timezone/localtime link names US/Pacific, the one file with a last row near its modification time is within 3 seconds of it read as UTC, where Pacific time would put it 7 or 8 hours off. Text in another form leaves Timestamp blank. "
                 "One row per CSV data row. On the 12 tested images 158 of the 190 gaps between consecutive rows were seven calendar days; the others ranged from 0 to 48 calendar days. RaTableRaw0 is left as its raw "
                 "hex token here; its encoding and meaning are not established.",
        "paths": ('*/Battery/BDC/BDC_Weekly_*.csv', '*/BatteryBDC/BDC_Weekly_*.csv'),
        "output_types": "standard",
        "artifact_icon": "battery",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 20 rows",
            "felix_ios17": "iOS 17.6.1 | 13 rows",
            "fsfull002_ios17": "iOS 17.1 | 20 rows",
            "hc_ios18_7": "iOS 18.7.8 | 26 rows",
            "iphone11_ios17": "iOS 17.3 | 44 rows",
            "iphone12_ios18": "iOS 18.7 | 5 rows",
            "iphone14plus_ios18": "iOS 18.0 | 6 rows",
            "otto_ios17": "iOS 17.5.1 | 12 rows",
            "abe_ios16": "iOS 16.5 | 19 rows",
            "felix23_ios16": "iOS 16.5 | 23 rows",
            "jess_ios15": "iOS 15.0.2 | 6 rows",
            "magnet_ios16": "iOS 16.1.1 | 8 rows",
        },
    },
    "battery_bdc_obc": {
        "name": "Battery Data Collection (BDC) - OBC",
        "description": "External power and charging fields (FamilyCode, ExternalConnected, ChargingOverride, "
                       "NotChargingReason) from BDC_OBC logs, one row per CSV row",
        "author": "@stark4n6, @ChrisJr404, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamp is the stored TimeStamp text read as UTC; TimeStamp (as stored) keeps the text, which carries no zone. The zone is measured, not sourced: of 959 BDC files with a zone-less TimeStamp on 15 corpus images, 135 files on all 15 images have a last row within 6 seconds of the file\'s modification time read as UTC, and only 4 files, on otto_ios17 and felix_ios17, sit within two minutes of a whole-hour offset of 1 to 14 hours (three at 12 hours, one at 9). On felix23_ios16, whose /private/var/db/timezone/localtime link names US/Pacific, the one file with a last row near its modification time is within 3 seconds of it read as UTC, where Pacific time would put it 7 or 8 hours off. Text in another form leaves Timestamp blank. "
                 "One row per CSV data row; what writes a row is not sourced here. FamilyCode is reported as stored and as hex. For a negative value, 2^32 is added before the hex is formed (its unsigned 32-bit form). On the 12 tested images FamilyCode "
                 "was empty on 1,154 of 2,729 rows and negative on the other 1,575. Its correspondence "
                 "to IOKit adapter family codes is not sourced here. Vac Voltage Limit is reported as "
                 "stored; its unit is not sourced here. NotChargingReason is reported as stored; the "
                 "meaning of its values is not established.",
        "paths": ('*/Battery/BDC/BDC_OBC_*.csv', '*/BatteryBDC/BDC_OBC_*.csv'),
        "output_types": "standard",
        "artifact_icon": "plug",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 589 rows",
            "felix_ios17": "iOS 17.6.1 | 104 rows",
            "fsfull002_ios17": "iOS 17.1 | 118 rows",
            "hc_ios18_7": "iOS 18.7.8 | 315 rows",
            "iphone11_ios17": "iOS 17.3 | 228 rows",
            "iphone12_ios18": "iOS 18.7 | 102 rows",
            "iphone14plus_ios18": "iOS 18.0 | 11 rows",
            "otto_ios17": "iOS 17.5.1 | 305 rows",
            "abe_ios16": "iOS 16.5 | 753 rows",
            "felix23_ios16": "iOS 16.5 | 123 rows",
            "jess_ios15": "iOS 15.0.2 | 52 rows",
            "magnet_ios16": "iOS 16.1.1 | 29 rows",
        },
    },
    "battery_bdc_smartcharging": {
        "name": "Battery Data Collection (BDC) - SmartCharging",
        "description": "Charging state, charge limit and decision fields from "
                       "BDC_SmartCharging logs, reported as stored",
        "author": "@stark4n6, @ChrisJr404, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamp is the stored TimeStamp text read as UTC; TimeStamp (as stored) keeps the text, which carries no zone. The zone is measured, not sourced: of 959 BDC files with a zone-less TimeStamp on 15 corpus images, 135 files on all 15 images have a last row within 6 seconds of the file\'s modification time read as UTC, and only 4 files, on otto_ios17 and felix_ios17, sit within two minutes of a whole-hour offset of 1 to 14 hours (three at 12 hours, one at 9). On felix23_ios16, whose /private/var/db/timezone/localtime link names US/Pacific, the one file with a last row near its modification time is within 3 seconds of it read as UTC, where Pacific time would put it 7 or 8 hours off. Text in another form leaves Timestamp blank. "
                 "One row per CSV data row; what writes a row is not sourced here. ChargeLimit and "
                 "ChargingState are reported as stored; their meaning is not sourced here. Columns are "
                 "read by header name, so files of different versions stay aligned; DecisionMaker is "
                 "carried by some files only (on 8 of the 11 tested images with this file) and is empty "
                 "for files without it.",
        "paths": ('*/Battery/BDC/BDC_SmartCharging_*.csv', '*/BatteryBDC/BDC_SmartCharging_*.csv'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 618 rows",
            "felix_ios17": "iOS 17.6.1 | 64 rows",
            "fsfull002_ios17": "iOS 17.1 | 75 rows",
            "hc_ios18_7": "iOS 18.7.8 | 248 rows",
            "iphone11_ios17": "iOS 17.3 | 245 rows",
            "iphone12_ios18": "iOS 18.7 | 79 rows",
            "iphone14plus_ios18": "iOS 18.0 | 12 rows",
            "otto_ios17": "iOS 17.5.1 | 475 rows",
            "abe_ios16": "iOS 16.5 | 182 rows",
            "felix23_ios16": "iOS 16.5 | 30 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows (no BDC_SmartCharging file)",
            "magnet_ios16": "iOS 16.1.1 | 8 rows",
        },
    },
    "battery_bdc_cpmsrc": {
        "name": "Battery Data Collection (BDC) - CPMSRC",
        "description": "Impedance columns from BDC_CPMSRC logs, reported as stored; not "
                       "exercised on any tested image",
        "author": "@stark4n6, @ChrisJr404, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Nine value columns are read by header name: ImpedanceR0PlusRtrace, four ImpedanceR "
                 "columns and four RCFreq columns, reported as stored. The CSV is read as UTF-8. None of the 5 images this artifact was run on carries this file, so the parsing, cadence and column meanings are not exercised. The source of the column names is not recorded here.",
        "paths": ('*/Battery/BDC/BDC_CPMSRC_*.csv', '*/BatteryBDC/BDC_CPMSRC_*.csv'),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "battery_bdc_timestamps": {
        "name": "Battery Data Collection (BDC) - Timestamps",
        "description": "System time and RTC tick pairs from BDC_Timestamps logs. The two times "
                       "are converted to UTC and the stored text is kept beside them.",
        "author": "@stark4n6, @ChrisJr404, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Each file row holds two system times (reference_system_time and set_system_time) and "
                 "two RTC tick values (reference_rtc_ticks and current_rtc_ticks); the output shows the "
                 "two times first, then the two tick values. Which tick value goes with which time, and "
                 "what writes a row, are not sourced here. The stored times end in a signed four-digit suffix in the form of a UTC offset (zero on all 30 values of the 7 images run; a non-zero suffix was not seen, so that conversion is not exercised). Reference System Time and Set System Time convert each text from that offset, and the two (as stored) columns keep the text. That the suffix is a UTC offset is measured, not sourced: on 7 of 12 corpus images with a BDC_Timestamps file, the last set_system_time is within 1 second of the file's modification time read as UTC; on the other 5 the file was modified before that time. Text in another form leaves the time blank.",
        "paths": ('*/Battery/BDC/BDC_Timestamps_*.csv', '*/BatteryBDC/BDC_Timestamps_*.csv'),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "iphone14plus_ios18": "iOS 18.0 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 2 rows"
        },
    },
}

import csv
import os
from datetime import datetime, timezone
from scripts.ilapfuncs import artifact_processor, logfunc


def _bdc_time(text):
    """A BDC time cell as a UTC datetime, or '' when it is not in a form seen on the tested images.

    'YYYY-MM-DD HH:MM:SS' (no zone) is read as UTC, a reading measured against the files'
    modification times (see the artifact notes). 'YYYY-MM-DD HH:MM:SS +HHMM', the
    BDC_Timestamps form, is converted from the offset it carries.
    """
    text = (text or '').strip()
    for fmt, has_zone in (('%Y-%m-%d %H:%M:%S %z', True), ('%Y-%m-%d %H:%M:%S', False)):
        try:
            parsed = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return parsed.astimezone(timezone.utc) if has_zone else parsed.replace(tzinfo=timezone.utc)
    return ''


def _with_time(rows):
    """Each row with its first cell converted and placed in front of the stored text."""
    return [(_bdc_time(row[0]), *row) for row in rows]


# BDC_SBC header names with the zero-based position used when a header lacks the name.
_SBC_COLUMNS = (('timestamp', 0), ('currentcapacity', 2), ('ischarging', 3),
                ('temperature', 4), ('amperage', 5), ('voltage', 7), ('stateofcharge', 8))


def _col(row, index, default=''):
    return row[index] if len(row) > index else default


def _header_index(header, key):
    """Index of the column whose (normalized) name equals or starts with key, else None."""
    key = key.strip().lower()
    normed = [h.strip().lower() for h in header]
    if key in normed:
        return normed.index(key)
    for i, name in enumerate(normed):
        if name.startswith(key):
            return i
    return None


def _resolve(header, keys):
    return [_header_index(header, k) for k in keys]


def _values(row, indices):
    return [row[i] if (i is not None and i < len(row)) else '' for i in indices]


def _source_dirs(context):
    """Newline-joined directories of the files this artifact matched."""
    return '\n'.join(sorted({os.path.dirname(str(f)) for f in context.get_files_found()}))


def _iter_bdc_files(context):
    """Yield (relative_source, header, remaining_rows) for each BDC CSV, header row skipped."""
    for file_found in context.get_files_found():
        file_found = str(file_found)
        with open(file_found, 'r', encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=',')
            header = next(reader, None)
            if header is None:
                continue
            source = context.get_relative_path(file_found)
            yield source, header, reader


def _simple_stream(context, keys):
    """Resolve keys by header name for every file and flatten rows, appending the source path."""
    data_list = []
    for source, header, reader in _iter_bdc_files(context):
        indices = _resolve(header, keys)
        for row in reader:
            data_list.append((*_values(row, indices), source))
    return data_list


@artifact_processor
def battery_bdc(context):
    """
    Processes battery data from Battery Data Collection (BDC) logs
    """

    data_list = []
    files_found = context.get_files_found()

    for file_found in files_found:
        file_found = str(file_found)

        with open(file_found, 'r', encoding='utf-8') as f:
            delimited = csv.reader(f, delimiter=',')
            header = next(delimited, None)
            if header is None:
                continue
            normed = [h.strip().lower() for h in header]
            # Exact header name where the file carries it, else the fixed position.
            (i_ts, i_cap, i_chg, i_temp, i_amp, i_volt, i_soc) = [
                normed.index(name) if name in normed else position
                for name, position in _SBC_COLUMNS]
            # Watts by header name, else position 19 (the 19-column layout carries it there)
            i_watts = normed.index('watts') if 'watts' in normed else 18

            for item in delimited:
                if len(item) < 9:
                    logfunc(
                        f"Skipping BDC data row: expected at least 9 columns, "
                        f"found {len(item)}"
                    )
                    continue
                if len(item) <= max(i_ts, i_cap, i_chg, i_temp, i_amp, i_volt, i_soc):
                    logfunc(
                        f"Skipping BDC data row: named columns not present, "
                        f"found {len(item)} columns"
                    )
                    continue
                timestamp = item[i_ts]
                current_cap = item[i_cap]
                is_charging = int(item[i_chg])
                if is_charging == 0:
                    charging_status = 'No'
                elif is_charging == 1:
                    charging_status = 'Yes'
                else:
                    charging_status = is_charging
                temp = round(float(item[i_temp]) / 100 * 1.8 + 32, 3)
                temp2 = float(item[i_temp]) / 100
                amperage = item[i_amp]
                voltage = item[i_volt]
                soc = item[i_soc]
                watts = _col(item, i_watts)

                data_list.append((
                    _bdc_time(timestamp), timestamp, soc, current_cap, charging_status, temp, temp2,
                    amperage, voltage, watts, context.get_relative_path(file_found),
                ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'TimeStamp (as stored)',
        'StateOfCharge (as stored)',
        'CurrentCapacity (as stored)',
        'Is Charging',
        'Temperature (F)',
        'Temperature (C)',
        'Amperage (mA)',
        'Voltage (mV)',
        'Watts',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)


@artifact_processor
def battery_bdc_once(context):
    """Static per-battery identity from BDC_Once logs"""
    keys = ['TimeStamp', 'ChemID', 'AlgoChemID', 'EEEE', 'YWW',
            'DesignCapacity', 'GasGaugeFirmwareVersion']
    data_list = _with_time(_simple_stream(context, keys))
    data_headers = (
        ('Timestamp', 'datetime'),
        'TimeStamp (as stored)',
        'Chem ID',
        'Algo Chem ID',
        'EEEE (as stored)',
        'YWW (as stored)',
        'Design Capacity (as stored)',
        'Gas Gauge Firmware Version',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)


@artifact_processor
def battery_bdc_daily(context):
    """Daily battery health snapshots from BDC_Daily logs"""
    keys = ['TimeStamp', 'WeightedRa', 'Qmax0', 'CycleCount', 'NominalChargeCapacity',
            'MaxCapacityPercent', 'TimeAtHighSoc', 'ChargingVoltage', 'BHServiceFlags',
            'BHCalibrationFlags']
    data_list = _with_time(_simple_stream(context, keys))
    data_headers = (
        ('Timestamp', 'datetime'),
        'TimeStamp (as stored)',
        'Weighted Ra',
        'Qmax0 (as stored)',
        'Cycle Count',
        'Nominal Charge Capacity (as stored)',
        'Max Capacity Percent (as stored)',
        'Time At High SoC',
        'Charging Voltage (as stored)',
        'BH Service Flags',
        'BH Calibration Flags',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)


@artifact_processor
def battery_bdc_weekly(context):
    """Weekly gauge resistance table from BDC_Weekly logs"""
    keys = ['TimeStamp', 'RaTableRaw0', 'TotalOperatingTime', 'GasGaugeFirmwareVersion']
    data_list = _with_time(_simple_stream(context, keys))
    data_headers = (
        ('Timestamp', 'datetime'),
        'TimeStamp (as stored)',
        'Ra Table Raw0',
        'Total Operating Time (as stored)',
        'Gas Gauge Firmware Version',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)


@artifact_processor
def battery_bdc_obc(context):
    """On-charger / external power events from BDC_OBC logs"""
    keys = ['TimeStamp', 'FamilyCode', 'ExternalConnected', 'AppleRawExternalConnected',
            'ChargingOverride', 'NotChargingReason', 'VacVoltageLimit']
    data_list = []
    for source, header, reader in _iter_bdc_files(context):
        indices = _resolve(header, keys)
        for row in reader:
            vals = _values(row, indices)
            family = vals[1]
            family_hex = ''
            try:
                fc = int(family)
                if fc < 0:
                    fc += 2 ** 32
                family_hex = f'0x{fc:08X}'
            except (ValueError, TypeError):
                family_hex = ''
            data_list.append((
                _bdc_time(vals[0]), vals[0], vals[1], family_hex, vals[2], vals[3], vals[4], vals[5], vals[6],
                source,
            ))
    data_headers = (
        ('Timestamp', 'datetime'),
        'TimeStamp (as stored)',
        'Family Code',
        'Family Code (Hex)',
        'External Connected',
        'Apple Raw External Connected',
        'Charging Override',
        'Not Charging Reason',
        'Vac Voltage Limit (as stored)',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)


@artifact_processor
def battery_bdc_smartcharging(context):
    """Optimized Battery Charging policy decisions from BDC_SmartCharging logs"""
    keys = ['TimeStamp', 'ChargingState', 'InflowState', 'ChargeLimit', 'CheckPoint',
            'DecisionMaker', 'ModeOfOperation']
    data_list = _with_time(_simple_stream(context, keys))
    data_headers = (
        ('Timestamp', 'datetime'),
        'TimeStamp (as stored)',
        'Charging State',
        'Inflow State',
        'Charge Limit (as stored)',
        'Check Point',
        'Decision Maker',
        'Mode Of Operation',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)


@artifact_processor
def battery_bdc_cpmsrc(context):
    """Battery RC equivalent-circuit impedance model from BDC_CPMSRC logs"""
    keys = ['TimeStamp', 'ImpedanceR0PlusRtrace', 'ImpedanceR1', 'ImpedanceR2',
            'ImpedanceR3', 'ImpedanceR4', 'ImpedanceRCFreq1', 'ImpedanceRCFreq2',
            'ImpedanceRCFreq3', 'ImpedanceRCFreq4']
    data_list = _simple_stream(context, keys)
    data_headers = (
        'Timestamp (as stored)',
        'R0 + Rtrace (as stored)',
        'R1 (as stored)',
        'R2 (as stored)',
        'R3 (as stored)',
        'R4 (as stored)',
        'RC Freq1 (as stored)',
        'RC Freq2 (as stored)',
        'RC Freq3 (as stored)',
        'RC Freq4 (as stored)',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)


@artifact_processor
def battery_bdc_timestamps(context):
    """RTC-to-wall-clock set events from BDC_Timestamps logs"""
    keys = ['reference_system_time', 'set_system_time',
            'reference_rtc_ticks', 'current_rtc_ticks']
    data_list = [(_bdc_time(row[0]), _bdc_time(row[1]), *row)
                 for row in _simple_stream(context, keys)]
    data_headers = (
        ('Reference System Time', 'datetime'),
        ('Set System Time', 'datetime'),
        'reference_system_time (as stored)',
        'set_system_time (as stored)',
        'Reference RTC Ticks',
        'Current RTC Ticks',
        'Source File',
    )
    return data_headers, data_list, _source_dirs(context)
