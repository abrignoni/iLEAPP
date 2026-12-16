"""Proton Mail decrypts a store whose keychain store archive has an NSArray root, as on the iphone11_ios17 image, also
after another artifact has called nska_deserialize (which sets ccl_bplist's converter for the whole run), and whose PGP
bodies decrypt to a text, a UTF-8 or a binary literal, with nothing in the body dropped. The structure (archive
classes and keys, plist wrapping, table columns and types) is copied from that image; every key, password, address and
text is an example value."""
import json
import os
import pathlib
import plistlib
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

import ccl_bplist
import nska_deserialize
import pgpy
from Crypto.Cipher import AES
from pgpy.constants import (CompressionAlgorithm, HashAlgorithm, KeyFlags, PubKeyAlgorithm,
                            SymmetricKeyAlgorithm)

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import protonMail as module  # pylint: disable=wrong-import-position

MAIN = bytes(range(32))
PASSWORD = 'example password'


class Context:
    def __init__(self, files):
        self.files = files

    def get_files_found(self):
        return self.files

    @staticmethod
    def get_relative_path(path):
        return pathlib.Path(path).name


def with_main_key(plaintext, iv=b'\x07' * 16):
    return iv + AES.new(MAIN, AES.MODE_CTR, initial_value=iv, nonce=b'').encrypt(plaintext)


def wrapped(value):
    """A value as the store keeps it: a binary plist array of one item, encrypted with the main key."""
    return with_main_key(plistlib.dumps([value], fmt=plistlib.PlistFormat.FMT_BINARY))


def credential_archive(*armored_keys):
    """NSKeyedArchiver archive whose root is an NSArray of ProtonCoreNetworking.AuthCredential, one per key.

    A key may be a (key, password) tuple; a password of None leaves the password out."""
    uid = plistlib.UID
    objects = ['$null', {'NS.objects': [], '$class': uid(2)},
               {'$classname': 'NSArray', '$classes': ['NSArray', 'NSObject']},
               {'$classname': 'ProtonCoreNetworking.AuthCredential',
                '$classes': ['ProtonCoreNetworking.AuthCredential', 'NSObject']}]
    for armored_key in armored_keys:
        armored_key, password = armored_key if isinstance(armored_key, tuple) else (armored_key, PASSWORD)
        fields = {'privateKeyCoderKey': armored_key, 'AuthCredential.Password': password,
                  'AuthCredential.UserID': 'example-user-id', 'AuthCredential.UserName': 'example',
                  'accessTokenCoderKey': 'example-access', 'refreshTokenCoderKey': 'example-refresh',
                  'userIDCoderKey': 'example-user-id', 'passwordKeySalt': 'example-salt'}
        if armored_key is None:
            del fields['privateKeyCoderKey']
        if password is None:
            del fields['AuthCredential.Password']
        credential = {'$class': uid(3)}
        objects[1]['NS.objects'].append(uid(len(objects)))
        objects.append(credential)
        for name, value in fields.items():
            credential[name] = uid(len(objects))
            objects.append(value)
    return plistlib.dumps({'$archiver': 'NSKeyedArchiver', '$version': 100000, '$top': {'root': uid(1)},
                           '$objects': objects}, fmt=plistlib.PlistFormat.FMT_BINARY)


def protected_key():
    key = pgpy.PGPKey.new(PubKeyAlgorithm.RSAEncryptOrSign, 2048)
    key.add_uid(pgpy.PGPUID.new('example', email='example@example.com'),
                usage={KeyFlags.Sign, KeyFlags.EncryptCommunications},
                hashes=[HashAlgorithm.SHA256], ciphers=[SymmetricKeyAlgorithm.AES256],
                compression=[CompressionAlgorithm.Uncompressed])
    key.protect(PASSWORD, SymmetricKeyAlgorithm.AES256, HashAlgorithm.SHA256)
    return key


class ProtonMailDecryptionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = protected_key()

    def setUp(self):
        # nska_deserialize sets ccl_bplist's converter for the whole process; give each test the state it found.
        self.addCleanup(setattr, ccl_bplist, '_object_converter',
                        ccl_bplist._object_converter)  # pylint: disable=protected-access

    @staticmethod
    def armor(key):
        if isinstance(key, tuple):
            return (ProtonMailDecryptionTest.armor(key[0]), key[1])
        return key if key is None or isinstance(key, str) else str(key)

    def store(self, folder, bodies, keys=None):
        plist, db = os.path.join(folder, 'group.ch.protonmail.protonmail.plist'), os.path.join(folder, 'ProtonMail.sqlite')
        archive = plistlib.dumps([credential_archive(*(self.armor(k) for k in (keys or [self.key])))],
                                 fmt=plistlib.PlistFormat.FMT_BINARY)
        with open(plist, 'wb') as f:
            plistlib.dump({'authKeychainStoreKeyProtectedWithMainKey': with_main_key(archive)}, f)
        con = sqlite3.connect(db)
        con.execute('CREATE TABLE ZMESSAGE (Z_PK INTEGER PRIMARY KEY, ZTIME TIMESTAMP, ZBODY VARCHAR, '
                    'ZMIMETYPE VARCHAR, ZTOLIST BLOB, ZREPLYTOS BLOB, ZSENDER BLOB, ZTITLE BLOB, '
                    'ZNUMATTACHMENTS INTEGER)')
        con.execute('CREATE TABLE ZATTACHMENT (Z_PK INTEGER PRIMARY KEY, ZMESSAGE INTEGER, ZFILESIZE INTEGER, '
                    'ZFILENAME BLOB, ZMIMETYPE BLOB, ZHEADERINFO BLOB, ZLOCALURL BLOB, ZKEYPACKET VARCHAR)')
        person = json.dumps({'Address': 'a@example.com', 'Name': 'A'})
        for pk, body in enumerate(bodies, 1):
            body, recipient = body if isinstance(body, tuple) else (body, self.key)
            con.execute('INSERT INTO ZMESSAGE VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)',
                        (pk, 700000000.0 + pk, str(recipient.pubkey.encrypt(body)), 'text/html',
                         wrapped(json.dumps([{'Address': 'b@example.com', 'Name': 'B'}])), None,
                         wrapped(person), wrapped(f'Subject {pk}')))
        con.commit()
        con.close()
        return [plist, db]

    def run_on(self, bodies, log=None, keys=None):
        with tempfile.TemporaryDirectory() as folder:
            files = self.store(folder, bodies, keys)
            with mock.patch.object(module, '_keychain_values', return_value={b'NoneProtection': MAIN}), \
                    mock.patch.object(module, 'logfunc') as logfunc:
                _, rows, _ = module.protonMail.__wrapped__(Context(files))
        if log is not None:
            log.extend(call.args[0] for call in logfunc.call_args_list)
        return rows

    def test_text_and_binary_literal_bodies(self):
        rows = self.run_on([pgpy.PGPMessage.new('Hello'),
                            pgpy.PGPMessage.new(bytearray('Caffè &amp; tè'.encode('utf-8')), format='b')])
        self.assertEqual([(r[1], r[2], r[4], r[5]) for r in rows],
                         [('a@example.com A', 'b@example.com B', 'Subject 1', 'Hello'),
                          ('a@example.com A', 'b@example.com B', 'Subject 2', 'Caffè & tè')])

    def test_non_ascii_bodies_in_every_literal_form(self):
        # Capitals with accents, sharp s, curly quotes, a long dash and an emoji: their UTF-8 bytes include
        # 0x80 to 0x9F, which a cp1252 round trip drops.
        text = '\u00c9t\u00e9 \u00d6l Stra\u00dfe \u201cquoted\u201d \u2013 done \U0001F600'
        log = []
        rows = self.run_on([pgpy.PGPMessage.new(text, format='t'),
                            pgpy.PGPMessage.new(text, format='u'),
                            pgpy.PGPMessage.new('Caff\u00e8 &amp; t\u00e8', format='u'),
                            pgpy.PGPMessage.new('\u00c3\u00a9', format='u'),
                            pgpy.PGPMessage.new(bytearray(text.encode('utf-8')), format='b')], log)
        self.assertEqual([r[5] for r in rows], [text, text, 'Caff\u00e8 & t\u00e8', '\u00c3\u00a9', text])
        self.assertEqual(log, [])

    def test_binary_body_that_is_not_utf8_keeps_every_byte(self):
        raw = b'Caff\xe8 \xd6l \x81\x9d end'
        log = []
        rows = self.run_on([pgpy.PGPMessage.new(bytearray(raw), format='b')], log)
        self.assertEqual([r[5] for r in rows], [raw.decode('latin-1')])
        self.assertEqual(len(rows[0][5]), len(raw))
        self.assertEqual(log, ['Proton Mail: a message body is not valid UTF-8; reported with each byte as '
                               'one Latin-1 character'])

    def test_every_stored_credential_key_is_tried(self):
        other = protected_key()
        rows = self.run_on([pgpy.PGPMessage.new('First'), (pgpy.PGPMessage.new('Second'), other)],
                           keys=[self.key, other])
        self.assertEqual([r[5] for r in rows], ['First', 'Second'])

    def test_a_credential_without_a_usable_key_is_skipped(self):
        log = []
        rows = self.run_on([pgpy.PGPMessage.new('Kept')], log, keys=[None, 'not a key', self.key])
        self.assertEqual([r[5] for r in rows], ['Kept'])
        self.assertEqual(log, ['Proton Mail: a stored credential has no private key; skipped',
                               'Proton Mail: a stored credential key could not be read; skipped'])

    def test_a_password_that_does_not_open_its_key_moves_on(self):
        log = []
        rows = self.run_on([pgpy.PGPMessage.new('Kept')], log,
                           keys=[(self.key, ''), (self.key, 'wrong'), (self.key, None), self.key])
        self.assertEqual([r[5] for r in rows], ['Kept'])
        self.assertEqual(log, [])

    def test_a_body_no_key_opens_keeps_its_row(self):
        log = []
        rows = self.run_on([(pgpy.PGPMessage.new('Hidden'), protected_key()), pgpy.PGPMessage.new('Shown')], log)
        self.assertEqual([(r[4], r[5]) for r in rows], [('Subject 1', '<Not Decrypted>'), ('Subject 2', 'Shown')])
        self.assertEqual(log, ['Proton Mail: a message body could not be decrypted with any stored credential key'])

    def test_after_nska_deserialize_ran(self):
        nska_deserialize.deserialize_plist_from_string(credential_archive('x'))
        rows = self.run_on([pgpy.PGPMessage.new('Hello')])
        self.assertEqual([r[5] for r in rows], ['Hello'])


if __name__ == '__main__':
    unittest.main()
