"""admin/scripts/install_requirements.py downloads the heicreader wheel, checks it and tries again.

On GitHub's runners the wheel download sometimes returns a short body that pip takes as the
wheel, and the install stops. These tests hold the installer to what it promises: it leaves the
heicreader lines out of what pip downloads, picks one wheel by marker, keeps only a body whose
sha256 matches, and fails loudly after its last try.
"""
import hashlib
import http.client
import importlib.util
import os
import pathlib
import tempfile
import subprocess
import unittest
import urllib.error
from unittest import mock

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
                           http.client.IncompleteRead(b'PK', 1000),
                           (200, 'application/octet-stream', WHEEL)])
        self.assertEqual(pathlib.Path(self.destination).read_bytes(), WHEEL)
        self.assertEqual(self.slept, [1, 2, 3])

    def test_the_first_good_download_is_kept_without_a_pause(self):
        self.run_download([(200, 'application/octet-stream', WHEEL)])
        self.assertEqual(self.slept, [])

    def test_no_good_download_fails_after_the_last_try(self):
        with self.assertRaises(SystemExit):
            self.run_download([(200, 'text/html', SHORT_BODY)] * 4)
        self.assertEqual(self.slept, [1, 2, 3])
        self.assertFalse(os.path.exists(self.destination))

    def test_the_context_verifies_certificates(self):
        context = installer.ssl_context()
        self.assertTrue(context.check_hostname)
        self.assertGreater(len(context.get_ca_certs()) + context.cert_store_stats()['x509_ca'], 0)

    def test_the_description_shows_the_start_of_the_body(self):
        line = installer.describe(200, 'text/html', SHORT_BODY)
        self.assertIn('23 bytes', line)
        self.assertIn('short body', line)


class MainTests(unittest.TestCase):

    def setUp(self):
        self.fail_first = False
        self.calls = []
        self.trimmed_texts = []

    def fake_run(self, command, cwd, check):
        self.assertEqual(cwd, installer.ROOT)
        self.assertTrue(check)
        self.calls.append(command)
        if '-r' in command:
            with open(command[command.index('-r') + 1], encoding='utf-8') as handle:
                self.trimmed_texts.append(handle.read())
            if self.fail_first:
                raise subprocess.CalledProcessError(1, command)

    def run_main(self, fail_first=False):
        self.fail_first = fail_first
        def download(url, sha256, destination):
            self.assertNotIn('#', url)
            self.assertRegex(sha256, '^[0-9a-f]{64}$')
            return destination
        with mock.patch.object(installer.subprocess, 'run', self.fake_run), \
                mock.patch.object(installer, 'download_checked', download), \
                mock.patch.object(installer, 'marker_matches', lambda marker: 'win_amd64' in marker or 'AMD64' in marker):
            installer.main(['--prefer-binary', '-q'])

    def test_the_rest_then_the_checked_wheel_both_with_the_options(self):
        self.run_main()
        self.assertEqual(len(self.calls), 2)
        for command in self.calls:
            self.assertEqual(command[:6], [installer.sys.executable, '-m', 'pip', 'install', '--prefer-binary', '-q'])
        self.assertEqual(installer.heicreader_lines(self.trimmed_texts[0]), [])
        self.assertTrue(self.calls[1][-1].endswith('heicreader-0.1.0-py3-none-win_amd64.whl'), self.calls[1])

    def test_the_trimmed_file_is_removed_when_pip_fails(self):
        before = set(os.listdir(installer.ROOT))
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_main(fail_first=True)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(set(os.listdir(installer.ROOT)), before)


if __name__ == '__main__':
    unittest.main()
