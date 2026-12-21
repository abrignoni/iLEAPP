__artifacts_v2__ = {
    "whatsAppLogSessions": {
        "name": "WhatsApp - Log Sessions",
        "description": "One row per WhatsApp log file whose name has the form given in the notes, with the "
                       "time the log was started, the process named in the file name, the device model, iOS "
                       "and WhatsApp versions, the JID in the log header and the time zone the log recorded.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the whatsapp-<date>-<time>-<process>-<n>[-launch].log files, where the time "
                 "ends in a 3- or 4-digit fraction of a second, under the shared app group's Logs folder and, "
                 "on the iOS 12, 13 and 14 images, the app's own Library/Logs, in per-process subfolders "
                 "(WhatsApp_2, MainApp_2, ServiceExtension_2, ShareExtension_2, Intents_2 and "
                 "WidgetExtension_2 on the tested images), including the whatsapp-secondary-payments-<date> "
                 "files WhatsApp writes beside them. The whatsapp-<...>-metrickit.log files in the same "
                 "folders hold JSON, not log lines, and are not read. The file name carries the date and "
                 "time the log was opened on the device clock, reported in Log Start (from file name). On "
                 "117 of the 119 header-bearing files of five tested images (otto_ios17, abe_ios16, "
                 "iphone11_ios17, hickman_ios14, dexter_ios18) the first line's time matched the name's time "
                 "to the second, and the other two were within a minute. The first line of a "
                 "secondary-payments log differed from its name's time on 33 of 38 files, by more than an "
                 "hour on 15. Log lines carry a time of day only. A log can record the device's zone in "
                 "three forms: a body line Time zone: Local Time Zone (<IANA zone> (<abbr>) offset "
                 "<seconds>[ (Daylight)]) [<hours>] (abe_ios16, hickman_ios14), a body line Time zone: <IANA "
                 "zone> (<abbr>) offset <seconds>[ (Daylight)] [<hours>] (otto_ios17, iphone11_ios17, "
                 "dexter_ios18), and a Time zone: header field holding letters, a sign and HH:MM "
                 "(dexter_ios18). A body line is used when present, else the header field. Time Zone (as "
                 "stored) is that text, without the trailing hours for a body line, and Log Start (UTC) is "
                 "the name's time less the offset. Log Start (UTC) is filled on 6 of 74 rows on otto_ios17, "
                 "27 of 54 on abe_ios16 and 16 of 17 on dexter_ios18, the rows whose log carries a zone. On "
                 "the tested images a body line's offset in seconds equalled its trailing hours times 3600 "
                 "on every line, and on the 4 dexter_ios18 files with both forms the two offsets agreed. "
                 "Last Line Time (as stored) is the time of day on the last timestamped line, with no date "
                 "and no zone. Device, iOS Version, WhatsApp Version, Build Number, Hash, PID, JID and Launch "
                 "ID come from the Device: | System: | WhatsApp version: | Build number: | Hash: | PID: | "
                 "JID: | launchID: header the main process and its extensions write at the top of a log, "
                 "under those labels as stored. Not every header has every label: Hash is blank on "
                 "hickman_ios14 and Launch ID on dexter_ios18. Build number: and PID: are in every header on "
                 "otto_ios17, iphone11_ios17 and dexter_ios18 and in none on abe_ios16 or hickman_ios14, so "
                 "those columns are blank there; Build Number holds a parenthesised word instead of a number "
                 "on 25 rows of otto_ios17, "
                 "iphone11_ios17 and dexter_ios18, as stored. The 38 secondary-payments logs on "
                 "abe_ios16, otto_ios17, iphone11_ios17 and dexter_ios18 carry no header. The JID is as stored. On the tested images it is masked to its last digits in some "
                 "logs, unmasked or a placeholder word in a few, and absent in others, so a blank or masked "
                 "value does not mean no account. Log Kind is the process name and launch marker from the "
                 "file name, prefixed with secondary-payments for those files. No WhatsApp source code or "
                 "format specification was consulted; apart from Log Start (UTC), values are reported under "
                 "the labels the log itself carries, and the body lines are read only for the time zone line "
                 "and the last line time. A row with a header records that the named process started a log "
                 "at Log Start with that header; a secondary-payments row records only the file. A row does "
                 "not by itself say who used the device.",
        "paths": ('*/Logs/*whatsapp-*.log',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 54 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 17 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 41 rows",
            "felix_ios17": "iOS 17.6.1 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | 34 rows",
            "hc_ios26": "iOS 26.5.2 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 2 rows",
            "hickman_ios14": "iOS 14.3 | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | 11 rows",
            "iphone11_ios17": "iOS 17.3 | 7 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | 74 rows",
        },
    },
}

import os
import re
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_NAME = re.compile(r'^whatsapp-(?:secondary-payments-)?(\d{4}-\d{2}-\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{3,4})-([A-Za-z]+)-(\d+)(-launch)?\.log$')
_LINE_TIME = re.compile(r'^(\d{2}:\d{2}:\d{2}\.\d{3}) ')
# Two forms are written: 'Time zone: Local Time Zone (<zone> (<abbr>) offset <s>[ (Daylight)]) [<h>]'
# and 'Time zone: <zone> (<abbr>) offset <s>[ (Daylight)] [<h>]'.
_ZONE = re.compile(r'Time zone: (?:Local Time Zone \()?(\S+ \([^)]*\)) offset (-?\d+)')
# Newer headers also carry 'Time zone: <letters><+|->HH:MM' as a header field.
_HEADER_ZONE = re.compile(r'^[A-Za-z]{0,5}([+-])(\d{1,2}):(\d{2})$')
_HEADER_KEYS = ('Device', 'System', 'WhatsApp version', 'Build number', 'Hash', 'PID', 'Time zone', 'JID',
                'launchID')


def _header(lines):
    for line in lines[:6]:
        if line.startswith('Device:'):
            fields = {}
            for part in line.split(' | '):
                key, _, value = part.partition(':')
                if key.strip() in _HEADER_KEYS:
                    fields[key.strip()] = value.strip()
            return fields
    return {}


def _read(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as fh:
            return fh.read().splitlines()
    except OSError as error:
        logfunc(f'WhatsApp log sessions: could not read {os.path.basename(path)}: {error}')
        return None


@artifact_processor
def whatsAppLogSessions(context):
    data_headers = (
        ('Log Start (UTC)', 'datetime'),
        'Log Start (from file name)',
        'Last Line Time (as stored)',
        'Log Kind',
        'Device',
        'iOS Version',
        'WhatsApp Version',
        'Build Number',
        'Hash',
        'PID',
        'JID (as stored)',
        'Launch ID',
        'Time Zone (as stored)',
        'Lines',
        'Size Bytes',
        'Source File',
    )
    data_list = []
    sources = []
    seen = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        base = os.path.basename(file_found)
        if os.path.isdir(file_found) or base.startswith('._') or file_found in seen:
            continue
        m = _NAME.match(base)
        if not m:
            continue
        seen.add(file_found)
        lines = _read(file_found)
        if lines is None:
            continue
        day, hour, minute, second, milli, process, _number, launch = m.groups()
        started = f'{day} {hour}:{minute}:{second}.{milli}'
        kind = process + (' launch' if launch else '')
        if base.startswith('whatsapp-secondary-payments-'):
            kind = 'secondary-payments ' + kind
        fields = _header(lines)
        zone_text = ''
        started_utc = ''
        offset = None
        for line in lines:
            z = _ZONE.search(line)
            if z:
                zone_text = line[line.index('Time zone: ') + len('Time zone: '):].split(' [')[0].strip()
                offset = int(z.group(2))
                break
        if offset is None and fields.get('Time zone'):
            h = _HEADER_ZONE.match(fields['Time zone'])
            if h:
                zone_text = fields['Time zone']
                offset = (1 if h.group(1) == '+' else -1) * (int(h.group(2)) * 3600 + int(h.group(3)) * 60)
        if offset is not None:
            try:
                local = datetime.strptime(started, '%Y-%m-%d %H:%M:%S.%f')
                started_utc = (local - timedelta(seconds=offset)).replace(tzinfo=timezone.utc)
            except (ValueError, OverflowError):
                started_utc = ''
        stamps = [t.group(1) for t in (_LINE_TIME.match(line) for line in lines) if t]
        data_list.append((
            started_utc,
            started,
            stamps[-1] if stamps else '',
            kind,
            fields.get('Device', ''),
            fields.get('System', ''),
            fields.get('WhatsApp version', ''),
            fields.get('Build number', ''),
            fields.get('Hash', ''),
            fields.get('PID', ''),
            fields.get('JID', ''),
            fields.get('launchID', ''),
            zone_text,
            len(lines),
            os.path.getsize(file_found),
            context.get_relative_path(file_found),
        ))
        sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
