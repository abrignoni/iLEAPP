"""Files of the evidence that a run could not read or write, and folders that it could not list,
are counted, each once, and the examiner is told: on the Results screen, at the end of the command line and in the report.

Until then only a line in the log said so, and the Results screen read "Nothing needs your
attention." (https://github.com/abrignoni/iLEAPP/issues/3623).
"""
import contextlib
import gzip
import hashlib
import io
import os
import pathlib
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from leapp_functions import leapp  # pylint: disable=wrong-import-position
from leapp_functions.app.gui.results import notices  # pylint: disable=wrong-import-position
from leapp_functions.app.platform import full_path  # pylint: disable=wrong-import-position
from scripts import raw_image, search_files  # pylint: disable=wrong-import-position

FOLDER = 'Evidence folders that could not be listed: 1.'
LINE = 'Evidence files that could not be read or written: 1.'
FULL = OSError(28, 'No space left on device')
ARTIFACT = '''
__artifacts_v2__ = {
    'lost_files_test': {
        'name': 'Lost Files Test', 'description': '', 'author': '', 'creation_date': '2026-12-28',
        'last_update_date': '2026-12-28', 'requirements': 'none', 'category': 'Lost Files Test',
        'notes': '', 'paths': ('*/notes/*.txt', '*/notes/*'), 'output_types': 'standard'}}
from scripts.ilapfuncs import artifact_processor

@artifact_processor
def lost_files_test(context):
    return ('Files',), [(len(context.get_files_found()),)], ''
'''


class LostFilesTest(unittest.TestCase):
    """What each seeker counts, and where the count is told."""

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        self.data = os.path.join(self.root, 'data')
        self.input = os.path.join(self.root, 'in')
        os.makedirs(os.path.join(self.input, 'notes'))
        for name in ('one.txt', 'two.txt'):
            pathlib.Path(self.input, 'notes', name).write_text(name, encoding='utf-8')

    def quiet(self, function, *args, **kwargs):
        """Call it, and return what it returned and what it logged."""
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            result = function(*args, **kwargs)
        return result, log.getvalue()

    def make_zip(self, damage=False):
        """A zip of the two files, the bytes of the first changed when damage is asked for."""
        path = os.path.join(self.root, 'in.zip')
        with zipfile.ZipFile(path, 'w') as archive:
            for name in ('one.txt', 'two.txt'):
                archive.writestr(f'notes/{name}', f'the text of {name}')
        if damage:
            whole = pathlib.Path(path).read_bytes()
            pathlib.Path(path).write_bytes(whole.replace(b'the text of one', b'THE text of one', 1))
        return path

    def check(self, seeker, writer):
        """One file cannot be written: it counts once for two patterns, and still when it was written later."""
        self.addCleanup(seeker.cleanup)
        with mock.patch.object(search_files, writer, side_effect=FULL):
            self.quiet(seeker.search, '*/one.txt')
            _found, log = self.quiet(seeker.search, '*/one.t*')
        self.assertIn('No space left on device', log)
        self.assertEqual(seeker.lost_files, 1)
        self.quiet(seeker.search, '*/notes/*')
        self.assertEqual(seeker.lost_files, 1)

    def test_a_folder(self):
        self.check(self.quiet(search_files.FileSeekerDir, self.input, self.data)[0], 'copy2')

    def test_a_zip(self):
        seeker = self.quiet(search_files.FileSeekerZip, self.make_zip(), self.data)[0]
        with mock.patch.object(seeker, '_extract_member', side_effect=FULL):
            self.quiet(seeker.search, '*/one.txt')
        self.assertEqual(seeker.lost_files, 1)
        self.quiet(seeker.search, '*/notes/*')
        self.assertEqual(seeker.lost_files, 1)
        seeker.cleanup()

    def test_a_tar(self):
        path = os.path.join(self.root, 'in.tar')
        with tarfile.open(path, 'w') as archive:
            archive.add(os.path.join(self.input, 'notes'), 'notes')
        self.check(self.quiet(search_files.FileSeekerTar, path, self.data)[0], 'copyfileobj')

    def test_a_tar_member_whose_time_cannot_be_set(self):
        path = os.path.join(self.root, 'in.tar')
        with tarfile.open(path, 'w') as archive:
            archive.add(os.path.join(self.input, 'notes'), 'notes')
            pathlib.Path(self.input, 'notes', 'one.txt').write_text('another version', encoding='utf8')
            archive.add(os.path.join(self.input, 'notes'), 'notes')
        seeker = self.quiet(search_files.FileSeekerTar, path, self.data)[0]
        self.addCleanup(seeker.cleanup)
        with mock.patch.object(search_files.os, 'utime', side_effect=OSError(22, 'Invalid argument')):
            found, log = self.quiet(seeker.search, '*/one.txt')
        self.assertTrue(os.path.isfile(found[0]))
        self.assertIn('Invalid argument', log)
        self.assertIn('stored more than once', log)
        self.assertEqual(seeker.lost_files, 0)

    def test_a_zip_member_whose_time_cannot_be_set(self):
        seeker = self.quiet(search_files.FileSeekerZip, self.make_zip(), self.data)[0]
        self.addCleanup(seeker.cleanup)
        with mock.patch.object(search_files.os, 'utime', side_effect=OSError(22, 'Invalid argument')):
            found, log = self.quiet(seeker.search, '*/one.txt')
        self.assertTrue(os.path.isfile(found[0]))
        self.assertIn('Invalid argument', log)
        self.assertEqual(seeker.lost_files, 0)

    def test_a_single_file(self):
        path = os.path.join(self.input, 'notes', 'one.txt')
        seeker = self.quiet(search_files.FileSeekerFile, path, self.data)[0]
        with mock.patch.object(search_files, 'copy2', side_effect=FULL):
            self.quiet(seeker.search, '*.txt')
        self.assertEqual(seeker.lost_files, 1)

    def test_a_raw_image(self):
        image = os.path.join(self.root, 'ntfs.img')
        packed = REPO_ROOT / 'admin' / 'test' / 'data' / 'raw_images' / 'ntfs-fixture.img.gz'
        with gzip.open(packed) as source, open(image, 'wb') as out:
            shutil.copyfileobj(source, out)
        seeker = self.quiet(raw_image.FileSeekerRaw, image, self.data)[0]
        self.addCleanup(seeker.cleanup)
        self.quiet(seeker.search, '*')
        self.assertEqual(seeker.lost_files, 0)
        for result in ({'side_effect': FULL}, {'return_value': None}):
            with mock.patch.object(seeker, '_stage', **result):
                self.quiet(seeker.search, '*', force=True)
            files = [name for name in seeker.name_list if not name.endswith('/')]
            self.assertGreaterEqual(seeker.lost_files, len(files))

    def test_a_damaged_member_of_a_zip(self):
        seeker = self.quiet(search_files.FileSeekerZip, self.make_zip(damage=True), self.data)[0]
        self.addCleanup(seeker.cleanup)
        self.quiet(seeker.search, '*/notes/*')
        self.assertEqual(seeker.lost_files, 1)

    def test_a_file_of_a_folder_that_cannot_be_reached(self):
        seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        os.remove(os.path.join(self.input, 'notes', 'one.txt'))
        _found, log = self.quiet(seeker.search, '*/notes/*')
        self.assertEqual(seeker.lost_files, 1)
        self.assertIn('Could not copy', log)
        self.assertNotIn('symlink', log)

    def cut(self, name, error=FULL):
        """A copy2 that breaks off half way through the file of that name."""
        whole = search_files.copy2

        def copy(source, target):
            if os.path.basename(source) != name:
                return whole(source, target)
            pathlib.Path(target).write_bytes(pathlib.Path(source).read_bytes()[:3])
            raise error
        return mock.patch.object(search_files, 'copy2', copy)

    def staged(self):
        """The names of the files in the data folder."""
        return sorted(name for _folder, _folders, names in os.walk(self.data) for name in names)

    def test_a_lost_file_is_not_handed_over(self):
        pathlib.Path(self.input, 'notes', 'three.txt').write_text('three.txt', encoding='utf-8')
        first = self.quiet(self.quiet(search_files.FileSeekerDir, self.input, self.data)[0].search,
                           '*/notes/*.txt', return_on_first_hit=True)[0]
        shutil.rmtree(self.data)
        seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        with self.cut(os.path.basename(first)):
            found = self.quiet(seeker.search, '*/notes/*.txt')[0]
            self.assertEqual(len(found), 2)
            self.assertEqual(sorted(map(os.path.basename, found)), self.staged())
            again = self.quiet(seeker.search, '*/notes/*.tx*', return_on_first_hit=True)[0]
        self.assertIn(again, found)
        self.assertEqual(seeker.lost_files, 1)
        self.assertEqual(len(self.quiet(seeker.search, '*/notes/*.t*')[0]), 3)

    def test_a_copy_without_its_times_is_there(self):
        seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        with mock.patch('shutil.copystat', side_effect=PermissionError(1, 'Operation not permitted')):
            found, log = self.quiet(seeker.search, '*/one.txt')
        self.assertEqual(pathlib.Path(found[0]).read_text(encoding='utf-8'), 'one.txt')
        self.assertIn('Could not set the times', log)
        self.assertEqual(seeker.lost_files, 0)

    def test_a_good_copy_outlives_a_later_one_that_breaks_off(self):
        pathlib.Path(self.input, 'notes', 'one.txt~new').write_text('a file of its own', encoding='utf-8')
        archive = self.make_zip()
        for kind, source, where, writer in (
                (search_files.FileSeekerDir, self.input, search_files, 'copy2'),
                (search_files.FileSeekerZip, archive, search_files, 'open')):
            shutil.rmtree(self.data, True)
            seeker = self.quiet(kind, source, self.data)[0]
            self.addCleanup(seeker.cleanup)
            found = self.quiet(seeker.search, '*/notes/*')[0]
            before = {name: pathlib.Path(name).read_bytes() for name in found if os.path.isfile(name)}

            def part(*names, **_options):
                target = names[0] if names[-1] == 'wb' else names[-1]
                pathlib.Path(target).write_bytes(b'cut')
                raise FULL
            with mock.patch.object(where, writer, part, create=True):
                self.assertEqual(self.quiet(seeker.search, '*/notes/*', force=True)[0], found)
            self.assertGreater(seeker.lost_files, 0)
            for name, content in before.items():
                self.assertEqual(pathlib.Path(name).read_bytes(), content)
            self.quiet(seeker.search, '*/notes/*', force=True)
            self.assertEqual(self.staged(), sorted(map(os.path.basename, before)))

    def test_an_archive_leaves_no_part_of_a_file(self):
        def part(source, target, *_length):
            target.write(source.read(3))
            raise FULL
        path = os.path.join(self.root, 'in.tar')
        with tarfile.open(path, 'w') as archive:
            archive.add(os.path.join(self.input, 'notes'), 'notes')
        for kind, source, where in ((search_files.FileSeekerTar, path, search_files),
                                    (search_files.FileSeekerZip, self.make_zip(), shutil)):
            seeker = self.quiet(kind, source, self.data)[0]
            self.addCleanup(seeker.cleanup)
            with mock.patch.object(where, 'copyfileobj', part):
                self.assertEqual(self.quiet(seeker.search, '*/*.txt')[0], [])
            self.assertEqual((self.staged(), seeker.lost_files), ([], 2))

    def test_a_file_of_a_backup(self):
        rows = ((0o100644, 'Library/one.txt'), (0o040755, 'Library/folder'), (0o100644, 'Library/two.txt'))
        record = b'mbdb\x05\x00'
        for mode, path in rows:
            for text in ('HomeDomain', path):
                record += struct.pack('>H', len(text)) + text.encode()
            record += b'\xff\xff' * 3 + struct.pack('>H', mode) + bytes(4 * 7 + 8 + 1 + 1)
            if mode & 0o100000:
                name = hashlib.sha1(f'HomeDomain-{path}'.encode()).hexdigest()
                pathlib.Path(self.input, name).write_text(path, encoding='utf-8')
        pathlib.Path(self.input, 'Manifest.mbdb').write_bytes(record)
        seeker = self.quiet(search_files.FileSeekerItunes, self.input, self.data, 'mbdb', None)[0]
        os.remove(os.path.join(self.input, hashlib.sha1(b'HomeDomain-Library/one.txt').hexdigest()))
        found = self.quiet(seeker.search, '*/Library/*')[0]
        self.assertEqual(sorted(map(os.path.basename, found)), ['folder', 'two.txt'])
        self.assertEqual(seeker.lost_files, 1)

    def test_a_folder_that_cannot_be_listed(self):
        scandir = os.scandir

        def closed(path):
            if os.path.basename(path) == 'notes':
                raise PermissionError(13, 'Permission denied')
            return scandir(path)
        with mock.patch.object(search_files.os, 'scandir', closed):
            seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        self.assertEqual(seeker.losses, [FOLDER])

    def test_a_folder_of_a_raw_image_that_cannot_be_listed(self):
        image = os.path.join(self.root, 'apfs.img')
        packed = REPO_ROOT / 'admin' / 'test' / 'data' / 'raw_images' / 'apfs-fixture.img.gz'
        with gzip.open(packed) as source, open(image, 'wb') as out:
            shutil.copyfileobj(source, out)
        listdir = raw_image.qnxprobe.ApfsWalker.listdir

        def damaged(walker, node):
            if node != walker.root:
                raise ValueError('damaged')
            return listdir(walker, node)
        with mock.patch.object(raw_image.qnxprobe.ApfsWalker, 'listdir', damaged):
            seeker, log = self.quiet(raw_image.FileSeekerRaw, image, self.data)
        self.addCleanup(seeker.cleanup)
        folders = log.count('Could not list ')
        self.assertGreater(folders, 0)
        self.assertEqual(seeker.losses, [f'Evidence folders that could not be listed: {folders:,}.'])

    def test_an_entry_of_a_raw_image_that_cannot_be_read(self):
        image = os.path.join(self.root, 'apfs.img')
        packed = REPO_ROOT / 'admin' / 'test' / 'data' / 'raw_images' / 'apfs-fixture.img.gz'
        with gzip.open(packed) as source, open(image, 'wb') as out:
            shutil.copyfileobj(source, out)
        walker = raw_image.qnxprobe.ApfsWalker
        entry, line = walker.entry, 'Evidence files or folders whose entry could not be read: '

        def open_with(answer, *others):
            def damaged(self, node):
                got = entry(self, node)
                return answer() if got and got[0] & 0o170000 == 0o100000 else got
            with mock.patch.object(walker, 'entry', damaged), contextlib.ExitStack() as stack:
                for other in others:
                    stack.enter_context(other)
                seeker, log = self.quiet(raw_image.FileSeekerRaw, image, self.data)
            self.addCleanup(seeker.cleanup)
            return seeker, log

        whole = self.quiet(raw_image.FileSeekerRaw, image, self.data)[0]
        self.addCleanup(whole.cleanup)
        self.assertEqual(whole.losses, [])
        files = len([name for name in whole.name_list if not name.endswith('/')])
        self.assertGreater(files, 0)
        for answer in (lambda: None, mock.Mock(side_effect=ValueError('damaged'))):
            seeker, log = open_with(answer)
            self.assertEqual(seeker.losses, [f'{line}{files:,}.'])
            self.assertEqual(log.count('Could not read the entry for '), files)
        # A locked volume is reported when the image opens and is no damage.
        locked = mock.patch.object(walker, 'encryption', return_value='locked')
        self.assertEqual(open_with(lambda: None, locked)[0].losses, [])

    def test_a_folder_that_is_gone_is_not_a_lost_file(self):
        seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        shutil.rmtree(os.path.join(self.input, 'notes'))
        self.quiet(seeker.search, '*/notes*')
        self.assertEqual(seeker.lost_files, 2)

    @unittest.skipIf(sys.platform == 'win32', 'Windows takes a .. out before it follows a link')
    def test_a_full_path_names_the_same_file(self):
        os.makedirs(os.path.join(self.root, 'elsewhere', 'folder'))
        os.symlink(os.path.join(self.root, 'elsewhere', 'folder'), os.path.join(self.root, 'link'))
        pathlib.Path(self.root, 'elsewhere', 'here').touch()
        typed = os.path.join(self.root, 'link', '..', 'here')
        self.assertTrue(os.path.samefile(full_path(typed), typed))
        seeker = self.quiet(search_files.FileSeekerFile, typed, self.data)[0]
        self.assertTrue(os.path.samefile(seeker.single_file_abs_path, typed))
        self.assertEqual(full_path('./in/'), os.path.join(os.getcwd(), 'in'))
        self.assertEqual(full_path(''), '')
        self.assertEqual(full_path(pathlib.Path(typed)), typed)

    @unittest.skipIf(sys.platform == 'win32', 'a link needs a right that a Windows user may not have')
    def test_a_link_that_leads_nowhere_is_not_a_lost_file(self):
        notes = os.path.join(self.input, 'notes')
        os.symlink('nowhere', os.path.join(notes, 'link.txt'))
        os.symlink('circle.txt', os.path.join(notes, 'circle.txt'))
        seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        found, log = self.quiet(seeker.search, '*/notes/*')
        self.assertEqual(sorted(map(os.path.basename, found)), ['one.txt', 'two.txt'])
        self.assertEqual(self.staged(), ['one.txt', 'two.txt'])
        self.assertEqual(log.count(' leads to nothing. It was left out.'), 2)
        self.assertIn("points to 'nowhere'", log)
        self.assertEqual(seeker.lost_files, 0)
        self.assertEqual(len(self.quiet(seeker.peek, '*/notes/*')[0]), 2)

    @unittest.skipIf(sys.platform == 'win32', 'a pipe with a path of its own')
    def test_a_pipe_is_skipped(self):
        os.mkfifo(os.path.join(self.input, 'notes', 'pipe.txt'))
        seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        found, log = self.quiet(seeker.search, '*/notes/*')
        self.assertEqual(sorted(map(os.path.basename, found)), ['one.txt', 'two.txt'])
        self.assertIn('neither a file nor a directory', log)
        self.assertEqual(seeker.lost_files, 0)
        self.assertEqual(len(self.quiet(seeker.peek, '*/notes/*')[0]), 2)

    def test_a_file_that_goes_away_between_two_looks(self):
        seeker = self.quiet(search_files.FileSeekerDir, self.input, self.data)[0]
        gone, look = os.path.join(self.input, 'notes', 'one.txt'), os.stat

        def then_gone(path, *args, **kwargs):
            details = look(path, *args, **kwargs)
            if path == gone:
                os.remove(gone)
            return details
        with mock.patch.object(search_files.os, 'stat', then_gone):
            found, log = self.quiet(seeker.search, '*/notes/*')
        self.quiet(seeker.search, '*/one.txt')
        self.assertEqual(list(map(os.path.basename, found)), ['two.txt'])
        self.assertEqual(seeker.lost_files, 1)
        self.assertIn('Could not copy ' + gone, log)
        peeked = self.quiet(seeker.peek, '*/notes/*')[0]
        self.assertEqual(sorted((item.path, item.head is None) for item in peeked),
                         [('notes/one.txt', True), ('notes/two.txt', False)])

    @mock.patch('leapp_functions.app.gui.results.lava_only_count', return_value=0)
    def test_the_results_screen(self, count):
        summary = SimpleNamespace(errors=[], losses=[FOLDER, LINE], heic_not_converted=2,
                                  heic_in_part=1)
        worker = SimpleNamespace(shown=SimpleNamespace(outcome='done', summary=summary))
        self.assertEqual(notices(worker), [('attention', f'{loss} The log on the Run screen names them.')
                                           for loss in (FOLDER, LINE)]
                         + [('attention', 'HEIC photos shown only in part: 1. The missing parts are striped.'),
                            ('attention', 'HEIC photos that could not be converted: 2. '
                             'The report links the originals.')])
        summary.losses, summary.heic_not_converted = (), 0
        self.assertEqual(len(notices(worker)), 1)
        self.assertEqual(notices(worker)[0][0], 'attention')
        summary.heic_in_part = 0
        self.assertEqual(notices(worker), [('ok', 'Nothing needs your attention.')])
        count.return_value = 1
        self.assertEqual(notices(worker), [
            ('attention', "Artifacts that are only in LAVA, not in the HTML report: 1. See the "
             "'LAVA only artifacts' tab of the report for how to view them.")])

    def run_leapp(self, name, *source):
        """A run of the command line from self.root, and its log and its report's first page."""
        modules = os.path.join(self.root, 'modules')
        os.makedirs(modules, exist_ok=True)
        pathlib.Path(modules, 'lostFilesTest.py').write_text(ARTIFACT, encoding='utf-8')
        environment = {**os.environ, 'PYTHONPATH': str(REPO_ROOT)}
        run = subprocess.run(
            [sys.executable, str(REPO_ROOT / f'{leapp.name.lower()}.py'), *source, '-o', self.root,
             '--custom_output_folder', name, '--custom_artifacts_path', modules],
            cwd=self.root, env=environment, stdin=subprocess.DEVNULL, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=900, check=False)
        self.assertEqual(run.returncode, 0, run.stdout[-3000:] + run.stderr[-3000:])
        page = pathlib.Path(self.root, name, '_HTML', 'index.html').read_text(encoding='utf-8')
        return run.stdout, page

    def test_the_command_line_and_the_report(self):
        self.make_zip(damage=True)
        log, page = self.run_leapp('damaged', '-t', 'zip', '-i', 'in.zip')
        self.assertIn(LINE + ' The lines above name them.', log[-400:])
        self.assertIn(LINE + ' The run log names them.', page)

    def test_a_run_without_a_loss_and_with_a_relative_input(self):
        log, page = self.run_leapp('whole', '-t', 'fs', '-i', 'in')
        self.assertNotIn('could not be read or written', log + page)
        self.assertIn(f'  Input: {self.input}\n', log)


if __name__ == '__main__':
    unittest.main()
