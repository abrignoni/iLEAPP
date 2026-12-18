__artifacts_v2__ = {
    "protonMail": {
        "name": "Proton Mail - Decrypted Emails",
        "description": "Proton Mail emails. Sender, To recipients, title and attachment names are decrypted with "
                       "the main key from the device keychain (passed with --keychain, found in the extraction, or "
                       "placed in scripts/keychain/). PGP bodies are decrypted with the stored credential keys when "
                       "one of them opens the message; a body that no key opens is reported as <Not Decrypted>. "
                       "Attachment decryption is code present and was not exercised on the tested images.",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2026-06-23",
        "last_update_date": "2026-12-18",
        "requirements": "pgpy, pycryptodome, nska_deserialize; a decrypted keychain",
        "category": "Email",
        "notes": "Decryption requires a decrypted device keychain holding the Proton Mail main key (account "
                 "NoneProtection): the keychain passed with --keychain or found in the extraction "
                 "(scripts/ios_keychain.py), else the first plist by name in scripts/keychain/. That plist is "
                 "also used when it holds both keys and the other keychain holds only the main key. Without "
                 "the main key the artifact reports no rows regardless of the data present. The encrypted "
                 "credential store (authKeychainStoreKeyProtectedWithMainKey) is read from the application "
                 "plist group.ch.protonmail.protonmail.plist. When that plist is present and lacks the key, the "
                 "keychain is searched for it. No tested image had the key in the keychain. When the application plist "
                 "or ProtonMail.sqlite is absent, or neither the plist nor the keychain holds "
                 "authKeychainStoreKeyProtectedWithMainKey, the artifact reports no rows. On "
                 "iphone11_ios17 the keychain found in the extraction holds the main key, the application "
                 "plist holds authKeychainStoreKeyProtectedWithMainKey, and the main-key and PGP body "
                 "decryption ran (5 PGP bodies decrypted). There no attachment row has ZLOCALURL, so "
                 "Attachment is empty on every row; files under tmp/attachments are present in that extraction "
                 "and are not linked to a row, and the same holds on abe_ios16. Columns absent from a store's schema "
                 "generation are read as empty instead of failing the whole query. ZISENCRYPTED is absent from "
                 "both stores that produced rows (abe_ios16 and iphone11_ios17). No model version in the "
                 "ios-mail commit cited below (2.0.0 to 2.0.15) has an isEncrypted attribute. The abe_ios16 "
                 "store records model 1.11.0, which is not in that commit. The ZISENCRYPTED (as stored) column "
                 "was empty on every tested row. The meaning of a value in it is not established. The artifact needs group.ch.protonmail.protonmail.plist and "
                 "a ProtonMail.sqlite. When more than one ProtonMail.sqlite is matched, only the last one found "
                 "is read. Stores of other Proton Mail app groups were not examined. Neither tested image has a "
                 "group.me.proton.mail folder. A body holding a PGP message, and attachments, are decrypted with the PGP "
                 "keys of the credentials in the credential store, each tried in turn; a credential with no private key, "
                 "or whose key cannot be read, is skipped and logged. A body none of them "
                 "decrypts is reported as <Not Decrypted>, the log says so, and the row's other columns are "
                 "kept; on abe_ios16 no stored key decrypted either of the 2 message bodies (13 rows). HTML "
                 "character references in a decrypted body are converted to their characters. A decrypted body "
                 "that is not valid UTF-8 is shown with each byte as one Latin-1 character, and the log says "
                 "so; that was not seen on the tested images. A body with no PGP header is reported as stored. "
                 "An empty Body is the stored value: the store holds no body text for that message. On "
                 "iphone11_ios17 that is 11 of 16 messages, all with ZISDETAILDOWNLOADED = 0 in the store; the "
                 "module does not report that flag, and its meaning is not established here. "
                 "Sender, To recipients, reply-to, title, attachment names and attachment MIME types are "
                 "decrypted with the main key from the keychain. The CC and BCC lists (ZCCLIST, ZBCCLIST) are "
                 "not read, so To Recipients is not the full recipient list; on both tested stores every CC and "
                 "BCC value had the same short length, and their content was not decrypted. A sender or title "
                 "that cannot be decoded is shown as <Not Decoded>. A reply-to, attachment name or attachment "
                 "MIME type that cannot be decoded is shown empty, the same as a message that has none. "
                 "<Not Decoded> was not seen on the tested images. A message with more than one attachment "
                 "appears once per attachment. Attachment columns come from ZATTACHMENT rows joined to the "
                 "message. A message with no ZATTACHMENT row has empty attachment columns even when its stored "
                 "attachment count (ZNUMATTACHMENTS) is above zero: that was the case for 5 messages on "
                 "iphone11_ios17. On abe_ios16 the message with 12 ZATTACHMENT rows has a stored count of 0. The "
                 "stored count is not reported. A To list that cannot be decoded, or a NULL body, stops the "
                 "artifact and it reports no rows; neither was seen on the tested images. Timestamp is ZMESSAGE.ZTIME, read as seconds since 2001-01-01 "
                 "UTC. time is a Date attribute in every model version in the app's data model at ProtonMail "
                 "ios-mail 4.22.1 (2.0.0 to 2.0.15; current version "
                 "https://github.com/ProtonMail/ios-mail/blob/86a2208dc8bbdb7d1aa35a32520ab61713ee18e3/ProtonMail/ProtonMail/Models/APP_share/CoreData/ProtonMail.xcdatamodeld/2.0.14.xcdatamodel/contents). "
                 "The iphone11_ios17 store records model 2.0.14. The abe_ios16 store records model 1.11.0, "
                 "which is not in that commit; there ZTIME is declared TIMESTAMP. Which event the time marks is not established. The "
                 "reading was not checked against known data.",
        "paths": ('*/group.ch.protonmail.protonmail.plist', '*/ProtonMail.sqlite*',
                  '*/Containers/Data/Application/*/tmp/attachments/*'),
        "output_types": "standard",
        "artifact_icon": "mail",
        "sample_data": {
            "hickman_ios13": "iOS 13.3.1 | 0 rows (store holds 7 messages, reachable only with the WAL; no decrypted keychain available)",
            "hickman_ios14": "iOS 14.3 | 0 rows (store present; no decrypted keychain available)",
            "abe_ios16": "iOS 16.5 | 13 rows (2 messages, reachable only with the WAL; keychain found in the extraction; both bodies reported as <Not Decrypted>)",
            "felix23_ios16": "iOS 16.5 | 0 rows (keychain found in the extraction; authKeychainStoreKeyProtectedWithMainKey in neither the application plist nor the keychain)",
            "iphone11_ios17": "iOS 17.3 | 24 rows (16 messages: 11 attachment rows from 3 messages, 13 messages without a ZATTACHMENT row; keychain found in the extraction)",
            "felix_ios17": "iOS 17.6.1 | 0 rows (keychain found in the extraction; ZMESSAGE is empty)",
        }
    }
}

import html
import json
import os
import plistlib
from base64 import b64decode
from pathlib import Path

import nska_deserialize
import pgpy
from Crypto.Cipher import AES

from scripts.ios_keychain import active_keychain_path, find_keychain_secrets
from scripts.ilapfuncs import (artifact_processor, get_sqlite_db_records,
                               check_in_embedded_media, convert_cocoa_core_data_ts_to_utc, logfunc,
                               null_absent_columns)

_DECODE_ERRORS = (KeyError, ValueError, TypeError, IndexError, plistlib.InvalidFileException)
_IV_SIZE = 16

_QUERY = '''SELECT
    ZMESSAGE.ZTIME, ZMESSAGE.ZBODY, ZMESSAGE.ZMIMETYPE, ZMESSAGE.ZTOLIST, ZMESSAGE.ZREPLYTOS,
    ZMESSAGE.ZSENDER, ZMESSAGE.ZTITLE, ZMESSAGE.ZISENCRYPTED, ZMESSAGE.ZNUMATTACHMENTS,
    ZATTACHMENT.ZFILESIZE, ZATTACHMENT.ZFILENAME, ZATTACHMENT.ZMIMETYPE, ZATTACHMENT.ZHEADERINFO,
    ZATTACHMENT.ZLOCALURL, ZATTACHMENT.ZKEYPACKET
    FROM ZMESSAGE
    LEFT JOIN ZATTACHMENT ON ZMESSAGE.Z_PK = ZATTACHMENT.ZMESSAGE'''


def _build_keychain_values(plist):
    """Collect the protonmail keychain account -> v_Data entries from the keychain plist."""
    values = {}
    rows = plist if isinstance(plist, list) else [dd for d in plist for dd in plist[d]]
    for dd in rows:
        if isinstance(dd, dict) and 'svce' in dd and 'protonmail' in str(dd['svce']):
            values[dd['acct']] = dd['v_Data']
    return values


def _keychain_values():
    """account -> secret of the Proton Mail keychain entries: from the keychain passed with --keychain or found in
    the extraction when it holds both keys, else from a plist placed in scripts/keychain/ when that plist holds both
    or the keychain lacks the main key (NoneProtection), else the keychain's main key alone; empty when neither has
    them."""
    main, auth = b'NoneProtection', b'authKeychainStoreKeyProtectedWithMainKey'
    active = {}
    path = active_keychain_path()
    if path:
        for account in (main, auth):
            found = find_keychain_secrets(path, account=account.decode(), service='protonmail')
            if found:
                active[account] = found[0]
        if main in active and auth in active:
            return active
    legacy = {}
    keychain_dir = Path(__file__).parents[1].joinpath('keychain')
    for name in sorted(os.listdir(keychain_dir)) if keychain_dir.is_dir() else []:
        if name.endswith('plist'):
            try:
                with open(keychain_dir.joinpath(name), 'rb') as f:
                    legacy = _build_keychain_values(plistlib.load(f))
            except (OSError, *_DECODE_ERRORS) as ex:
                logfunc(f'Proton Mail: scripts/keychain/{name} not read ({type(ex).__name__})')
            break
    if main not in active or (main in legacy and auth in legacy):
        return legacy
    return active


def _body_text(message):
    """The text of a decrypted body, with no bytes dropped. pgpy's .message decodes a text ('t') literal
    as Latin-1 and a UTF-8 ('u') literal as UTF-8, and returns any other literal as bytes (PGPy 0.6.0,
    LiteralData.contents), so the literal's own bytes are read instead and decoded as UTF-8 whatever the format
    says. Bytes that are not valid UTF-8 are shown one Latin-1 character per byte."""
    raw = bytes(message._message._contents)  # pylint: disable=protected-access
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        logfunc('Proton Mail: a message body is not valid UTF-8; reported with each byte as one Latin-1 character')
        return raw.decode('latin-1')


@artifact_processor
def protonMail(context):
    data_headers = (('Timestamp', 'datetime'), 'Sender', 'To Recipients', 'Reply To', 'Title',
                    'Body', 'Message MIME Type', 'ZISENCRYPTED (as stored)', 'Attachment File Size (as stored)',
                    ('Attachment', 'media'), 'Decrypted Attachment Filename', 'Attachment MIME Type')
    data_list = []

    plist_name = db_name = ''
    files = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        files.append(file_found)
        if 'group.ch.protonmail.protonmail.plist' in file_found:
            plist_name = file_found
        elif file_found.endswith('ProtonMail.sqlite'):
            db_name = file_found
    if not (plist_name and db_name):
        logfunc("Proton Mail plist or database not found")
        return data_headers, data_list, '\n'.join(
            context.get_relative_path(p) for p in (plist_name, db_name) if p)

    keychain_values = _keychain_values()
    try:
        main_key = keychain_values[b'NoneProtection']
    except KeyError:
        logfunc("Proton Mail main key (NoneProtection) not found in the keychain passed with --keychain, found "
                "in the extraction or placed in scripts/keychain/")
        return data_headers, data_list, context.get_relative_path(db_name)

    def decrypt_with_main_key(encrypted):
        iv = encrypted[:_IV_SIZE]
        cipher = AES.new(main_key, AES.MODE_CTR, initial_value=iv, nonce=b'')
        return cipher.decrypt(encrypted[_IV_SIZE:])

    with open(plist_name, 'rb') as p:
        prefplist = plistlib.load(p)
    enc_val = prefplist.get('authKeychainStoreKeyProtectedWithMainKey', 'empty')
    if enc_val == 'empty':
        enc_val = keychain_values.get(b'authKeychainStoreKeyProtectedWithMainKey')
    if not enc_val or enc_val == 'empty':
        logfunc('Decryption key not found in the keychain or the application plist.')
        return data_headers, data_list, context.get_relative_path(db_name)

    # The archive's root is an NSArray of AuthCredential; each one carries a key and its password.
    credentials = nska_deserialize.deserialize_plist_from_string(
        plistlib.loads(decrypt_with_main_key(enc_val))[0])
    # The app writes credentials without a private key too, so a credential is skipped, never fatal.
    keys = []
    for credential in credentials:
        armored = credential.get('privateKeyCoderKey') if isinstance(credential, dict) else None
        if not isinstance(armored, str) or not armored:
            logfunc('Proton Mail: a stored credential has no private key; skipped')
            continue
        try:
            password = credential.get('AuthCredential.Password')
            keys.append((pgpy.PGPKey.from_blob(armored)[0], password if isinstance(password, str) else ''))
        except _DECODE_ERRORS + (pgpy.errors.PGPError,):
            logfunc('Proton Mail: a stored credential key could not be read; skipped')

    def decrypt_with_keys(message):
        for key, pwd_key in keys:
            try:
                with key.unlock(pwd_key):
                    return key.decrypt(message)
            # PGPDecryptionError (a password that does not open the key) is not a PGPError subclass.
            except (pgpy.errors.PGPError, pgpy.errors.PGPDecryptionError):
                continue
        return None

    def decrypt_message(encm):
        if '-----BEGIN PGP MESSAGE-----' in encm:
            decrypted = decrypt_with_keys(pgpy.PGPMessage.from_blob(encm))
            if decrypted is None:
                logfunc('Proton Mail: a message body could not be decrypted with any stored credential key')
                return '<Not Decrypted>'
            return html.unescape(_body_text(decrypted))
        return encm

    def decrypt_attachment_bytes(proton_path, key_packet, encfilename):
        att = None
        for root_dir, _, names in os.walk(proton_path):
            for fname in names:
                if encfilename in fname:
                    att = os.path.join(root_dir, fname)
                    break
            if att:
                break
        if not att:
            return None
        with open(att, 'rb') as attfh:
            buf = b64decode(key_packet) + attfh.read()
        decrypted = decrypt_with_keys(pgpy.PGPMessage.from_blob(buf))
        if decrypted is None:
            logfunc('Proton Mail: an attachment could not be decrypted with any stored credential key')
            return None
        return decrypted.message

    for row in get_sqlite_db_records(db_name, null_absent_columns(db_name, _QUERY)):
        aggregatorto = aggregatorfor = ''
        decryptedtime = convert_cocoa_core_data_ts_to_utc(row[0])
        decryptedbody = decrypt_message(row[1])
        mime = row[2]

        to = json.loads(plistlib.loads(decrypt_with_main_key(row[3]))[0])
        aggregatorto = '; '.join(f"{r['Address']} {r['Name']}" for r in to)
        try:
            replyto = json.loads(plistlib.loads(decrypt_with_main_key(row[4]))[0])
            aggregatorfor = '; '.join(f"{r['Address']} {r['Name']}" for r in replyto)
        except _DECODE_ERRORS:
            aggregatorfor = ''
        try:
            sender = json.loads(plistlib.loads(decrypt_with_main_key(row[5]))[0])
            sender_info = f"{sender['Address']} {sender['Name']}"
        except _DECODE_ERRORS:
            sender_info = '<Not Decoded>'
        try:
            title = plistlib.loads(decrypt_with_main_key(row[6]))[0]
        except _DECODE_ERRORS:
            title = '<Not Decoded>'

        isencrypted = row[7]
        file_size = row[9]
        try:
            decfilename = plistlib.loads(decrypt_with_main_key(row[10]))[0]
        except _DECODE_ERRORS:
            decfilename = ''
        try:
            att_mimetype = plistlib.loads(decrypt_with_main_key(row[11]))[0]
        except _DECODE_ERRORS:
            att_mimetype = ''

        attachment_ref = ''
        if row[13]:
            try:
                objects = plistlib.loads(row[13])['$objects']
                encfilename = objects[2].split('/')[-1]
                guidi = objects[2].split('/')[-4]
            except _DECODE_ERRORS:
                encfilename = guidi = ''
            proton_path = ''
            if guidi:
                for match in files:
                    if f'/Data/Application/{guidi}/tmp/attachments' in match:
                        proton_path = match.split('/attachments')[0]
                        break
                    if f'\\Data\\Application\\{guidi}\\tmp\\attachments' in match:
                        proton_path = match.split('\\attachments')[0]
                        break
            if proton_path and encfilename:
                decbytes = decrypt_attachment_bytes(proton_path, row[14], encfilename)
                if decbytes:
                    attachment_ref = check_in_embedded_media(db_name, bytes(decbytes),
                                                             decfilename or encfilename)

        data_list.append((decryptedtime, sender_info, aggregatorto, aggregatorfor, title,
                          decryptedbody, mime, isencrypted, file_size, attachment_ref, decfilename,
                          att_mimetype))

    return data_headers, data_list, context.get_relative_path(db_name)
