#!/usr/bin/env python3
"""Opt-in structural checks of the Clock reports that read the iOS 26 database, and of the
saved timer durations in the plist, against a local, non-public extraction (see
admin/docs/testing/local_corpus_tests.md). Only shapes, value types and timestamp sanity are
asserted; no value from the image is recorded or printed.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \
        python -m pytest admin/test/scripts/test_apple_clock_local_corpus.py -v
"""

import fnmatch
import os
import shutil
import unittest
import zipfile
from pathlib import Path

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase, \
    _ListContext
from scripts.artifacts import appleAlarms, appleTimers

UUID = r'^[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}$'
LENGTH = r'^(\d+ days?, )?\d{1,2}:\d\d:\d\d(\.\d+)?$'
FLAG = r'^[01]$'


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class ClockLocalTest(LocalCorpusTestCase):
    def matched(self, artifact, module):
        """Copy every file the artifact's own paths match, each in its own folder.

        local.sqlite is a common name, so the first match need not be the Clock database, and
        the newest rows can be in its -wal.
        """
        patterns = module.__artifacts_v2__[artifact.__name__]['paths']
        root, source = Path(self.temp_dir.name), Path(LOCAL_IMAGE)
        folders, found = {}, []

        def wanted(name):
            return any(fnmatch.fnmatchcase('root/' + name.lstrip('/'), pattern) for pattern in patterns)

        def destination(name):
            parent, _, base = name.rpartition('/')
            folder = root / folders.setdefault(parent, str(len(folders)))
            folder.mkdir(exist_ok=True)
            found.append(folder / base)
            return found[-1]

        if source.is_dir():
            for candidate in source.rglob('*'):
                name = str(candidate.relative_to(source)).replace(os.sep, '/')
                if wanted(name) and candidate.is_file():
                    shutil.copy2(candidate, destination(name))
        else:
            with zipfile.ZipFile(source) as archive:
                for name in archive.namelist():
                    if wanted(name) and not name.endswith('/'):
                        with archive.open(name) as member, open(destination(name), 'wb') as out:
                            shutil.copyfileobj(member, out)
        return found

    def rows(self, artifact, module):
        files = self.matched(artifact, module)
        if not files:
            self.skipTest('no file of this report in the local image')
        headers, rows, source = artifact.__wrapped__(_ListContext(files))
        if not source:
            self.skipTest('no Clock database in the local image')
        self.assert_row_shape(headers, rows)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        times = [header[0] for header in headers if isinstance(header, tuple) and header[1] == 'datetime']
        rows = [dict(zip(names, row)) for row in rows]
        for row in rows:
            for name in times:
                self.assert_plausible_timestamp(row[name])
        return rows

    def assert_kind(self, value, kinds, label):
        self.assertTrue(isinstance(value, kinds), f'{label} is a {type(value).__name__}')

    def test_timers(self):
        for row in self.rows(appleTimers.timerDatabase, appleTimers):
            self.assert_matches(row['Timer ID'], UUID, 'Timer ID')
            self.assert_matches(row['Timer Duration'], LENGTH, 'Timer Duration')
            self.assert_kind(row['Timer State'], int, 'Timer State')
            for name in ('Timer Title', 'Timer Sound'):
                self.assert_kind(row[name], (str, type(None)), name)

    def test_timer_durations(self):
        for row in self.rows(appleTimers.timerDurationsDatabase, appleTimers):
            self.assertTrue(row['Last Modified'], 'a saved duration has no Last Modified')
            self.assert_matches(row['Timer Duration'], LENGTH, 'Timer Duration')
            for name in ('Timer Title', 'Timer Sound'):
                self.assert_kind(row[name], (str, type(None)), name)
            for name in ('Latest (as stored)', 'Valid Recent (as stored)', 'Favorite (as stored)'):
                self.assert_matches(row[name], FLAG, name)

    def test_alarms(self):
        for row in self.rows(appleAlarms.alarmsDatabase, appleAlarms):
            self.assert_matches(row['Alarm ID'], UUID, 'Alarm ID')
            self.assert_matches(row['Alarm Time'], r'^\d\d:\d\d$', 'Alarm Time')
            for name in ('Alarm Enabled', 'Is Sleep Alarm'):
                self.assert_kind(row[name], bool, name)
            for name in ('Alarm Title', 'Alarm Sound'):
                self.assert_kind(row[name], (str, type(None)), name)

    def test_saved_durations_in_the_plist(self):
        for row in self.rows(appleTimers.timerDurations, appleTimers):
            self.assertTrue(row['Last Modified'], 'a saved duration has no Last Modified')
            self.assert_matches(row['Timer Duration'], LENGTH, 'Timer Duration')
            self.assert_matches(row['Saved Under'], r'^(Recents|Latest \(can be saved by the system\)|Favorites)$', 'Saved Under')
            for name in ('Timer Title', 'Timer Sound'):
                self.assert_kind(row[name], str, name)


if __name__ == '__main__':
    unittest.main()
