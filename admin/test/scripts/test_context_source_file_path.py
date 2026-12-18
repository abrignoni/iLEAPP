"""Tests for Context.get_source_file_path."""
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.context import Context  # pylint: disable=wrong-import-position


class GetSourceFilePathTests(unittest.TestCase):

    def setUp(self):
        Context.clear()

    def tearDown(self):
        Context.clear()

    def test_leading_slash_partial_matches_among_duplicate_basenames(self):
        cand_a = 'private/var/mobile/Library/A/file.db'
        cand_b = 'private/var/mobile/Library/B/file.db'
        Context.set_files_found([cand_a, cand_b])

        self.assertEqual(
            Context.get_source_file_path('/private/var/mobile/Library/B/file.db'),
            cand_b,
        )

    def test_leading_slash_and_backslash_match_windows_rooted_candidates(self):
        win_a = r'D:\extract\private\var\mobile\Library\A\file.db'
        win_b = r'D:\extract\private\var\mobile\Library\B\file.db'
        Context.set_files_found([win_a, win_b])

        self.assertEqual(
            Context.get_source_file_path('/private/var/mobile/Library/B/file.db'),
            win_b,
        )
        self.assertEqual(
            Context.get_source_file_path(r'\private\var\mobile\Library\B\file.db'),
            win_b,
        )

    def test_leading_slash_matches_posix_rooted_candidates(self):
        posix_a = '/data/private/var/mobile/Library/A/file.db'
        posix_b = '/data/private/var/mobile/Library/B/file.db'
        Context.set_files_found([posix_a, posix_b])

        self.assertEqual(
            Context.get_source_file_path('/private/var/mobile/Library/B/file.db'),
            posix_b,
        )

    def test_leading_slash_candidate_and_partial_with_glob_metacharacters(self):
        cand_a = '/data/private/var/mobile/Library/A/IMG_0347[1].jpg'
        cand_b = '/data/private/var/mobile/Library/B/IMG_0347[1].jpg'
        Context.set_files_found([cand_a, cand_b])

        self.assertEqual(
            Context.get_source_file_path('private/var/mobile/Library/B/IMG_0347[1].jpg'),
            cand_b,
        )
        self.assertEqual(
            Context.get_source_file_path('/private/var/mobile/Library/B/IMG_0347[1].jpg'),
            cand_b,
        )

    def test_relative_partial_and_directory_boundary(self):
        cand_a = 'private/var/mobile/Library/A/file.db'
        cand_b = 'private/var/mobile/Library/B/file.db'
        Context.set_files_found([cand_a, cand_b])

        self.assertEqual(Context.get_source_file_path('Library/B/file.db'), cand_b)
        self.assertIsNone(Context.get_source_file_path('notB/file.db'))

    def test_non_matching_absolute_partial_and_bare_slashes_return_none(self):
        cand_a = 'private/var/mobile/Library/A/file.db'
        cand_b = 'private/var/mobile/Library/B/file.db'
        Context.set_files_found([cand_a, cand_b])

        self.assertIsNone(
            Context.get_source_file_path('/private/var/mobile/Library/C/file.db')
        )
        self.assertIsNone(Context.get_source_file_path('/'))
        self.assertIsNone(Context.get_source_file_path('///'))

    def test_single_candidate_shortcut_is_preserved(self):
        only = 'private/var/mobile/Library/Only/only.db'
        Context.set_files_found([only])

        self.assertEqual(Context.get_source_file_path('/some/other/dir/only.db'), only)


if __name__ == '__main__':
    unittest.main()
