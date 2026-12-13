"""Cover the native Apple Unified Log import and the streaming LAVA writer behind it.

Two things here are easy to break and expensive to notice.

The first is memory. The logarchive artifact imports tens of millions of records, and
a module that returns a list has every row materialized twice: once as the returned
data_list and again as the converted rows lava_insert_sqlite_data builds before
executemany(). At ~617 bytes per row that is roughly 19 GB for a 31M row import and ~39 GB
at peak, which is why the artifact streams through an ArtifactResult instead, adding each
row as it arrives. Nothing in a normal test run would catch a regression back to list
building, so the writer is tested directly: it must never pull more than one batch of rows
into memory at a time.

The second is the table contract. Twelve dependent artifacts all query `FROM logarchive`
with LIKE predicates against the same eight columns. Whether the rows came from Apple's
json export or from tracev3 data read natively, the column order and meaning have to be
identical or those artifacts silently return nothing.
"""
import datetime
import inspect
import os
import pathlib
import shutil
import sqlite3
import sys
import tarfile
import tempfile
import unittest
import unittest.mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts import unifiedlogs  # pylint: disable=wrong-import-position
from scripts.artifacts import logarchive  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import artifact_processor  # pylint: disable=wrong-import-position


class TestIteratorTimestamp(unittest.TestCase):
    """unifiedlog_iterator emits nanosecond RFC 3339 timestamps that 3.10 cannot parse."""

    def test_nanosecond_precision_is_accepted(self):
        parsed = logarchive.parse_iterator_timestamp('2026-07-29T14:11:07.452774400Z')
        self.assertEqual(parsed,
                         datetime.datetime(2026, 7, 29, 14, 11, 7, 452774,
                                           tzinfo=datetime.timezone.utc))

    def test_result_is_utc(self):
        # The parser always emits UTC; tagging it as such is what stops lava_insert_sqlite_data
        # from reading the value in the examiner machine's local timezone.
        parsed = logarchive.parse_iterator_timestamp('2026-01-01T00:00:00.000000000Z')
        self.assertEqual(parsed.utcoffset(), datetime.timedelta(0))

    def test_microsecond_and_second_precision_still_parse(self):
        self.assertEqual(logarchive.parse_iterator_timestamp('2026-07-29T14:11:07.452774Z').second, 7)
        self.assertEqual(logarchive.parse_iterator_timestamp('2026-07-29T14:11:07Z').minute, 11)

    def test_unparsable_input_yields_empty_rather_than_raising(self):
        # A single malformed record must not abort an import of millions.
        self.assertEqual(logarchive.parse_iterator_timestamp('not a timestamp'), '')
        self.assertEqual(logarchive.parse_iterator_timestamp(''), '')


class TestJsonExportTimestamp(unittest.TestCase):
    """'log show --style json' writes the offset without a colon, which 3.10 cannot parse."""

    def test_offset_without_colon_is_accepted(self):
        parsed = logarchive.convert_to_utc('2026-03-14 10:00:00.100000-0500')
        self.assertEqual(parsed, datetime.datetime(2026, 3, 14, 15, 0, 0, 100000,
                                                   tzinfo=datetime.timezone.utc))

    def test_positive_offset_and_other_fraction_widths(self):
        self.assertEqual(logarchive.convert_to_utc('2026-03-14 10:00:00.1+0130').minute, 30)
        self.assertEqual(logarchive.convert_to_utc('2026-03-14 10:00:00.123456789+0000').microsecond,
                         123456)

    def test_offset_with_colon_still_parses(self):
        self.assertEqual(logarchive.convert_to_utc('2026-03-14 10:00:00.000000-05:00').hour, 15)


class TestSearchPatternsMatchRealLayouts(unittest.TestCase):
    """The declared globs must match every extraction layout the data arrives in.

    This failed in the field before it failed in a test: the globs were anchored at
    private/var/db/, Cellebrite UFED zips store the data partition as filesystem2/db/
    with no private/var prefix, and an 18 GB image with 616 MB of tracev3 data produced
    'No data found for logarchive' in three seconds. The corpus CSVs in
    admin/data/filepath-lists use the same filesystem2/db/ layout.

    Matching is checked with the seeker's own machinery (fnmatch against 'root/' + path),
    not a reimplementation, so these stay honest if the seeker changes.
    """

    # Verbatim shapes from, respectively: a UFED FFS zip (CTF23 Felix), an Apple-native
    # full file system extraction, and a collected/reconstructed logarchive package.
    UFED = [
        'filesystem2/db/diagnostics/Persist/000000000000034f.tracev3',
        'filesystem2/db/diagnostics/timesync/0000000000000002.timesync',
        'filesystem2/db/uuidtext/03/1122334455667788',
        'filesystem2/db/uuidtext/dsc/ABCDEF0011',
    ]
    NATIVE = [
        'private/var/db/diagnostics/Persist/0000000000000001.tracev3',
        'private/var/db/uuidtext/00/AABBCCDD',
    ]
    LOGARCHIVE = [
        'case/device.logarchive/Persist/0000000000000001.tracev3',
        'case/device.logarchive/dsc/ABCDEF',
    ]

    @classmethod
    def setUpClass(cls):
        from fnmatch import _compile_pattern  # what search_files.py matches with
        patterns = logarchive.__artifacts_v2__['logarchive']['paths']
        compiled = [_compile_pattern(os.path.normcase(p)) for p in patterns]
        cls.matches = staticmethod(
            lambda path: any(pat(os.path.normcase('root/' + path)) for pat in compiled))

    def test_ufed_layout_matches(self):
        for path in self.UFED:
            with self.subTest(path=path):
                self.assertTrue(self.matches(path), f'globs miss UFED path {path}')

    def test_apple_native_layout_matches(self):
        for path in self.NATIVE:
            with self.subTest(path=path):
                self.assertTrue(self.matches(path), f'globs miss native path {path}')

    def test_logarchive_package_matches(self):
        for path in self.LOGARCHIVE:
            with self.subTest(path=path):
                self.assertTrue(self.matches(path), f'globs miss logarchive path {path}')

    def test_globs_do_not_swallow_unrelated_databases(self):
        # 'db' appears all over an iOS filesystem; the diagnostics/uuidtext anchors are
        # what keep this artifact from claiming files that belong to other modules.
        for path in ('private/var/db/CoreDuet/Knowledge/knowledgeC.db',
                     'private/var/mobile/Library/CallHistoryDB/CallHistory.storedata',
                     'filesystem2/db/timezone/localtime'):
            with self.subTest(path=path):
                self.assertFalse(self.matches(path), f'globs wrongly claim {path}')


class TestArchiveRootDiscovery(unittest.TestCase):
    """The parser needs directory roots, but the seeker hands back individual file paths."""

    def test_finds_diagnostics_and_uuidtext_roots(self):
        found = [
            '/case/data/private/var/db/diagnostics/Persist/0000000000000001.tracev3',
            '/case/data/private/var/db/diagnostics/timesync/0000000000000002.timesync',
            '/case/data/private/var/db/uuidtext/dsc/ABCDEF',
            '/case/data/private/var/db/uuidtext/00/1122334455',
        ]
        archive, diagnostics, uuidtext = unifiedlogs.find_archive_roots(found)
        self.assertIsNone(archive)
        self.assertEqual(diagnostics, '/case/data/private/var/db/diagnostics')
        self.assertEqual(uuidtext, '/case/data/private/var/db/uuidtext')

    def test_ready_made_logarchive_is_used_directly(self):
        # An examiner who already built a .logarchive should not have it reassembled.
        found = ['/case/device.logarchive/Persist/0000000000000001.tracev3',
                 '/case/device.logarchive/dsc/ABCDEF']
        archive, diagnostics, uuidtext = unifiedlogs.find_archive_roots(found)
        self.assertEqual(archive, '/case/device.logarchive')
        self.assertIsNone(diagnostics)
        self.assertIsNone(uuidtext)

    def test_populated_partition_beats_empty_system_partition(self):
        """The UFED two-partition trap: CTF23 Felix reported zero records because
        filesystem1's empty diagnostics directory was found first and won on order.
        The root with the files under it has to win regardless of position."""
        found = [
            # The system partition's directory arrives first and is empty (the seeker
            # extracts the bare directory entry from the zip).
            '/out/data/filesystem1/private/var/db/diagnostics/',
            '/out/data/filesystem2/db/diagnostics/Persist/000000000000034f.tracev3',
            '/out/data/filesystem2/db/diagnostics/timesync/0000000000000002.timesync',
            '/out/data/filesystem2/db/uuidtext/03/1122334455667788',
        ]
        _, diagnostics, uuidtext = unifiedlogs.find_archive_roots(found)
        self.assertEqual(diagnostics, '/out/data/filesystem2/db/diagnostics')
        self.assertEqual(uuidtext, '/out/data/filesystem2/db/uuidtext')

    def test_stale_sysdiagnose_logarchive_does_not_outrank_device_store(self):
        """The Jess trap: iPhones carry their own .logarchive leftovers. An interrupted
        sysdiagnose left IN_PROGRESS_.../system_logs.logarchive in the extraction, the
        old absolute .logarchive priority handed the parser that stale 2022 snapshot,
        and 556 MB of live tracev3 produced zero records with no error anywhere."""
        found = [
            '/o/data/private/var/mobile/Library/Logs/CrashReporter/DiagnosticLogs/'
            'sysdiagnose/IN_PROGRESS_sysdiagnose_2022.02.14_12-57-34-0500/'
            'system_logs.logarchive/Persist',
            '/o/data/private/var/db/diagnostics/Persist/0000000000000001.tracev3',
            '/o/data/private/var/db/diagnostics/timesync/0000000000000002.timesync',
            '/o/data/private/var/db/uuidtext/00/AABBCCDD',
        ]
        archive, diagnostics, uuidtext = unifiedlogs.find_archive_roots(found)
        self.assertIsNone(archive, 'stale sysdiagnose leftovers won over the device store')
        self.assertEqual(diagnostics, '/o/data/private/var/db/diagnostics')
        self.assertEqual(uuidtext, '/o/data/private/var/db/uuidtext')

    def test_populated_logarchive_wins_when_no_device_store(self):
        # A completed sysdiagnose (or examiner-collected archive) with real content is
        # the right choice when there is no populated diagnostics directory at all.
        found = ['/case/sysdiagnose/system_logs.logarchive/Persist/0000000000000001.tracev3',
                 '/case/sysdiagnose/system_logs.logarchive/dsc/ABCDEF']
        archive, diagnostics, _ = unifiedlogs.find_archive_roots(found)
        self.assertEqual(archive, '/case/sysdiagnose/system_logs.logarchive')
        self.assertIsNone(diagnostics)

    def test_lone_empty_directory_still_resolves(self):
        # With nothing better on offer, an empty directory is still the right answer;
        # the artifact reports the absence of tracev3 data rather than "no files found".
        found = ['/out/data/private/var/db/diagnostics/']
        _, diagnostics, _ = unifiedlogs.find_archive_roots(found)
        self.assertEqual(diagnostics, '/out/data/private/var/db/diagnostics')

    def test_bare_logarchive_input_root_is_recognized_by_structure(self):
        """The UFADE trap: "Collect Unified Logs" produces a bare .logarchive bundle,
        and selecting it as the fs input root strips the input root - the only
        '.logarchive' component - from every path the seeker returns. Every file
        matched and was copied, yet the artifact reported "No data found". The
        bundle-content layout has to carry the identification instead."""
        found = [
            '/out/data/Info.plist',
            '/out/data/Persist/0000000000000ab6.tracev3',
            '/out/data/Special/0000000000000d40.tracev3',
            '/out/data/Signpost/0000000000000153.tracev3',
            '/out/data/HighVolume/0000000000000073.tracev3',
            '/out/data/timesync/0000000000000002.timesync',
            '/out/data/dsc/1A2B3C4D556677',
            '/out/data/00/AABBCCDD',
        ]
        archive, diagnostics, uuidtext = unifiedlogs.find_archive_roots(found)
        self.assertEqual(archive, '/out/data')
        self.assertIsNone(diagnostics)
        self.assertIsNone(uuidtext)

    def test_bare_bundle_recognition_tolerates_appledouble_files(self):
        # The validation image lives on exFAT, so AppleDouble ._* siblings appear
        # beside every real file. They must neither block nor skew the detection.
        found = [
            '/out/data/._Persist',
            '/out/data/Persist/._0000000000000ab6.tracev3',
            '/out/data/Persist/0000000000000ab6.tracev3',
            '/out/data/timesync/._0000000000000002.timesync',
            '/out/data/timesync/0000000000000002.timesync',
        ]
        archive, _, _ = unifiedlogs.find_archive_roots(found)
        self.assertEqual(archive, '/out/data')

    def test_bare_bundle_with_only_timesync_still_resolves(self):
        # timesync alone is enough to name the root; the artifact then honestly
        # reports that no tracev3 records came out of it.
        found = ['/out/data/timesync/0000000000000002.timesync']
        archive, _, _ = unifiedlogs.find_archive_roots(found)
        self.assertEqual(archive, '/out/data')

    def test_structure_recognition_defers_to_named_roots(self):
        # A device store's own Persist directory must not spawn a competing structural
        # root: the name-based diagnostics discovery (and with it the populated-store
        # priority rules) keeps precedence whenever a name is there to match.
        found = [
            '/o/data/private/var/db/diagnostics/Persist/0000000000000001.tracev3',
            '/o/data/private/var/db/diagnostics/timesync/0000000000000002.timesync',
            '/o/data/private/var/db/uuidtext/00/AABBCCDD',
        ]
        archive, diagnostics, uuidtext = unifiedlogs.find_archive_roots(found)
        self.assertIsNone(archive)
        self.assertEqual(diagnostics, '/o/data/private/var/db/diagnostics')
        self.assertEqual(uuidtext, '/o/data/private/var/db/uuidtext')

    def test_unrelated_directories_do_not_masquerade_as_bundles(self):
        # 'Special' and 'Persist' are ordinary words; without tracev3 files beneath
        # them they must not conjure an archive root out of application data.
        found = ['/out/data/App/Special/config.plist',
                 '/out/data/App/Persist/cache.db']
        archive, diagnostics, uuidtext = unifiedlogs.find_archive_roots(found)
        self.assertIsNone(archive)
        self.assertIsNone(diagnostics)
        self.assertIsNone(uuidtext)


class TestArchiveAssembly(unittest.TestCase):
    """diagnostics/ and uuidtext/ contents must merge into the single directory the parser wants."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmpdir, True)
        self.diagnostics = os.path.join(self.tmpdir, 'diagnostics')
        self.uuidtext = os.path.join(self.tmpdir, 'uuidtext')
        os.makedirs(os.path.join(self.diagnostics, 'Persist'))
        os.makedirs(os.path.join(self.diagnostics, 'timesync'))
        os.makedirs(os.path.join(self.uuidtext, 'dsc'))
        os.makedirs(os.path.join(self.uuidtext, '1A'))
        with open(os.path.join(self.diagnostics, 'Persist', '01.tracev3'), 'wb') as handle:
            handle.write(b'tracev3')
        with open(os.path.join(self.uuidtext, 'dsc', 'ABC'), 'wb') as handle:
            handle.write(b'dsc')

    def test_contents_of_both_directories_appear_at_the_root(self):
        workdir = unifiedlogs.assemble_archive(
            self.diagnostics, self.uuidtext, os.path.join(self.tmpdir, 'assembled'))
        entries = sorted(os.listdir(workdir))
        self.assertEqual(entries, ['1A', 'Persist', 'dsc', 'timesync'])
        # Contents have to be reachable through the assembled tree, not just the names.
        with open(os.path.join(workdir, 'Persist', '01.tracev3'), 'rb') as handle:
            self.assertEqual(handle.read(), b'tracev3')

    def test_assembly_is_repeatable(self):
        # Two runs against the same output folder must not fail on existing entries.
        target = os.path.join(self.tmpdir, 'assembled')
        unifiedlogs.assemble_archive(self.diagnostics, self.uuidtext, target)
        unifiedlogs.assemble_archive(self.diagnostics, self.uuidtext, target)
        self.assertEqual(len(os.listdir(target)), 4)


class TestImportProgress(unittest.TestCase):
    """The progress reporter has one job: honest numbers, rarely, cheaply.

    A Unified Log import is silent for 10+ minutes without it, which reads as a
    hang. But it runs inside a 30-million-iteration loop, so the throttle and the
    per-record cost are correctness concerns, not niceties.
    """

    def setUp(self):
        self.now = [0.0]
        self.lines = []

    def _make(self, total_bytes=1000, interval=20.0):
        progress = unifiedlogs.ImportProgress(
            total_bytes, interval=interval,
            clock=lambda: self.now[0], log=self.lines.append)
        return progress

    def test_throttle_no_output_before_interval(self):
        progress = self._make()
        for _ in range(unifiedlogs.ImportProgress.CHECK_EVERY * 3):
            progress.add_record()
        self.assertEqual(self.lines, [], 'reported before the interval elapsed')

    def test_reports_after_interval_with_all_fields(self):
        progress = self._make(total_bytes=1000)
        progress.set_bytes_done(400)
        self.now[0] = 25.0
        for _ in range(unifiedlogs.ImportProgress.CHECK_EVERY):
            progress.add_record()
        self.assertEqual(len(self.lines), 1)
        line = self.lines[0]
        self.assertIn('8,192 records', line)
        self.assertIn('40% of source data', line)
        self.assertIn('rec/s', line)
        self.assertIn('elapsed 0:25', line)
        # 400 bytes in 25s -> 600 remaining at 16 B/s = 37.5s
        self.assertIn('~0:37 left', line)

    def test_no_percent_or_eta_when_total_unknown(self):
        progress = self._make(total_bytes=0)
        self.now[0] = 30.0
        for _ in range(unifiedlogs.ImportProgress.CHECK_EVERY):
            progress.add_record()
        self.assertEqual(len(self.lines), 1)
        self.assertNotIn('%', self.lines[0])
        self.assertNotIn('left', self.lines[0])

    def test_finish_line_has_total_elapsed_and_rate(self):
        progress = self._make()
        for _ in range(100):
            progress.add_record()
        self.now[0] = 10.0
        progress.finish()
        self.assertIn('finished: 100 records', self.lines[-1])
        self.assertIn('0:10', self.lines[-1])
        self.assertIn('10 rec/s', self.lines[-1])

    def test_report_line_fits_the_gui_log_pane(self):
        # The GUI log pane holds roughly 120 fixed-width characters at the window's
        # 890px minimum width (TkFixedFont, minus frame padding and the scrollbar).
        # A worst-case line - 100M records, hour-scale elapsed and estimate - has to
        # fit inside that with margin, so nobody has to widen the window to read it.
        progress = self._make(total_bytes=10 ** 12)
        progress.records = 100_000_000 - unifiedlogs.ImportProgress.CHECK_EVERY
        progress.set_bytes_done(3 * 10 ** 11)
        self.now[0] = 4289.0
        for _ in range(unifiedlogs.ImportProgress.CHECK_EVERY):
            progress.add_record()
        line = self.lines[-1]
        self.assertIn('1:11:29', line)  # elapsed rendered at hour scale
        self.assertIn('left', line)
        self.assertLessEqual(len(line), 110, f'progress line too wide for the GUI: {line}')

    def test_bytes_done_clamped_to_total(self):
        # A stale size map must never produce 130% progress in a report.
        progress = self._make(total_bytes=100)
        progress.set_bytes_done(130)
        self.assertEqual(progress.bytes_done, 100)

    def test_duration_formatting(self):
        fmt = unifiedlogs._format_duration  # pylint: disable=protected-access
        self.assertEqual(fmt(65), '1:05')
        self.assertEqual(fmt(3753), '1:02:33')
        self.assertEqual(fmt(-3), '0:00')


class TestBinaryDiscovery(unittest.TestCase):
    """A missing binary must degrade to 'not available', never to a crash."""

    def setUp(self):
        self.original = os.environ.get(unifiedlogs.BINARY_ENV_VAR)
        self.addCleanup(self._restore)

    def _restore(self):
        if self.original is None:
            os.environ.pop(unifiedlogs.BINARY_ENV_VAR, None)
        else:
            os.environ[unifiedlogs.BINARY_ENV_VAR] = self.original

    def test_env_var_pointing_at_nothing_returns_none(self):
        os.environ[unifiedlogs.BINARY_ENV_VAR] = '/nonexistent/unifiedlog_iterator'
        self.assertIsNone(unifiedlogs.find_iterator())

    def test_env_var_pointing_at_an_executable_wins(self):
        tmpdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmpdir, True)
        fake = os.path.join(tmpdir, 'unifiedlog_iterator')
        with open(fake, 'w', encoding='utf-8') as handle:
            handle.write('#!/bin/sh\n')
        os.chmod(fake, 0o755)
        os.environ[unifiedlogs.BINARY_ENV_VAR] = fake
        self.assertEqual(unifiedlogs.find_iterator(), fake)


class TestIteratorVersion(unittest.TestCase):
    """The run log must name the parser build; a binary that cannot say must not break the import."""

    def _fake(self, script):
        tmpdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmpdir, True)
        fake = os.path.join(tmpdir, 'unifiedlog_iterator')
        with open(fake, 'w', encoding='utf-8') as handle:
            handle.write(script)
        os.chmod(fake, 0o755)
        return fake

    def test_reports_first_line_of_version_output(self):
        fake = self._fake('#!/bin/sh\necho "unifiedlog_iterator 0.7.0"\necho "extra"\n')
        self.assertEqual(unifiedlogs.iterator_version(fake), 'unifiedlog_iterator 0.7.0')

    def test_nonzero_exit_still_yields_the_text(self):
        # Some releases exit non-zero on --version; the text is what matters.
        fake = self._fake('#!/bin/sh\necho "unifiedlog_iterator 0.6.0"\nexit 1\n')
        self.assertEqual(unifiedlogs.iterator_version(fake), 'unifiedlog_iterator 0.6.0')

    def test_silent_binary_yields_empty_string(self):
        fake = self._fake('#!/bin/sh\nexit 0\n')
        self.assertEqual(unifiedlogs.iterator_version(fake), '')

    def test_unrunnable_binary_yields_empty_string(self):
        self.assertEqual(unifiedlogs.iterator_version('/nonexistent/unifiedlog_iterator'), '')


__artifacts_v2__ = {
    'streaming_probe': {
        'name': 'streaming probe',
        'description': 'test fixture',
        'category': 'Unified Logs',
        'paths': None,
        'output_types': 'lava_only',
        'artifact_icon': 'database',
    },
}


class TestStreamingWriter(unittest.TestCase):
    """Adding rows one at a time must write everything without ever holding everything."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmpdir, True)
        # initialize_lava sets module-level singletons. Left set, they point at this
        # directory after it is deleted, and any later test that streams rows would write
        # into a database that is gone. Put them back the way they were found.
        for name in ('lava_data', 'lava_db', 'lava_db_path'):
            self.addCleanup(setattr, lavafuncs, name, getattr(lavafuncs, name))
        lavafuncs.initialize_lava(self.tmpdir, self.tmpdir, 'fs')
        self.addCleanup(Context.clear)

    def _run(self, row_count):
        """Run the artifact over a generator, tracking how far ahead it consumes."""
        headers = (('Timestamp', 'datetime'), 'Row Number', 'Event Message')
        # Size every hand-off to SQLite. The largest one is the writer's true footprint:
        # a module that built a list would hand over every row in a single call.
        state = {'largest_insert': 0, 'calls': 0}
        written = {'count': 0}
        created = {}

        original_insert = lavafuncs.lava_insert_sqlite_data

        def counting_insert(table_name, data, object_columns, hdrs, column_map, **kwargs):
            written['count'] += len(data)
            state['calls'] += 1
            state['largest_insert'] = max(state['largest_insert'], len(data))
            return original_insert(table_name, data, object_columns, hdrs, column_map, **kwargs)

        lavafuncs.lava_insert_sqlite_data = counting_insert
        self.addCleanup(setattr, lavafuncs, 'lava_insert_sqlite_data', original_insert)

        # ilapfuncs imported the symbol directly, so patch it there too.
        from scripts import ilapfuncs
        original_ref = ilapfuncs.lava_insert_sqlite_data
        ilapfuncs.lava_insert_sqlite_data = counting_insert
        self.addCleanup(setattr, ilapfuncs, 'lava_insert_sqlite_data', original_ref)

        def rows():
            for index in range(row_count):
                yield (datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc),
                       index, f'message {index}')

        @artifact_processor
        def streaming_probe(context):
            result = context.create_artifact_result(headers=headers)
            created['result'] = result
            return result.extend(rows())

        streaming_probe.__globals__['__artifacts_v2__'] = __artifacts_v2__
        # The decorator copies the wrapped function's one-argument signature, so pylint
        # reads this five-argument call (the framework's calling convention) as wrong.
        streaming_probe([], self.tmpdir, None, False, 0)  # pylint: disable=too-many-function-args
        return written['count'], state, created['result']

    def test_all_rows_reach_the_database(self):
        row_count = 3 * 50000 + 137  # deliberately not a batch multiple
        written, _, _ = self._run(row_count)
        self.assertEqual(written, row_count)

        lavafuncs.lava_db.commit()
        with sqlite3.connect(os.path.join(self.tmpdir, '_lava_artifacts.db')) as connection:
            stored = connection.execute('SELECT COUNT(*) FROM streaming_probe').fetchone()[0]
        self.assertEqual(stored, row_count)

    def test_memory_stays_bounded_by_the_batch_size(self):
        # Read the batch size off the result rather than restating it, so the bound stays
        # true if the default moves.
        row_count = 3 * 10000 + 137
        _, state, result = self._run(row_count)
        # A regression to building a list hands every row over in one call, so both of
        # these move: the largest hand-off becomes row_count and the call count becomes 1.
        self.assertLessEqual(state['largest_insert'], result.batch_size)
        self.assertEqual(state['calls'], -(-row_count // result.batch_size))

    def test_record_count_is_corrected_after_streaming(self):
        row_count = 12345
        self._run(row_count)
        artifacts = lavafuncs.lava_data['artifacts']['Unified Logs']
        probe = next(a for a in artifacts if a['tablename'] == 'streaming_probe')
        # Registered before the rows were counted; must not stay that way.
        self.assertEqual(probe['record_count'], row_count)

    def test_empty_result_creates_no_table(self):
        written, _, _ = self._run(0)
        self.assertEqual(written, 0)
        lavafuncs.lava_db.commit()
        with sqlite3.connect(os.path.join(self.tmpdir, '_lava_artifacts.db')) as connection:
            tables = [row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")]
        self.assertNotIn('streaming_probe', tables)


class TestFlashlightPredicates(unittest.TestCase):
    """The flashlight artifact has to match both spellings AVFoundation emits.

    On iOS 17.1 the logging macro renders '<<<< AVFlashlight >>>> -[AVFlashlight
    turnPowerOff]:' with spaces inside the brackets. The original predicate has no spaces,
    so an image with 190 genuine flashlight records reported nothing at all, which reads
    as "the flashlight was never used" rather than "the pattern did not match". Both
    spellings are now matched and both must stay.

    logarchive_flashlight selects from the table logarchive_artifacts builds, so a
    predicate missing from the broad query cannot be recovered by the narrow one. That
    coupling is the easy thing to get wrong, hence checking both.
    """

    SPACED = "'%<<<< AVFlashlight >>>>%'"
    UNSPACED = "'%<<<<AVFlashlight>>>>-%'"

    def _query_for(self, function_name):
        source = pathlib.Path(logarchive.__file__).read_text(encoding='utf-8')
        return source.split(f'def {function_name}', 1)[1].split("'''")[1]

    def test_broad_query_matches_both_spellings(self):
        query = self._query_for('logarchive_artifacts')
        self.assertIn(self.UNSPACED, query)
        self.assertIn(self.SPACED, query)

    def test_flashlight_artifact_matches_both_spellings(self):
        query = self._query_for('logarchive_flashlight')
        self.assertIn(self.UNSPACED, query)
        self.assertIn(self.SPACED, query)

    def test_spaced_predicate_matches_real_message_text(self):
        # Verbatim from an iOS 17.1 extraction.
        message = ('<<<< AVFlashlight >>>> -[AVFlashlight setFlashlightLevel:withError:]: '
                   'called (2800F8780) level 0')
        with sqlite3.connect(':memory:') as connection:
            connection.execute('CREATE TABLE t (event_message TEXT)')
            connection.execute('INSERT INTO t VALUES (?)', (message,))
            matched = connection.execute(
                f'SELECT COUNT(*) FROM t WHERE event_message LIKE {self.SPACED}').fetchone()[0]
        self.assertEqual(matched, 1)


class TestColumnContract(unittest.TestCase):
    """Both sources must produce the eight columns the dependent artifacts query."""

    def test_headers_match_the_dependent_artifact_queries(self):
        self.assertEqual(
            logarchive.DATA_HEADERS,
            (('Timestamp', 'datetime'), ('Row Number', 'number'), 'Process Image Path',
             ('Process ID', 'number'), 'Subsystem', 'Category', 'Event Message', 'Trace ID'))

    def test_the_import_stays_lava_only(self):
        # Nothing replays a 31M row table for a second output. Declaring any other output
        # type would send the HTML, TSV and timeline writers back through every row.
        self.assertEqual(logarchive.__artifacts_v2__['logarchive']['output_types'], 'lava_only')

    def test_native_rows_line_up_with_the_headers(self):
        record = {
            'timestamp': '2026-07-29T14:11:07.452774400Z',
            'process': '/usr/libexec/locationd',
            'pid': 96,
            'subsystem': 'com.apple.locationd',
            'category': 'client',
            'message': 'Airplane Mode is now On',
        }
        original = unifiedlogs.stream_records
        unifiedlogs.stream_records = lambda binary, archive_dir: iter([record])
        self.addCleanup(setattr, unifiedlogs, 'stream_records', original)

        row = next(iter(logarchive.rows_from_tracev3('binary', 'archive')))
        self.assertEqual(len(row), len(logarchive.LOGARCHIVE_HEADERS))
        self.assertEqual(row[2], '/usr/libexec/locationd')  # Process Image Path
        self.assertEqual(row[3], 96)                        # Process ID
        self.assertEqual(row[6], 'Airplane Mode is now On')  # Event Message
        self.assertEqual(row[7], '')                        # Trace ID, not emitted by the parser
        self.assertEqual(row[8], '')                        # Message Arguments, resolved message
        self.assertEqual(row[1], 1)                         # Row Number starts at 1

    def test_the_import_adds_only_message_arguments(self):
        self.assertEqual(logarchive.LOGARCHIVE_HEADERS,
                         logarchive.DATA_HEADERS + ('Message Arguments',))


class TestDegradedImportLog(unittest.TestCase):
    """A run without uuidtext says so in the log, with how many messages are the parser's note."""
    # pylint: disable=protected-access

    def test_the_count_line_names_the_unresolved_entries(self):
        lines = []
        original = logarchive.logfunc
        logarchive.logfunc = lines.append
        self.addCleanup(setattr, logarchive, 'logfunc', original)
        rows = [('', 1, '', 1, '', '', 'Unknown shared string message', '', '[]'),
                ('', 2, '', 1, '', '', 'title: a statedump', '', ''),
                ('', 3, '', 1, '', '', 'Failed to get string message from UUIDText file: 0A', '', '[]')]
        self.assertEqual(list(logarchive._count_unresolved(iter(rows), 'the extraction')), rows)
        self.assertEqual(len(lines), 1)
        self.assertIn('DEGRADED IMPORT', lines[0])
        self.assertIn('2 of 3 entries carry', lines[0])

    def test_the_warning_is_remembered_for_the_filtering_step(self):
        original = logarchive.logfunc
        logarchive.logfunc = lambda line: None
        self.addCleanup(setattr, logarchive, 'logfunc', original)
        self.addCleanup(logarchive._NO_UUIDTEXT_SOURCES.clear)
        logarchive._warn_no_uuidtext('sysdiagnose_x.tar.gz')
        self.assertEqual(logarchive._NO_UUIDTEXT_SOURCES, ['sysdiagnose_x.tar.gz'])


class _Results:
    """Stands in for the artifact result: keeps the source path and consumes the rows."""

    def __init__(self):
        self.source_path = None
        self.rows = []

    def set_source_path(self, path):
        self.source_path = path

    def extend(self, rows):
        self.rows = list(rows)
        return self


class TestDegradedImportRuns(unittest.TestCase):
    """logarchive() imports tracev3 data that has no uuidtext, and says so in the log.

    The parser itself is replaced by a stub that returns one entry whose format string
    was not found, so these tests run the module's own branches, not unifiedlog_iterator.
    """

    RECORD = {'timestamp': '2026-07-29T14:11:07.452774400Z', 'pid': 96,
              'subsystem': 'com.apple.locationd', 'category': 'client',
              'message': 'Failed to get string message from UUIDText file: 0A1B',
              'message_entries': [{'message_strings': 'com.example.app'}]}

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.logs = []
        self.archives = []
        patches = {
            (logarchive, 'logfunc'): self.logs.append,
            (unifiedlogs, 'find_iterator'): lambda: 'unifiedlog_iterator',
            (unifiedlogs, 'iterator_version'): lambda binary: 'unifiedlog_iterator 0.7.0',
            (unifiedlogs, 'stream_records'): self.fake_stream,
        }
        for (owner, name), value in patches.items():
            self.addCleanup(setattr, owner, name, getattr(owner, name))
            setattr(owner, name, value)
        self.addCleanup(logarchive._NO_UUIDTEXT_SOURCES.clear)  # pylint: disable=protected-access

    def fake_stream(self, binary, archive_dir):
        del binary
        self.archives.append(archive_dir)
        return iter([dict(self.RECORD)])

    def run_logarchive(self, files_found):
        context = unittest.mock.Mock()
        context.get_files_found.return_value = files_found
        context.get_data_folder.return_value = os.path.join(self.tmp, 'data')
        context.create_artifact_result.side_effect = lambda headers: _Results()
        return logarchive.logarchive.__wrapped__(context)

    def assert_degraded(self, results, where):
        self.assertEqual(len(results.rows), 1)
        row = results.rows[0]
        self.assertEqual(len(row), len(logarchive.LOGARCHIVE_HEADERS))
        self.assertEqual(row[8], '["com.example.app"]')
        degraded = [line for line in self.logs if 'DEGRADED' in line]
        self.assertEqual(len(degraded), 2, self.logs)
        self.assertIn(f'found in {where}', degraded[0])
        self.assertIn(f'from {where}: 1 of 1 entries', degraded[1])

    def test_an_extraction_without_uuidtext_is_imported(self):
        diagnostics = os.path.join(self.tmp, 'private', 'var', 'db', 'diagnostics')
        tracev3 = os.path.join(diagnostics, 'Persist', '0000000000000001.tracev3')
        os.makedirs(os.path.dirname(tracev3))
        pathlib.Path(tracev3).write_bytes(b'')
        results = self.run_logarchive([tracev3])
        self.assert_degraded(results, 'the extraction')
        self.assertEqual(results.source_path, diagnostics)
        self.assertEqual(len(self.archives), 1)

    def test_a_sysdiagnose_without_uuidtext_is_imported(self):
        tarball = os.path.join(self.tmp, 'sysdiagnose_2026.07.29_14-11-07-0700_iPhone-OS_iPhone_23A1.tar.gz')
        source = os.path.join(self.tmp, 'src')
        member = os.path.join(source, 'sysdiag', 'logs', 'db', 'diagnostics', 'Persist',
                              '0000000000000001.tracev3')
        os.makedirs(os.path.dirname(member))
        pathlib.Path(member).write_bytes(b'tracev3')
        with tarfile.open(tarball, 'w:gz') as archive:
            archive.add(os.path.join(source, 'sysdiag'), arcname='sysdiag')
        results = self.run_logarchive([tarball])
        self.assert_degraded(results, os.path.basename(tarball))
        self.assertEqual(results.source_path, tarball)
        self.assertEqual(len(self.archives), 1)


class TestUnresolvedArguments(unittest.TestCase):
    """Argument values are kept only where the parser could not read the format string."""

    ENTRIES = [{'item_type': 34, 'message_strings': 'com.example.app'},
               {'item_type': 0, 'message_strings': '42'},
               {'item_type': 65, 'message_strings': '<private>'}]

    def test_each_placeholder_the_parser_writes_keeps_the_arguments(self):
        # The placeholders of macos-UnifiedLogs v0.7.0, src/chunks/firehose/message.rs.
        for message in ('Failed to get string message from UUIDText file: 0A1B',
                        'Failed to get string message from absolute UUIDText file: 0A1B',
                        'Failed to get string message from absolute UUIDText file: ',
                        'Failed to get string message from alternative UUIDText file: 0A1B',
                        'Unknown shared string message',
                        'Error: Invalid UUID index',
                        'Error: Invalid shared string offset',
                        'Error: Invalid offset 512 for UUID 0A1B',
                        'Error: Invalid offset 512 for absolute UUID 0A1B',
                        'Error: Invalid offset 512 for alternative UUID 0A1B'):
            with self.subTest(message=message):
                self.assertEqual(logarchive.unresolved_arguments(message, self.ENTRIES),
                                 '["com.example.app", "42", "<private>"]')

    def test_a_backtrace_in_front_of_the_placeholder_is_allowed(self):
        message = ('Backtrace:\n"0A1B" +0x10\n"0A1B" +0x20\n'
                   'Failed to get string message from UUIDText file: 0A1B')
        self.assertNotEqual(logarchive.unresolved_arguments(message, self.ENTRIES), '')

    def test_a_signpost_prefix_is_allowed(self):
        # src/unified_log.rs: "Signpost ID: {:X} - Signpost Name: {:X}\n {log_message}"
        for message in ('Signpost ID: 1A2B - Signpost Name: 3C4D\n Unknown shared string message',
                        'Backtrace:\n"0A1B" +0x10\nSignpost ID: 1A2B - Signpost Name: 3C4D\n '
                        'Failed to get string message from UUIDText file: 0A1B'):
            with self.subTest(message=message):
                self.assertNotEqual(logarchive.unresolved_arguments(message, self.ENTRIES), '')

    def test_a_resolved_message_gets_nothing(self):
        for message in ('Airplane Mode is now On',
                        'Backtrace:\n"0A1B" +0x10\nAirplane Mode is now On',
                        'Signpost ID: 1A2B - Signpost Name: 3C4D\n Airplane Mode is now On',
                        'The app said Unknown shared string message'):
            with self.subTest(message=message):
                self.assertEqual(logarchive.unresolved_arguments(message, self.ENTRIES), '')

    def test_no_entries_gets_nothing(self):
        self.assertEqual(logarchive.unresolved_arguments('Unknown shared string message', None), '')
        self.assertEqual(logarchive.unresolved_arguments('Unknown shared string message', []), '')

    def test_an_unresolved_native_row_carries_its_arguments(self):
        record = {'timestamp': '2026-07-29T14:11:07.452774400Z', 'pid': 96,
                  'subsystem': 'com.apple.locationd', 'category': 'client',
                  'message': 'Failed to get string message from UUIDText file: 0A1B',
                  'message_entries': self.ENTRIES}
        original = unifiedlogs.stream_records
        unifiedlogs.stream_records = lambda binary, archive_dir: iter([record])
        self.addCleanup(setattr, unifiedlogs, 'stream_records', original)

        row = next(iter(logarchive.rows_from_tracev3('binary', 'archive')))
        self.assertEqual(row[2], '')
        self.assertEqual(row[6], 'Failed to get string message from UUIDText file: 0A1B')
        self.assertEqual(row[8], '["com.example.app", "42", "<private>"]')


class TestDialedNumbersPredicates(unittest.TestCase):
    """The dialed numbers query runs against a fixture shaped like logarchive_artifacts.

    Every clause in that artifact pairs a category with a message pattern, and the reason
    is a false positive that only shows up at corpus scale: locationd logs
    'kPhoneNumberStatusNotification' under category Emergency, which carries no number at
    all. A bare '%kPhoneNumber%' predicate collected 7 of those on an iOS 16.5 image and 44
    on an iOS 17.1 image, against 3 genuine CommCenter setup blocks in the whole sweep. The
    rows below are the shapes that mattered, so a later loosening of the query fails here
    rather than in someone's report.
    """

    COMMCENTER = '/System/Library/Frameworks/CoreTelephony.framework/Support/CommCenter'

    ROWS = [
        # (subsystem, category, process, event_message, should_match)
        ('com.apple.CommCenter', 'call.provider', COMMCENTER,
         '#I {\n\t"kActionType": 0,\n\t"kUuid": "U1",\n\t"kPhoneNumber": "+15555550100"\n}', True),
        ('com.apple.CommCenter', 'call.provider', COMMCENTER,
         '#I {\n\t"kActionType": 2,\n\t"kUuid": "U1"\n}', True),
        ('com.apple.CommCenter', 'call', COMMCENTER,
         '#N ### Call(StatusUpdate) InitializingMedia -> Dialing for call <private>', True),
        ('com.apple.calls.mobilephone', 'ContactSearchManager', '/Applications/MobilePhone.app/MobilePhone',
         'Searching for 5555550', True),
        # The false positive the scoping exists for: no number, wrong process, wrong category.
        ('com.apple.locationd.Position', 'Emergency', '/usr/libexec/locationd',
         '#EmergCon,EMERGENCY:notification,kPhoneNumberStatusNotification', False),
        # Ordinary call.provider bookkeeping stays in the collection table, not this report.
        ('com.apple.CommCenter', 'call.provider', COMMCENTER,
         '#I Updating caller id/phone number to <private>', False),
        # 'Searching for' is not a dial field on its own.
        ('com.apple.contacts', 'api-triage', '/usr/libexec/suggestd',
         '0x1 Searching for 1 identifier: ABCDEF:ABPerson', False),
    ]

    def setUp(self):
        self.tempdir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tempdir)
        self.db_path = os.path.join(self.tempdir, '_lava_artifacts.db')
        conn = sqlite3.connect(self.db_path)
        conn.execute('''CREATE TABLE logarchive_artifacts (
            timestamp TEXT, row_number INTEGER, process_image_path TEXT, process_id INTEGER,
            subsystem TEXT, category TEXT, event_message TEXT, trace_id TEXT)''')
        for number, (subsystem, category, process, message, _) in enumerate(self.ROWS, start=1):
            conn.execute('INSERT INTO logarchive_artifacts VALUES (?,?,?,?,?,?,?,?)',
                         ('2026-08-14 00:00:00', number, process, 102,
                          subsystem, category, message, ''))
        conn.commit()
        conn.close()

    def run_artifact(self):
        context = unittest.mock.Mock()
        context.get_files_found.return_value = [self.db_path]
        _headers, rows, _source = logarchive.logarchive_dialed_numbers.__wrapped__(context)
        return [row[6] for row in rows]

    def test_only_the_scoped_rows_come_back(self):
        returned = self.run_artifact()
        expected = [row[3] for row in self.ROWS if row[4]]
        self.assertEqual(sorted(returned), sorted(expected))

    def test_locationd_notification_is_not_reported_as_a_dialed_number(self):
        self.assertNotIn('#EmergCon,EMERGENCY:notification,kPhoneNumberStatusNotification',
                         self.run_artifact())

    def test_collection_query_gathers_the_categories_the_artifact_reads(self):
        # The dependent query can only find what logarchive_artifacts materialized.
        source = inspect.getsource(logarchive.logarchive_artifacts.__wrapped__)
        for category in ("category = 'call.provider'", "category = 'call'",
                         "category = 'ContactSearchManager'"):
            with self.subTest(category=category):
                self.assertIn(category, source)


class TestNavigationPredicates(unittest.TestCase):
    """Navigation is matched by subsystem, never by spoken guidance text.

    The artifact used to filter event_message for fifteen English turn-by-turn phrases
    ('Starting route to', 'Turn right', 'your destination'). Those phrases occur in 0 of
    117,678,121 unified log records across six images spanning iOS 16.5 to 26.5.2, all of
    them en-US devices, so the artifact returned nothing on every one of them and a
    non-English device could never have matched regardless.

    Two of the old clauses could not match anything at all: SQLite reads the backslash in
    "%Arrived\\%" literally without an ESCAPE clause, so the pattern required a literal
    backslash after the word.

    logarchive_navigation selects from the table logarchive_artifacts builds, so a
    predicate missing from the broad query cannot be recovered by the narrow one. Both
    halves are checked here for that reason.
    """

    SUBSYSTEM = "subsystem LIKE 'com.apple.Navigation%'"

    # Every phrase the artifact used to match. None of them appeared in any tested image.
    RETIRED_PHRASES = (
        'Starting route to', 'Proceed to', 'Turn right', 'Turn left', 'roundabout',
        'first exit', 'Stay in the', 'parking lot', 'of a mile', 'In about',
        'then arrive', 'your destination', 'At the light', 'Arrived',
    )

    def test_collection_query_gathers_the_subsystem_the_artifact_reads(self):
        source = inspect.getsource(logarchive.logarchive_artifacts.__wrapped__)
        self.assertIn(self.SUBSYSTEM, source)

    def test_navigation_artifact_matches_the_subsystem(self):
        source = inspect.getsource(logarchive.logarchive_navigation.__wrapped__)
        self.assertIn(self.SUBSYSTEM, source)

    def test_spoken_guidance_phrases_are_not_matched_anywhere_in_the_module(self):
        source = pathlib.Path(logarchive.__file__).read_text(encoding='utf-8')
        predicates = [line for line in source.splitlines() if 'event_message LIKE' in line]
        for phrase in self.RETIRED_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertFalse(
                    [line for line in predicates if phrase in line],
                    f'{phrase!r} is a spoken guidance phrase; match the subsystem instead')

    def test_subsystem_predicate_matches_real_navigation_rows(self):
        # Verbatim subsystem values from iOS 17.1, 18 and 26.5.2 extractions. The
        # lowercase VirtualGarage spelling is included on purpose: SQLite LIKE is
        # case-insensitive for ASCII, so one pattern covers both.
        subsystems = ('com.apple.Navigation', 'com.apple.Navigation.Audio',
                      'com.apple.Navigation.NavigationListener',
                      'com.apple.navigation.VirtualGarage')
        with sqlite3.connect(':memory:') as connection:
            connection.execute('CREATE TABLE t (subsystem TEXT)')
            connection.executemany('INSERT INTO t VALUES (?)', [(s,) for s in subsystems])
            connection.execute("INSERT INTO t VALUES ('com.apple.locationd.Core')")
            matched = connection.execute(
                f'SELECT COUNT(*) FROM t WHERE {self.SUBSYSTEM}').fetchone()[0]
        self.assertEqual(matched, len(subsystems))


if __name__ == '__main__':
    unittest.main()
