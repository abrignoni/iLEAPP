#!/usr/bin/env python3
"""Opt-in structural checks of Zangi Messenger - Message Reactions against a local,
non-public extraction (see admin/docs/testing/local_corpus_tests.md). Only shapes and
timestamp sanity are asserted; no value from the image is recorded.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \\
        python -m pytest admin/test/scripts/test_zangi_message_reactions_local_corpus.py -v
"""

import re
import shutil
import unittest
import zipfile
from pathlib import Path

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase, \
    _Context
from scripts.artifacts.ZangiMessenger import zangi_message_reactions

MODERN = re.compile(r'/Containers/Shared/AppGroup/[^/]+/db_\d+Modern\.sqlite$')


class _StagedContext(_Context):
    def __init__(self, paths):
        super().__init__(paths[0])
        self.paths = [str(path) for path in paths]

    def get_files_found(self):
        return self.paths


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class ZangiReactionsLocalTest(LocalCorpusTestCase):
    def staged(self):
        """The first Modern store and the zangidb files of its own folder, copied together."""
        source = Path(LOCAL_IMAGE)
        if source.is_dir():
            members = sorted(str(p.relative_to(source)).replace('\\', '/') for p in source.rglob('*') if p.is_file())
        else:
            with zipfile.ZipFile(source) as archive:
                members = sorted(archive.namelist())
        modern = next((m for m in members if MODERN.search('/' + m)), None)
        if not modern:
            self.skipTest('no Zangi Modern store in the local image')
        folder = modern.rsplit('/', 1)[0] + '/'
        wanted = [m for m in members if m.startswith(folder) and '/' not in m[len(folder):]
                  and (m in (modern, modern + '-wal', modern + '-shm')
                       or re.match(r'zangidb[^/]*\.sqlite(-wal|-shm)?$', m[len(folder):]))]
        out = Path(self.temp_dir.name) / 'group'
        out.mkdir()
        paths = []
        for member in wanted:
            target = out / member[len(folder):]
            if source.is_dir():
                shutil.copyfile(source / member, target)
            else:
                with zipfile.ZipFile(source) as archive, archive.open(member) as src, open(target, 'wb') as dst:
                    shutil.copyfileobj(src, dst)
            paths.append(target)
        return _StagedContext(sorted(paths, key=lambda p: p.name != Path(modern).name))

    def test_structure(self):
        headers, rows, _ = zangi_message_reactions.__wrapped__(self.staged())
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[5])
            if row[5]:
                self.assertTrue(row[0] >= row[5], 'a reaction is not earlier than its message')
            self.assertTrue(row[6] in ('Incoming', 'Outgoing', ''), 'unexpected Message Direction')


if __name__ == '__main__':
    unittest.main()
