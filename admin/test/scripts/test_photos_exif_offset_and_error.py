"""The EXIF reader returns the UTC offset tags and the GPS positioning error. All values are made up."""
import pathlib
import sys
import tempfile
import unittest

from PIL import Image
from PIL.TiffImagePlugin import IFDRational

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import photosDbexif  # noqa: E402  pylint: disable=wrong-import-position


class ExifOffsetAndError(unittest.TestCase):
    def read(self, with_tags):
        exif = Image.Exif()
        exif[306] = '2020:01:02 03:04:05'
        if with_tags:
            exif.get_ifd(0x8769).update({36867: '2020:01:02 03:04:05', 36880: '-05:00', 36881: '+01:00'})
            exif.get_ifd(0x8825).update({1: 'N', 2: (10.0, 30.0, 0.0), 3: 'W', 4: (20.0, 0.0, 0.0),
                                         31: IFDRational(65, 10)})
        with tempfile.TemporaryDirectory() as folder:
            path = str(pathlib.Path(folder) / 'a.jpg')
            Image.new('RGB', (8, 8)).save(path, exif=exif)
            return photosDbexif._read_file_exif(path)[5:]  # pylint: disable=protected-access

    def test_tags_present(self):
        self.assertEqual(self.read(True), ('-05:00', '+01:00', 6.5))

    def test_tags_absent(self):
        self.assertEqual(self.read(False), ('', '', ''))


if __name__ == '__main__':
    unittest.main()
