import stat
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.search_files import FileSeekerZip


class TestZipLinks(unittest.TestCase):
    def test_matching_symlink_stages_its_target_name(self):
        with tempfile.TemporaryDirectory() as temp:
            archive_path = Path(temp) / 'input.zip'
            alias = zipfile.ZipInfo('alias')
            alias.create_system = 3
            alias.external_attr = (stat.S_IFLNK | 0o777) << 16
            with zipfile.ZipFile(archive_path, 'w') as archive:
                archive.writestr('target.txt', b'example')
                archive.writestr(alias, b'target.txt')

            seeker = FileSeekerZip(str(archive_path), str(Path(temp) / 'staged'))
            try:
                found = seeker.search('*/alias')
                self.assertEqual(len(found), 1)
                self.assertEqual(Path(found[0]).read_bytes(), b'target.txt')
            finally:
                seeker.cleanup()
