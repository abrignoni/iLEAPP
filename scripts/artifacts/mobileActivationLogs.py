__artifacts_v2__ = {
    "mobileActivationLogs": {
        "name": "Mobile Activation Logs",
        "description": "Upgrade and Mobile Activation Startup events parsed from mobileactivationd.log "
                       "(including logs found inside sysdiagnose archives)",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-06-23",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamps are read from the log line, which carries no time zone marker; the "
                 "artifact reports them as text, and whether the log writes UTC or device-local time "
                 "is not established here. The value is the log's own date and time, reformatted to "
                 "YYYY-MM-DD HH:MM:SS without the weekday, and is not corrected: 2 rows on hc_ios18_7 "
                 "are dated 1969-12-31 and 3 on felix23_ios16 are dated 1970-01-01, and lines in one "
                 "log are not always in time order. A log present both in the file system and inside "
                 "a sysdiagnose archive is read from each, so the same event can appear more than "
                 "once; Log Name gives the file. Only two kinds of line are reported: 'Upgrade "
                 "from X to Y detected' and the Mobile Activation Startup banner. X and Y are a build, "
                 "with or without a version in parentheses, and X can be empty; for an upgrade row "
                 "Event is the log text from 'Upgrade' to 'detected.'. For a startup row Event is text "
                 "written by the artifact: the number after 'at line:' is the line of the banner in "
                 "the file named in Log Name, counted from 1.",
        "paths": ('*/mobileactivationd.log*', '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz'),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 24 rows",
            "dexter_ios18": "iOS 18.3.2 | 32 rows",
            "felix_ios17": "iOS 17.6.1 | 18 rows",
            "fsfull002_ios17": "iOS 17.1 | 33 rows",
            "hc_ios18_7": "iOS 18.7.8 | 90 rows",
            "iphone11_ios17": "iOS 17.3 | 27 rows",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 57 rows",
            "abe_ios16": "iOS 16.5 | 118 rows",
            "felix23_ios16": "iOS 16.5 | 70 rows",
            "hickman_ios13": "iOS 13.3.1 | 40 rows",
            "hickman_ios14": "iOS 14.3 | 84 rows",
            "jess_ios15": "iOS 15.0.2 | 18 rows",
            "mvs2021_ios14": "iOS 14.4 | 17 rows",
        }
    }
}

import re
from datetime import datetime
from pathlib import Path

from scripts.ilapfuncs import artifact_processor, get_sysdiagnose_files

_DATE_RE = re.compile(r'(([A-Za-z]+[\s]+([a-zA-Z]+[\s]+[0-9]+)[\s]+([0-9]+\:[0-9]+\:[0-9]+)[\s]+'
                      r'([0-9]{4}))([\s]+[\[\d\]]+[\s]+[\<a-z\>]+[\s]+[\(\w\)]+[\s]+[A-Z]{2}\:[\s]+)'
                      r'([main\:\s]*.*)$)')
# Seen shapes: 'Upgrade from <build> (<version>) to <build> (<version>) detected.', the same
# with an empty 'from' build and empty parentheses, 'Upgrade from <build> to <build> detected.'
# and the same with an empty 'from' build.
_UPGRADE_RE = re.compile(r'Upgrade\s+from\s.*?\sto\s.*?\sdetected\.')
_STARTUP = '____________________ Mobile Activation Startup _____________________'

_LOG_MATCH_RE = re.compile(r"mobileactivationd\.log(\.\d+)?$")

@artifact_processor
def mobileActivationLogs(context):
    data_headers = ('Timestamp (no zone recorded)', 'Event', 'Log Name')
    data_list = []
    source_files = []

    for file_obj, source in get_sysdiagnose_files(context.get_files_found(), _LOG_MATCH_RE):
        # 1. Separate base path and member name to correctly apply relative paths
        if ' >> ' in source:
            base_source, member = source.split(' >> ', 1)
            rel_source = f"{context.get_relative_path(base_source)} >> {member}"
            log_name = member
        else:
            rel_source = context.get_relative_path(source)
            log_name = Path(source).name

        # 2. Deduplicate on the full string (Relative Archive >> Member)
        if rel_source not in source_files:
            source_files.append(rel_source)

        # 3. Process the file
        for linecount, line in enumerate(file_obj, 1):
            match = _DATE_RE.match(line)
            if not match:
                continue
            try:
                dtime_obj = datetime.strptime(' '.join(match.group(3, 5, 4)),
                                              '%b %d %Y %H:%M:%S').strftime('%Y-%m-%d %H:%M:%S')
            except ValueError:
                continue

            values = match.group(7)
            if 'perform_data_migration' in values:
                upgrade_match = _UPGRADE_RE.search(values)
                if upgrade_match:
                    data_list.append((dtime_obj, upgrade_match.group(0), log_name))
            if _STARTUP in values:
                data_list.append((dtime_obj, f'Mobile Activation Startup at line: {linecount}', log_name))

    # 4. Join the fully prepared, deduplicated strings
    source_path = '\n'.join(source_files)
    return data_headers, data_list, source_path
