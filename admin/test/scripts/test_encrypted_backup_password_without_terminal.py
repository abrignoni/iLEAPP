"""An encrypted iTunes backup with no --itunes_password and no terminal stops with a message.

The password prompt reads from the terminal. With none (a script, a CI job, a closed
standard input) getpass raises EOFError. ileapp.py used to print the traceback and still
exit 0 without a report, so a caller could not tell the run had failed. It now says the
backup is encrypted and needs --itunes_password, and exits non-zero.

The backup below is the smallest one the tool accepts as encrypted: a Manifest.plist with
IsEncrypted set and a Manifest.db that is not a SQLite file.
"""
import pathlib
import plistlib
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]


class TestEncryptedBackupPasswordWithoutTerminal(unittest.TestCase):
    """The run fails with a plain message, not a traceback, and with a non-zero exit code."""

    def setUp(self):
        self._folder = tempfile.TemporaryDirectory()
        root = pathlib.Path(self._folder.name)
        self.backup = root / 'backup'
        self.output = root / 'output'
        self.backup.mkdir()
        self.output.mkdir()
        (self.backup / 'Manifest.plist').write_bytes(plistlib.dumps({'IsEncrypted': True}))
        (self.backup / 'Manifest.db').write_bytes(b'not a sqlite file' * 8)

    def tearDown(self):
        self._folder.cleanup()

    def run_tool(self, *extra):
        return subprocess.run(
            [sys.executable, str(REPO_ROOT / 'ileapp.py'), '-t', 'itunes',
             '-i', str(self.backup), '-o', str(self.output), *extra],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, check=False)

    def test_no_password_and_no_terminal_exits_non_zero_with_a_message(self):
        result = self.run_tool()
        transcript = result.stdout + result.stderr
        self.assertNotEqual(result.returncode, 0, transcript)
        self.assertIn('--itunes_password', transcript)
        self.assertNotIn('Traceback', transcript)

    def test_a_wrong_password_exits_non_zero(self):
        result = self.run_tool('--itunes_password', 'wrong')
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
