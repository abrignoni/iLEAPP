"""
An encrypted iTunes backup on the command line is opened before the run, as the window opens it,
and every run that stops exits non-zero.

Without --itunes_password and without a terminal (a script, a CI job, a closed standard input)
the password prompt used to raise EOFError inside the run: the traceback was printed, an empty
case folder was left behind and the exit code was 0. Now ileapp.py refuses before it writes
anything, names --itunes_password, and exits 1.

The backups are made with the keybag of test_input_type_backup_decrypt, which decrypts for real,
and a Manifest.db that is not a SQLite file, which is how an encrypted one looks.
"""

import copy
import os
import pathlib
import plistlib
import site
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from unittest import mock

import ileapp
from leapp_functions.app import input_type
from scripts import search_files
from admin.test.scripts.test_input_type_backup_decrypt import PASSWORD, make_backup

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]


def keep_run_state(test, module):
    """ main() points the run log and the context at its output folder. Put them back, or every
    later test in the same process logs into a folder that no longer exists. """
    params = module.OutputParameters
    prefix = 'screen_output_file_path'
    saved = {name: getattr(params, name) for name in dir(params) if name.startswith(prefix)}
    # Every class attribute, copied, since main() sets several and some are dicts and lists
    context = module.Context
    saved_context = {name: copy.copy(value) for name, value in vars(context).items()
                     if not name.startswith('__') and not callable(value)
                     and not isinstance(value, (staticmethod, classmethod))}

    def restore():
        for name in [name for name in dir(params) if name.startswith(prefix)]:
            if name in saved:
                setattr(params, name, saved[name])
            else:
                delattr(params, name)
        for name, value in saved_context.items():
            setattr(context, name, value)

    test.addCleanup(restore)
CLASS_KEYS = {1: bytes(range(32)), 3: bytes(range(32, 64))}


def encrypted_backup(folder, manifest_key=True):
    """ A backup folder the tool reads as encrypted, with a keybag the test password opens. """
    make_backup(folder, CLASS_KEYS, bytes(range(64, 96)))
    if not manifest_key:
        with open(os.path.join(folder, 'Manifest.plist'), 'rb') as handle:
            manifest = plistlib.load(handle)
        del manifest['ManifestKey']
        with open(os.path.join(folder, 'Manifest.plist'), 'wb') as handle:
            plistlib.dump(manifest, handle)
    with open(os.path.join(folder, 'Manifest.db'), 'wb') as handle:
        handle.write(b'encrypted, not a SQLite file' * 8)


def sqlite_manifest_db(folder):
    """ The Manifest.db of a backup that is not encrypted: a SQLite database with its Files table. """
    with closing(sqlite3.connect(os.path.join(folder, 'Manifest.db'))) as database:
        database.execute('CREATE TABLE Files (fileID TEXT, domain TEXT, relativePath TEXT, '
                         'flags INTEGER, file BLOB)')
        database.commit()


class TestCliBackupKeys(unittest.TestCase):
    """ cli_backup_keys opens the backup with what it is given, or refuses with a message. """

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.folder = self.temp.name
        quiet = mock.patch.object(input_type, 'logfunc')
        quiet.start()
        self.addCleanup(quiet.stop)

    def tearDown(self):
        self.temp.cleanup()

    def test_the_password_given_opens_it_without_asking(self):
        encrypted_backup(self.folder)
        ask = mock.Mock()
        keys, password = input_type.cli_backup_keys(self.folder, PASSWORD, at_terminal=True, ask=ask)
        self.assertEqual(password, PASSWORD)
        self.assertEqual(keys[1], bytes(range(64, 96)))
        ask.assert_not_called()

    def test_a_wrong_password_given_is_refused_without_asking(self):
        encrypted_backup(self.folder)
        ask = mock.Mock()
        with self.assertRaisesRegex(ValueError, '--itunes_password does not open'):
            input_type.cli_backup_keys(self.folder, 'wrong', at_terminal=True, ask=ask)
        ask.assert_not_called()

    def test_no_password_and_no_terminal_is_refused_without_asking(self):
        encrypted_backup(self.folder)
        ask = mock.Mock()
        with self.assertRaisesRegex(ValueError, 'give it with --itunes_password'):
            input_type.cli_backup_keys(self.folder, None, at_terminal=False, ask=ask)
        ask.assert_not_called()

    def test_at_a_terminal_it_asks_until_a_password_opens_it(self):
        encrypted_backup(self.folder)
        ask = mock.Mock(side_effect=['wrong', PASSWORD])
        with mock.patch('sys.stderr'):
            _, password = input_type.cli_backup_keys(self.folder, None, at_terminal=True, ask=ask)
        self.assertEqual(password, PASSWORD)
        self.assertEqual(ask.call_count, 2)

    def test_at_a_terminal_it_stops_after_three_wrong_passwords(self):
        encrypted_backup(self.folder)
        ask = mock.Mock(return_value='wrong')
        with mock.patch('sys.stderr'), self.assertRaisesRegex(ValueError, 'None of the passwords'):
            input_type.cli_backup_keys(self.folder, None, at_terminal=True, ask=ask)
        self.assertEqual(ask.call_count, 3)

    def test_an_end_of_input_at_the_prompt_is_refused_not_a_crash(self):
        """ Ctrl-D at the prompt makes getpass raise EOFError, which used to escape as a traceback. """
        encrypted_backup(self.folder)
        ask = mock.Mock(side_effect=EOFError)
        with self.assertRaisesRegex(ValueError, 'No password was typed'):
            input_type.cli_backup_keys(self.folder, None, at_terminal=True, ask=ask)
        self.assertEqual(ask.call_count, 1)

    def test_a_backup_that_is_not_encrypted_needs_nothing(self):
        with open(os.path.join(self.folder, 'Manifest.plist'), 'wb') as handle:
            plistlib.dump({'IsEncrypted': False}, handle)
        sqlite_manifest_db(self.folder)
        self.assertIsNone(input_type.cli_backup_keys(self.folder, None, at_terminal=False))

    def test_a_manifest_db_that_is_not_sqlite_is_refused(self):
        """ Not encrypted by its Manifest.plist, yet a Manifest.db no SQLite reader opens: the run
        used to stop in the file search, after writing its case folder. """
        encrypted_backup(self.folder)
        with open(os.path.join(self.folder, 'Manifest.plist'), 'wb') as handle:
            plistlib.dump({'IsEncrypted': False}, handle)
        self.assertIn('not a SQLite database', input_type.detect([self.folder]).problem)
        with self.assertRaisesRegex(ValueError, 'not a SQLite database'):
            input_type.cli_backup_keys(self.folder, None, at_terminal=False)

    def test_a_folder_that_is_not_a_backup_is_refused(self):
        with self.assertRaisesRegex(ValueError, 'not a valid iTunes backup'):
            input_type.cli_backup_keys(self.folder, None, at_terminal=False)

    def test_a_manifest_without_its_key_is_refused_not_a_crash(self):
        """ decrypt_itunes_backup used to raise TypeError on this; the window calls it too. """
        encrypted_backup(self.folder, manifest_key=False)
        keys, message = input_type.decrypt_itunes_backup(self.folder, PASSWORD)
        self.assertIsNone(keys)
        self.assertIn('no key for Manifest.db', message)
        with self.assertRaisesRegex(ValueError, 'does not open the backup'):
            input_type.cli_backup_keys(self.folder, PASSWORD, at_terminal=False)


    def test_a_damaged_keybag_is_refused_not_a_crash(self):
        """ An empty keybag, and one cut short before a class key, used to raise KeyError. """
        for name in ('empty', 'cut before a class key'):
            with self.subTest(name):
                encrypted_backup(self.folder)
                path = os.path.join(self.folder, 'Manifest.plist')
                with open(path, 'rb') as handle:
                    manifest = plistlib.load(handle)
                keybag = manifest['BackupKeyBag']
                manifest['BackupKeyBag'] = b'' if name == 'empty' else keybag[:keybag.rfind(b'WPKY')]
                with open(path, 'wb') as handle:
                    plistlib.dump(manifest, handle)
                keys, message = input_type.decrypt_itunes_backup(self.folder, PASSWORD)
                self.assertIsNone(keys)
                self.assertIn('keybag that cannot be read', message)
                with self.assertRaisesRegex(ValueError, 'does not open the backup'):
                    input_type.cli_backup_keys(self.folder, PASSWORD, at_terminal=False)

    def test_a_manifest_that_is_not_a_dictionary_is_not_a_crash(self):
        """ A Manifest.plist whose root is a list used to raise AttributeError when read, in the
        window's detection, on the command line, and again during the run. It is read as one
        that says nothing, the way a Manifest.plist that is not a plist is; with a Manifest.db
        that is not SQLite, the backup is then refused before the run. """
        encrypted_backup(self.folder)
        with open(os.path.join(self.folder, 'Manifest.plist'), 'wb') as handle:
            plistlib.dump(['IsEncrypted', True], handle)
        self.assertFalse(input_type.is_encrypted(self.folder, 'db'))
        self.assertIn('not a SQLite database', input_type.detect([self.folder]).problem)
        with self.assertRaisesRegex(ValueError, 'not a SQLite database'):
            input_type.cli_backup_keys(self.folder, PASSWORD, at_terminal=False)
        keys, message = input_type.decrypt_itunes_backup(self.folder, PASSWORD)
        self.assertIsNone(keys)
        self.assertIn('no key for Manifest.db', message)
        with mock.patch.object(search_files, 'logfunc'):
            self.assertFalse(search_files.get_itunes_backup_encryption(self.folder))


class TestCommandLineRefusals(unittest.TestCase):
    """ ileapp.py refuses before writing anything, says why, and exits 1. """

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        root = pathlib.Path(self.temp.name)
        self.backup, self.output, self.home = root / 'backup', root / 'output', root / 'home'
        for folder in (self.backup, self.output, self.home):
            folder.mkdir()
        encrypted_backup(str(self.backup))

    def tearDown(self):
        self.temp.cleanup()

    def run_tool(self, *extra):
        # A new session has no controlling terminal, so getpass could not reach one even if
        # something still called it: the test cannot hang at a prompt when run from a terminal.
        # HOME is private so the run cannot touch the examiner's history; the user site folder is
        # pinned first, since it is found from HOME.
        environment = dict(os.environ, HOME=str(self.home), PYTHONUSERBASE=site.getuserbase())
        return subprocess.run(
            [sys.executable, str(REPO_ROOT / 'ileapp.py'), '-t', 'itunes',
             '-i', str(self.backup), '-o', str(self.output), *extra],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, check=False,
            start_new_session=True, env=environment)

    def assert_refused(self, result, message):
        transcript = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, transcript)
        self.assertIn(message, transcript)
        self.assertNotIn('Traceback', transcript)
        self.assertEqual(list(self.output.iterdir()), [], 'a refused run left a case folder')

    def test_no_password_and_no_terminal(self):
        self.assert_refused(self.run_tool(), '--itunes_password')

    def test_a_wrong_password(self):
        self.assert_refused(self.run_tool('--itunes_password', 'wrong'), 'does not open the backup')

    def test_a_manifest_db_that_is_not_sqlite_and_not_encrypted(self):
        """ It used to stop in the file search with a traceback in the log and a case folder. """
        with open(self.backup / 'Manifest.plist', 'wb') as handle:
            plistlib.dump({'IsEncrypted': False}, handle)
        self.assert_refused(self.run_tool(), 'not a SQLite database')

    def test_a_profile_that_is_not_one(self):
        profile = self.home / 'not.ilprofile'
        profile.write_text('not json', encoding='utf-8')
        self.assert_refused(self.run_tool('-m', str(profile)), 'not a valid')


class TestFailedRunExitCode(unittest.TestCase):
    """ A run that crunch_artifacts reports as failed exits 1, so a caller can tell. """

    def test_a_failed_run_exits_one(self):
        with tempfile.TemporaryDirectory() as temp:
            source, output = pathlib.Path(temp, 'in'), pathlib.Path(temp, 'out')
            source.mkdir()
            output.mkdir()
            (source / 'file.txt').write_text('x', encoding='utf-8')
            argv = ['ileapp.py', '-t', 'fs', '-i', str(source), '-o', str(output)]
            keep_run_state(self, ileapp)
            with mock.patch.object(sys, 'argv', argv), \
                    mock.patch.object(ileapp, 'crunch_artifacts', return_value=False), \
                    mock.patch.object(ileapp, 'history'), \
                    mock.patch.object(ileapp, 'initialize_lava'), \
                    mock.patch.object(ileapp, 'lava_finalize_output'), \
                    self.assertRaises(SystemExit) as stopped:
                ileapp.main()
            self.assertEqual(stopped.exception.code, 1)


if __name__ == '__main__':
    unittest.main()
