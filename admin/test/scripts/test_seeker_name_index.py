"""The seekers' name index must give the matches a check of every name gives, in order."""
# These tests exercise the private index and matcher boundary.
# pylint: disable=protected-access
import os
from pathlib import Path
import random
import sys
import tarfile
import tempfile
import unittest
from unittest import mock
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import scripts.search_files as sf  # pylint: disable=wrong-import-position


def every_name(entries, pattern):
    """The positions a loop over every name matches, the way search() matched before."""
    return [position for position, entry in enumerate(entries)
            if entry is not None and pattern.matches(*entry)]


class NameIndexTests(unittest.TestCase):
    """_NameIndex against a check of every name, on generated names and patterns."""

    def check(self, entries, patterns):
        index = sf._NameIndex(entries)
        for text in patterns:
            pattern = sf._PathPattern(text)
            with self.subTest(pattern=text):
                self.assertEqual(list(index.positions(pattern)), every_name(entries, pattern))

    def generated(self, seed, chars, count=400):
        rng = random.Random(seed)
        names = ['root/' + ''.join(rng.choices(chars, k=rng.randrange(1, 30)))
                 for _ in range(count)]
        patterns = []
        for picked in rng.sample(names, 120):
            patterns.append(''.join('*' if rng.random() < .2 else
                                    '?' if rng.random() < .1 else c for c in str(picked)))
        patterns += ['*', '*a*', '*/B*', '*[ab]*', '*É*', '*é🙂*', '*\n*', '*missing*']
        return rng, names, patterns

    def test_exact_names(self):
        _, names, patterns = self.generated(20261215, 'abAB/._é🙂É[]')
        self.check([(name, False) for name in names], patterns)

    def test_mixed_exact_and_folded_names_keep_their_order(self):
        rng, names, patterns = self.generated(20261216, 'abAB/._é🙂ÉΣς[]')
        self.check([(name, rng.random() < .5) for name in names], patterns)

    def test_names_holding_the_separator_fall_back_to_the_per_name_scan(self):
        rng, names, patterns = self.generated(20261217, 'abAB/.\n')
        entries = [(name, rng.random() < .3) for name in names]
        self.assertTrue(any('\n' in name for name in names))
        self.check(entries, patterns)

    def test_skipped_names_never_match(self):
        rng, names, patterns = self.generated(20261218, 'abAB/._')
        self.check([None if rng.random() < .2 else (name, False) for name in names], patterns)

    def test_a_literal_never_matches_across_two_names(self):
        entries = [('root/ab', False), ('root/cd', False)]
        index = sf._NameIndex(entries)
        self.assertEqual(list(index.positions(sf._PathPattern('*b\nroot/c*'))), [])
        self.assertEqual(list(index.positions(sf._PathPattern('*b*'))), [0])


class SeekerOrderTests(unittest.TestCase):
    """search() on each seeker returns the names a check of every name finds, in order."""
    NAMES = ['z/History.db', 'a/History.db', 'q/History.db-wal', 'other/NO.db',
             'brackets/[abc].db', 'unicode/é🙂.db', 'Case/MIXED.db', 'deep/x/y/History.db']
    PATTERNS = ['*', '*/History.db*', '*/History.db', '*[[]abc].db', '*/MIXED.db',
                '*/mixed.db', '*é?.db', '*/x/*/History.db', '*/missing.db']

    def setUp(self):
        self.tmp = self.enterContext(
            tempfile.TemporaryDirectory(prefix='leapp_name_index_'))  # pylint: disable=consider-using-with

    def assert_order(self, seeker, names_in_seeker_order, source_of):
        for text in self.PATTERNS:
            with self.subTest(seeker=type(seeker).__name__, pattern=text):
                pattern = sf._PathPattern(text)
                expected = [name for name in names_in_seeker_order
                            if pattern.matches(*seeker._member_target(name))]
                found = seeker.search(text, force=True)
                self.assertEqual([source_of(path) for path in found], expected)

    def test_zip(self):
        archive = Path(self.tmp) / 'input.zip'
        with zipfile.ZipFile(archive, 'w') as output:
            for name in ['__MACOSX/History.db'] + self.NAMES:
                output.writestr(name, name.encode())
        seeker = sf.FileSeekerZip(str(archive), str(Path(self.tmp) / 'data'))
        self.addCleanup(seeker.cleanup)
        self.assert_order(seeker, self.NAMES,
                          lambda path: seeker.file_infos[path].source_path)

    def test_tar(self):
        archive = Path(self.tmp) / 'input.tar'
        with tarfile.open(archive, 'w') as output:
            for name in self.NAMES:
                source = Path(self.tmp) / 'one'
                source.write_bytes(name.encode())
                output.add(source, arcname=name)
        seeker = sf.FileSeekerTar(str(archive), str(Path(self.tmp) / 'data'))
        self.addCleanup(seeker.cleanup)
        self.assert_order(seeker, self.NAMES,
                          lambda path: Path(path).read_bytes().decode())

    def test_folder(self):
        root = Path(self.tmp) / 'input'
        for name in self.NAMES:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
        data = Path(self.tmp) / 'data'
        seeker = sf.FileSeekerDir(str(root), str(data))
        self.addCleanup(seeker.cleanup)
        listed = list(seeker._all_files)
        entries = list(seeker._match_entries())
        for text in self.PATTERNS:
            with self.subTest(pattern=text):
                pattern = sf._PathPattern(text)
                expected = [os.path.relpath(item, root).replace('\\', '/')
                            for item, entry in zip(listed, entries) if pattern.matches(*entry)]
                found = seeker.search(text, force=True)
                self.assertEqual([os.path.relpath(path, data).replace('\\', '/') for path in found],
                                 expected)


class FirstHitTests(unittest.TestCase):
    """A first-hit search stops at its first usable name, even with no literal to filter on."""

    def test_bracket_pattern_first_hit_calls_the_matcher_once(self):
        tmp = self.enterContext(
            tempfile.TemporaryDirectory(prefix='leapp_first_hit_'))  # pylint: disable=consider-using-with
        archive = Path(tmp) / 'input.zip'
        with zipfile.ZipFile(archive, 'w') as output:
            output.writestr('photos/[a].jpg', b'first')
            for number in range(500):
                output.writestr(f'other/{number}.txt', b'x')
        seeker = sf.FileSeekerZip(str(archive), str(Path(tmp) / 'data'))
        self.addCleanup(seeker.cleanup)
        original = sf._compile_pattern
        calls = []

        def compile_counted(text):
            match = original(text)

            def counted(name):
                calls.append(name)
                return match(name)
            return counted

        with mock.patch.object(sf, '_compile_pattern', side_effect=compile_counted):
            found = seeker.search('*/[[]a].jpg', return_on_first_hit=True)
        self.assertEqual(Path(found).read_bytes(), b'first')
        self.assertEqual(len(calls), 1)

    def test_mixed_groups_first_hit_matches_only_the_first_name(self):
        class Counting:  # a pattern with no literal that matches only the first name
            required = ''
            folded_required = ''
            calls = 0

            def matches(self, target, _folds):
                Counting.calls += 1
                return target == 'root/first'

        for first_folds in (False, True):
            Counting.calls = 0
            entries = [('root/first', first_folds)]
            entries += [(f'root/{number}', number % 2 == 0) for number in range(500)]
            index = sf._NameIndex(entries)
            self.assertEqual(next(iter(index.positions(Counting()))), 0)
            self.assertEqual(Counting.calls, 1)


if __name__ == '__main__':
    unittest.main()
