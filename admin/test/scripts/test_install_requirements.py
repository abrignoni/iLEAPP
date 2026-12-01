"""admin/scripts/install_requirements.py downloads the heicreader wheel, checks it and tries again.

On GitHub's runners the wheel download sometimes returns a short body that pip takes as the
wheel, and the install stops. These tests hold the installer to what it promises: it leaves the
heicreader lines out of what pip downloads, picks one wheel by marker, keeps only a body whose
sha256 matches, and fails loudly after its last try.
"""
import hashlib
import importlib.util
import os
import pathlib
import tempfile
import unittest
import urllib.error

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location(
    'install_requirements_under_test', REPO_ROOT / 'admin' / 'scripts' / 'install_requirements.py')
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)

WHEEL = b'PK\x03\x04 not really a wheel, but bytes with a known sha256'
WHEEL_SHA256 = hashlib.sha256(WHEEL).hexdigest()
SHORT_BODY = b'<html>short body</html>'
URL = 'https://example.invalid/heicreader-0.1.0-py3-none-any.whl'


class RequirementsFileTests(unittest.TestCase):

    def setUp(self):
        self.text = (REPO_ROOT / 'requirements.txt').read_text(encoding='utf-8')

    def test_every_heicreader_line_is_found_and_carries_a_sha256(self):
        lines = installer.heicreader_lines(self.text)
        self.assertEqual(len(lines), 6)
        for _line, url, marker in lines:
            installer.split_sha256(url)
            self.assertTrue(marker)

    def test_trimming_drops_the_heicreader_lines_and_nothing_else(self):
        trimmed = installer.without_heicreader(self.text)
        self.assertEqual(installer.heicreader_lines(trimmed), [])
        kept = [line for line in self.text.splitlines() if not line.strip().startswith('heicreader @')]
        self.assertEqual(trimmed.splitlines(), kept)

    def test_this_platform_gets_at_most_one_wheel(self):
        url = installer.wheel_for_this_platform(self.text)
        if url is not None:
            self.assertIn('/heicreader-', url)


class ParsingTests(unittest.TestCase):

    def test_no_heicreader_line_is_refused(self):
        with self.assertRaises(SystemExit):
            installer.without_heicreader('pillow\n')

    def test_a_url_without_a_sha256_is_refused(self):
        with self.assertRaises(SystemExit):
            installer.split_sha256(URL)
        with self.assertRaises(SystemExit):
            installer.split_sha256(URL + '#md5=0123')

    def test_the_sha256_is_split_from_the_url(self):
        self.assertEqual(installer.split_sha256(f'{URL}#sha256={WHEEL_SHA256}'), (URL, WHEEL_SHA256))

    def test_the_marker_picks_the_wheel(self):
        text = ('heicreader @ https://x/a.whl#sha256=' + '0' * 64 + ' ; sys_platform == "a"\n'
                'heicreader @ https://x/b.whl#sha256=' + '1' * 64 + ' ; sys_platform == "b"\n')
        def only_b(marker):
            return marker == 'sys_platform == "b"'
        self.assertEqual(installer.wheel_for_this_platform(text, only_b), 'https://x/b.whl#sha256=' + '1' * 64)
        self.assertIsNone(installer.wheel_for_this_platform(text, lambda marker: False))
        with self.assertRaises(SystemExit):
            installer.wheel_for_this_platform(text, lambda marker: True)


class DownloadTests(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.destination = os.path.join(self.folder.name, 'heicreader.whl')
        self.slept = []

    def run_download(self, responses, pauses=(1, 2, 3)):
        calls = iter(responses)

        def get(url):
            self.assertEqual(url, URL)
            response = next(calls)
            if isinstance(response, Exception):
                raise response
            return response
        return installer.download_checked(URL, WHEEL_SHA256, self.destination,
                                          get=get, sleep=self.slept.append, pauses=pauses)

    def test_a_short_body_is_tried_again_and_only_the_wheel_is_written(self):
        self.run_download([(200, 'application/octet-stream', SHORT_BODY),
                           urllib.error.URLError('reset'),
                           (200, 'application/octet-stream', WHEEL)])
        self.assertEqual(pathlib.Path(self.destination).read_bytes(), WHEEL)
        self.assertEqual(self.slept, [1, 2])

    def test_the_first_good_download_is_kept_without_a_pause(self):
        self.run_download([(200, 'application/octet-stream', WHEEL)])
        self.assertEqual(self.slept, [])

    def test_no_good_download_fails_after_the_last_try(self):
        with self.assertRaises(SystemExit):
            self.run_download([(200, 'text/html', SHORT_BODY)] * 4)
        self.assertEqual(self.slept, [1, 2, 3])
        self.assertFalse(os.path.exists(self.destination))

    def test_the_description_shows_the_start_of_the_body(self):
        line = installer.describe(200, 'text/html', SHORT_BODY)
        self.assertIn('23 bytes', line)
        self.assertIn('short body', line)


if __name__ == '__main__':
    unittest.main()
