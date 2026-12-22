"""
What the source is, named as the -t option of the command line names it, and the keys of an
encrypted iTunes backup.
"""

import getpass
import hashlib
import os
import plistlib
import re
import struct
import sys
from collections import namedtuple
from xml.parsers.expat import ExpatError

from Crypto.Cipher import AES

from leapp_functions import leapp
from scripts.filetype import guess_mime
from scripts.ilapfuncs import logfunc
from scripts.raw_image import (RAW_IMAGE_SUFFIXES, logical_among, logical_refusal,
                               names_an_image_folder, names_raw_images)
from scripts.vendor import qnxprobe

Detected = namedtuple("Detected", "kind label note problem encrypted", defaults=("", "", False))

NO_ANSWER = Detected("", "No answer", problem="Its drive does not answer: it may be disconnected.")
LOOKING = Detected("", "Looking at the source", note="Waiting for its drive to answer.")

LABELS = {"fs": "Folder of extracted files", "tar": "tar archive", "gz": "tar.gz archive",
          "zip": "zip archive", "raw": "Raw disk image", "iva": "Berla iVe export", "ram": "RAM dump"}
SUPPORTED = frozenset(leapp.input_types)

# A RAM dump of a phone: one file of at least this size, with no partition table or volume at
# its start, whose memory is full of arm64 kernel addresses (8-byte words with their top 24 bits
# set). In 512 pages spread over the file, the five phone dumps tested held 5.8 to 15 such words
# per page that is not all zeros, and 26 disk images at most 1.4. Looked for only by a LEAPP that
# reads RAM dumps ("ram").
RAM_MIN_SIZE = 512 << 20
RAM_SAMPLE_PAGES = 512
RAM_MIN_ADDRESSES = 1000
RAM_ADDRESSES_PER_PAGE = 3

# The archives known by their first bytes, and the input type that reads each of them
CONTENT_KINDS = {"application/zip": "zip", "application/x-tar": "tar",
                 "application/gzip": "gz", "application/x-xz": "tar"}

# The names qnxprobe gives to the formats it recognises, as an examiner knows them
FORMAT_NAMES = {"EWF": "E01", "EWF2": "Ex01", "UDIF": "DMG", "DMG_ENCRYPTED": "encrypted DMG",
                "SPARSEIMAGE": "sparse image", "SPARSEBUNDLE": "sparse bundle",
                "AD_ENCRYPTED": "encrypted AD1"}


def detect(paths, supported=SUPPORTED, single_file=False):
    """
    Detect the file type. Nothing is opened beyond the first bytes of a file, except that a
    LEAPP that reads RAM dumps reads 512 pages spread over a disk image to tell one.
    Args:
        paths (list): the paths of the source field, several for the images of a RAID set.
        supported (frozenset): the -t values this LEAPP reads.
        single_file (bool): one file is to be read as it is (-t file), if this LEAPP can.
    Returns:
        Detected, or None when there is no path.
    """
    paths = [path for path in paths if path]
    if not paths:
        return None
    if len(paths) > 1:
        return detect_images(paths)
    path = paths[0]
    if not os.path.exists(path):
        return Detected("", "Not found", problem="This file or folder does not exist.")
    if names_an_image_folder(path):
        return detect_image(path)
    if os.path.isdir(path):
        return detect_folder(path, supported)
    return detect_one_file(path, supported, single_file)


def detect_images(paths):
    """ Several files: they are read together only as the disk images of a RAID set. """
    for path in paths:
        if not os.path.isfile(path) and not names_an_image_folder(path):
            return Detected("", "Not found", problem=f"{path} does not exist.")
    if not names_raw_images(paths):
        return Detected("", "Several files", problem="Several files are read together only as "
                        "disk images, the member images of a RAID set.")
    logical = logical_among(paths)
    if logical is not None:
        return Detected("", "Several files", problem=logical_refusal(logical))
    return Detected("raw", f"{len(paths)} disk images", note="Read together, as a RAID set.")


def detect_image(path):
    """ A disk image, with the name of its format when the first bytes give it. """
    try:
        found = qnxprobe.acquisition_format(path)
    except OSError as error:
        return unreadable(error)
    if found is None:
        return Detected("raw", LABELS["raw"])
    if found in ("L01", "Lx01", "AD1"):
        return Detected("raw", f"Logical evidence ({found})")
    return Detected("raw", f"Disk image ({FORMAT_NAMES.get(found, found)})")


def detect_folder(path, supported):
    """ An iPhone or iPad backup, or else a folder of extracted files. """
    kind = backup_type(path)
    if kind and not ("itunes" in supported and backup_under_own_names(path, kind)):
        return detect_backup(path, kind, supported)
    try:
        empty = not os.listdir(path)
    except OSError as error:
        return unreadable(error)
    if empty:
        return Detected("", "Empty folder", problem="This folder holds nothing to parse.")
    if kind:
        return Detected("fs", LABELS["fs"], "It holds the Manifest.db of a backup, but its files are under "
                        "their own names, so it is not read as an iTunes backup.")
    return Detected("fs", LABELS["fs"])


def backup_under_own_names(path, kind):
    """ Whether a folder with a Manifest.db holds other folders and none of those a backup keeps
    its files in, named with the first two digits of their hashes. Some tools write a backup's
    files under their own names and leave Manifest.db beside them. """
    if kind != "db":
        return False
    try:
        with os.scandir(path) as entries:
            folders = [entry.name for entry in entries if entry.is_dir()]
    except OSError:
        return False
    return bool(folders) and not any(re.fullmatch("[0-9a-fA-F]{2}", name) for name in folders)


def detect_backup(path, kind, supported):
    """ An iTunes or Finder backup, "db" or the older "mbdb" kind: only iLEAPP reads them. """
    label = "iTunes backup" if kind == "db" else "Legacy iTunes backup"
    if "itunes" not in supported:
        return Detected("", label, problem=f"iLEAPP reads iPhone and iPad backups, {leapp.name} does not.")
    if not is_encrypted(path, kind):
        if kind == "db" and not manifest_db_is_sqlite(path):
            # Encrypted, with a Manifest.plist that does not say so, or damaged: neither is read
            return Detected("", label, problem="Manifest.db is not a SQLite database and Manifest.plist "
                            "does not say the backup is encrypted, so it cannot be read.")
        return Detected("itunes", label)
    if kind == "mbdb":
        return Detected("", f"{label}, encrypted", problem="iTunes Legacy Encrypted Backup not supported",
                        encrypted=True)
    return Detected("itunes", f"{label}, encrypted", encrypted=True)


def backup_type(path):
    """ "db" for a backup of iOS 10 or later, "mbdb" for an older one, "" for any other folder. """
    for name, kind in (("Manifest.db", "db"), ("Manifest.mbdb", "mbdb")):
        if os.path.exists(os.path.join(path, name)):
            return kind
    return ""


def is_encrypted(path, kind):
    """ Whether the backup is encrypted, as Manifest.plist says. """
    try:
        with open(os.path.join(path, "Manifest.plist"), "rb") as manifest:
            content = plistlib.load(manifest)
    except (OSError, ValueError, ExpatError):  # missing, or not a plist
        return False
    if not isinstance(content, dict):  # a plist, but not the dictionary a backup writes
        return False
    encrypted = bool(content.get("IsEncrypted"))
    if encrypted and kind == "db":
        return not manifest_db_is_sqlite(path)
    return encrypted


def manifest_db_is_sqlite(path):
    """ Whether the Manifest.db of a backup folder is a SQLite database, as it is unless the
    backup is encrypted. One that cannot be read is not. """
    try:
        return guess_mime(os.path.join(path, "Manifest.db")) == "application/x-sqlite3"
    except OSError:
        return False


def keybag_classes(keybag):
    """ The protection classes of a backup keybag, and the salts and iteration counts of the
    backup password, which the keybag holds before its first class.
    Args:
        keybag (bytes): BackupKeyBag of Manifest.plist, a run of 4-byte tag, 4-byte big-endian
            length, value.
    Returns:
        tuple: ({class number: {tag: value}}, {"SALT", "ITER", "DPSL", "DPIC": value}).
    """
    classes, current, password = {}, {}, {}
    first_uuid = True
    index = 0
    while index < len(keybag):
        tag = keybag[index:index + 4]
        length = int.from_bytes(keybag[index + 4:index + 8], byteorder="big")
        value = keybag[index + 8:index + 8 + length]
        index += 8 + length
        if tag == b"UUID":
            # The first one names the keybag, each later one starts a class
            if not first_uuid:
                if current:
                    classes[current["CLAS"]] = current
                current = {}
            first_uuid = False
        elif tag in (b"CLAS", b"KTYP"):
            current[tag.decode()] = int.from_bytes(value, byteorder="big")
        elif tag in (b"ITER", b"DPIC"):
            password[tag.decode()] = int.from_bytes(value, byteorder="big")
        elif tag in (b"SALT", b"DPSL"):
            password[tag.decode()] = value
        elif tag == b"WPKY" or (tag == b"WRAP" and current):
            current[tag.decode()] = value
    classes[current["CLAS"]] = current
    return classes, password


def unwrap(key, wrapped):
    """ AES key unwrap (RFC 3394). Raises ValueError when key is not the one that wrapped it. """
    return AES.new(key, AES.MODE_KW).unseal(wrapped)


def log_backup_password(passcode):
    """ The line of the log that records the password of an encrypted backup, in clear. """
    logfunc(f"Manifest.db was successfully decrypted with passcode {passcode}")


def decrypt_itunes_backup(directory, passcode):
    """
    Decrypt the keys of an encrypted iTunes backup with its password.
    Manifest.plist holds the keybag, whose protection class keys are wrapped with a key derived
    from the password (PBKDF2), and the key of Manifest.db, wrapped with one of those classes.
    Args:
        directory (str): the backup folder, holding Manifest.plist.
        passcode (str): the password set when the backup was encrypted.
    Returns:
        tuple: ((protection classes with their "Unwrapped" key, Manifest.db key),
            "Decryption successful"), or (None, "No password provided"), (None, "Incorrect
            password"), (None, "Could not find protection class for Manifest.db"), (None,
            "Manifest.plist holds no key for Manifest.db or no keybag"), or (None,
            "Manifest.plist holds a keybag that cannot be read").
    """
    with open(os.path.join(directory, "Manifest.plist"), "rb") as manifest_file:
        manifest = plistlib.load(manifest_file)
    if not isinstance(manifest, dict):  # a plist, but not the dictionary a backup writes
        manifest = {}
    manifest_key = manifest.get("ManifestKey")
    keybag = manifest.get("BackupKeyBag")
    if not isinstance(manifest_key, bytes) or len(manifest_key) < 4 or not isinstance(keybag, bytes):
        return None, "Manifest.plist holds no key for Manifest.db or no keybag"
    manifest_key_class = int.from_bytes(manifest_key[0:4], byteorder="little")
    try:
        classes, password = keybag_classes(keybag)
    except KeyError:
        classes = {}
    if not classes or any("WPKY" not in protection_class for protection_class in classes.values()):
        return None, "Manifest.plist holds a keybag that cannot be read"

    try:
        initial_key = hashlib.pbkdf2_hmac("sha256", str.encode(passcode),
                                          password.get("DPSL", ""), password.get("DPIC", 0))
        key = hashlib.pbkdf2_hmac("sha1", initial_key, password.get("SALT", ""),
                                  password.get("ITER", 0), dklen=32)
    except TypeError:
        return None, "No password provided"

    for protection_class in classes.values():
        try:
            protection_class["Unwrapped"] = unwrap(key, protection_class["WPKY"])
        except ValueError:
            logfunc("Could not unwrap a protection class key, likely due to an incorrect passcode. "
                    "Exiting.")
            return None, "Incorrect password"

    if manifest_key_class not in classes:
        logfunc("Did not find the right protection class to decrypt Manifest.db. Exiting.")
        return None, "Could not find protection class for Manifest.db"

    manifest_db_key = unwrap(classes[manifest_key_class]["Unwrapped"], manifest_key[4:])
    log_backup_password(passcode)
    return (classes, manifest_db_key), "Decryption successful"


def cli_backup_keys(directory, password=None, at_terminal=False, ask=getpass.getpass):
    """
    Open an iTunes backup for a command line run, before the run creates its output folder.
    An encrypted backup is opened with the password given, or one typed at a terminal (three
    tries; an end of input, Ctrl-D, gives up). With neither, or when the backup cannot be read
    as one, this refuses.
    Args:
        directory (str): the backup folder.
        password (str): the value of --itunes_password, or None.
        at_terminal (bool): whether a password may be asked for.
        ask: reads a password without showing it.
    Returns:
        tuple: (the keys as decrypt_itunes_backup returns them, the password) for an encrypted
        backup, None for one that is not encrypted.
    Raises:
        ValueError: with the message to show when the backup cannot be opened.
    """
    kind = backup_type(directory)
    if not kind:
        raise ValueError('Input folder is not a valid iTunes backup!')
    detected = detect_backup(directory, kind, ("itunes",))
    if detected.problem:
        raise ValueError(detected.problem)
    if not detected.encrypted:
        return None
    if password:
        keys, message = _open_backup(directory, password)
        if keys:
            return keys, password
        raise ValueError(f'The password given with --itunes_password does not open the backup ({message}).')
    if not at_terminal:
        raise ValueError('The iTunes backup is encrypted and opens only with its password; give it '
                         'with --itunes_password, or run at a terminal to be asked for it.')
    for _ in range(3):
        try:
            typed = ask('iTunes Backup password: ')
        except EOFError:
            raise ValueError('No password was typed for the iTunes backup.') from None
        keys, message = _open_backup(directory, typed)
        if keys:
            return keys, typed
        print(f'{message}.', file=sys.stderr)
    raise ValueError('None of the passwords typed opens the iTunes backup.')


def _open_backup(directory, password):
    """ decrypt_itunes_backup, with a Manifest.plist that cannot be read as a refusal. """
    try:
        return decrypt_itunes_backup(directory, password)
    except (OSError, ValueError, ExpatError) as error:
        raise ValueError(f'The iTunes backup could not be opened: {error}') from None


def detect_export(path, supported):
    """ A Berla iVe export, a zip that holds another: only VLEAPP reads them. """
    if "iva" not in supported:
        return Detected("", LABELS["iva"], problem=f"VLEAPP reads Berla iVe exports, {leapp.name} does not.")
    try:
        zipped = guess_mime(path) == "application/zip"
    except OSError as error:
        return unreadable(error)
    note = "" if zipped else "Its content does not look like a zip archive, which an export is."
    return Detected("iva", LABELS["iva"], note)


def kind_by_name(path):
    """ The input type that the extension of a file stands for, or None. """
    name = os.path.basename(path).lower()
    if name.endswith((".tar", ".tar.xz")):
        return "tar"
    if name.endswith((".gz", ".tgz")):
        return "gz"
    if name.endswith(".zip"):
        return "zip"
    suffix = name.rpartition(".")[2]
    # A numbered segment of a split image: .001, .002...
    if suffix in RAW_IMAGE_SUFFIXES or (suffix.isascii() and suffix.isdigit()):
        return "raw"
    return None


def detect_one_file(path, supported, single_file):
    """ A file read as it is (-t file), a Berla iVe export, or else an archive or a disk image. """
    if single_file and "file" in supported:
        return detect_single_file(path)
    if path.lower().endswith(".iva"):
        return detect_export(path, supported)
    looks = detect_file(path)
    if (looks.kind == "raw" or looks.label == "Unknown file") and "ram" in supported and is_ram_dump(path):
        return Detected("ram", LABELS["ram"], "It has no partition table and is full of arm64 kernel "
                        "addresses. Only the artifacts made for RAM dumps read it.")
    return looks


def is_ram_dump(path):
    """ True for a file that looks like a RAM dump of a phone (see RAM_MIN_SIZE). A disk image
    has a partition table or a volume at its start; a RAM dump has neither. """
    try:
        size = os.path.getsize(path)
        if size < RAM_MIN_SIZE or qnxprobe.acquisition_format(path) is not None:
            return False
        with open(path, "rb") as source:
            head = source.read(8192)
            if (head[510:512] == b"\x55\xaa" or b"EFI PART" in (head[512:520], head[4096:4104])
                    or head[1080:1082] == b"\x53\xef" or head[1024:1028] == b"\x10\x20\xf5\xf2"):
                return False                         # MBR or boot sector, GPT, ext2/3/4, F2FS
            addresses = pages = 0
            for i in range(RAM_SAMPLE_PAGES):
                source.seek((size // RAM_SAMPLE_PAGES * i) & ~4095)
                page = source.read(4096)
                if len(page) < 4096 or not any(page):
                    continue
                pages += 1
                addresses += sum(1 for word in struct.unpack("<512Q", page) if not word & 7 and word >> 40 == 0xFFFFFF)
    except OSError:
        return False
    return addresses >= RAM_MIN_ADDRESSES and addresses >= RAM_ADDRESSES_PER_PAGE * pages

def detect_file(path):
    """ A file, by its extension and by its first bytes. """
    try:
        if qnxprobe.acquisition_format(path) is not None:
            return detect_image(path)
        by_content = CONTENT_KINDS.get(guess_mime(path))
    except OSError as error:
        return unreadable(error)
    by_name = kind_by_name(path)
    kind = by_content or by_name
    if kind is None:
        return Detected("", "Unknown file", problem="It is neither an archive nor a disk image.")

    note = ""
    if by_content is None:
        if kind != "raw":
            note = f"Its content does not look like a {LABELS[kind]}."
    elif by_name not in (None, by_content):
        note = (f"Its name says {LABELS[by_name]}, its content {LABELS[by_content]}: "
                "it is read as its content.")
    return Detected(kind, LABELS[kind], note)


def detect_single_file(path):
    """ A file read as it is, even an archive or a disk image: it is not opened. """
    note = "Only the artifacts that look for a file of this name read it."
    looks = detect_file(path)
    if looks.kind:
        label = looks.label[0].lower() + looks.label[1:]
        note = f"It looks like a {label}, but it is read as it is, not opened. {note}"
    return Detected("file", "Single file", note)


def unreadable(error):
    """ The source exists but cannot be opened. """
    return Detected("", "Unreadable", problem=f"It cannot be read: {error.strerror}.")
