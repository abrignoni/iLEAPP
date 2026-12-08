"""The raw seeker's pattern prefilter changes how fast members are matched, never which.

FileSeekerRaw._matching_members sets aside a member whose lowercased name lacks the
pattern's longest literal piece before running the pattern. These tests compare it
with the matching it replaced, kept below as the reference, on names that exercise
what the filter has to respect: case-folding and case-sensitive volumes, a member
staged under another name than its path in the evidence, wildcards, bracket classes,
and a non-ASCII literal whose lowercase depends on the letters around it.
"""
import pathlib
import sys
import unittest
from unittest import mock
from fnmatch import _compile_pattern

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import raw_image, search_files  # pylint: disable=wrong-import-position
from scripts.search_files import match_form  # pylint: disable=wrong-import-position


def reference_matching(seeker, filepattern):
    """FileSeekerRaw._matching_members as it was before the prefilter."""
    pat = _compile_pattern(match_form(filepattern))
    folded = _compile_pattern(match_form(filepattern).lower())
    root = "root/"
    members = seeker.name_list
    for member in members:
        target = root + match_form(seeker._member_source.get(member, member))  # pylint: disable=protected-access
        if seeker._folding_prefixes and match_form(member).startswith(seeker._folding_prefixes):  # pylint: disable=protected-access
            if folded(target.lower()) is None:
                continue
        elif pat(target) is None:
            continue
        yield member


def make_seeker(names, folding=(), sources=None):
    seeker = object.__new__(raw_image.FileSeekerRaw)
    seeker.name_list = list(names)
    seeker.stream_list = []
    seeker.index_list = []
    seeker.free_list = []
    seeker.deleted_list = []
    seeker._member_source = dict(sources or {})  # pylint: disable=protected-access
    seeker._folding_prefixes = tuple(folding)  # pylint: disable=protected-access
    seeker._folded_targets = {}  # pylint: disable=protected-access
    return seeker


NAMES = [
    'ntfs/Users/John/AppData/Local/Google/Chrome/User Data/Default/History',
    'ntfs/Users/John/AppData/Local/Google/Chrome/User Data/Default/history',
    'ntfs/Windows/Prefetch/CCLEANER64.EXE-D13225AB.pf',
    'ntfs/Users/John/Documents/Report.DOCX',
    'ext4/data/data/com.android.chrome/app_chrome/Default/History',
    'ext4/data/data/com.android.chrome/app_chrome/Default/HISTORY',
    'ext4/media/ABΣ',
    'ext4/media/abσ',
    'ext4/media/ABΣX',
    'ntfs/Users/John/Desktop/ΣΑΣ.txt',
    'ntfs/renamed~case-1/Report.docx',
    'ntfs/folder/',
]
FOLDING = ('ntfs/',)
SOURCES = {'ntfs/renamed~case-1/Report.docx': 'ntfs/Users/John/Downloads/Report.docx'}
PATTERNS = [
    '*/User Data/Default/History',
    '*/user data/default/history',
    '*/app_chrome/Default/History',
    '*/Prefetch/*.pf',
    '*/Prefetch/ccleaner*',
    '*Report.docx',
    '*/Downloads/Report.docx',
    '*/media/*Σ*',
    '*/media/ab?',
    '*/media/ABΣ*',
    '*/Desktop/ΣΑΣ.txt',
    '*/Desktop/σας.txt',
    '*/[Pp]refetch/*',
    '*/folder/',
    '**',
    '*nothing-matches-this*',
]


class PrefilterMatchesLikeTheReference(unittest.TestCase):

    def test_every_pattern_matches_the_same_members(self):
        for pattern in PATTERNS:
            with self.subTest(pattern=pattern):
                seeker = make_seeker(NAMES, FOLDING, SOURCES)
                expected = list(reference_matching(make_seeker(NAMES, FOLDING, SOURCES), pattern))
                self.assertEqual(list(seeker._matching_members(pattern)), expected)  # pylint: disable=protected-access

    def test_case_sensitive_volume_keeps_a_context_dependent_lowercase_match(self):
        # 'Σ' lowercases to 'σ' alone but to 'ς' at the end of a word, so a
        # non-ASCII piece cannot be used as the filter on a case-sensitive volume.
        # Before the wildcard the pattern's 'ABΣ' lowercases to 'abς'; inside the
        # name 'ABΣX' it lowercases to 'abσ', so the lowercased piece is not found.
        # match_form keeps case on every host, so this holds on Windows too.
        seeker = make_seeker(['ext4/media/ABΣX'])
        self.assertEqual(list(seeker._matching_members('*/media/ABΣ*')),  # pylint: disable=protected-access
                         ['ext4/media/ABΣX'])

    def test_a_renamed_member_is_matched_by_its_path_in_the_evidence(self):
        seeker = make_seeker(NAMES, FOLDING, SOURCES)
        self.assertEqual(list(seeker._matching_members('*/Downloads/Report.docx')),  # pylint: disable=protected-access
                         ['ntfs/renamed~case-1/Report.docx'])

    def test_a_logical_root_with_a_backslash_folds_on_windows(self):
        # An L01 folder label such as C:\ keeps its backslash in the member name;
        # on Windows the root is found in match form, so the member is compared so.
        names = ['C:\\/$MFT', 'C:\\/Windows/prefetch/CMD.EXE-0BD30981.pf']
        match_form.cache_clear()
        self.addCleanup(match_form.cache_clear)
        with mock.patch.object(search_files.os, 'sep', '\\'):
            roots = search_files.windows_volume_roots(names)
            seeker = make_seeker(names, roots)
            self.assertEqual(list(seeker._matching_members('*/Windows/Prefetch/*.pf')),  # pylint: disable=protected-access
                             [names[1]])

    def test_lowered_names_are_built_once_and_reused(self):
        seeker = make_seeker(NAMES, FOLDING, SOURCES)
        list(seeker._matching_members('*/Prefetch/*.pf'))  # pylint: disable=protected-access
        cached = dict(seeker._folded_targets)  # pylint: disable=protected-access
        self.assertEqual(len(cached), len(NAMES))
        list(seeker._matching_members('*Report.docx'))  # pylint: disable=protected-access
        self.assertEqual(seeker._folded_targets, cached)  # pylint: disable=protected-access
        for member, lowered in cached.items():
            # the same string objects, not rebuilt copies with the same text
            self.assertIs(seeker._folded_targets[member], lowered)  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
