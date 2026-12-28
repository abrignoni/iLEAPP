"""admin/scripts/install_requirements.py downloads the heicreader wheel, checks it and tries again.

On GitHub's runners the wheel download sometimes returns a short body that pip takes as the
wheel, and the install stops. These tests hold the installer to what it promises: it leaves the
heicreader lines out of what pip installs from requirements.txt, picks the right wheel on every
supported platform, keeps only a file whose sha256 matches, passes pip's network settings to the
download, and fails loudly after its last try.
"""
import hashlib
import importlib.util
import os
import pathlib
import subprocess
import tempfile
import types
import unittest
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
# (sys_platform, platform_machine) -> the wheel's platform tag, for every platform with a wheel.
PLATFORMS = {
    ('darwin', 'arm64'): 'macosx_12_0_arm64',
    ('darwin', 'x86_64'): 'macosx_12_0_x86_64',
    ('win32', 'AMD64'): 'win_amd64',
    ('win32', 'ARM64'): 'win_arm64',
    ('linux', 'x86_64'): 'manylinux_2_17_x86_64',
    ('linux', 'aarch64'): 'manylinux_2_17_aarch64',
}


class RequirementsFileTests(unittest.TestCase):

    def setUp(self):
        self.text = (REPO_ROOT / 'requirements.txt').read_text(encoding='utf-8')

    def test_every_heicreader_line_is_found_and_carries_a_sha256(self):
        lines = installer.heicreader_lines(self.text)
        self.assertEqual(len(lines), len(PLATFORMS))
        for _line, url, marker in lines:
            installer.split_sha256(url)
            self.assertTrue(marker)

    def test_trimming_drops_the_heicreader_lines_and_nothing_else(self):
        trimmed = installer.without_heicreader(self.text)
        self.assertEqual(installer.heicreader_lines(trimmed), [])
        kept = [line for line in self.text.splitlines() if not line.strip().startswith('heicreader @')]
        self.assertEqual(trimmed.splitlines(), kept)

    def test_each_supported_platform_gets_its_own_wheel(self):
        for (system, machine), tag in PLATFORMS.items():
            environment = {'sys_platform': system, 'platform_machine': machine}
            url = installer.wheel_for_this_platform(
                self.text, lambda marker, environment=environment: installer.marker_matches(marker, environment))
            self.assertIsNotNone(url, (system, machine))
            self.assertIn(f'-py3-none-{tag}', url, (system, machine))

    def test_a_platform_without_a_wheel_gets_none(self):
        environment = {'sys_platform': 'linux', 'platform_machine': 'armv7l'}
        self.assertIsNone(installer.wheel_for_this_platform(
            self.text, lambda marker: installer.marker_matches(marker, environment)))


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

    def test_several_wheels_for_one_platform_are_refused(self):
        text = ('heicreader @ https://x/a.whl#sha256=' + '0' * 64 + ' ; sys_platform == "a"\n'
                'heicreader @ https://x/b.whl#sha256=' + '1' * 64 + ' ; sys_platform == "b"\n')
        with self.assertRaises(SystemExit):
            installer.wheel_for_this_platform(text, lambda marker: True)

    def test_only_network_and_output_options_reach_the_download(self):
        self.assertEqual(installer.download_options(
            ['-q', '--disable-pip-version-check', '--prefer-binary', '--only-binary=:all:',
             '--no-binary=biplist,pgpy', '-r', 'build.txt', '--proxy', 'http://proxy:3128',
             '--cert=/ca.pem', '--trusted-host', 'example.org', '-vv']),
            ['-q', '--disable-pip-version-check', '--proxy', 'http://proxy:3128', '--cert=/ca.pem',
             '--trusted-host', 'example.org', '-vv'])


class DownloadTests(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.destination = os.path.join(self.folder.name, os.path.basename(URL))
        self.slept = []
        self.commands = []

    def run_download(self, outcomes, pauses=(1, 2, 3), options=()):
        """Each outcome is the bytes pip download leaves behind, or None for a failed download."""
        results = iter(outcomes)

        def run(command, cwd, check):
            self.assertEqual(cwd, installer.ROOT)
            self.assertFalse(check)
            self.commands.append(command)
            body = next(results)
            if body is None:
                return types.SimpleNamespace(returncode=1)
            pathlib.Path(self.destination).write_bytes(body)
            return types.SimpleNamespace(returncode=0)
        return installer.download_checked(URL, WHEEL_SHA256, self.folder.name, options,
                                          run=run, sleep=self.slept.append, pauses=pauses)

    def test_a_failed_or_wrong_download_is_tried_again_and_the_wheel_kept(self):
        self.assertEqual(self.run_download([None, SHORT_BODY, WHEEL]), self.destination)
        self.assertEqual(pathlib.Path(self.destination).read_bytes(), WHEEL)
        self.assertEqual(self.slept, [1, 2])

    def test_pip_downloads_the_url_with_its_sha256_and_network_options(self):
        self.run_download([WHEEL], options=['--prefer-binary', '--cert', '/ca.pem'])
        self.assertEqual(self.slept, [])
        command = self.commands[0]
        self.assertEqual(command[1:4], ['-m', 'pip', 'download'])
        self.assertIn('--no-cache-dir', command)
        self.assertEqual(command[-3:], ['--cert', '/ca.pem', f'heicreader @ {URL}#sha256={WHEEL_SHA256}'])
        self.assertNotIn('--prefer-binary', command)

    def test_no_good_download_fails_after_the_last_try(self):
        with self.assertRaises(SystemExit):
            self.run_download([SHORT_BODY, None, SHORT_BODY, SHORT_BODY])
        self.assertEqual(self.slept, [1, 2, 3])
        self.assertEqual(len(self.commands), 4)
        self.assertFalse(os.path.exists(self.destination))


class KeptWheelTests(unittest.TestCase):
    """The wheel a GitHub Actions job restores from its cache is used only when it is the right one."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.runner_temp = os.path.join(folder.name, 'runner')
        self.kept = pathlib.Path(self.runner_temp, 'heicreader-wheel', os.path.basename(URL))
        self.downloaded = pathlib.Path(folder.name, 'downloaded.whl')
        self.downloaded.write_bytes(WHEEL)

    def wheel(self, runner_temp):
        with mock.patch.dict(os.environ, {'RUNNER_TEMP': runner_temp}), \
                mock.patch.object(installer, 'download_checked', return_value=str(self.downloaded)) as download:
            return installer.checked_wheel(URL, WHEEL_SHA256, 'unused'), download.call_count

    def test_a_download_is_kept_and_used_by_the_next_job(self):
        self.assertEqual(self.wheel(self.runner_temp), (str(self.downloaded), 1))
        self.assertEqual(self.kept.read_bytes(), WHEEL)
        self.assertEqual(self.wheel(self.runner_temp), (str(self.kept), 0))

    def test_a_kept_file_with_another_sha256_is_replaced(self):
        self.kept.parent.mkdir(parents=True)
        self.kept.write_bytes(SHORT_BODY)
        self.assertEqual(self.wheel(self.runner_temp), (str(self.downloaded), 1))
        self.assertEqual(self.kept.read_bytes(), WHEEL)

    def test_outside_github_actions_nothing_is_kept(self):
        self.assertEqual(self.wheel(''), (str(self.downloaded), 1))
        self.assertFalse(self.kept.exists())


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
            with open(command[command.index('-r', 6) + 1], encoding='utf-8') as handle:
                self.trimmed_texts.append(handle.read())
            if self.fail_first:
                raise subprocess.CalledProcessError(1, command)

    def run_main(self, fail_first=False):
        self.fail_first = fail_first

        def download(url, sha256, folder, pip_options):
            self.assertNotIn('#', url)
            self.assertRegex(sha256, '^[0-9a-f]{64}$')
            self.assertEqual(pip_options, ['--prefer-binary', '-q'])
            return os.path.join(folder, os.path.basename(url))
        with mock.patch.object(installer.subprocess, 'run', self.fake_run), \
                mock.patch.object(installer, 'checked_wheel', download), \
                mock.patch.object(installer, 'marker_matches', lambda marker: 'AMD64' in marker):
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
