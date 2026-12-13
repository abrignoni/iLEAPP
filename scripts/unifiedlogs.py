"""Native Apple Unified Log (.tracev3) reading, without Apple's `log` command.

The established iLEAPP workflow needs a Mac: rebuild a .logarchive package, generate an
evidence-specific Info.plist (harder since macOS 26.4), run
`log show --style json --info --debug`, and hand iLEAPP a JSON file 15-25x the size of the
archive. Most examiners running iLEAPP are not on a Mac, and the JSON step alone produced
26.7 GB from a 1.16 GB archive in local testing.

This module removes that detour. It drives Mandiant's `unifiedlog_iterator`
(https://github.com/mandiant/macos-UnifiedLogs), a Rust parser that reads the tracev3
format directly. Three properties make it a fit:

  * it runs on Windows, Linux and macOS, so the workflow no longer needs Apple tooling;
  * it reads a plain directory holding the *contents* of `diagnostics` and `uuidtext`,
    so no .logarchive bundle and no Info.plist are required;
  * with no -o argument it streams JSONL to stdout, so records reach SQLite without a
    multi-gigabyte intermediate file ever touching disk.

On a 1.16 GB / 29.3M event store it parsed in 250s against 355s for `log show` on the
same data, so this path is not a speed trade-off.

The binary is not committed to this repository; release builds fetch a digest-verified
copy into bin/ (see bin/PROVENANCE.md). `find_iterator()` looks for it in an explicit
environment variable, then alongside the packaged application, then on PATH; when it is
absent the artifact reports that and does nothing, leaving the existing JSON workflow as
the supported route.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

from scripts.ilapfuncs import logfunc, is_platform_windows, open_sqlite_db_readonly
from scripts.log_filter import accelerate_query

BINARY_NAME = 'unifiedlog_iterator.exe' if is_platform_windows() else 'unifiedlog_iterator'

# Environment override, so an examiner can point at a build they downloaded and hashed
# themselves rather than whatever happens to be bundled.
BINARY_ENV_VAR = 'ILEAPP_UNIFIEDLOG_ITERATOR'

# Directory names that make up a logarchive. `diagnostics` supplies the tracev3 streams
# and the timesync data; `uuidtext` supplies the format strings needed to render them.
# The two never use the same top-level names, which is why their contents can be merged
# into a single directory.
DIAGNOSTICS_DIR = 'diagnostics'
UUIDTEXT_DIR = 'uuidtext'

# Subdirectories the log store keeps its tracev3 streams in, and the timesync directory
# that sits beside them. These identify bundle *contents* when no path component names
# the bundle itself; see _bundle_content_candidates.
TRACEV3_SUBDIRS = ('Persist', 'Special', 'Signpost', 'HighVolume')
TIMESYNC_DIR = 'timesync'

# How many parser errors to surface before going quiet. The parser logs one line per
# record it cannot decode; a handful is normal and thousands would drown the iLEAPP log.
MAX_REPORTED_ERRORS = 20

# One parser error class dumps a whole decoded struct on a single line.
MAX_DIAGNOSTIC_LINE_LENGTH = 300

# On Windows the parser is a console program. Started by a build that has no console, as
# one opened from Explorer, it would open a terminal window of its own without this.
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


def _bundled_binary_dirs():
    """Directories to search for a binary shipped with iLEAPP, frozen or from source.

    Both point at 'bin': packaging/build.py places the executable there inside the
    bundle, and admin/scripts/fetch_unifiedlog_iterator.py places it in the repository's
    bin/ for a source checkout. Keep the two in step; a mismatch means a build that
    bundles the parser cannot find it at runtime.
    """
    dirs = []
    meipass = getattr(sys, '_MEIPASS', None)
    if meipass:
        dirs.append(os.path.join(meipass, 'bin'))
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dirs.append(os.path.join(repo_root, 'bin'))
    return dirs


def find_iterator():
    """Locate the unifiedlog_iterator binary, or return None when it is unavailable."""
    override = os.environ.get(BINARY_ENV_VAR)
    if override:
        # An explicit path that does not resolve is a configuration mistake worth
        # reporting, rather than something to silently fall through.
        if os.path.isfile(override) and os.access(override, os.X_OK):
            return override
        logfunc(f'{BINARY_ENV_VAR} is set to "{override}" but that is not an executable file')
        return None

    for directory in _bundled_binary_dirs():
        candidate = os.path.join(directory, BINARY_NAME)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate

    return shutil.which(BINARY_NAME)


def iterator_version(binary):
    """Return what the binary reports for --version ('unifiedlog_iterator 0.7.0'), or ''.

    Logged at the start of an import so the run log records which parser produced the
    rows; the version is what bin/PROVENANCE.md asks an examiner to be able to name. Some
    releases exit non-zero on --version, so the exit status is ignored and only the text
    counts. Any failure to run it yields '' and the import proceeds regardless.
    """
    try:
        result = subprocess.run([binary, '--version'], capture_output=True, text=True,
                                encoding='utf-8', errors='replace', timeout=30, check=False,
                                creationflags=NO_WINDOW)
    except (OSError, subprocess.SubprocessError):
        return ''
    return (result.stdout or '').strip().splitlines()[0].strip() if (result.stdout or '').strip() else ''


def _path_components(path):
    return os.path.normpath(path).replace('\\', '/').split('/')


def _bundle_content_candidates(files_found):
    """Roots recognized by bundle-content layout rather than by directory name.

    When the examiner selects a bare .logarchive package as the input root - which is
    exactly what UFADE's "Collect Unified Logs" hands them - the seeker matches the
    original absolute paths but returns data-folder copies with the input root stripped,
    and with it the only '.logarchive' component. Nothing is left for find_archive_roots
    to match by name, so every file was found and copied yet the artifact reported
    "No data found".

    The layout still gives the bundle away: tracev3 streams live in
    Persist/Special/Signpost/HighVolume, next to a timesync directory. Each such
    component's parent becomes a candidate root, scored by the store files under it the
    same way the name-based candidates are. Only populated evidence registers - a stray
    'Special' folder full of plists must not turn into an archive root.
    """
    candidates = {}
    for path in files_found:
        components = _path_components(path)
        is_file = bool(components) and not str(path).replace('\\', '/').endswith('/')
        if not is_file:
            continue
        for index in range(1, len(components) - 1):
            component = components[index]
            if component in TRACEV3_SUBDIRS:
                if not components[-1].lower().endswith('.tracev3'):
                    continue
            elif component != TIMESYNC_DIR:
                continue
            root = '/'.join(components[:index])
            if root:
                candidates[root] = candidates.get(root, 0) + 1
    return candidates


def find_archive_roots(files_found):
    """Work out what to hand the parser from the paths the seeker returned.

    Returns (logarchive_dir, diagnostics_dir, uuidtext_dir), where either the first item
    is set (a usable .logarchive package) or the other two are.

    Roots are chosen by how many found files sit beneath them, judged from the seeker's
    list alone - the paths may describe files that only exist inside an archive. Two
    real-world traps drove that:

    - A UFED zip carries filesystem1 (system) with an *empty* private/var/db/diagnostics
      next to the populated one on filesystem2; taking the first name match handed the
      parser the empty directory.
    - iPhones carry their own .logarchive leftovers: an interrupted sysdiagnose leaves
      .../DiagnosticLogs/sysdiagnose/IN_PROGRESS_.../system_logs.logarchive in the
      extraction. Giving any .logarchive absolute priority handed the parser a stale,
      near-empty 2022 snapshot while 556 MB of live tracev3 sat in var/db - zero records,
      no error. A .logarchive only wins when the device store has no tracev3 content;
      when the examiner's input IS a .logarchive package, there is no diagnostics
      directory in sight and it wins by default.

    A third trap has no name to match at all: an examiner who selects a bare .logarchive
    bundle as the input root (UFADE's "Collect Unified Logs" output) gets seeker paths
    with the input root - and with it the '.logarchive' component - stripped. When
    nothing matches by name, roots are recognized from the bundle-content layout instead;
    see _bundle_content_candidates.
    """
    logarchive_candidates = {}
    diagnostics_candidates = {}
    uuidtext_candidates = {}

    for path in files_found:
        components = _path_components(path)
        is_file = bool(components) and not str(path).replace('\\', '/').endswith('/')
        for index, component in enumerate(components):
            if component.lower().endswith('.logarchive'):
                candidates = logarchive_candidates
            elif component == DIAGNOSTICS_DIR:
                candidates = diagnostics_candidates
            elif component == UUIDTEXT_DIR:
                candidates = uuidtext_candidates
            else:
                continue
            root = '/'.join(components[:index + 1])
            below = index + 1 < len(components) and is_file
            candidates[root] = candidates.get(root, 0) + (1 if below else 0)

    if not logarchive_candidates and not diagnostics_candidates:
        # Bare-bundle fallback: nothing to match by name, so let the content layout
        # identify the archive. Structural candidates only ever register populated,
        # so a recognized bundle wins below just like a named one would.
        logarchive_candidates = _bundle_content_candidates(files_found)

    def best(candidates):
        if not candidates:
            return None
        # Most files underneath wins; insertion order breaks ties, so a lone empty
        # directory still resolves when it is all there is.
        return max(candidates, key=lambda root: candidates[root])

    best_diagnostics = best(diagnostics_candidates)
    best_logarchive = best(logarchive_candidates)

    if best_diagnostics and diagnostics_candidates[best_diagnostics] > 0:
        return None, best_diagnostics, best(uuidtext_candidates)
    if best_logarchive and logarchive_candidates[best_logarchive] > 0:
        return best_logarchive, None, None
    # Nothing populated: keep the old preference order so an empty input still
    # resolves to something and the artifact reports absence of data honestly.
    if best_logarchive:
        return best_logarchive, None, None
    return None, best_diagnostics, best(uuidtext_candidates)


def _link_file(source, destination):
    """Materialize one file at destination as cheaply as the filesystem allows.

    uuidtext alone runs to hundreds of megabytes, so copying it for every run is worth
    avoiding. Hardlinks cost nothing but fail across volumes and on filesystems that do
    not support them, hence the copy fallback.

    Symlinks are deliberately not used, including for whole directories, which would
    otherwise be the cheapest option by far. The parser lists directory entries without
    following links, so a symlinked Persist/ is silently skipped and the import comes back
    empty with no error anywhere.
    """
    try:
        os.link(source, destination)
    except (OSError, NotImplementedError, AttributeError):
        shutil.copy2(source, destination)


def assemble_archive(diagnostics_dir, uuidtext_dir, workdir):
    """Merge the contents of diagnostics/ and uuidtext/ into one directory.

    This is the shape the parser expects, and it is also exactly what the manual
    .logarchive reconstruction produces, minus the Info.plist that the parser does not
    need. Real directories are created and their files linked into place.
    """
    os.makedirs(workdir, exist_ok=True)

    for source_dir in (diagnostics_dir, uuidtext_dir):
        if not source_dir or not os.path.isdir(source_dir):
            continue
        for root, _, filenames in os.walk(source_dir):
            relative = os.path.relpath(root, source_dir)
            target_dir = workdir if relative == '.' else os.path.join(workdir, relative)
            os.makedirs(target_dir, exist_ok=True)
            for filename in filenames:
                destination = os.path.join(target_dir, filename)
                if os.path.exists(destination):
                    continue
                _link_file(os.path.join(root, filename), destination)

    return workdir


def _format_duration(seconds):
    """1:05 / 12:07 / 1:02:33 - compact, no unit soup."""
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f'{hours}:{minutes:02d}:{secs:02d}'
    return f'{minutes}:{secs:02d}'


def filtered_records(source_path, query, batch_size=10000, interval=20.0,
                     clock=time.monotonic, log=logfunc):
    """Filter the imported logarchive in bounded rowid ranges, reporting progress.

    ``query`` is a SELECT from logarchive with its WHERE predicates enclosed in
    parentheses. Range bounds are appended outside those parentheses so every OR
    branch respects them. The table is immutable during filtering; rowid endpoints
    provide a cheap progress denominator without a preliminary COUNT(*) scan.
    Percent describes the source rowid range, so gaps do not inflate a row count.

    Each SELECT is exhausted and closed before yielding its matches. The caller
    can then write/commit them to another table in the same database without a
    reader holding a lock. Errors propagate so the artifact processor can discard
    partial output rather than report an incomplete collection as successful.
    """
    if batch_size <= 0:
        raise ValueError('Unified Log filter batch_size must be positive')
    started = last_report = clock()
    log('Filtering imported Unified Logs for relevant events...')
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        raise OSError('Cannot open imported Unified Logs for filtering')
    selected = 0
    try:
        query, filter_mode = accelerate_query(db, query)
        log(f'Unified Log filtering mode: {filter_mode}')
        first = db.execute('SELECT rowid FROM logarchive ORDER BY rowid LIMIT 1').fetchone()
        if first is None:
            log('Unified Log filtering finished: 0 selected (empty source)')
            return
        last = db.execute('SELECT rowid FROM logarchive ORDER BY rowid DESC LIMIT 1').fetchone()[0]
        lower = first[0] - 1
        span = last - lower
        completed = 0
        bounded_query = query + ' AND rowid > ? AND rowid <= ? ORDER BY rowid'
        while lower < last:
            upper = min(lower + batch_size, last)
            cursor = db.execute(bounded_query, (lower, upper))
            try:
                rows = cursor.fetchall()
            finally:
                cursor.close()
            # Finish writing these rows before starting the next SELECT.
            yield from rows
            selected += len(rows)
            completed += upper - lower
            lower = upper
            now = clock()
            if now - last_report >= interval:
                log(f'Unified Log filtering: {100.0 * completed / span:.0f}% of source range'
                    f' | {selected:,} selected | elapsed {_format_duration(now - started)}')
                last_report = now
        log(f'Unified Log filtering finished: 100% of source range | {selected:,} selected'
            f' | elapsed {_format_duration(clock() - started)}')
    finally:
        db.close()


class ImportProgress:
    """Throttled progress lines for a long import, through logfunc.

    A Unified Log import runs for 10-15 minutes on a real image with no output at
    all between "artifact started" and the final record count, which reads as a
    hang. This emits a line at most every `interval` seconds, carrying the numbers
    an examiner actually wants: records so far, percent of the source data consumed,
    rate, elapsed, and a remaining-time estimate.

    Percent is by BYTES of source consumed, not records, because the total record
    count is unknowable without a second pass. The callers know their bytes:
    the tracev3 path advances on evidence-file transitions (each record names its
    source file), the json path uses the file read position. The remaining time
    carries a "~" because parse rate varies between log streams; it converges as
    the import runs.

    The per-record cost has to survive 30M calls, so add_record() is a counter
    increment plus one modulo check; the clock is consulted at most once per 8192
    records.

    The line is kept short enough to fit the GUI log pane at the window's minimum
    width (roughly 120 fixed-width characters) without anyone having to widen it.
    """

    CHECK_EVERY = 8192

    def __init__(self, total_bytes, label='Unified Logs', interval=20.0,
                 clock=time.monotonic, log=logfunc):
        self.total_bytes = max(0, int(total_bytes or 0))
        self.label = label
        self.interval = interval
        self.clock = clock
        self.log = log
        self.records = 0
        self.bytes_done = 0
        self.started = clock()
        self.last_report = self.started

    def add_record(self):
        self.records += 1
        if self.records % self.CHECK_EVERY == 0:
            self.maybe_report()

    def set_bytes_done(self, done):
        self.bytes_done = min(int(done), self.total_bytes) if self.total_bytes else int(done)

    def maybe_report(self):
        now = self.clock()
        if now - self.last_report < self.interval:
            return
        self.last_report = now
        elapsed = now - self.started
        parts = [f'{self.label}: {self.records:,} records']
        if self.total_bytes and self.bytes_done:
            percent = 100.0 * self.bytes_done / self.total_bytes
            parts.append(f'{percent:.0f}% of source data')
        if elapsed > 0:
            parts.append(f'{self.records / elapsed:,.0f} rec/s')
        parts.append(f'elapsed {_format_duration(elapsed)}')
        if self.total_bytes and 0 < self.bytes_done < self.total_bytes and elapsed > 0:
            remaining = (self.total_bytes - self.bytes_done) / (self.bytes_done / elapsed)
            parts.append(f'~{_format_duration(remaining)} left')
        self.log(' | '.join(parts))

    def finish(self):
        elapsed = self.clock() - self.started
        rate = f', {self.records / elapsed:,.0f} rec/s' if elapsed > 0 else ''
        self.log(f'{self.label} finished: {self.records:,} records '
                 f'in {_format_duration(elapsed)}{rate}')


def _tracev3_sizes(archive_dir):
    """Map every .tracev3 path under archive_dir to its size, for byte progress."""
    sizes = {}
    for root, _, filenames in os.walk(archive_dir):
        for filename in filenames:
            if filename.endswith('.tracev3'):
                path = os.path.join(root, filename)
                try:
                    sizes[path] = os.path.getsize(path)
                except OSError:
                    sizes[path] = 0
    return sizes


def _report_parser_diagnostics(stderr_file):
    """Summarize what the parser complained about, without flooding the iLEAPP log."""
    stderr_file.seek(0)
    reported = 0
    total = 0
    for line in stderr_file:
        line = line.strip()
        if not line:
            continue
        total += 1
        if reported < MAX_REPORTED_ERRORS:
            # One class of parser error dumps an entire decoded struct, which runs to
            # well over a kilobyte on a single line.
            logfunc(f'unifiedlog_iterator: {line[:MAX_DIAGNOSTIC_LINE_LENGTH]}')
            reported += 1
    if total > reported:
        logfunc(f'unifiedlog_iterator reported {total:,} messages in total; first {reported} shown. '
                f'They are the parser\'s own per-record diagnostics; the records they concern are '
                f'imported as the parser rendered them, and every other record is unaffected.')


def stream_records(binary, archive_dir):
    """Yield one decoded record per log entry, as the parser produces them.

    Deliberately a generator over the child's stdout: the parser emits tens of gigabytes
    of JSONL for a full archive, and nothing here should ever hold more than the record
    being handled.

    stderr goes to a temporary file rather than a second pipe. The parser logs one line
    per record it cannot decode, which on a real archive runs to thousands of lines; with
    stderr on a pipe that nothing drains until stdout is exhausted, the child blocks once
    the 64 KB pipe buffer fills and the import deadlocks.
    """
    command = [binary, '--mode', 'log-archive', '--input', archive_dir, '--format', 'jsonl']

    # Byte-accurate progress: every record names its source tracev3 file in the
    # 'evidence' field, so a change of evidence file means the previous file is
    # fully parsed. pop() keeps a revisited file from being counted twice.
    remaining_sizes = _tracev3_sizes(archive_dir)
    progress = ImportProgress(sum(remaining_sizes.values()))
    parsed_bytes = 0
    current_evidence = None

    with tempfile.TemporaryFile(mode='w+', encoding='utf-8', errors='replace') as stderr_file:
        with subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=stderr_file,
                text=True,
                encoding='utf-8',
                errors='replace',
                bufsize=1,
                creationflags=NO_WINDOW) as process:

            malformed = 0
            for line in process.stdout:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    malformed += 1
                    if malformed <= MAX_REPORTED_ERRORS:
                        logfunc('unifiedlog_iterator emitted a line that is not valid JSON: '
                                f'{line[:MAX_DIAGNOSTIC_LINE_LENGTH]}')
                    continue

                evidence = record.get('evidence')
                if evidence != current_evidence:
                    if current_evidence is not None:
                        parsed_bytes += remaining_sizes.pop(current_evidence, 0)
                        progress.set_bytes_done(parsed_bytes)
                    current_evidence = evidence
                progress.add_record()
                yield record

            return_code = process.wait()

        if malformed > MAX_REPORTED_ERRORS:
            logfunc(f'{malformed:,} unreadable output lines in total from unifiedlog_iterator')

        _report_parser_diagnostics(stderr_file)

    progress.finish()

    # A non-zero exit after records were already yielded means a partial parse. Say so
    # rather than letting the artifact look complete.
    if return_code != 0:
        logfunc(f'unifiedlog_iterator exited with code {return_code}; results may be incomplete')
