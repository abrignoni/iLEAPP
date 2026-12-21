"""Context.get_source_file_path finds files the seeker staged under another spelling.

Three cases where an artifact asks for a file the extraction holds and gets None:

- A zip member whose name is UTF-8 but stored without the UTF-8 flag (0x800) was
  staged under its cp437 reading, so the name the artifact's database stores
  never matched (#3194).
- A member whose evidence name holds a character the seeker replaces ('?', ':',
  '|', a control character) is staged with '_', and the lookup keyed on the
  staged name missed it (#3193).
- An absolute partial path ('/private/var/...') missed when several staged files
  share the file name, because the suffix test looked for '//private/...' (#3191).

Each test builds a zip, stages it through FileSeekerZip and asks the lookup the
way an artifact does.
"""
import os
import pathlib
import shutil
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerZip  # pylint: disable=wrong-import-position

ATTACH = 'private/var/mobile/Library/SMS/Attachments/0a/10/AB-CD/'
UTF8_NAME = ATTACH + '写真とメモ.jpg'
QMARK_NAME = ATTACH + 'what?.jpg'
UNDERSCORE_NAME = ATTACH.replace('AB-CD', 'EF-GH') + 'what_.jpg'
COLON_A = ATTACH.replace('AB-CD', 'C1') + 'voice:note.m4a'
COLON_B = ATTACH.replace('AB-CD', 'C2') + 'voice:note.m4a'
SHARED_A = 'private/var/mobile/Library/Recordings/a/same.m4a'
SHARED_B = 'private/var/mobile/Library/Recordings/b/same.m4a'


def _write_unflagged_utf8(zf, name, data):
    """Write data under name's UTF-8 bytes with the UTF-8 flag clear.

    zipfile sets the flag for any non-ASCII name, so the member is written under
    an ASCII placeholder of the same byte length and patched afterwards.
    """
    raw = name.encode('utf-8')
    placeholder = ('P' * (len(raw) - 4)) + '.tmp'
    assert len(placeholder.encode()) == len(raw)
    zf.writestr(placeholder, data)
    return placeholder.encode(), raw


def _unicode_path_extra(raw_name, unicode_name):
    body = struct.pack('<BL', 1, zlib.crc32(raw_name)) + unicode_name.encode('utf-8')
    return struct.pack('<HH', 0x7075, len(body)) + body


def _build_zip(path):
    patches = []
    with zipfile.ZipFile(path, 'w') as zf:
        patches.append(_write_unflagged_utf8(zf, UTF8_NAME, b'utf8 attachment'))
        # A '?' as well as UTF-8, so the member goes through the manual write branch.
        patches.append(_write_unflagged_utf8(zf, ATTACH + 'été?.jpg', b'both'))
        # Flagged UTF-8: zipfile reads it as UTF-8 already.
        zf.writestr(ATTACH + 'flagged-ü.jpg', b'flagged')
        # Not valid UTF-8: keeps its cp437 reading.
        patches.append((b'Q' * 4 + b'.txt', b'caf\x82.txt'))
        zf.writestr('Q' * 4 + '.txt', b'cp437')
        # Unicode Path extra field: zipfile takes the name from it; left as it is.
        raw = 'résumé.txt'.encode('utf-8')
        info = zipfile.ZipInfo('R' * (len(raw) - 4) + '.txt')
        info.extra = _unicode_path_extra(raw, 'from-extra-field.txt')
        zf.writestr(info, b'extra')
        patches.append((info.filename.encode(), raw))
        zf.writestr(QMARK_NAME, b'question mark')
        zf.writestr(UNDERSCORE_NAME, b'real underscore')
        zf.writestr(COLON_A, b'colon a')
        zf.writestr(COLON_B, b'colon b')
        zf.writestr(SHARED_A, b'recording a')
        zf.writestr(SHARED_B, b'recording b')
        zf.writestr('retry/a_b/photo.jpg', b'underscore folder')
        zf.writestr('retry/c:d/photo.jpg', b'colon folder')
        zf.writestr('retry/pair/clip_.jpg', b'underscore')
        zf.writestr('retry/pair/clip?.jpg', b'question')
        zf.writestr('retry/reversed/pic?.jpg', b'question first')
        zf.writestr('retry/reversed/pic_.jpg', b'underscore second')
        zf.writestr('retry/one/shared_.jpg', b'first folder')
        zf.writestr('retry/two/shared?.jpg', b'question')
        zf.writestr('retry/two/shared_.jpg', b'second folder')
        zf.writestr('retry/1/literal_.jpg', b'digit folder')
        zf.writestr('retry/[1]/literal?.jpg', b'bracket folder')
        zf.writestr('retry/mix/a:b/cam?.jpg', b'colon folder')
        zf.writestr('retry/mix/other/cam?.jpg', b'other folder')
        zf.writestr('retry/one/frame[1].jpg', b'first')
        zf.writestr('retry/two/frame[1].jpg', b'second')
    with open(path, 'rb') as f:
        blob = f.read()
    for placeholder, raw in patches:
        assert blob.count(placeholder) == 2, placeholder  # local header and central directory
        blob = blob.replace(placeholder, raw)
    # The extra field's CRC is of the raw name, so it was built from raw already.
    with open(path, 'wb') as f:
        f.write(blob)


class SourceLookupNamesTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.zip_path = os.path.join(cls.tmp, 'extraction.zip')
        _build_zip(cls.zip_path)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.data = tempfile.mkdtemp(dir=self.tmp)
        self.seeker = FileSeekerZip(self.zip_path, self.data)
        self.found = self.seeker.search('*')
        Context.clear()
        Context.set_seeker(self.seeker)
        Context.set_data_folder(self.data)
        Context.set_files_found([p for p in self.found if os.path.isfile(p)])

    def tearDown(self):
        Context.clear()
        self.seeker.cleanup()

    def _staged(self, member):
        for path, info in self.seeker.file_infos.items():
            if info.source_path == member:
                return path
        return None

    def _read(self, path):
        with open(path, 'rb') as f:
            return f.read()

    # 3194: names
    def test_unflagged_utf8_member_is_staged_and_reported_under_its_utf8_name(self):
        staged = self._staged(UTF8_NAME)
        self.assertIsNotNone(staged, sorted(i.source_path for i in self.seeker.file_infos.values()))
        self.assertTrue(staged.endswith(os.path.join(*UTF8_NAME.split('/'))))
        self.assertEqual(self._read(staged), b'utf8 attachment')

    def test_unflagged_utf8_member_with_replaced_character_opens_by_its_zipinfo(self):
        staged = self._staged(ATTACH + 'été?.jpg')
        self.assertIsNotNone(staged)
        self.assertEqual(os.path.basename(staged), 'été_.jpg')
        self.assertEqual(self._read(staged), b'both')

    def test_other_names_keep_their_reading(self):
        names = {i.source_path for i in self.seeker.file_infos.values()}
        self.assertIn(ATTACH + 'flagged-ü.jpg', names)
        self.assertIn('café.txt', names)  # cp437 0x82
        # Python 3.12 and later take the name from the Unicode Path extra field, and
        # that name is left as zipfile read it. Python 3.11 ignores the field, so the
        # raw name, which is UTF-8, is read as UTF-8.
        raw = 'r\u00e9sum\u00e9.txt'.encode('utf-8')
        with zipfile.ZipFile(self.zip_path) as plain:
            info = next(i for i in plain.infolist() if i.orig_filename == raw.decode('cp437'))
            honours_extra_field = info.filename != info.orig_filename
        self.assertIn('from-extra-field.txt' if honours_extra_field else 'r\u00e9sum\u00e9.txt', names)

    def test_utf8_name_is_found_by_the_name_the_database_stores(self):
        found = Context.get_source_file_path('*/' + UTF8_NAME.replace('private/var/mobile/', ''))
        self.assertIsNotNone(found)
        self.assertEqual(found, self._staged(UTF8_NAME))

    # 3193: a replaced character
    def test_name_with_replaced_character_is_found(self):
        found = Context.get_source_file_path('*/Library/SMS/Attachments/0a/10/AB-CD/what?.jpg')
        self.assertEqual(found, self._staged(QMARK_NAME))
        self.assertEqual(self._read(found), b'question mark')

    def test_shared_name_with_replaced_character_is_found_through_a_wildcard(self):
        for member, content in ((COLON_A, b'colon a'), (COLON_B, b'colon b')):
            partial = '*/' + member.replace('private/var/mobile/', '')
            found = Context.get_source_file_path(partial)
            self.assertEqual(found, self._staged(member), partial)
            self.assertEqual(self._read(found), content)

    def test_a_real_underscore_name_is_not_returned_for_a_replaced_character(self):
        os.remove(self._staged(QMARK_NAME))
        Context.set_files_found([p for p in self.found if os.path.isfile(p)])
        self.assertIsNone(Context.get_source_file_path('what?.jpg'))
        self.assertEqual(Context.get_source_file_path('what_.jpg'), self._staged(UNDERSCORE_NAME))

    # 3191: absolute partial path with a shared file name
    def test_absolute_partial_with_shared_file_name_is_found(self):
        self.assertEqual(Context.get_source_file_path('/' + SHARED_B), self._staged(SHARED_B))
        self.assertEqual(Context.get_source_file_path('//' + SHARED_A), self._staged(SHARED_A))

    def test_single_candidate_shortcut_is_kept(self):
        # One staged file with the name: returned whatever the rest of the path says.
        found = Context.get_source_file_path('/var/mobile/elsewhere/' + os.path.basename(UTF8_NAME))
        self.assertEqual(found, self._staged(UTF8_NAME))

    def test_retry_checks_the_directory_as_recorded(self):
        self.assertIsNone(Context.get_source_file_path('a:b/photo.jpg'))
        self.assertEqual(Context.get_source_file_path('a_b/photo.jpg'),
                         self._staged('retry/a_b/photo.jpg'))
        self.assertEqual(Context.get_source_file_path('*/c:d/photo.jpg'),
                         self._staged('retry/c:d/photo.jpg'))

    def test_retry_finds_the_copy_renamed_for_a_collision(self):
        path = Context.get_source_file_path('pair/clip?.jpg')
        self.assertEqual(path, self._staged('retry/pair/clip?.jpg'))
        self.assertEqual(self._read(path), b'question')
        self.assertEqual(self._read(Context.get_source_file_path('pair/clip_.jpg')),
                         b'underscore')

    def test_recorded_name_wins_when_the_question_mark_stages_first(self):
        found = Context.get_source_file_path('reversed/pic_.jpg')
        self.assertEqual(self._read(found), b'underscore second')
        self.assertEqual(self._read(Context.get_source_file_path('reversed/pic?.jpg')),
                         b'question first')

    def test_staged_name_still_works_without_a_recorded_match(self):
        staged = self._staged('retry/reversed/pic?.jpg')
        Context.set_files_found([staged])
        self.assertEqual(Context.get_source_file_path('reversed/pic_.jpg'), staged)
        self.assertEqual(Context.get_source_file_path(r'reversed\pic_.jpg'), staged)

    def test_staged_folder_and_recorded_name(self):
        staged = self._staged('retry/mix/a:b/cam?.jpg')
        self.assertEqual(Context.get_source_file_path('mix/a_b/cam?.jpg'), staged)
        self.assertEqual(Context.get_source_file_path('mix/a:b/cam?.jpg'), staged)
        self.assertIsNone(Context.get_source_file_path('mix/missing/cam?.jpg'))

    def test_shared_recorded_name_with_only_one_staged_name_in_selection(self):
        first = self._staged('retry/one/shared_.jpg')
        second = self._staged('retry/two/shared_.jpg')
        Context.set_files_found([first, second])
        self.assertEqual(self._read(Context.get_source_file_path('two/shared_.jpg')),
                         b'second folder')
        self.assertEqual(self._read(Context.get_source_file_path('one/shared_.jpg')),
                         b'first folder')

    def test_staged_folder_match_beats_a_unique_recorded_name_elsewhere(self):
        first = self._staged('retry/one/shared_.jpg')
        alias = self._staged('retry/two/shared?.jpg')
        Context.set_files_found([first, alias])
        for request in ('two/shared_.jpg', r'two\shared_.jpg', alias):
            with self.subTest(request=request):
                self.assertEqual(Context.get_source_file_path(request), alias)
        self.assertEqual(Context.get_source_file_path('elsewhere/shared_.jpg'), first)

    def test_staged_folder_with_brackets_is_literal(self):
        digit = self._staged('retry/1/literal_.jpg')
        bracket = self._staged('retry/[1]/literal?.jpg')
        Context.set_files_found([digit, bracket])
        for request in ('[1]/literal_.jpg', bracket):
            with self.subTest(request=request):
                self.assertEqual(Context.get_source_file_path(request), bracket)

    def test_single_recorded_name_ignores_the_directory(self):
        found = Context.get_source_file_path('/var/mobile/elsewhere/what?.jpg')
        self.assertEqual(found, self._staged(QMARK_NAME))

    def test_retry_takes_brackets_literally_after_a_wildcard(self):
        path = Context.get_source_file_path('*/one/frame[1].jpg')
        self.assertEqual(path, self._staged('retry/one/frame[1].jpg'))
        self.assertEqual(self._read(path), b'first')

    def test_retry_forgets_files_outside_the_current_selection(self):
        member = 'retry/pair/clip?.jpg'
        self.assertEqual(Context.get_source_file_path(member), self._staged(member))
        Context.set_files_found([self._staged('retry/pair/clip_.jpg')])
        self.assertIsNone(Context.get_source_file_path(member))

    def test_retry_keeps_a_backslash_in_a_member_name(self):
        # Supply the recorded spelling directly. zipfile on Windows can
        # convert a backslash to a separator when building a test ZIP.
        staged = self._staged('retry/pair/clip?.jpg')
        member = r'photos/a\b.jpg'
        self.seeker.file_infos[staged].source_path = member
        Context.set_files_found([staged])
        self.assertIsNone(Context.get_source_file_path('b.jpg'))
        self.assertIsNone(Context.get_source_file_path('photos/a/b.jpg'))
        self.assertEqual(Context.get_source_file_path(member), staged)

    def test_retry_accepts_windows_separators_in_the_request(self):
        self.assertEqual(Context.get_source_file_path(r'retry\pair\clip?.jpg'),
                         self._staged('retry/pair/clip?.jpg'))

    def test_unknown_name_is_none(self):
        self.assertIsNone(Context.get_source_file_path('/private/var/none?.jpg'))


if __name__ == '__main__':
    unittest.main()
