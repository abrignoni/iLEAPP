#!/usr/bin/env python3
"""Opt-in structural checks of KakaoTalk - NSE Received Messages against a local,
non-public extraction (see admin/docs/testing/local_corpus_tests.md). Only shapes and
timestamp sanity are asserted; no value from the image is recorded.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \\
        python -m pytest admin/test/scripts/test_kakaotalk_notification_received_local_corpus.py -v
"""

import unittest

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase, \
    _Context
from scripts.artifacts.kakaoTalk import kakaoTalkNotificationReceived

SUFFIX = 'Library/NSEShared/NSEShared.sqlite'


class _StagedContext(_Context):
    def __init__(self, paths):
        super().__init__(paths[0])
        self.paths = [str(path) for path in paths]

    def get_files_found(self):
        return self.paths


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class KakaoTalkNotificationReceivedLocalTest(LocalCorpusTestCase):
    def test_structure(self):
        store = self.fetch(SUFFIX)
        if not store:
            self.skipTest(f'{SUFFIX} not present in the local image')
        staged = [store] + [path for path in (self.fetch(SUFFIX + '-wal'), self.fetch(SUFFIX + '-shm')) if path]
        headers, rows, source = kakaoTalkNotificationReceived.__wrapped__(_StagedContext(staged))
        self.assert_row_shape(headers, rows)
        if rows:
            self.assertEqual(source, str(store))
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_matches(row[2], r'^\d+$', 'chat id')
            self.assert_matches(row[3], r'^\d+$', 'log id')
            self.assertIn(row[6], ('Live', 'Recovered'))
            self.assertEqual(bool(row[7]), row[6] == 'Recovered', 'recovery method only on recovered rows')


if __name__ == '__main__':
    unittest.main()
