"""
This module parses AppConduit log files to extract information about device
interactions between iPhone and other iOS devices (e.g., Apple Watch).
"""

__artifacts_v2__ = {
    'app_conduit': {
        'name': 'App Conduit',
        'description': "Device connection and disconnection entries parsed from the AppConduit "
                       "log files",
        'author': '@ydkhatri',
        'creation_date': '2020-08-05',
        "last_update_date": "2026-12-19",
        'requirements': 'none',
        'category': 'Installed Apps',
        'notes': 'The log lines record no time zone, so Logged Time shows the logged date and '
                 'time as text, not as a UTC time. On the tested images the logged time is behind '
                 'UTC by a whole number of hours: the last line of each log file (2 on '
                 'hickman_ios14, 2 on iphone11_ios17) is exactly 5 hours (February) or 4 hours '
                 '(July) behind the file modification time the extraction records in UTC, which '
                 'fits US Eastern time with daylight saving. A Disconnected row takes its device '
                 'type and OS build from the first Connected line read with the same pairing id, '
                 'in the order the files and lines are read, and those cells are blank when no such '
                 'line was read before it. Device Model and OS Version are not read from the log '
                 'line. They are looked up from iLEAPP\'s own device and build tables using the '
                 'logged device type and build. The Connected line also holds a case size and an '
                 'OS version number, which this artifact does not show.',
        'paths': ('*/mobile/Library/Logs/AppConduit/AppConduit.log.*',),
        'output_types': 'standard',
        'artifact_icon': 'activity',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 64 rows',
            'hickman_ios13': 'iOS 13.3.1 | 40 rows',
            'hickman_ios14': 'iOS 14.3 | 74 rows',
        }
    }
}

import pathlib
import re

from datetime import datetime

from scripts.ilapfuncs import artifact_processor, get_txt_file_content


@artifact_processor
def app_conduit(context):
    """
    Parses each log file found and from lines that match a specific regular
    expression pattern extracts device connection and disconnection events,
    along with associated device information.
    """

    files_found = context.get_files_found()
    source_paths = set()
    data_list = []
    device_type_and_info = {}

    info = ''
    reg_filter = r'(([A-Za-z]+[\s]+([a-zA-Z]+[\s]+[0-9]+)[\s]+' + \
        r'([0-9]+\:[0-9]+\:[0-9]+)[\s]+([0-9]{4}))([\s]+[\[\d\]]+[\s]+' + \
        r'[\<a-z\>]+[\s]+[\(\w\)]+)[\s\-]+(((.*)(device+\:([\w]+\-[\w]+\-' + \
        r'[\w]+\-[\w]+\-[\w]+))(.*)$)))'
    date_filter = re.compile(reg_filter)

    for file_found in files_found:
        if file_found.startswith('\\\\?\\'):
            file_name = pathlib.Path(file_found[4:]).name
            file_location = pathlib.Path(file_found[4:]).parent
        else:
            file_name = pathlib.Path(file_found).name
            file_location = pathlib.Path(file_found).parent
        source_paths.add(str(file_location))

        file = get_txt_file_content(file_found)
        for line in file:
            line_match = re.match(date_filter, line)

            if line_match:
                date_time = line_match.group(3, 5, 4)
                conv_time = ' '.join(date_time)
                # The line holds no zone: keep the logged local time as text
                try:
                    dtime_obj = datetime.strptime(
                        conv_time, '%b %d %Y %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
                except ValueError:
                    dtime_obj = conv_time

                values = line_match.group(9)
                device_id = line_match.group(11)

                if 'devicesAreNowConnected' in values:
                    pairing_id = line_match.group(12).split(' ')[3][:-1]
                    device_type = line_match.group(12).split(' ')[4]
                    device_model = context.lookup_metadata('apple_device_id_to_model', device_type)
                    os_build = line_match.group(12).split(' ')[7].strip('()')
                    os_version = context.get_apple_os_version(os_build, device_type)
                    device_type_and_info.setdefault(
                        pairing_id, {'device_type': device_type,
                                     'device_model': device_model,
                                     'os_build': os_build,
                                     'os_version': os_version})
                    info = 'Connected'
                    data_list.append((dtime_obj, info, device_id, pairing_id,
                                      device_type, device_model, os_build,
                                      os_version, file_name))
                if 'devicesAreNoLongerConnected' in values:
                    pairing_id = line_match.group(12).split(' ')[3][:-1]
                    device_info = device_type_and_info.get(pairing_id, {})
                    device_type = device_info.get('device_type', '')
                    device_model = device_info.get('device_model', '')
                    os_build = device_info.get('os_build', '')
                    os_version = device_info.get('os_version', '')
                    info = 'Disconnected'
                    data_list.append((dtime_obj, info, device_id, pairing_id,
                                      device_type, device_model, os_build,
                                      os_version, file_name))
                # if 'Resuming because' in values:
                #     info = 'Resumed'
                #     data_list.append((dtime_obj,info,device_id,device_type_tmp,file_name))
                # if 'Suspending because' in values:
                #     info = 'Suspended'
                #     data_list.append((dtime_obj,info,device_id,device_type_tmp,file_name))
                # if 'Starting reunion sync because device ' in values:
                #     info = 'Reachable again after reunion sync'
                #     data_list.append((dtime_obj,info,device_id,device_type_tmp,file_name))

    data_headers = ('Logged Time (no zone)', 'Device interaction',
                    'Device ID', 'Pairing ID', 'Device Type', 'Device Model',
                    'OS Build', 'OS Version', 'Log File Name')

    return data_headers, data_list, '\n'.join(sorted(source_paths))
