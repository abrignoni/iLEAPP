#!/usr/bin/env python3
"""Opt-in structural checks of the freenet Mail iOS artifacts against a local,
non-public extraction (see admin/docs/testing/local_corpus_tests.md). Only shapes and
timestamp sanity are asserted; no value from the image is recorded.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \\
        python -m pytest admin/test/scripts/test_freenet_mail_ios_local_corpus.py -v
"""

import unittest

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase, \
    _Context
from scripts.artifacts.freenetMail import freenetMailAttachments, freenetMailContacts, \
    freenetMailMessages

SUFFIX = 'mail.sqlite'


class _StagedContext(_Context):
    def __init__(self, paths):
        super().__init__(paths[0])
        self.paths = [str(path) for path in paths]

    def get_files_found(self):
        return self.paths


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class FreenetMailLocalTest(LocalCorpusTestCase):
    def staged(self):
        store = self.fetch('/' + SUFFIX)
        if not store:
            self.skipTest(f'{SUFFIX} not present in the local image')
        sidecars = (self.fetch('/' + SUFFIX + '-wal'), self.fetch('/' + SUFFIX + '-shm'))
        return _StagedContext([store] + [path for path in sidecars if path])

    def test_messages(self):
        headers, rows, _ = freenetMailMessages.__wrapped__(self.staged())
        self.assert_row_shape(headers, rows)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        origin, method = names.index('Record Origin'), names.index('Recovery Method')
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assertIn(row[origin], ('Live', 'Recovered'))
            self.assertEqual(row[method] == 'WAL diff', row[origin] == 'Recovered')
            for flag in ('Is HTML', 'Seen', 'Has Attachments', 'Answered', 'Forwarded', 'Draft'):
                self.assertIn(row[names.index(flag)], ('Yes', 'No', ''))

    def test_attachments(self):
        headers, rows, _ = freenetMailAttachments.__wrapped__(self.staged())
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assertIn(row[8], ('Live', 'Recovered', 'Cached file only'))

    def test_contacts(self):
        headers, rows, _ = freenetMailContacts.__wrapped__(self.staged())
        self.assert_row_shape(headers, rows)


if __name__ == '__main__':
    unittest.main()
