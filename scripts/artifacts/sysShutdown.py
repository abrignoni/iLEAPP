__artifacts_v2__ = {
    "sysShutdownProcesses": {
        "name": "Sysdiagnose - Shutdown Log Processes",
        "description": "Client processes that shutdown.log lists as still running during a shutdown, from the "
                       "live log and from the copy a sysdiagnose holds, based off work by Kaspersky Lab "
                       "https://github.com/KasperskyLab/iShutdown. Each row is one logged line, so a process "
                       "listed under several delay notices has several rows. Includes the shutdown delay each "
                       "line appeared under and marks paths under /private/var/db/ and /private/var/tmp/, two "
                       "directories Kaspersky's research names; a mark is a lead to review, not a finding",
        "author": "@KevinPagano3, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2024-02-13",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Sysdiagnose",
        "notes": ("Timestamp is the Unix time on the next 'SIGTERM:' line after the client line. The client"
                 " line has no time of its own. The lines before one SIGTERM line can hold more than one "
                 "shutdown sequence, so an earlier row can carry the time of a later shutdown. On "
                 "hickman_ios13 the sysdiagnose copy already held 80 of these lines, and the archive gives"
                 " that copy a modification time more than five days before the time the live log puts on "
                 "them. No published rule for separating the sequences was found, so the rows are reported"
                 " as they are. For the counts here, a new sequence starts when, in Entry Number order "
                 "within one Timestamp, Delay (s) drops, or more than half of the PIDs under a notice were"
                 " not under the notice before it. At least 11 of the 369 different SIGTERM lines on 23 "
                 "test images follow more than one sequence (hc_ios26 and hc_ios26_sysdiag share 5 lines, "
                 "counted once). Eight show both signs and three, all on hc_ios18_7, show only the new "
                 "PIDs. A join that shows neither sign is not counted. Rows in the earlier sequences: 340 "
                 "of 537 on hickman_ios13, 91 of 1,064 on hc_ios18_7, 37 of 257 on cookbook_ios1751, 33 of"
                 " 79 on iphone12_ios18, 27 of 668 on falken_ios26 and 13 of 188 on otto_ios17. Client "
                 "lines with no SIGTERM line after them are kept with no Timestamp value. This does not "
                 "establish a reboot or a complete log. On ctf2020_ios12 the live log holds one SIGTERM "
                 "line, so Timestamp is filled on 10 of its 626 rows and the other 616 are client lines "
                 "after it. By the same rule those 616 rows hold eight sequences. They are not part of the"
                 " 11 of 369. The Location Indicator column marks processes running from /private/var/db/ "
                 "or /private/var/tmp/. Kaspersky reports a Pegasus process ('rolexd') listed in "
                 "Shutdown.log under /private/var/db/, says the Reign path Citizen Lab published is "
                 "similar, and says Predator often uses /private/var/tmp/ "
                 "(https://securelist.com/shutdown-log-lightweight-ios-malware-detection-method/111734/). "
                 "Legitimate software can also run from these paths, so a mark is a lead to review, not a "
                 "finding. Location Indicator was empty on every row of the test images except "
                 "fsfull002_ios17, where it marked 7 of 539 rows. The log is read from every file the "
                 "paths match: the live shutdown.log and the copy a sysdiagnose, packed "
                 "(sysdiagnose_*.tar.gz or *_sysdiagnose.tar.gz) or not, holds under "
                 "system_logs.logarchive/Extra. A row identical to one already reported from another copy "
                 "is reported once, from the copy read first; entry numbers restart per file. A row with "
                 "no Timestamp is also dropped when a row from another copy has the same entry number, "
                 "PID, path and delay and carries a Timestamp. The match relies on entry numbers lining up"
                 " between copies, which held on the three test images with both a live log and a packed "
                 "copy. Copies that do not share their opening lines were not tested."),
        "paths": (
            '*/shutdown*.log',
            '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz',
        ),
        "output_types": "standard",
        "artifact_icon": "power",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 626 rows",
            "dexter_ios18": "iOS 18.3.2 | 253 rows",
            "fsfull002_ios17": "iOS 17.1 | 539 rows",
            "hc_ios18_7": "iOS 18.7.8 | 1064 rows",
            "iphone12_ios18": "iOS 18.7 | 79 rows",
            "iphone14plus_ios18": "iOS 18.0 | 64 rows",
            "otto_ios17": "iOS 17.5.1 | 188 rows",
            "abe_ios16": "iOS 16.5 | 644 rows",
            "felix23_ios16": "iOS 16.5 | 501 rows",
            "hickman_ios13": "iOS 13.3.1 | 537 rows",
            "hickman_ios14": "iOS 14.3 | 217 rows",
            "jess_ios15": "iOS 15.0.2 | 448 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 173 rows",
            "belkactf6_tar": "iOS 16.3 | 135 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 257 rows",
            "falken_ios26": "iOS 26.2.1 | 668 rows",
            "hc_ios17_2": "iOS 17.2.1 | 461 rows",
            "hc_ios26": "iOS 26.5.2 | 166 rows",
            "hickman_ios15": "iOS 15.3.1 | 118 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1051 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1217 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 sysdiagnose | 554 rows",
            "hc_ios26_sysdiag": "iOS 26 sysdiagnose | 192 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 sysdiagnose | 0 rows",
        }
    },
    "sysShutdownReboots": {
        "name": "Sysdiagnose - Shutdown Log SIGTERM Lines",
        "description": "SIGTERM lines in shutdown.log, from the live log and from the copy a sysdiagnose "
                       "holds, based off work by Kaspersky Lab https://github.com/KasperskyLab/iShutdown, whose "
                       "script counts each one as a reboot. Includes the count of shutdown delay notices and the "
                       "longest delay logged since the previous SIGTERM line",
        "author": "@KevinPagano3, Claude",
        "creation_date": "2024-02-13",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Sysdiagnose",
        "notes": ("Each row is one 'SIGTERM:' line. Kaspersky's script counts these lines as reboots "
                 "(https://github.com/KasperskyLab/iShutdown/blob/6e1312ce58b99f46bd7a155d234c61e2205409c6/iShutdown_stats.py#L25-L45)."
                 " Timestamp is the Unix time on the line, which Kaspersky's article describes as memory "
                 "buffers being flushed in preparation for a full shutdown. It does not show whether or "
                 "when the phone started again. SIGTERM Number is assigned by this module and counts the "
                 "SIGTERM lines in a file, so a shutdown with no SIGTERM line in the log is not counted. "
                 "Delay Notices counts the 'these clients are still here' messages since the previous "
                 "SIGTERM line or the start of the file, and Longest Delay (s) is the highest delay among "
                 "them. Both can cover more than one shutdown sequence. By the rule in the Processes notes"
                 " (a delay that drops, or more than half new PIDs) this was seen on at least 11 of the "
                 "369 different SIGTERM lines on 23 test images. Five of those rows have more than four "
                 "notices: 14 and 13 on hickman_ios13 and 7 on cookbook_ios1751, each three sequences, and"
                 " 6 on hc_ios18_7 and 5 on otto_ios17, each two. Check the PIDs and delays in the "
                 "Processes artifact before reading a count. Delay notices after the last SIGTERM line "
                 "have no row here (35 of the 36 on ctf2020_ios12); their client lines are in the "
                 "Processes artifact with no Timestamp. Kaspersky reports two to three delay notices on "
                 "non-infected phones and Pegasus-related processes in more than four, and treats more "
                 "than four as an anomaly to investigate "
                 "(https://securelist.com/shutdown-log-lightweight-ios-malware-detection-method/111734/). "
                 "A high count is a lead to review, not a finding. On ten test images, 24 rows in all have"
                 " 5 notices and show neither sign: abe_ios16, belkactf6_tar, cookbook_ios1751, "
                 "felix23_ios16, fsfull002_ios17, hc_ios17_2, hickman_ios14, hill_iphone15pro_ios26, "
                 "jess_ios15 and wilkerson_iphone16_ios26. The log is read from every file the paths "
                 "match: the live shutdown.log and the copy a sysdiagnose, packed (sysdiagnose_*.tar.gz or"
                 " *_sysdiagnose.tar.gz) or not, holds under system_logs.logarchive/Extra. A row identical"
                 " to one already reported from another copy is reported once, from the copy read first; "
                 "SIGTERM numbers restart per file."),
        "paths": (
            '*/shutdown*.log',
            '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz',
        ),
        "output_types": "standard",
        "artifact_icon": "refresh",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 1 row",
            "dexter_ios18": "iOS 18.3.2 | 9 rows",
            "fsfull002_ios17": "iOS 17.1 | 30 rows",
            "hc_ios18_7": "iOS 18.7.8 | 57 rows",
            "iphone12_ios18": "iOS 18.7 | 5 rows",
            "iphone14plus_ios18": "iOS 18.0 | 5 rows",
            "otto_ios17": "iOS 17.5.1 | 6 rows",
            "abe_ios16": "iOS 16.5 | 18 rows",
            "felix23_ios16": "iOS 16.5 | 35 rows",
            "hickman_ios13": "iOS 13.3.1 | 3 rows",
            "hickman_ios14": "iOS 14.3 | 7 rows",
            "jess_ios15": "iOS 15.0.2 | 12 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 11 rows",
            "belkactf6_tar": "iOS 16.3 | 7 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 8 rows",
            "falken_ios26": "iOS 26.2.1 | 32 rows",
            "hc_ios17_2": "iOS 17.2.1 | 48 rows",
            "hc_ios26": "iOS 26.5.2 | 5 rows",
            "hickman_ios15": "iOS 15.3.1 | 4 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 29 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 23 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 sysdiagnose | 11 rows",
            "hc_ios26_sysdiag": "iOS 26 sysdiagnose | 8 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 sysdiagnose | 0 rows",
        }
    }
}

import re
import tarfile
import zlib

from scripts.ilapfuncs import artifact_processor, convert_ts_int_to_utc, get_sysdiagnose_files, logfunc


# Directories Kaspersky's iShutdown research associates with mobile malware
# (Pegasus, Reign, Predator ran from these; see the artifact notes). Legitimate
# software can also live here, so matches are surfaced, not judged.
INDICATOR_DIRS = ('/private/var/db/', '/private/var/tmp/')

# The same files the '*/shutdown*.log' glob matches: the live log and the copy a
# sysdiagnose keeps under system_logs.logarchive/Extra, named shutdown.log or, on iOS 26
# test data, shutdown.0.log. In a regex a bare '*' would only repeat the 'n'.
SHUTDOWN_LOG_RE = re.compile(r'shutdown[^/]*\.log$')

_READ_ERRORS = (OSError, EOFError, tarfile.TarError, zlib.error)


def _path_indicator(path):
    for prefix in INDICATOR_DIRS:
        if path.startswith(prefix):
            return f'path in {prefix}'
    return ''


def _parse_shutdown_logs(context):
    """Parse shutdown.log(s): return (processes, reboots, joined sources). Times are UTC.

    Per reboot block, the log records one or more 'After N s, these clients are
    still here:' notices, each followed by the 'remaining client pid' lines that
    were delaying shutdown, then a 'SIGTERM: [epoch]' line when logd flushed. A
    process row keeps the delay of the notice it appeared under; a reboot row
    keeps the notice count and the longest delay of its block.
    """
    processes = []
    reboots = []
    sources = []
    # A packed sysdiagnose holds a copy of the live log as it stood when the sysdiagnose
    # was taken, so a row identical to one already reported is reported once, from the
    # first copy read. Entry and reboot numbers restart per file.
    seen_processes = set()
    seen_reboots = set()

    for file_obj, source_path in get_sysdiagnose_files(
            context.get_files_found(), SHUTDOWN_LOG_RE, text_mode=False):
        rel = context.get_relative_path(source_path)
        try:
            lines = file_obj.read().decode('utf-8', errors='replace').splitlines()
        except _READ_ERRORS as ex:
            logfunc(f'Failed to read shutdown log {rel}: {ex}')
            continue

        entry_num = 1
        reboot_num = 1
        entries = []
        current_delay = None
        delay_notices = 0
        longest_delay = None
        for line in lines:
            delay_match = re.search(r'After ([0-9.]+)\s*s, these clients are still here', line)
            if delay_match:
                current_delay = float(delay_match.group(1))
                delay_notices += 1
                if longest_delay is None or current_delay > longest_delay:
                    longest_delay = current_delay

            pid_match = re.search(r'remaining client pid: (\d+) \((.*?)\)', line)
            if pid_match:
                entries.append(pid_match.groups() + (current_delay,))

            sigterm_match = re.search(r'SIGTERM: \[(\d+)\]', line)
            if sigterm_match:
                reboot_time = convert_ts_int_to_utc(int(sigterm_match.group(1)))
                reboot = (reboot_time, reboot_num, delay_notices, longest_delay)
                if reboot not in seen_reboots:
                    seen_reboots.add(reboot)
                    reboots.append(reboot + (rel,))
                reboot_num += 1
                for pid, path, delay in entries:
                    process = (reboot_time, entry_num, pid, path, delay, _path_indicator(path))
                    if process not in seen_processes:
                        seen_processes.add(process)
                        processes.append(process + (rel,))
                    entry_num += 1
                entries = []
                current_delay = None
                delay_notices = 0
                longest_delay = None
        for pid, path, delay in entries:
            process = (None, entry_num, pid, path, delay, _path_indicator(path))
            if process not in seen_processes:
                seen_processes.add(process)
                processes.append(process + (rel,))
            entry_num += 1
        sources.append(rel)

    return _drop_undated_twins(processes), reboots, '\n'.join(dict.fromkeys(sources))


def _drop_undated_twins(processes):
    """Drop an undated process row whose dated twin was read from another copy.

    A copy that ends inside a shutdown block leaves that block's client lines with no
    SIGTERM after them, so they come out undated while the longer copy reports the same
    lines dated. The twin key leaves out the timestamp: entry number, PID, path and
    delay. The match runs over every copy after all are read, so the read order does
    not matter. An undated row with no dated twin is kept, and no row is given a time.
    """
    dated_sources = {}
    for row in processes:
        if row[0] is not None:
            dated_sources.setdefault(row[1:5], set()).add(row[-1])
    return [row for row in processes
            if row[0] is not None or not dated_sources.get(row[1:5], set()) - {row[-1]}]


@artifact_processor
def sysShutdownProcesses(context):
    data_headers = (('Timestamp', 'datetime'), 'Entry Number', 'PID', 'Path', 'Delay (s)',
                    'Location Indicator', 'Source File')
    processes, _reboots, source_path = _parse_shutdown_logs(context)
    return data_headers, processes, source_path


@artifact_processor
def sysShutdownReboots(context):
    data_headers = (('Timestamp', 'datetime'), 'SIGTERM Number', 'Delay Notices',
                    'Longest Delay (s)', 'Source File')
    _processes, reboots, source_path = _parse_shutdown_logs(context)
    return data_headers, reboots, source_path
