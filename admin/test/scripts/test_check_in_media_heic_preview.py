"""check_in_media attaches an image sniffed or forced as HEIC as a JPEG copy, so LAVA can show it.

An image with transparency is attached as a PNG instead, since JPEG cannot hold it.

LAVA 2026.1.0 and 2026.1.1 show a media item of type image/heic as "This file could not be
shown" (media.cannot_display in RenderMedia.jsx). The images are
decoded with heicreader. The fixtures in admin/test/fixtures/heic are synthetic (see the
README there): plain.heic is 200x120 with a red block at x 10-59, y 10-29, and grid_alpha.heic
is 1100x700 with its alpha stored as a grid of its own, transparent outside an ellipse.

These tests check a file and an embedded image in through the shared code and read back the
media item, the media file and the evidence copy. A HEIC that cannot be decoded, and a caller
that forces a type other than HEIC, keep the original bytes.

The rest check the original beside the converted copy, what the metadata of the media item says,
and what the HTML report shows for a damaged photo (iLEAPP issue 3611).
"""
import hashlib
import io
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest import mock

from PIL import Image

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import heicreader  # noqa: E402  pylint: disable=wrong-import-position
from scripts import ilapfuncs, lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.filetype import guess_mime  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir  # pylint: disable=wrong-import-position

FIXTURES = REPO_ROOT / 'admin' / 'test' / 'fixtures' / 'heic'
# The third of the six tiles of grid_alpha.heic ends here.
CUT_AFTER_THREE_TILES = 14759
CACHE = 'private/var/mobile/Containers/Data/Application/A/Library/Caches/com.example/fsCachedData'


def fixture(name):
    return (FIXTURES / name).read_bytes()


NEEDS_NO_DECODER = 'test_without_a_decoder_the_report_says_so_and_links_the_original'


class CheckInMediaHeicPreviewTests(unittest.TestCase):

    def setUp(self):
        if self._testMethodName != NEEDS_NO_DECODER and not heicreader.available():
            self.skipTest('this computer has no HEVC decoder')
        self.tmpdir = tempfile.mkdtemp()
        root = pathlib.Path(self.tmpdir)
        self.input = root / 'input'
        self.report = root / 'report'
        self.data_folder = self.report / 'data'
        media_folder = self.report / 'media'
        html_media_folder = self.report / '_HTML' / 'media'
        for folder in (self.input, self.data_folder, media_folder, html_media_folder):
            folder.mkdir(parents=True, exist_ok=True)
        lavafuncs.initialize_lava(str(self.report), str(self.report), 'fs')
        Context.clear()
        Context.set_output_params(types.SimpleNamespace(
            media_folder=str(media_folder), html_media_folder=str(html_media_folder),
            data_folder=str(self.data_folder), output_folder_base=str(self.report)))
        Context.set_module_name('test_module')
        Context.set_artifact_name('Test Artifact')

    def tearDown(self):
        if lavafuncs.lava_db is not None:
            try:
                lavafuncs.lava_db.close()
            except sqlite3.ProgrammingError:
                pass
            lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        Context.clear()
        Context.set_output_params(None)
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _stage(self, name, content):
        rel_path = f'{CACHE}/{name}'
        path = self.input / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        seeker = FileSeekerDir(str(self.input), str(self.data_folder))  # lists the input when made
        Context.set_seeker(seeker)
        found = seeker.search(f'*/fsCachedData/{name}')
        Context.set_files_found(found)
        self.assertEqual(len(found), 1)
        return rel_path, found[0]

    def _media_item(self, rel_path):
        return lavafuncs.lava_db.execute(
            'SELECT source_path, extraction_path, type FROM _lava_media_items WHERE id = ?',
            (hashlib.sha1(rel_path.encode()).hexdigest(),)).fetchone()

    def _media_bytes(self, extraction_path):
        return (self.report / extraction_path).read_bytes()

    def test_the_fixtures_sniff_as_heic(self):
        self.assertEqual(guess_mime(fixture('plain.heic')), 'image/heic')
        self.assertEqual(guess_mime(fixture('grid_alpha.heic')), 'image/heic')

    def test_a_heic_with_10_bits_per_colour_sniffs_as_heic(self):
        original = fixture('plain.heic')
        end = int.from_bytes(original[:4], 'big')
        brands = original[16:end].replace(b'heic', b'heix')
        for major in (b'heix', b'mif1'):
            self.assertEqual(guess_mime(original[:8] + major + original[12:16] + brands + original[end:]),
                             'image/heic')

    def test_a_heic_file_is_attached_as_a_jpeg_and_the_evidence_copy_is_untouched(self):
        original = fixture('plain.heic')
        rel_path, staged = self._stage('B2AB81F5', original)

        self.assertIsNotNone(ilapfuncs.check_in_media(staged))

        source_path, extraction_path, mime = self._media_item(rel_path)
        self.assertEqual(source_path, rel_path)
        self.assertEqual(mime, 'image/jpeg')
        self.assertTrue(extraction_path.endswith('.jpg'))
        with Image.open(io.BytesIO(self._media_bytes(extraction_path))) as image:
            self.assertEqual(image.format, 'JPEG')
            self.assertEqual(image.size, (200, 120))
            red, green, blue = image.convert('RGB').getpixel((30, 20))
            self.assertGreater(red, 200)
            self.assertLess(max(green, blue), 60)
        self.assertEqual(pathlib.Path(staged).read_bytes(), original)
        html_copy = self.report / '_HTML' / extraction_path
        self.assertEqual(html_copy.read_bytes(), self._media_bytes(extraction_path))

    def test_an_embedded_heic_is_attached_as_a_jpeg(self):
        _, staged = self._stage('container.db', b'SQLite format 3\x00')

        ref = ilapfuncs.check_in_embedded_media(staged, fixture('plain.heic'), name='thumb')

        self.assertIsNotNone(ref)
        _, extraction_path, mime = lavafuncs.lava_db.execute(
            'SELECT source_path, extraction_path, type FROM _lava_media_items').fetchone()
        self.assertEqual(mime, 'image/jpeg')
        with Image.open(io.BytesIO(self._media_bytes(extraction_path))) as image:
            self.assertEqual(image.format, 'JPEG')

    def test_a_heic_with_transparency_is_attached_as_a_png(self):
        rel_path, staged = self._stage('layer', fixture('grid_alpha.heic'))

        ilapfuncs.check_in_media(staged)

        _, extraction_path, mime = self._media_item(rel_path)
        self.assertEqual(mime, 'image/png')
        with Image.open(io.BytesIO(self._media_bytes(extraction_path))) as image:
            self.assertEqual(image.format, 'PNG')
            self.assertEqual(image.getchannel('A').getextrema()[0], 0)
            self.assertEqual(image.getpixel((550, 350))[3], 255)

    def test_a_heic_that_cannot_be_decoded_keeps_the_original(self):
        damaged = fixture('plain.heic')[:64]
        self.assertEqual(guess_mime(damaged), 'image/heic')
        rel_path, staged = self._stage('damaged', damaged)

        with mock.patch.object(ilapfuncs, 'logfunc') as log:
            self.assertIsNotNone(ilapfuncs.check_in_media(staged))

        _, extraction_path, mime = self._media_item(rel_path)
        self.assertEqual(mime, 'image/heic')
        self.assertEqual(self._media_bytes(extraction_path), damaged)
        self.assertTrue(any('could not be converted' in str(call) for call in log.call_args_list))

    def test_a_caller_that_forces_another_type_is_left_as_it_asked(self):
        original = fixture('plain.heic')
        rel_path, staged = self._stage('forced.bin', original)

        ilapfuncs.check_in_media(staged, force_type='application/octet-stream', force_extension='bin')

        _, extraction_path, mime = self._media_item(rel_path)
        self.assertEqual(mime, 'application/octet-stream')
        self.assertEqual(self._media_bytes(extraction_path), original)

    def test_a_caller_that_forces_the_heic_type_still_gets_a_jpeg(self):
        rel_path, staged = self._stage('forced.heic', fixture('plain.heic'))

        with mock.patch.object(ilapfuncs.GuiWindow, 'heic_not_converted', 0):
            ilapfuncs.check_in_media(staged, force_type='image/heic', force_extension='heic')
            self.assertEqual(ilapfuncs.GuiWindow.heic_not_converted, 0)

        _, extraction_path, mime = self._media_item(rel_path)
        self.assertEqual(mime, 'image/jpeg')
        self.assertTrue(extraction_path.endswith('.jpg'))

    def test_a_jpeg_is_copied_as_it_is(self):
        buffer = io.BytesIO()
        Image.new('RGB', (4, 4), 'green').save(buffer, 'JPEG')
        rel_path, staged = self._stage('photo.jpg', buffer.getvalue())

        ilapfuncs.check_in_media(staged)

        _, extraction_path, mime = self._media_item(rel_path)
        self.assertEqual(mime, 'image/jpeg')
        self.assertEqual(self._media_bytes(extraction_path), buffer.getvalue())

    def test_no_helper_logs_once_and_keeps_the_original(self):
        original = fixture('plain.heic')
        rel_path, staged = self._stage('nohelper', original)
        with mock.patch.object(heicreader, 'binary_path', return_value=None), \
                mock.patch.object(ilapfuncs, '_heic_unavailable_logged', False), \
                mock.patch.object(ilapfuncs, 'logfunc') as log:
            heicreader.close()
            self.assertIsNotNone(ilapfuncs.check_in_media(staged))
            self.assertEqual(ilapfuncs._heic_to_viewable(original), (None, None))  # pylint: disable=protected-access
        heicreader.close()
        _, extraction_path, mime = self._media_item(rel_path)
        self.assertEqual(mime, 'image/heic')
        self.assertEqual(self._media_bytes(extraction_path), original)
        self.assertEqual(sum('heicreader' in str(call) for call in log.call_args_list), 1)

    def test_without_a_decoder_the_report_says_so_and_links_the_original(self):
        with mock.patch.object(heicreader, 'to_pil', side_effect=heicreader.Unavailable('no decoder')), \
                mock.patch.object(ilapfuncs.GuiWindow, 'heic_not_converted', 0), \
                mock.patch.object(ilapfuncs, 'logfunc'):
            with mock.patch.object(ilapfuncs, 'lava_insert_sqlite_media_item', side_effect=OSError(28, 'full')), \
                    self.assertRaises(OSError):
                self._check(fixture('plain.heic'), 'photo.html')
            self.assertEqual(ilapfuncs.GuiWindow.heic_not_converted, 0)
            _, state, html = self._check(fixture('plain.heic'), 'photo.html')
            ilapfuncs.check_in_media(next(self.data_folder.rglob('photo.html')), name='again')
            self.assertEqual(ilapfuncs.GuiWindow.heic_not_converted, 1)
        self.assertEqual((state, self._row()['type']), ({}, 'image/heic'))
        path = self._row()['extraction_path']
        self.assertTrue(path.endswith('.heic'))
        self.assertEqual((self.report / '_HTML' / path).read_bytes(), fixture('plain.heic'))
        self.assertIn('>This photo could not be converted on this computer.</div>', html)
        self.assertIn(f'<a href="{path}" target="_blank" title="photo.html">Original (HEIC)</a>', html)
        self.assertNotIn('<img', html)

    # From here on: the original beside the copy, and what is said of a damaged photo.

    def _row(self):
        ref, = lavafuncs.lava_db.execute('SELECT id FROM _lava_media_references').fetchone()
        return lavafuncs.lava_get_full_media_info(ref)

    def _html(self, ref):
        html, text = ilapfuncs.get_data_list_with_media({0: ''}, [(ref,)])
        self.assertEqual(html, list(ilapfuncs.iter_data_list_with_media({0: ''}, [(ref,)], html_output=True)))
        self.assertEqual(text, list(ilapfuncs.iter_data_list_with_media({0: ''}, [(ref,)])))
        self.assertEqual(text[0][0], self._row()['extraction_path'])
        return html[0][0]

    def _check(self, content, name='photo.HEIC'):
        """Check content in. Returns the staged file, the state and the HTML of the cell."""
        _, staged = self._stage(name, content)
        ref = ilapfuncs.check_in_media(staged, name)
        self.assertEqual(pathlib.Path(staged).read_bytes(), content, 'the evidence copy changed')
        state = ilapfuncs.heic_state(self._row())
        html = self._html(ref)
        if state:
            for folder in (self.report, self.report / '_HTML'):
                self.assertEqual((folder / state['original']).read_bytes(), content)
            title = f' title="{name}"' if state['readable'] == 'none' else ''
            self.assertIn(f'<a href="{state["original"]}" target="_blank"{title}>Original (HEIC)</a>', html)
        self.assertEqual(lavafuncs.lava_db.execute('SELECT COUNT(*) FROM _lava_media_items').fetchone()[0], 1)
        return pathlib.Path(staged), state, html

    def test_a_second_try_after_a_failed_write_uses_the_link_that_is_there(self):
        """The first try leaves hard links in the report folder."""
        png = io.BytesIO()
        Image.new('RGB', (4, 4)).save(png, 'PNG')
        for name, content in (('photo.HEIC', fixture('plain.heic')), ('photo.png', png.getvalue())):
            with self.subTest(name):
                _, staged = self._stage(name, content)
                with mock.patch.object(ilapfuncs, 'lava_insert_sqlite_media_item',
                                       side_effect=OSError('disk full')), self.assertRaises(OSError):
                    ilapfuncs.check_in_media(staged, name)
                self.assertIsNotNone(ilapfuncs.check_in_media(staged, name))
                self.assertEqual(pathlib.Path(staged).read_bytes(), content, 'the evidence copy changed')

    def test_a_second_try_does_not_write_through_the_link_into_the_evidence_copy(self):
        """The first try links media/<id>.jpg to the staged file. The second writes a JPEG there."""
        content = fixture('plain.heic')
        _, staged = self._stage('photo.HEIC', content)
        with mock.patch.object(ilapfuncs, 'lava_insert_sqlite_media_item',
                               side_effect=OSError('disk full')), self.assertRaises(OSError):
            ilapfuncs.check_in_media(staged, 'photo.jpg', force_type='image/jpeg')
        ilapfuncs.check_in_media(staged, 'photo.jpg')
        self.assertEqual(pathlib.Path(staged).read_bytes(), content, 'the evidence copy changed')
        shown = self._row()['extraction_path']
        self.assertEqual((self.report / '_HTML' / shown).read_bytes(), self._media_bytes(shown))

    def test_an_unreadable_photo_has_its_name_on_the_link(self):
        """The name comes from the evidence, so it is escaped."""
        _, staged = self._stage('photo.HEIC', fixture('plain.heic'))
        with mock.patch.object(ilapfuncs, '_heic_to_viewable', return_value=(None, {'readable': 'none'})):
            ref = ilapfuncs.check_in_media(staged, 'IMG "1" <b>.HEIC')
        self.assertIn('target="_blank" title="IMG &quot;1&quot; &lt;b&gt;.HEIC">Original (HEIC)</a>',
                      self._html(ref))

    def test_a_whole_photo_has_its_original_and_no_sentence(self):
        staged, state, html = self._check(fixture('plain.heic'))
        self.assertEqual(state['readable'], 'all')
        self.assertNotIn('damaged', state)
        self.assertIn('<img', html)
        self.assertNotIn('could', html)
        self.assertTrue((self.report / state['original']).samefile(staged))

    def test_a_heic_named_jpg_does_not_lose_its_evidence_copy(self):
        # The converted copy is a .jpg. Were the original beside it named after the evidence, the
        # copy would be written into the hard link, and so into the evidence copy.
        _, state, _ = self._check(fixture('plain.heic'), 'IMG_0001.jpg')
        self.assertTrue(state['original'].endswith('_original.heic'))

    def test_without_hard_links_the_original_is_a_copy(self):
        with mock.patch.object(ilapfuncs.os, 'link', side_effect=OSError), \
                mock.patch.object(pathlib.Path, 'hardlink_to', side_effect=OSError):
            staged, state, _ = self._check(fixture('plain.heic'))
        self.assertFalse((self.report / state['original']).samefile(staged))

    def test_no_link_to_a_file_outside_the_report_folder(self):
        outside = self.input / 'outside.heic'
        outside.write_bytes(fixture('plain.heic'))
        path = ilapfuncs._save_heic_original('0' * 40, 'image/heic', outside, None)  # pylint: disable=protected-access
        self.assertEqual((self.report / path).read_bytes(), outside.read_bytes())
        self.assertFalse((self.report / path).samefile(outside))

    def test_an_embedded_photo_has_its_original_too(self):
        _, staged = self._stage('container.db', b'SQLite format 3\x00')
        ref = ilapfuncs.check_in_embedded_media(staged, fixture('plain.heic'), name='thumb')
        state = ilapfuncs.heic_state(self._row())
        self.assertEqual((self.report / state['original']).read_bytes(), fixture('plain.heic'))
        self.assertIn('Original (HEIC)', self._html(ref))

    def test_a_photo_cut_short_shows_its_readable_part_with_stripes(self):
        _, state, html = self._check(fixture('grid_alpha.heic')[:CUT_AFTER_THREE_TILES])
        self.assertEqual({k: v for k, v in state.items() if k != 'original'},
                         {'readable': 'part', 'damaged': True, 'parts': 6, 'parts_read': 3})
        self.assertIn('<img', html)
        self.assertIn('>Damaged. 3 of 6 parts could be read.</div>', html)
        with Image.open(self.report / self._row()['extraction_path']) as image:
            self.assertEqual(image.size, (1100, 700))
            grey = image.convert('RGB')
            lost = {grey.getpixel((x, 600)) for x in range(0, 1100, 3)}
            self.assertTrue(all(max(p) - min(p) < 12 for p in lost), 'a colour where nothing was read')
            self.assertGreater(max(lost)[0] - min(lost)[0], 60, 'no stripes')
            self.assertGreater(max(max(p) - min(p) for p in (grey.getpixel((x, 350)) for x in range(400, 700))), 12)

    def test_each_photo_is_counted_once_and_in_one_line(self):
        photos = (fixture('grid_alpha.heic')[:CUT_AFTER_THREE_TILES], fixture('plain.heic')[:-10],
                  fixture('plain.heic'))
        window = ilapfuncs.GuiWindow
        with mock.patch.object(window, 'heic_not_converted', 0), mock.patch.object(window, 'heic_in_part', 0), \
                mock.patch.object(ilapfuncs, 'logfunc'):
            with mock.patch.object(ilapfuncs, 'lava_insert_sqlite_media_item', side_effect=OSError(28, 'full')), \
                    self.assertRaises(OSError):
                self._check(photos[0], 'part.heic')
            self.assertEqual((window.heic_in_part, window.heic_not_converted), (0, 0))
            for number, content in enumerate(photos):
                _, staged = self._stage(f'photo{number}', content)
                ilapfuncs.check_in_media(staged)
                ilapfuncs.check_in_media(staged, name='again')
            self.assertEqual((window.heic_in_part, window.heic_not_converted), (1, 1))

    def test_a_photo_cut_short_with_nothing_to_read(self):
        _, state, html = self._check(fixture('plain.heic')[:-10])
        self.assertEqual((state['readable'], state['damaged']), ('none', True))
        self.assertIn('>Damaged. No part could be read.</div>', html)
        self.assertNotIn('<img', html)

    def test_a_photo_the_decoder_refuses_is_not_called_damaged(self):
        with mock.patch.object(heicreader, 'to_pil', side_effect=heicreader.HeicReaderError('refused')):
            _, state, html = self._check(fixture('plain.heic'))
        self.assertEqual((state['readable'], state['damaged']), ('none', False))
        self.assertIn('>This photo could not be read.</div>', html)
        self.assertNotIn('Damaged', html)
        self.assertNotIn('<img', html)

    def test_a_refused_photo_whose_parts_can_all_be_read(self):
        with mock.patch.object(heicreader, 'to_pil', side_effect=heicreader.HeicReaderError('refused')):
            _, state, html = self._check(fixture('grid_alpha.heic'))
        self.assertEqual((state['readable'], state['damaged']), ('all', False))
        self.assertIn('>6 of 6 parts could be read.</div>', html)

    def test_an_unreadable_photo_is_linked_by_its_type_whatever_its_name(self):
        _, state, html = self._check(fixture('plain.heic')[:-10], 'photo.html')
        self.assertTrue(state['original'].endswith('.heic'))
        self.assertNotRegex(html, r'href="[^"]*\.html"')

    def test_without_a_decoder_nothing_is_called_damaged(self):
        real = heicreader._helper.request  # pylint: disable=protected-access
        for number, content in enumerate((fixture('plain.heic'), fixture('plain.heic')[:-10],
                                          fixture('grid_alpha.heic')[:CUT_AFTER_THREE_TILES])):
            with self.subTest(number), mock.patch.object(ilapfuncs, 'logfunc'):
                def request(op, data, timeout):
                    try:
                        real(op, data, timeout)
                    except heicreader.CutShort:
                        if op == 'decode':  # found without a decoder
                            raise
                    except heicreader.HeicReaderError:
                        if op == 'readable':  # nothing to ask a decoder for
                            raise
                    raise heicreader.Unavailable('no decoder')

                with mock.patch.object(heicreader._helper, 'request', request):  # pylint: disable=protected-access
                    converted, state = ilapfuncs._heic_to_viewable(content)  # pylint: disable=protected-access
                self.assertEqual((converted, state), (None, None))

    def test_an_item_of_any_other_kind_has_no_state(self):
        _, state, html = self._check(b'\xff\xd8\xff\xe0' + bytes(20), 'a.jpg')
        self.assertEqual((state, self._row()['metadata']), ({}, 'not parsed yet'))
        self.assertNotIn('Original', html)
        self.assertEqual(ilapfuncs.heic_state(None), {})


if __name__ == '__main__':
    unittest.main()
