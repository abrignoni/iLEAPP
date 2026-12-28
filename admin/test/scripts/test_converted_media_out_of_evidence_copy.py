"""Images converted to PNG are not written into the report's evidence copy.

posterboard_wallpaper, springboard_wallpaper and apple_atx_images wrote each converted PNG
beside its source file, inside the report's data folder, which holds the copy of the
extraction the report presents as the source. On the josh-hickman-ios17 path listing that is
250 wallpaper layers and 108 ATX images, each adding a file the extraction never held; and a
layer.HEIC beside a layer.png would have had its conversion saved over the staged layer.png.
These tests run posterboard_wallpaper through the wrapper on exactly that pair and check the
data folder afterwards, then check the shared helpers of both modules. A wallpaper that cannot
be converted is attached as its original file, and its row says so.
"""
import hashlib
import io
import os
import pathlib
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

import heicreader
from PIL import Image

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import lavafuncs  # pylint: disable=wrong-import-position
from scripts.artifacts import apple_atx_images, springboard  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import OutputParameters  # pylint: disable=wrong-import-position
from scripts.search_files import FileInfo  # pylint: disable=wrong-import-position

LAYERS = 'private/var/mobile/Containers/Data/Application/A/Library/output.layerStack'


def image_bytes(fmt, colour):
    buffer = io.BytesIO()
    Image.new('RGB', (8, 8), colour).save(buffer, fmt)
    return buffer.getvalue()


def tree_digest(folder):
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(pathlib.Path(folder).rglob('*')) if p.is_file()}


class ConvertedMediaOutOfEvidenceCopyTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        Context.clear()
        lavafuncs.initialize_lava(self.tmpdir, self.tmpdir, 'fs')
        self._saved_log_paths = {name: getattr(OutputParameters, name) for name in vars(OutputParameters)
                                 if name.startswith('screen_output_file_path')}
        self.output_params = OutputParameters(self.tmpdir)
        Context.set_output_params(self.output_params)
        patcher = mock.patch('scripts.ilapfuncs.logfunc')
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        for name, value in self._saved_log_paths.items():
            setattr(OutputParameters, name, value)
        lavafuncs.lava_db.close()
        lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        lavafuncs.lava_db_path = None
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    @unittest.skipUnless(heicreader.available(), 'this computer has no HEVC decoder')
    def test_a_heic_layer_beside_a_png_of_the_same_name(self):
        data = pathlib.Path(self.output_params.data_folder)
        folder = data / LAYERS
        folder.mkdir(parents=True)
        heic = folder / 'layer.HEIC'
        png = folder / 'layer.png'
        heic.write_bytes((REPO_ROOT / 'admin' / 'test' / 'fixtures' / 'heic' / 'plain.heic').read_bytes())
        png.write_bytes(image_bytes('PNG', 'blue'))
        before = tree_digest(data)
        seeker = types.SimpleNamespace(directory=self.tmpdir, file_infos={
            str(heic): FileInfo(f'{LAYERS}/layer.HEIC', 0, 0), str(png): FileInfo(f'{LAYERS}/layer.png', 0, 0)})
        report_folder = pathlib.Path(self.output_params.output_folder_base, '_HTML', 'iOS Screens')
        report_folder.mkdir(parents=True)

        headers, rows, _ = springboard.posterboard_wallpaper(  # pylint: disable=too-many-function-args
            [str(heic), str(png)], str(report_folder), seeker, True, 'UTC')

        self.assertEqual(tree_digest(data), before)
        self.assertEqual(headers[2], ('Layer Image', 'media'))
        self.assertEqual(sorted(row[5] for row in rows), ['Converted HEIC to JPEG', 'Media checked in'])
        self.assertEqual(len(list(pathlib.Path(self.output_params.media_folder).iterdir())), 3)
        self.assertEqual(list(pathlib.Path(self.output_params.output_folder_base).glob('_converting_*')), [])

    def _run_wallpaper(self, artifact, files):
        """Stage {evidence path: bytes}, run the artifact and return {file name: row}."""
        data = pathlib.Path(self.output_params.data_folder)
        file_infos = {}
        for evidence_path, content in files.items():
            staged = data / evidence_path
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(content)
            file_infos[str(staged)] = FileInfo(evidence_path, 0, 0)
        report_folder = pathlib.Path(self.output_params.output_folder_base, '_HTML', 'iOS Screens')
        report_folder.mkdir(parents=True)
        seeker = types.SimpleNamespace(directory=self.tmpdir, file_infos=file_infos)
        _, rows, _ = artifact(list(file_infos), str(report_folder), seeker, True, 'UTC')
        return {row[4]: row for row in rows}

    def _attached(self, media_ref):
        item = lavafuncs.lava_get_full_media_info(media_ref)
        return item['type'], pathlib.Path(self.output_params.output_folder_base, item['extraction_path'])

    def test_a_heic_that_cannot_be_converted_is_attached_as_it_is(self):
        damaged = (REPO_ROOT / 'admin' / 'test' / 'fixtures' / 'heic' / 'plain.heic').read_bytes()[:200]
        # Without a decoder nobody tried to read it, so it is not called unreadable.
        failed = 'could not be read' if heicreader.available() else 'conversion failed'
        for artifact, evidence_path in (
                (springboard.posterboard_wallpaper, f'{LAYERS}/layer.HEIC'),
                (springboard.springboard_wallpaper, 'private/var/mobile/Library/SpringBoard/HomeBackground.heic')):
            with self.subTest(evidence_path):
                with mock.patch.object(heicreader, 'to_pil', wraps=heicreader.to_pil) as decode:
                    rows = self._run_wallpaper(artifact, {evidence_path: damaged})
                row = rows[os.path.basename(evidence_path)]
                self.assertEqual(row[5], f'HEIC {failed}, original attached')
                mime, attached = self._attached(row[2])
                self.assertEqual(mime, 'image/heic')
                self.assertEqual(attached.read_bytes(), damaged)
                self.assertEqual(decode.call_count, 1)
            shutil.rmtree(pathlib.Path(self.output_params.output_folder_base, '_HTML', 'iOS Screens'))

    def test_a_cpbitmap_that_cannot_be_converted_is_attached_as_it_is(self):
        evidence_path = 'private/var/mobile/Library/SpringBoard/HomeBackground.cpbitmap'
        damaged = b'\x89PNG\r\n\x1a\n' + bytes(40)  # pixels that look like the start of a PNG
        rows = self._run_wallpaper(springboard.springboard_wallpaper, {evidence_path: damaged})
        row = rows['HomeBackground.cpbitmap']
        self.assertEqual(row[5], 'cpbitmap conversion failed, original attached')
        self.assertEqual(row[0], '')  # no creation time, as in a tar, is not 1 January 1970
        mime, attached = self._attached(row[2])
        self.assertEqual(mime, 'application/octet-stream')
        self.assertEqual(attached.suffix, '.cpbitmap')
        self.assertEqual(attached.read_bytes(), damaged)

    def test_the_helpers_give_each_source_its_own_name_outside_the_data_folder(self):
        for module in (springboard, apple_atx_images):
            work_dir = module._conversion_dir()  # pylint: disable=protected-access
            try:
                self.assertEqual(os.path.dirname(work_dir), self.output_params.output_folder_base)
                first = module._converted_png_path(work_dir, 'a/layer.HEIC')  # pylint: disable=protected-access
                second = module._converted_png_path(work_dir, 'b/layer.HEIC')  # pylint: disable=protected-access
                self.assertNotEqual(first, second)
                self.assertEqual(first.parent, pathlib.Path(work_dir))
            finally:
                shutil.rmtree(work_dir)


if __name__ == '__main__':
    unittest.main()
