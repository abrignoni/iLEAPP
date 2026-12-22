"""The files an artifact finds with its own search are recorded like those its paths find.

An artifact can call seeker.search() while it runs, for the photos of a chat for example.
Those files have to be in ProcessedFilesLog, in LAVA's file list and, when files are hashed,
in the list of hashes, with the digest of what was staged and not of what the artifact left.
"""
import hashlib
import io
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import ileapp  # pylint: disable=wrong-import-position
import scripts.report as report  # pylint: disable=wrong-import-position
import scripts.search_files as search_files  # pylint: disable=wrong-import-position


class TestArtifactOwnSearchRecorded(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='leapp_own_search_')
        self.addCleanup(shutil.rmtree, self.tmp, True)
        for name in ('app/chat.db', 'media/one.jpg', 'media/two.jpg'):
            path = os.path.join(self.tmp, 'src', name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as handle:
                handle.write(name.encode())
        self.patterns, self.files, self.links = [], [], []
        for name, value in (
                ('lava_insert_sqlite_artifact_search_pattern', lambda *row: self.patterns.append(row)),
                ('lava_insert_sqlite_file_path', lambda *row: self.files.append(row)),
                ('lava_insert_sqlite_artifact_link_pattern_to_file', lambda *row: self.links.append(row))):
            patcher = mock.patch.object(ileapp, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(search_files, 'logfunc', lambda *_a, **_k: None)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.seeker = search_files.FileSeekerDir(os.path.join(self.tmp, 'src'), os.path.join(self.tmp, 'out'))
        self.log, self.hashes = io.StringIO(), io.StringIO()
        self.files_log = ileapp.FilesFoundLog(self.seeker, self.log, self.hashes, True)
        self.files_log.follow_artifact_searches()
        self.chat = SimpleNamespace(name='Chat', module_name='chat')
        self.other = SimpleNamespace(name='Other', module_name='other')

    def _digests(self):
        return {row[1].replace(os.sep, '/').rsplit('/', 1)[-1]: row[2] for row in self.files}

    def _by_paths(self, plugin, pattern):
        found = self.files_log.search(pattern)
        self.files_log.add(plugin, pattern, found)
        return found

    def test_found_files_are_recorded_with_the_digest_of_what_was_staged(self):
        self._by_paths(self.chat, '*/app/chat.db')
        self.files_log.artifact_starts(self.chat)
        found = self.seeker.search('*/media/*.jpg')
        self.assertEqual(len(found), 2)
        for path in found:
            with open(path, 'ab') as handle:
                handle.write(b' changed by the artifact')
        self.assertEqual(self._digests(), {
            name.rsplit('/', 1)[-1]: hashlib.sha256(name.encode()).hexdigest()
            for name in ('app/chat.db', 'media/one.jpg', 'media/two.jpg')})
        self.assertEqual(self.patterns[1], (2, 'chat', 'Chat', '*/media/*.jpg'))
        self.assertEqual([link[0] for link in self.links], [1, 2, 2])
        self.assertEqual(len(self.hashes.getvalue().splitlines()), 3)
        self.assertEqual(self.files_log.hash_counts, {True: 3})
        self.assertIn("2 files found by the artifact's own search for <i>*/media/*.jpg</i>",
                      self.log.getvalue())

    def test_the_summary_of_a_large_log_keeps_the_search(self):
        self._by_paths(self.chat, '*/app/chat.db')
        self.files_log.artifact_starts(self.chat)
        self.seeker.search('*/media/*.jpg')
        path = os.path.join(self.tmp, 'ProcessedFilesLog.html')
        with open(path, 'w', encoding='utf8') as handle:
            handle.write(f'<b>For Chat artifact</b>{self.log.getvalue()}')
        with mock.patch.object(report, 'INDEX_TAB_EMBED_LIMIT', 1):
            summary = report.processed_files_tab_content(path)
        self.assertIn('1 file for regex <i>*/app/chat.db</i> located at:', summary)
        self.assertIn("2 files found by the artifact's own search for <i>*/media/*.jpg</i> located at:",
                      summary)
        self.assertIn('one.jpg', summary)

    def test_a_single_path_is_recorded(self):
        self.files_log.artifact_starts(self.chat)
        self.assertIsInstance(self.seeker.search('*/media/one.jpg', return_on_first_hit=True), str)
        self.assertEqual(list(self._digests()), ['one.jpg'])

    def test_the_same_search_again_adds_nothing(self):
        self.files_log.artifact_starts(self.chat)
        first = self.seeker.search('*/media/*.jpg')
        self.assertEqual(self.seeker.search('*/media/*.jpg'), first)
        self.assertEqual((len(self.patterns), len(self.files), len(self.links)), (1, 2, 2))

    def test_another_artifact_is_linked_to_a_file_listed_once(self):
        self.files_log.artifact_starts(self.chat)
        self.seeker.search('*/media/one.jpg')
        self._by_paths(self.other, '*/media/one.jpg')
        self.assertEqual(len(self.files), 1)
        self.assertEqual([link[0] for link in self.links], [1, 2])

    def test_a_search_that_finds_nothing_is_not_recorded(self):
        self.files_log.artifact_starts(self.chat)
        self.assertEqual(self.seeker.search('*/none/*'), [])
        self.assertEqual((self.patterns, self.log.getvalue()), ([], ''))

    def test_a_pattern_is_escaped_in_the_log(self):
        self.files_log.add(self.chat, '*/<b>.db', [])
        self.assertEqual(self.log.getvalue(),
                         '<ul><li>No file found for regex <i>*/&lt;b&gt;.db</i></li></ul>')

    def test_nothing_is_recorded_once_the_artifacts_are_done(self):
        self.files_log.artifact_starts(self.chat)
        self.files_log.artifacts_done()
        self.assertEqual(len(self.seeker.search('*/media/*.jpg')), 2)
        self.assertEqual(self.files, [])


if __name__ == '__main__':
    unittest.main()
