"""
This module provides functionality to search and extract files from various
extraction sources.
It handles file pattern matching, copying files to a data folder, extracting
metadata (creation/modification dates), and decrypting encrypted iTunes backups.

Classes:
    FileInfo: Container for file metadata (source path, creation date, modification date)
    FileSeekerBase: Abstract base class for file searching implementations
    FileSeekerDir: File seeker for local directories
    FileSeekerItunes: File seeker for iTunes backups (supports encryption)
    FileSeekerTar: File seeker for TAR/TAR.GZ archives
    FileSeekerZip: File seeker for ZIP archives
    FileSeekerFile: File seeker for individual files

Functions:
    get_itunes_backup_type: Determines iTunes backup type (db/mbdb)
    get_itunes_backup_encryption: Checks if iTunes backup is encrypted
    check_itunes_backup_status: Validates iTunes backup status and encryption
"""

import time as timex
import atexit
import bisect
import errno
import heapq
from array import array
import importlib
import filecmp
import fnmatch
import os
import tarfile
import gzip
import hashlib
import stat
import collections
import contextlib
import struct
import zlib
from datetime import datetime as _datetime, timedelta as _timedelta, timezone as _timezone

from shutil import copy2, copyfileobj
import zipfile
from zipfile import ZipFile, BadZipFile
from fnmatch import _compile_pattern
from functools import lru_cache

# Yes, this is hazmat, but we're only using it to unwrap existing keys
import cryptography.hazmat.primitives.keywrap as crypt
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.padding import PKCS7


from leapp_functions.app.platform import full_path as full_input_path
from scripts.ilapfuncs import get_plist_file_content, get_plist_content, logfunc, \
    is_platform_windows, open_sqlite_db_readonly, sanitize_file_path
from scripts.filetype import guess_mime



@lru_cache(maxsize=None)
def match_form(path):
    """``path`` as artifact patterns are matched against it: case kept, and on Windows
    its separators turned to ``/``, the separator the patterns use.

    Case is kept on every host. ``os.path.normcase``, used here before, also
    lowercased on Windows only, so one input gave different files on Windows than on
    macOS or Linux. Whether case is ignored is decided by the evidence instead
    (windows_volume_roots, and the raw seeker's case-folding volume kinds)."""
    return path.replace('\\', '/') if os.sep == '\\' else path


# The NTFS metafiles, lowercased, which sit at the root of an NTFS volume and nowhere
# else. KAPE and Velociraptor copy several of them, and KAPE names the $Secure
# stream $Secure_$SDS.
_NTFS_ROOT_METAFILES = frozenset((
    '$mft', '$mftmirr', '$logfile', '$volume', '$attrdef', '$bitmap', '$boot',
    '$badclus', '$secure', '$secure_$sds', '$upcase', '$extend'))
# Folders, lowercased, that only the system volume of Windows holds at its root, as
# Windows/System32/<one of these>.
_WINDOWS_SYSTEM32_FOLDERS = frozenset(('config', 'winevt'))


def windows_volume_roots(paths):
    """The folders of a logical input (a zip, a tar, an extraction folder, logical
    evidence) that hold the root of a Windows volume, as prefixes of the paths given,
    each ending in ``/``, or ``''`` when the input's own top is one.

    Windows looks names up whatever their case, so a copy of its files keeps whatever
    case the disk had (``winevt/logs``, ``prefetch``), and the seekers match the paths
    under these folders whatever their case. A folder qualifies when it holds an NTFS
    metafile, or ``Windows/System32/config`` or ``Windows/System32/winevt``, in any
    case, as a file's folders or as a folder entry of its own. Nothing else is folded,
    so Android, iOS, Linux and macOS evidence, which looks names up case for case, is
    still matched exactly.

    Names are compared one path component at a time and the root is rebuilt from the
    components as given, because lowercasing can change a name's length (``İ``)."""
    roots = set()
    for path in paths:
        parts = match_form(path).strip('/').split('/')
        lowered = [part.lower() for part in parts]
        if lowered[-1] in _NTFS_ROOT_METAFILES:
            roots.add('/'.join(parts[:-1]) + '/' if len(parts) > 1 else '')
            continue
        for at in range(len(lowered) - 2):
            if (lowered[at] == 'windows' and lowered[at + 1] == 'system32'
                    and lowered[at + 2] in _WINDOWS_SYSTEM32_FOLDERS):
                roots.add('/'.join(parts[:at]) + '/' if at else '')
                break
    return tuple(sorted(roots))


def log_windows_volume_roots(roots):
    """Say in the run log which folders are matched whatever the case of their names."""
    for root in roots:
        logfunc(f"INFO: {root or 'The input'} holds the root of a Windows volume; artifact "
                f"paths under it are matched whatever the case of their names")


class _PathPattern:
    """One artifact pattern, as the zip, tar and folder seekers match it.

    ``matches(target, folds)`` takes the match form of ``root/`` plus the path, and
    whether that path sits under a Windows volume root. There the pattern and the path
    are compared lowercased, elsewhere exactly. search() and peek() both match through
    here, so the two cannot disagree. The literal prefilter is the zip seeker's
    (_required_literal), lowercased on the folding branch; a piece holding a character
    other than ASCII is not used there, since Unicode lowercasing can depend on the
    letters around it."""

    def __init__(self, filepattern):
        form = match_form(filepattern)
        self._exact = _compile_pattern(form)
        self._folded = None
        self._form = form
        self.required = _required_literal(form)
        folded_required = self.required.lower()
        self.folded_required = folded_required if folded_required.isascii() else ''

    def matches(self, target, folds=False):
        if folds:
            if self._folded is None:
                self._folded = _compile_pattern(self._form.lower())
            lowered = target.lower()
            if self.folded_required and self.folded_required not in lowered:
                return False
            return self._folded(lowered) is not None
        if self.required and self.required not in target:
            return False
        return self._exact(target) is not None


def _required_literal(pattern):
    """A necessary substring of a normalized fnmatch pattern, or no filter.

    Without bracket syntax, every literal segment separated by * or ? must
    occur in any match. Leave bracket patterns, including malformed ones, to
    fnmatch rather than attempting to interpret character classes here.
    """
    if '[' in pattern or ']' in pattern:
        return ''
    return max(pattern.replace('?', '*').split('*'), key=len)


class _NameGroup:
    """Match targets compared the same way (all exact, or all lowercased), with the
    position of each in the seeker's own list of names.

    The targets are joined into one string, so finding the names that hold a
    pattern's literal is a str.find run in C, not a Python call per name, and each
    target is read back out of that string. A target holding the separator keeps
    the per-name scan instead. ``originals`` are the targets as matched, when the
    joined ones are lowercased."""

    _SEPARATOR = '\n'

    def __init__(self, positions, targets, originals=None):
        self.positions = array('q', positions)
        self._originals = originals
        self._strings = None
        self._joined = None
        if any(self._SEPARATOR in target for target in targets):
            self._strings = targets
            return
        self._joined = self._SEPARATOR.join(targets) + self._SEPARATOR
        # where each target starts, and one past the end of the last
        self._starts = array('q', [0])
        start = 0
        for target in targets:
            start += len(target) + 1
            self._starts.append(start)

    def _searched(self, k):
        if self._joined is None:
            return self._strings[k]
        return self._joined[self._starts[k]:self._starts[k + 1] - 1]

    def target(self, k):
        """The kth target, as _PathPattern.matches takes it."""
        return self._originals[k] if self._originals is not None else self._searched(k)

    def slots(self, literal):
        """The slots of the targets that hold literal, in order, found as they are
        asked for; all of them when there is no literal."""
        if not literal:
            yield from range(len(self.positions))
        elif self._joined is None:
            yield from (k for k, string in enumerate(self._strings) if literal in string)
        else:
            index = self._joined.find(literal)
            while index != -1:
                k = bisect.bisect_right(self._starts, index) - 1
                yield k
                index = self._joined.find(literal, self._starts[k + 1])

    def matching(self, pattern, literal, folds):
        """The positions of this group's names pattern matches, in order, found as
        they are asked for."""
        for k in self.slots(literal):
            if pattern.matches(self.target(k), folds):
                yield self.positions[k]


class _NameIndex:
    """A seeker's match targets, built once, and the names a _PathPattern matches.

    Each name is matched by _PathPattern.matches, as before. The index only skips
    the names that cannot hold the pattern's literal, the same test matches() makes
    first, so the result is the one a loop over every name gives, in the same order.
    """

    def __init__(self, entries):
        exact, exact_targets, folded, folded_targets = [], [], [], []
        for position, entry in enumerate(entries):
            if entry is None:
                continue
            target, folds = entry
            if folds:
                folded.append(position)
                folded_targets.append(target)
            else:
                exact.append(position)
                exact_targets.append(target)
        self._exact = _NameGroup(exact, exact_targets)
        self._folded = _NameGroup(folded, [target.lower() for target in folded_targets],
                                  folded_targets)

    def positions(self, pattern):
        """The positions of the names pattern matches, in the seeker's order, found
        as they are asked for, so a first-hit search stops at its first usable name."""
        exact = self._exact.matching(pattern, pattern.required, False)
        if not self._folded.positions:
            return exact
        folded = self._folded.matching(pattern, pattern.folded_required, True)
        if not self._exact.positions:
            return folded
        return self._mixed(pattern)

    def _mixed(self, pattern):
        """positions() for a seeker holding both kinds of names. The candidates of
        both groups are put in order first and each is matched as it comes, so a
        first-hit search stops at its first usable name without matching every
        candidate of the other group (merging the two groups' matches would)."""
        groups = ((self._exact, False), (self._folded, True))
        candidates = heapq.merge(
            ((self._exact.positions[k], 0, k) for k in self._exact.slots(pattern.required)),
            ((self._folded.positions[k], 1, k)
             for k in self._folded.slots(pattern.folded_required)))
        for position, which, k in candidates:
            group, folds = groups[which]
            if pattern.matches(group.target(k), folds):
                yield position


# A damaged or unsupported member of an otherwise readable zip (bad CRC-32,
# truncated deflate stream, unsupported compression or encryption).
_ZIP_MEMBER_ERRORS = (BadZipFile, zlib.error, RuntimeError, NotImplementedError)

# Deflate64 (zip method 9), which KAPE triage zips use for every file. Python's
# zipfile has no decoder for it, so one from inflate64 is handed to zipfile for
# that method only. zipfile decodes any method other than stored and deflate
# with decompress(data) and the eof flag, and still checks each member's CRC-32.
_ZIP_DEFLATE64 = 9
try:
    import inflate64
except ImportError:
    inflate64 = None


class _Deflate64Decompressor:
    def __init__(self):
        self._inflater = inflate64.Inflater()
        self.eof = False

    def decompress(self, data):
        # inflate64 raises ValueError on some damaged streams; report it the way
        # zipfile reports a bad CRC-32, so the member is skipped, not the run.
        try:
            out = self._inflater.inflate(data)
        except ValueError as ex:
            raise BadZipFile(f'Damaged Deflate64 stream: {ex}') from ex
        self.eof = self._inflater.eof
        return out


def _add_deflate64_to_zipfile():
    get_decompressor = zipfile._get_decompressor  # pylint: disable=protected-access
    if inflate64 is None or getattr(get_decompressor, 'deflate64', False):
        return

    def _get_decompressor(compress_type):
        if compress_type == _ZIP_DEFLATE64:
            return _Deflate64Decompressor()
        return get_decompressor(compress_type)

    _get_decompressor.deflate64 = True
    zipfile._get_decompressor = _get_decompressor  # pylint: disable=protected-access


_add_deflate64_to_zipfile()


def _zip_member_skip_reason(ex):
    """Say why a member was skipped, without calling an unsupported feature damage.

    zipfile raises NotImplementedError for an unknown compression method, strong
    encryption, patched data and a newer zip version; the exception text that follows
    in the log line says which.
    """
    if isinstance(ex, NotImplementedError):
        return 'Could not extract zip member, unsupported zip feature, skipped'
    return 'Could not extract corrupt zip member, skipped'


def _remove_partial(path):
    try:
        if path and os.path.isfile(path):
            os.remove(path)
    except OSError:
        pass


@contextlib.contextmanager
def _in_full(path):
    '''Where to write the copy meant for path. A copy that breaks off is removed, so part of a
    file never passes for the whole, and one from an earlier search stays until the new one is
    complete.'''
    target = path
    while os.path.lexists(target):
        target += '~new'
    try:
        yield target
        if target != path:
            os.replace(target, path)
    except BaseException:
        _remove_partial(target)
        raise


def _copy_in_full(source, path):
    '''Copy a file and its times to path, or raise. A copy that has all the content and only not
    its times is a copy all the same.'''
    with _in_full(path) as target:
        try:
            copy2(source, target)
        except OSError as ex:
            try:
                whole = filecmp.cmp(source, target, shallow=False)
            except OSError:
                whole = False
            if not whole:
                raise
            logfunc(f'Could not set the times of {path}: {ex}')
domains = {
    "AppDomain-": "private/var/mobile/Containers/Data/Application",
    "AppDomainGroup-": "private/var/mobile/Containers/Shared/AppGroup",
    "AppDomainPlugin-": "private/var/mobile/Containers/Data/PluginKitPlugin",
    "CameraRollDomain": "private/var/mobile",
    "DatabaseDomain": "private/var/db",
    "HealthDomain": "private/var/mobile",
    "HomeDomain": "private/var/mobile",
    "HomeKitDomain": "private/var/mobile",
    "InstallDomain": "private/var/installd",
    "KeyboardDomain": "private/var/mobile",
    "KeychainDomain": "private/var/protected/trustd/private",
    "ManagedPreferencesDomain": "private/var/Managed Preferences",
    "MediaDomain": "private/var/mobile",
    "MobileDeviceDomain": "private/var/MobileDevice",
    "NetworkDomain": "private/var/networkd",
    "ProtectedDomain": "private/var/protected",
    "RootDomain": "private/var/root",
    "SysContainerDomain-": "private/var/containers/Data/System",
    "SysSharedContainerDomain-": "private/var/containers/Shared/SystemGroup",
    "SystemPreferencesDomain": "private/var/preferences",
    "TonesDomain": "private/var/mobile",
    "WirelessDomain": "private/var/wireless"
}


# iTunes backups functions
def get_itunes_backup_type(directory):
    """
    Determines the type of iTunes backup present in the specified directory.
    This function checks for the presence of specific manifest files that indicate
    the type of iTunes backup format used.
    Args:
        directory (str): The path to the directory containing the iTunes backup files.
    Returns:
        str: The backup type as a string:
            - "db" if Manifest.db exists (iOS 10+ backup format)
            - "mbdb" if Manifest.mbdb exists (older iOS backup format)
            - "" (empty string) if neither manifest file is found
    """
    if os.path.exists(os.path.join(directory, "Manifest.db")):
        return "db"
    if os.path.exists(os.path.join(directory, "Manifest.mbdb")):
        return "mbdb"
    return ""


def get_itunes_backup_encryption(directory):
    """
    Determines whether an iTunes backup is encrypted.
    Args:
        directory (str): The path to the iTunes backup directory.
    Returns:
        bool or None: True if the backup is encrypted, False if not encrypted,
                      or None if the 'IsEncrypted' key is not found in the manifest.
    """
    manifest_plist_path = os.path.join(directory, "Manifest.plist")
    manifest_db_path = os.path.join(directory, "Manifest.db")
    manifest = get_plist_file_content(manifest_plist_path)
    if not isinstance(manifest, dict):  # unreadable, or a plist that is not the backup's dictionary
        return False
    manifest_is_encrypted_key = manifest.get("IsEncrypted")
    if manifest_is_encrypted_key and guess_mime(manifest_db_path) != "application/x-sqlite3":
        return True
    return False


def check_itunes_backup_status(directory, backup_type):
    """
    This function determines whether an iTunes backup is supported based on its
    type and encryption status.
    Args:
        directory (str): The path to the directory containing the iTunes backup.
        backup_type (str): The type of backup, either "db" (actual iTunes backup) or
            "mbdb" (legacy iTunes backup).
    Returns:
        tuple: A tuple containing:
            - bool: Whether the backup is supported (True) or not (False).
            - bool or str: For supported backups, indicates if encrypted (True/False).
                For unsupported backups, this is an error message string.
            - str: A descriptive message about the backup status.
                Possible values:
                - "iTunes backup supported" (unencrypted, db or mbdb type)
                - "iTunes Legacy Encrypted Backup not supported" (encrypted mbdb)
                - "iTunes Encrypted Backup" (encrypted db)
                - "Missing Manifest.db, Manifest.mbdb or Manifest.plist" (unknown type)
    Note:
        Legacy encrypted backups (mbdb type with encryption) are not supported.
        For encrypted db backups, a log message is generated.
    """
    backup_encrypted = get_itunes_backup_encryption(directory)
    if not backup_encrypted and (backup_type == "db" or backup_type == "mbdb"):
        return True, False, "iTunes backup supported"
    if backup_encrypted and backup_type == "mbdb":
        return False, True, "iTunes Legacy Encrypted Backup not supported"
    if backup_encrypted and backup_type == "db":
        logfunc('Detected encrypted iTunes backup')
        return True, True, "iTunes Encrypted Backup"
    return False, "Missing Manifest.db, Manifest.mbdb or Manifest.plist"


def _without_cbc_padding(decrypted_contents):
    """Return decrypted contents without their PKCS#7 padding, or None when it is not valid."""
    unpadder = PKCS7(algorithms.AES.block_size).unpadder()
    try:
        return unpadder.update(decrypted_contents) + unpadder.finalize()
    except ValueError:
        return None


def _backup_file_plaintext(decrypted_contents, manifest_size, relative_path):
    """Return a decrypted backup file without its CBC padding.

    The length comes from the PKCS#7 padding the file was stored with, not from
    the Size in its Manifest.db record. The two disagree for SQLite databases
    in both directions, and the stored copy is the one whose header page count
    matches its own length; cutting it to Size drops pages or leaves the
    padding block on the end. Size is only used when the padding is not valid.
    """
    plaintext = _without_cbc_padding(decrypted_contents)
    if plaintext is None:
        logfunc(f'No valid padding at the end of {relative_path}, '
                f'writing the {manifest_size} bytes its Manifest.db record gives')
        return decrypted_contents[0:manifest_size]
    return plaintext


def _probe_volume_case_insensitive(folder):
    """True when this folder's volume folds case.

    os.path.normcase reports the platform convention, not the volume.
    Probe by creating Aa then exclusively creating aA.
    """
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        return os.path.normcase("Aa") == os.path.normcase("aA")
    probe_a = os.path.join(folder, ".leapp_case_probe_Aa")
    probe_b = os.path.join(folder, ".leapp_case_probe_aA")
    for leftover in (probe_a, probe_b):
        try:
            os.remove(leftover)
        except OSError:
            pass
    wrote_a = False
    wrote_b = False
    try:
        fd = os.open(probe_a, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, b"Aa")
        os.close(fd)
        wrote_a = True
        try:
            fd = os.open(probe_b, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, b"aA")
            os.close(fd)
            wrote_b = True
            return False
        except FileExistsError:
            return True
        except OSError:
            return os.path.normcase("Aa") == os.path.normcase("aA")
    except OSError:
        return os.path.normcase("Aa") == os.path.normcase("aA")
    finally:
        if wrote_a:
            try:
                os.remove(probe_a)
            except OSError:
                pass
        if wrote_b:
            try:
                os.remove(probe_b)
            except OSError:
                pass


def _path_inside(data_folder, clean_name, folder=False):
    """Where a stored name is staged, always under data_folder.

    Empty, '.' and '..' parts are left out, as the zip seeker does, so a name with
    parent steps or an absolute one cannot place a file outside the data folder. A
    backslash separates parts only on Windows; elsewhere a name can hold one. When no
    part is left, a folder is data_folder itself and a file is staged as _unnamed in it.
    """
    if os.sep == '\\':
        clean_name = clean_name.replace('\\', '/')
    parts = [part for part in clean_name.split('/') if part not in ('', '.', '..')]
    if not parts:
        return data_folder if folder else os.path.join(data_folder, '_unnamed')
    return os.path.join(data_folder, *parts)


def _dest_claim_key(data_path, folds_case):
    normalized = os.path.normpath(data_path)
    return normalized.casefold() if folds_case else normalized


def _case_variant_digest(hash_source):
    """Hex tag for a case-variant copy, derived from the source path.

    Hash the evidence-relative spelling, case preserved, separators normalized,
    so the same source maps to the same tag on every search, every run and
    every machine, and each case variant gets its own tag.
    """
    normalized = str(hash_source).replace('\\', '/').lstrip('/')
    return hashlib.sha256(normalized.encode('utf-8', 'surrogatepass')).hexdigest()


def _case_variant_candidates(root, ext, digest):
    """Candidate alternate names: short tag, full digest, then a counter tail.

    The later tiers only matter when a candidate name is already taken, for
    example by an evidence file that legitimately carries the tagged name. The
    walk over them stays finite because every blocker is a recorded claim or an
    existing file, and both sets are finite.
    """
    yield f"{root}~case-{digest[:8]}{ext}"
    yield f"{root}~case-{digest}{ext}"
    n = 2
    while True:
        yield f"{root}~case-{digest}-{n}{ext}"
        n += 1


def _disambiguated_data_path(data_path, source_key, dest_claims, folds_case,
                             hash_source=None):
    """Pick a dest that does not overwrite a different source.

    When the wanted destination is already claimed by a different source (two
    evidence paths differing only in case fold together on a case-insensitive
    report volume), the copy is written to name~case-<tag>.ext instead. The tag
    names the source rather than the arrival order, so re-searches and repeat
    runs land on the same path with nothing to remember.
    """
    key = _dest_claim_key(data_path, folds_case)
    claimed = dest_claims.get(key)
    if claimed is not None:
        claimed_source, claimed_path = claimed
        if claimed_source == source_key:
            return claimed_path
    elif not os.path.lexists(data_path):
        dest_claims[key] = (source_key, data_path)
        return data_path
    root, ext = os.path.splitext(data_path)
    digest = _case_variant_digest(source_key if hash_source is None else hash_source)
    for alt in _case_variant_candidates(root, ext, digest):
        alt_key = _dest_claim_key(alt, folds_case)
        claimed = dest_claims.get(alt_key)
        if claimed is not None:
            if claimed[0] == source_key:
                return claimed[1]
            continue
        if os.path.lexists(alt):
            continue
        dest_claims[alt_key] = (source_key, alt)
        logfunc(
            f"INFO: destination {data_path} already holds a different source; "
            f"writing {source_key} to {alt}"
        )
        return alt


# _member_content's answer for a link whose target the archive does not hold
_NOT_IN_ARCHIVE = object()


class FileInfo:
    """
    A class to store file metadata information.
    Attributes:
        source_path (str): Where the file sits in the evidence: an archive
            member name as stored, a path relative to the input directory, a
            volume path inside a raw image, or the file name for a single-file
            input. Never a path on the examiner's machine.
        creation_date (datetime): The date and time when the file was created.
        modification_date (datetime): The date and time when the file was last modified.
        kind (str): What the evidence holds at source_path, as the seeker that
            staged it knows: "file", or "link", "folder", "stream", "directory
            index", "deleted", "free space", "decrypted
            file" (an encrypted iTunes backup's file, staged as plaintext). Only some
            kinds are hashed (HASHED_KINDS): a link's or a folder's staged bytes are
            not what the evidence holds there.
        sha256 (str or None): The SHA-256 of the staged copy, set when staged files
            are hashed (--hash) and the kind is one that is.
        times (StagedTimes): The times the evidence records for the file and where
            they came from, set by the seeker that staged it (NO_STAGED_TIMES when
            it records none), and written beside sha256 and kind with --hash.
    """

    def __init__(self, source_path, creation_date, modification_date, kind='file', times=None):
        self.source_path = source_path
        self.creation_date = creation_date
        self.modification_date = modification_date
        self.kind = kind
        self.sha256 = None
        self.times = NO_STAGED_TIMES if times is None else times


# The kinds whose staged copy holds the bytes the evidence holds under that name, so
# its digest says something about the evidence. A link's copy holds its target's
# bytes or its target's name, and a folder has none.
HASHED_KINDS = frozenset(('file', 'stream', 'directory index', 'deleted', 'free space',
                          'decrypted file'))


# What peek() reads of a file by default: enough for the header of most formats.
PEEK_SIZE = 64 * 1024

# One file peek() read without staging it: path is where it sits in the evidence (as
# FileInfo.source_path), size its size there, info the FileInfo staging would record,
# head its first bytes (None when they could not be read) and note why, or what the
# read met, '' when nothing.
PeekedFile = collections.namedtuple('PeekedFile', 'path size info head note')


class PeekUnsupported(Exception):
    """This kind of input gives no way to read a file's first bytes without staging it."""


# Where a staged file's times came from (StagedTimes.source). One fixed vocabulary,
# the same in every LEAPP. A zip member whose times came from two of its fields names
# both, in the order they were preferred, joined by '; '. A FAT or exFAT directory
# entry fills only the readings with no zone (StagedTimes.modified_no_zone and the two
# beside it), never the UTC times.
TIME_SOURCE_CLBX = 'CLBX metadata'
TIME_SOURCE_FOUR_VALUE = 'four-value extended timestamp'
TIME_SOURCE_EXTENDED = 'Info-ZIP extended timestamp'
TIME_SOURCE_NTFS = 'NTFS extra field'
TIME_SOURCE_TAR = 'tar header'
TIME_SOURCE_FILE_SYSTEM = 'file system'
TIME_SOURCE_FAT = 'FAT directory entry'
TIME_SOURCE_EXFAT = 'exFAT directory entry'
TIME_SOURCE_MANIFEST = 'iTunes Manifest.db'
TIME_SOURCE_NONE = 'none'
# In the order a source is named when a record has more than one: the zip seeker
# prefers the NTFS field to the extended timestamp field.
TIME_SOURCES = (TIME_SOURCE_NTFS, TIME_SOURCE_FOUR_VALUE, TIME_SOURCE_EXTENDED, TIME_SOURCE_CLBX,
                TIME_SOURCE_TAR, TIME_SOURCE_FILE_SYSTEM, TIME_SOURCE_FAT, TIME_SOURCE_EXFAT,
                TIME_SOURCE_MANIFEST, TIME_SOURCE_NONE)


class StagedTimes(collections.namedtuple(
        'StagedTimes', 'modified accessed changed created source '
                       'modified_no_zone created_no_zone accessed_no_zone utc_offsets',
        defaults=(None, None, None, None, TIME_SOURCE_NONE, None, None, None, None))):
    """The times the evidence records for one staged file, as its seeker read them.

    modified, accessed, changed (status change) and created (birth) are Unix seconds,
    UTC, or None where none was read: the source records none, the field omits it, or
    the value is malformed or out of range. None is never filled from another time or
    from the staged copy. A time stored as 0 is read as none for the zip extra fields
    and the disk image readers: an NTFS file time of 0 and the readers' 0 mean unset,
    and the extended timestamp field defines no unset value, so its 0 is read the same
    way. A tar header's, the CLBX metadata's or an L01 or AD1 entry's 0 is kept as
    stored (an unset L01 or AD1 time is not in what ewfprobe reads, so it is None). A
    time past the year 9999 is not kept (an NTFS field holding one is skipped and
    logged; a CLBX or PAX value becomes None); within that range a far-future value is kept as stored. The
    four-byte extended timestamp value is read as unsigned. source names where they
    came from (TIME_SOURCES), TIME_SOURCE_NONE when no time was read.

    modified_no_zone, created_no_zone and accessed_no_zone are wall-clock readings, as
    text exactly as their reader gives them (a stamp whose fields are out of range comes
    back empty), so none is ever read as an instant or filled into the UTC times. FAT
    and a zip store no zone; exFAT stores a UTC offset beside each time, which
    utc_offsets reports and nothing applies. A zip member's DOS date
    and time fills modified_no_zone, YYYY-MM-DD HH:MM:SS, as zipfile decodes it from
    the central directory (writers commonly store local time). A FAT12, FAT16 or FAT32
    directory entry fills the readings it carries, up to three, as qnxprobe gives them:
    the modification time to
    2 seconds, the creation time with its hundredths when the entry stores them, and
    the access date only (YYYY-MM-DD). An exFAT entry fills the readings it carries the
    same way, with a time of day on the access time and hundredths on the other two
    when the entry stores them.
    utc_offsets is the UTC offsets an exFAT entry stores beside its times, as text
    ("modified -05:00; created -05:00; accessed -05:00", an unset one left out):
    reported, never applied. Each is None where nothing is recorded.
    """
    __slots__ = ()


NO_STAGED_TIMES = StagedTimes()


def staged_times(modified=None, accessed=None, changed=None, created=None, sources=(),
                 modified_no_zone=None, created_no_zone=None, accessed_no_zone=None,
                 utc_offsets=None, no_zone_source=None, zero_is_unset=True):
    """A StagedTimes, with each time stored as 0 read as none when zero_is_unset.

    sources is one source, or a source per time (modified, accessed, changed,
    created) for a record taken from more than one; only the sources of the times
    kept are named, in TIME_SOURCES order, so a record with no time is TIME_SOURCE_NONE.
    The readings with no zone and the UTC offsets are kept as given, an empty one as
    None; no_zone_source is named when any of them is kept (a zip's DOS date and time
    passes none, as it always has).
    """
    times = [None if value is None or (zero_is_unset and value == 0) else value
             for value in (modified, accessed, changed, created)]
    if isinstance(sources, str):
        sources = (sources,) * 4
    named = []
    for value, source in zip(times, sources or (None,) * 4):
        if value is not None and source and source not in named:
            named.append(source)
    no_zone = [value or None for value in
               (modified_no_zone, created_no_zone, accessed_no_zone, utc_offsets)]
    if no_zone_source and any(no_zone) and no_zone_source not in named:
        named.append(no_zone_source)
    named.sort(key=lambda source: TIME_SOURCES.index(source) if source in TIME_SOURCES
               else len(TIME_SOURCES))
    return StagedTimes(*times, '; '.join(named) or TIME_SOURCE_NONE, *no_zone)


# The staged-file record's time columns, in order: the _file_path_list column, its
# SQLite type and the staged-files TSV header. The four times are Unix seconds, UTC
# (REAL, NULL when not recorded), written to the TSV as ISO 8601 UTC text ending in Z
# (or the number stored when datetime cannot hold it);
# the source, the readings with no zone and the UTC offsets are text, written as
# stored. They are written only when staged files are hashed (--hash): without it
# _file_path_list keeps its columns.
STAGED_TIME_COLUMNS = (
    ('modified_time', 'REAL', 'Modified'),
    ('accessed_time', 'REAL', 'Accessed'),
    ('changed_time', 'REAL', 'Changed'),
    ('created_time', 'REAL', 'Created'),
    ('time_source', 'TEXT', 'Time Source'),
    ('modified_no_zone', 'TEXT', 'Modified (no zone, as stored)'),
    ('created_no_zone', 'TEXT', 'Created (no zone, as stored)'),
    ('accessed_no_zone', 'TEXT', 'Accessed (no zone, as stored)'),
    ('utc_offsets_as_stored', 'TEXT', 'UTC offsets (as stored)'),
)
STAGED_TIME_SQL_COLUMNS = tuple((name, sql_type) for name, sql_type, _ in STAGED_TIME_COLUMNS)
STAGED_FILES_TSV_HEADER = ('Path in evidence\tKind\tSHA-256\t'
                           + '\t'.join(header for *_, header in STAGED_TIME_COLUMNS) + '\n')
_UNIX_EPOCH = _datetime(1970, 1, 1, tzinfo=_timezone.utc)


def staged_time_values(file_info):
    """{_file_path_list column: value} for a staged file's times."""
    times = getattr(file_info, 'times', None) or NO_STAGED_TIMES
    return dict(zip((name for name, *_ in STAGED_TIME_COLUMNS),
                    (times.modified, times.accessed, times.changed, times.created,
                     times.source, times.modified_no_zone, times.created_no_zone,
                     times.accessed_no_zone, times.utc_offsets)))


def utc_text(seconds):
    """Unix seconds as ISO 8601 UTC text, YYYY-MM-DDTHH:MM:SSZ, with microseconds
    (YYYY-MM-DDTHH:MM:SS.ffffffZ) when there are any.

    '' for None. A value datetime cannot hold is written as the number stored.
    """
    if seconds is None:
        return ''
    try:
        when = _UNIX_EPOCH + _timedelta(seconds=seconds)
    except (OverflowError, ValueError, TypeError):
        return str(seconds)
    return when.strftime('%Y-%m-%dT%H:%M:%S.%fZ' if when.microsecond else '%Y-%m-%dT%H:%M:%SZ')


def staged_files_tsv_line(file_info, kind, digest):
    """One row of _TSV Exports/_Staged files SHA-256.tsv (STAGED_FILES_TSV_HEADER)."""
    times = getattr(file_info, 'times', None) or NO_STAGED_TIMES
    cells = [file_info.source_path, kind, digest or '',
             utc_text(times.modified), utc_text(times.accessed), utc_text(times.changed),
             utc_text(times.created), times.source, times.modified_no_zone or '',
             times.created_no_zone or '', times.accessed_no_zone or '', times.utc_offsets or '']
    return '\t'.join(cells) + '\n'


class FileSeekerBase:
    """
    Abstract base class for file seeking operations.
    This class provides an interface for searching files and performing cleanup operations
    in different storage contexts (e.g., filesystem, archives, databases).
    """
    def search(self, filepattern, return_on_first_hit=False):
        '''Returns a list of paths for files/folders that matched.
        For folder and tar input, the search skips and logs a link if its target cannot be
        resolved to a file or folder in the input. For ZIP input, the search returns the staged
        path of a matching symlink. Opening that path reads the target name stored in the ZIP entry.'''
        raise NotImplementedError

    def peek(self, filepattern, size=PEEK_SIZE):
        '''A PeekedFile for each file filepattern matches, holding its first size bytes,
        read without staging anything. An artifact that only needs a file's header calls
        this instead of searching, so a large file is not copied into the report.'''
        raise PeekUnsupported(f'{type(self).__name__} does not read files without staging them')

    def __init__(self):
        # Refined by _init_dest_guard once the subclass knows its data folder;
        # the defaults leave the dest-guard a pass-through.
        self._dest_claims = {}
        self._data_folder_folds_case = False
        self.copied = {}
        self._not_staged = set()
        self._links_named = set()
        self._links_left_out = {}
        self._folders_not_listed = 0
        self._entries_not_read = 0

    def _leave_out_link(self, name, target, why, filepattern):
        '''Keep a link out of what search() returns for filepattern. Its line is logged once.'''
        if name not in self._links_named:
            logfunc(f"INFO: Link '{name}' points to '{target}', which {why}. It was left out.")
            self._links_named.add(name)
        self._links_left_out.setdefault(filepattern, set()).add(name)

    def _say_links_left_out(self, filepattern):
        '''Say it on each search, so that one that finds nothing for a link that was left out
        does not look like one that matched nothing.'''
        if filepattern in self._links_left_out:
            count = len(self._links_left_out[filepattern])
            logfunc(f"INFO: Links left out for '{filepattern}': {count:,}. Their lines are above.")

    def _say_not_staged(self, key, line):
        '''Log why a file of the evidence could not be read or written, and remember it.'''
        logfunc(line)
        self._not_staged.add(key)

    @property
    def lost_files(self):
        '''How many files of the evidence could not be read or written. A file is counted once,
        and also when a later search did stage it: the artifact before went without it.'''
        return len(self._not_staged)

    @property
    def losses(self):
        '''A sentence for each kind of loss: folders of the evidence that could not be listed, names
        in a raw image behind which nothing could be read, so that no search finds them, and files
        that could not be read or written.'''
        counts = (('Evidence folders that could not be listed', self._folders_not_listed),
                  ('Evidence files or folders whose entry could not be read', self._entries_not_read),
                  ('Evidence files that could not be read or written', self.lost_files))
        return [f'{what}: {count:,}.' for what, count in counts if count]

    # The Windows volume roots of an archive input (windows_volume_roots), set by the
    # tar and zip seekers once they have listed their members.
    _fold_roots = ()

    def _member_target(self, name):
        '''The match target of the archive member ``name``, and whether it is matched
        whatever its case, as it is when it sits under a Windows volume root.'''
        form = match_form(name)
        folds = bool(self._fold_roots) and form.lstrip('/').startswith(self._fold_roots)
        return 'root/' + form, folds

    def cleanup(self):
        '''close any open handles'''

    def _init_dest_guard(self, data_folder):
        self._dest_claims = {}
        self._data_folder_folds_case = _probe_volume_case_insensitive(data_folder)

    def _unique_data_path(self, data_path, source_key, hash_source=None):
        return _disambiguated_data_path(
            data_path, source_key, self._dest_claims,
            self._data_folder_folds_case, hash_source=hash_source
        )


class _IndexedNames:
    """search() and peek() through a _NameIndex of the seeker's names."""

    _name_index = None

    def _match_entries(self):
        '''(target, folds) for each name search() and peek() walk, in their order, or
        None for a name they never match.'''
        raise NotImplementedError

    def _matching_positions(self, pattern):
        '''The positions, in the seeker's own list, of the names pattern matches.
        The index is built on first use, after the seeker has listed its input.'''
        if self._name_index is None:
            self._name_index = _NameIndex(self._match_entries())
        return self._name_index.positions(pattern)


class FileSeekerDir(_IndexedNames, FileSeekerBase):
    """
    This class extends FileSeekerBase to provide functionality for searching files
    within a directory structure, copying matched files to a destination folder,
    and caching search results for performance.
    Attributes:
        directory (str): The root directory to search within.
        data_folder (str): The destination folder where matched files will be copied.
        _all_files (list): Internal list containing all file paths found in the directory tree.
        searched (dict): Cache of search results, mapping file patterns to lists of matched paths.
        copied (dict): Mapping of source file paths to their copied destination paths.
        file_infos (dict): Dictionary storing FileInfo objects with metadata for copied files.
    Methods:
        build_files_list(directory): Recursively scans directory and populates _all_files list.
        search(filepattern, return_on_first_hit=False, force=False): Searches for files matching
            the given pattern, copies them to data_folder, and returns matching paths.
    A symbolic link is followed only when its target, with every link on the way
    resolved, is inside directory. A link to anywhere else (an absolute link such as
    etc/localtime, or a relative one that climbs out) resolves on the examiner's own
    machine, so nothing is staged for it: it is logged with its target and left out of
    what search() returns, as a link inside directory that leads to nothing is.

    The staged-file record's times (FileInfo.times) are left empty, source
    TIME_SOURCE_NONE: what os.stat reads here are the times of the copy on the
    examiner's disk, set by whatever copied the extraction there, not times the
    evidence records. (The creation_date and modification_date this seeker keeps
    are those same copy times.)
    """

    def __init__(self, directory, data_folder):
        FileSeekerBase.__init__(self)
        self.directory = directory
        self._real_directory = os.path.normcase(os.path.realpath(directory))
        self._all_files = []
        self._folders = set()
        self.data_folder = data_folder
        logfunc('Building files listing...')
        self.build_files_list(directory)
        logfunc(f'File listing complete - {len(self._all_files)} files')
        prefix_length = len(os.path.join(directory, ''))
        relative = [item[prefix_length:] for item in self._all_files]
        roots = windows_volume_roots(relative)
        log_windows_volume_roots(roots)
        self._folded_items = frozenset(
            item for item, rel in zip(self._all_files, relative)
            if roots and match_form(rel).startswith(roots))
        self.searched = {}
        self.copied = {}
        self.file_infos = {}
        self._init_dest_guard(self.data_folder)

    def _match_entries(self):
        return (('root/' + match_form(item), item in self._folded_items)
                for item in self._all_files)

    def build_files_list(self, directory):
        '''Populates all paths in directory into _all_files'''
        try:
            files_list = os.scandir(directory)
            for item in files_list:
                self._all_files.append(item.path)
                if item.is_dir(follow_symlinks=False):
                    self._folders.add(item.path)
                    self.build_files_list(item.path)
        except OSError as ex:
            logfunc(f'Error reading {directory} ' + str(ex))
            self._folders_not_listed += 1

    def _leaves_input(self, item):
        '''True when item is a symbolic link whose target, with every link on the
        way resolved, is not inside the input folder.'''
        if not os.path.islink(item):
            return False
        target = os.path.normcase(os.path.realpath(item))
        try:
            return os.path.commonpath([self._real_directory, target]) != self._real_directory
        except ValueError:
            # A target on another drive (Windows).
            return True

    @staticmethod
    def _link_target(item):
        '''The target a link holds, as stored.'''
        try:
            return os.readlink(item)
        except OSError:
            return '(unreadable)'

    @staticmethod
    def _what_is_at(item):
        '''What os.stat() says of item, or None for a link that leads to nothing or in a circle.'''
        try:
            return os.stat(item)
        except OSError as ex:
            nowhere = (ex.errno in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP)
                       or getattr(ex, 'winerror', None) == 1921)  # ERROR_CANT_RESOLVE_FILENAME
            if nowhere and os.path.islink(item):
                return None
            raise

    def peek(self, filepattern, size=PEEK_SIZE):
        """Each file filepattern matches, as search() matches it, read from the input
        folder only as far as its first size bytes; nothing is copied."""
        found = []
        pattern = _PathPattern(filepattern)
        for position in self._matching_positions(pattern):
            item = self._all_files[position]
            if self._leaves_input(item) or item in self._folders:
                continue
            source_path = os.path.relpath(item, self.directory).replace('\\', '/')
            try:
                details = self._what_is_at(item)
                if details is None or not stat.S_ISREG(details.st_mode):
                    continue
                with open(item, 'rb') as handle:
                    head, note = handle.read(size), ''
            except OSError as ex:
                details, head, note = None, None, f'not read: {ex.strerror or ex}'
            info = FileInfo(source_path, details.st_ctime if details else 0, details.st_mtime if details else 0,
                            kind='link' if os.path.islink(item) else 'file')
            logfunc(f'Read the first {len(head or b""):,} bytes of {source_path} without staging it'
                    + (f' ({note})' if note else ''))
            found.append(PeekedFile(source_path, details.st_size if details else 0, info, head, note))
        return found

    def search(self, filepattern, return_on_first_hit=False, force=False):
        if filepattern in self.searched and not force:
            self._say_links_left_out(filepattern)
            pathlist = self.searched[filepattern]
            return self.searched[filepattern][0] if return_on_first_hit and pathlist else pathlist
        pathlist = []
        pattern = _PathPattern(filepattern)
        for position in self._matching_positions(pattern):
            item = self._all_files[position]
            # Relative to the input root, so the staged tree and the recorded
            # source path do not depend on where the extraction sits on the
            # examiner's machine, on a trailing separator in the input path or
            # on the \\?\ prefix the entry points add on Windows. The former
            # prefix slice dropped the first character of every staged path
            # after a trailing separator, and every dot when the input was '.'.
            item_rel_path = os.path.relpath(item, self.directory)
            source_path = item_rel_path.replace('\\', '/')
            data_path = os.path.join(self.data_folder, item_rel_path)
            if self._leaves_input(item):
                self._leave_out_link(source_path, self._link_target(item),
                                     'resolves outside the input folder', filepattern)
                continue
            if item not in self.copied or force:
                try:
                    # asked once: a file that goes away between two questions is lost, and not skipped
                    details = self._what_is_at(item)
                    if details and stat.S_ISREG(details.st_mode):
                        data_path = self._unique_data_path(
                            data_path, item, hash_source=source_path)
                        os.makedirs(os.path.dirname(data_path), exist_ok=True)
                        _copy_in_full(item, data_path)
                        self.copied[item] = data_path
                        # a link inside the input is copied as its target, as a tar
                        # or zip link now is; its kind says it was a link
                        file_info = FileInfo(source_path, details.st_ctime, details.st_mtime,
                                             kind='link' if os.path.islink(item) else 'file')
                        self.file_infos[data_path] = file_info
                    elif details is None:
                        self._leave_out_link(source_path, self._link_target(item),
                                             'leads to nothing', filepattern)
                        continue
                    elif not stat.S_ISDIR(details.st_mode):
                        logfunc(f"INFO: Item '{item}' is neither a file nor a directory "
                                "(a socket or a pipe). Skipped.")
                        continue  # nothing was staged, so there is no path to hand over
                except OSError as ex:
                    line = f'Could not copy {item} to {data_path} ' + str(ex)
                    if item in self._folders:
                        logfunc(line)
                    else:
                        self._say_not_staged(item, line)
                        if item not in self.copied:
                            continue  # there is no file to hand over
                        data_path = self.copied[item]
            else:
                data_path = self.copied[item]
            pathlist.append(data_path)
            if return_on_first_hit:
                self.searched[filepattern] = pathlist
                return data_path
        self._say_links_left_out(filepattern)
        self.searched[filepattern] = pathlist
        return pathlist


def _manifest_times(metadata):
    """The StagedTimes of an iTunes backup file, from its Manifest.db Files.file record.

    The record is the MBFile the seeker already reads Birth and LastModified from
    (creation_date and modification_date). LastModified is the modification time,
    LastStatusChange the status change time and Birth the creation time, Unix seconds;
    the record holds no access time. LastStatusChange was in all 322 file records of
    the df020_mavic_pro_ios backup's Manifest.db (checked 2026-10-23). A key the
    record does not hold, or a value that is not a number, is no time; a 0 is kept as
    stored, since nothing defines it as unset.
    """
    def seconds(key):
        value = metadata.get(key)
        return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None
    return staged_times(seconds('LastModified'), None, seconds('LastStatusChange'),
                        seconds('Birth'), sources=TIME_SOURCE_MANIFEST, zero_is_unset=False)


class FileSeekerItunes(FileSeekerBase):
    """
    This is a subclass of FileSeekerBase that provides functionality to
    search and manage files from iTunes backups. It supports both Manifest.db and
    Manifest.mbdb formats for file listing and handles decryption of files if
    decryption keys are provided.
    Attributes:
        directory (str): The directory containing the iTunes backup.
        data_folder (str): The folder where the extracted files will be stored.
        backup_type (str): The type of backup, either 'db' or 'mbdb'.
        decryption_keys (list): A list of keys used for decrypting files, if applicable.
        _all_files (dict): A dictionary mapping full file paths to their corresponding hash filenames.
        _all_file_meta (dict): A dictionary storing metadata for each file.
        files_metadata (dict): A dictionary mapping hash filenames to their metadata.
        searched (dict): A dictionary storing search results for file patterns.
        copied (dict): A dictionary tracking copied files and their destinations.
        file_infos (dict): A dictionary storing file information such as creation and modification dates.
    Methods:
        __init__(directory, data_folder, backup_type, decryption_keys):
            Initializes the FileSeekerItunes instance and builds the file listing based on the backup type.
        get_root_path_from_domain(domain):
            Retrieves the root path associated with a given domain.
        build_files_list_from_manifest_db(manifest_path):
            Populates paths from Manifest.db files into _all_files.
        build_files_list_from_manifest_mbdb(manifest_path):
            Populates paths from Manifest.mbdb files into _all_files.
        search(filepattern, return_on_first_hit=False, force=False):
            Searches for files matching the given pattern and returns their paths.
    """

    def __init__(self, directory, data_folder, backup_type, decryption_keys):
        FileSeekerBase.__init__(self)
        self.directory = directory
        self._all_files = {}
        self._all_file_meta = {}
        self._not_files = set()  # folders and links, as Manifest.mbdb records them
        self.data_folder = data_folder
        self.files_metadata = {}
        self.decryption_keys = decryption_keys
        self.backup_type = backup_type
        logfunc('Building files listing...')
        if backup_type == "db":
            manifest_path = os.path.join(directory, "Manifest.db")
            if decryption_keys:
                unwrapped_manifest_key = decryption_keys[1]
                with open(manifest_path, "rb") as manifest_contents:
                    cipher = Cipher(algorithms.AES(unwrapped_manifest_key),
                                    modes.CBC(b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'))
                    decryptor = cipher.decryptor()
                    decrypted_manifest_contents = decryptor.update(manifest_contents.read()) + decryptor.finalize()
                    manifest_path = os.path.join(data_folder, "Manifest.db")
                    # Manifest.db is stored padded like the files it lists
                    unpadded_manifest_contents = _without_cbc_padding(decrypted_manifest_contents)
                    if unpadded_manifest_contents is None:
                        logfunc('No valid padding at the end of Manifest.db, writing it as decrypted')
                        unpadded_manifest_contents = decrypted_manifest_contents
                    with open(manifest_path, "wb") as new_manifest_contents:
                        new_manifest_contents.write(unpadded_manifest_contents)

            self.build_files_list_from_manifest_db(manifest_path)
        elif backup_type == "mbdb":
            manifest_path = os.path.join(directory, "Manifest.mbdb")
            self.build_files_list_from_manifest_mbdb(manifest_path)
        logfunc(f'File listing complete - {len(self._all_files)} files')
        self.searched = {}
        self.copied = {}
        self.file_infos = {}
        self._init_dest_guard(self.data_folder)

    def get_root_path_from_domain(self, domain):
        """
        Retrieve the root path associated with a given domain.
        Args:
            domain (str): The domain for which to retrieve the root path.
        Returns:
            str: The root path associated with the domain, or an empty string
                 if the domain is not found.
        """
        if domain in domains:
            return domains[domain]
        if '-' in domain:
            dash_position = domain.find("-") + 1
            path = domains[domain[:dash_position]]
            bundle_identifier = domain[dash_position:]
            return os.path.join(path, bundle_identifier)
        return ''

    def build_files_list_from_manifest_db(self, manifest_path):
        '''Populates paths from Manifest.db files into _all_files'''
        try:
            db = open_sqlite_db_readonly(manifest_path)
            cursor = db.cursor()
            cursor.execute(
                """
                SELECT fileID, domain, relativePath, file
                FROM Files
                WHERE flags=1
                """
            )
            all_rows = cursor.fetchall()
            for row in all_rows:
                hash_filename = row[0]
                domain = row[1]
                root_path = self.get_root_path_from_domain(domain)
                relative_path = row[2]
                file_metadata = row[3]
                full_path = os.path.join(root_path, relative_path)
                self._all_files[full_path] = hash_filename
                if self.decryption_keys:
                    # Load the file's plist and find the encryption key
                    tmp_file_plist = get_plist_content(row[3])
                    tmp_wrapped_key = tmp_file_plist["EncryptionKey"]["NS.data"]

                    # Store the results into a dict for future
                    self._all_file_meta[full_path] = {}
                    self._all_file_meta[full_path]['Class'] = int.from_bytes(tmp_wrapped_key[0:4], byteorder="little")
                    self._all_file_meta[full_path]['Key'] = tmp_wrapped_key[4:]
                    self._all_file_meta[full_path]['Size'] = tmp_file_plist["Size"]
                self.files_metadata[hash_filename] = file_metadata
            db.close()
        except Exception as ex:
            logfunc(f'Error opening Manifest.db from {manifest_path}, ' + str(ex))
            raise ex

    def build_files_list_from_manifest_mbdb(self, manifest_path):
        '''Populates paths from Manifest.mbdb files into _all_files'''
        def getint(data, offset, intsize):
            """Retrieve an integer (big-endian) and new offset from the current offset"""
            value = 0
            while intsize > 0:
                value = (value << 8) + data[offset]
                offset = offset + 1
                intsize = intsize - 1
            return value, offset

        def getstring(data, offset, binary=False):
            """Retrieve a string and new offset from the current offset into the data"""
            if chr(data[offset]) == chr(0xFF) and chr(data[offset+1]) == chr(0xFF):
                return '', offset+2  # Blank string
            length, offset = getint(data, offset, 2)  # 2-byte length
            value = "" if binary else data[offset:offset+length].decode()
            return value, (offset + length)

        def process_mbdb_file(manifest_path):
            files = []
            with open(manifest_path, 'rb') as f:
                data = f.read()
            if data[0:4].decode() != "mbdb":
                raise UnicodeDecodeError("This does not look like an MBDB file")
            offset = 4
            offset = offset + 2  # value x05 x00, not sure what this is
            while offset < len(data):
                domain, offset = getstring(data, offset)
                filename, offset = getstring(data, offset)
                _, offset = getstring(data, offset, True)
                _, offset = getstring(data, offset, True)
                _, offset = getstring(data, offset, True)
                mode, offset = getint(data, offset, 2)
                _, offset = getint(data, offset, 4)
                _, offset = getint(data, offset, 4)
                _, offset = getint(data, offset, 4)
                _, offset = getint(data, offset, 4)
                _, offset = getint(data, offset, 4)
                _, offset = getint(data, offset, 4)
                _, offset = getint(data, offset, 4)
                _, offset = getint(data, offset, 8)
                _, offset = getint(data, offset, 1)
                numprops, offset = getint(data, offset, 1)
                for _ in range(numprops):
                    _, offset = getstring(data, offset, True)
                    _, offset = getstring(data, offset, True)
                hash_filename = hashlib.sha1(f"{domain}-{filename}".encode()).hexdigest()
                files.append((hash_filename, domain, filename, mode))
            return files

        try:
            all_rows = process_mbdb_file(manifest_path)
            for row in all_rows:
                hash_filename = row[0]
                domain = row[1]
                root_path = self.get_root_path_from_domain(domain)
                relative_path = row[2]
                full_path = os.path.join(root_path, relative_path)
                self._all_files[full_path] = hash_filename
                if not stat.S_ISREG(row[3]):
                    self._not_files.add(full_path)
        except Exception as ex:
            logfunc(f'Error opening Manifest.mbdb from {self.directory}, ' + str(ex))
            raise ex

    def _matching_keys(self, filepattern):
        '''The backup paths filepattern matches, case for case on every host, as iOS
        paths are case sensitive. fnmatch.filter, used before, lowercased both sides on
        Windows only.'''
        pattern = match_form(filepattern)
        return [key for key in self._all_files if fnmatch.fnmatchcase(match_form(key), pattern)]

    def search(self, filepattern, return_on_first_hit=False, force=False):
        if filepattern in self.searched and not force:
            pathlist = self.searched[filepattern]
            return self.searched[filepattern][0] if return_on_first_hit and pathlist else pathlist
        pathlist = []
        for relative_path in self._matching_keys(filepattern):
            hash_filename = self._all_files[relative_path]
            if self.backup_type == "db":
                original_location = os.path.join(self.directory, hash_filename[:2], hash_filename)
                metadata = get_plist_content(self.files_metadata[hash_filename])
                creation_date = metadata.get('Birth', 0)
                modification_date = metadata.get('LastModified', 0)
                times = _manifest_times(metadata)
            else:
                original_location = os.path.join(self.directory, hash_filename)
                # TO DO: extract creation and modification dates from manifest.mbdb
                creation_date = 0
                modification_date = 0
                times = None  # the mbdb record's times are not read
            data_path = _path_inside(self.data_folder, sanitize_file_path(relative_path))
            if is_platform_windows():
                data_path = data_path.replace('/', '\\')
            if original_location not in self.copied or force:
                try:
                    data_path = self._unique_data_path(
                        data_path, original_location, hash_source=relative_path)
                    os.makedirs(os.path.dirname(data_path), exist_ok=True)

                    # Handle encrypted backups differently, don't just copy the encrypted files
                    if self.decryption_keys:
                        protection_classes = self.decryption_keys[0]
                        # Snag the right protection class
                        tmp_file_meta = self._all_file_meta[relative_path]
                        if tmp_file_meta['Class'] not in protection_classes:
                            logfunc(f'Can\'t locate the protection class for {relative_path}: {tmp_file_meta["Class"]}')
                            raise KeyError
                        tmp_protection_class = protection_classes[tmp_file_meta['Class']]

                        # Grab the file's key
                        tmp_file_wrapped_key = tmp_file_meta['Key']
                        tmp_file_unwrapped_key = crypt.aes_key_unwrap(tmp_protection_class['Unwrapped'],
                                                                      tmp_file_wrapped_key)

                        # Open the file and snag the contents
                        with open(original_location, "rb") as temp_original_file:
                            # Decrypt the contents, Apple uses a 0'd out 16-byte IV
                            cipher = Cipher(
                                algorithms.AES(tmp_file_unwrapped_key),
                                modes.CBC(b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'))
                            decryptor = cipher.decryptor()
                            decrypted_contents = decryptor.update(temp_original_file.read()) + decryptor.finalize()

                            # Write the decrypt into the expected located, without its padding
                            with _in_full(data_path) as target, open(target, "wb") as temp_new_file:
                                temp_new_file.write(_backup_file_plaintext(
                                    decrypted_contents, tmp_file_meta['Size'], relative_path))

                    # If not encrypted, just copy the thing
                    else:
                        _copy_in_full(original_location, data_path)

                    source_path = relative_path.replace('\\', '/')
                    # an encrypted backup's file is staged as its plaintext, which is
                    # not the bytes the backup holds; its kind says so
                    file_info = FileInfo(source_path, creation_date, modification_date,
                                         kind='decrypted file' if self.decryption_keys
                                         else 'file', times=times)
                    self.file_infos[data_path] = file_info
                    self.copied[original_location] = data_path
                except OSError as ex:
                    line = f'Could not copy {original_location} to {data_path} ' + str(ex)
                    if relative_path in self._not_files:
                        logfunc(line)
                    else:
                        self._say_not_staged(original_location, line)
                        if original_location not in self.copied:
                            continue  # there is no file to hand over
                        data_path = self.copied[original_location]
            else:
                data_path = self.copied[original_location]
            pathlist.append(data_path)
            if return_on_first_hit:
                self.searched[filepattern] = pathlist
                return data_path
        self.searched[filepattern] = pathlist
        return pathlist


def _compressed_tar_streams():
    """The reader classes tarfile wraps a compressed tar in, for the codecs this Python has."""
    streams = []
    for module, name in (('gzip', 'GzipFile'), ('bz2', 'BZ2File'), ('lzma', 'LZMAFile'),
                         ('compression.zstd', 'ZstdFile')):
        try:
            streams.append(getattr(importlib.import_module(module), name))
        except (ImportError, AttributeError):
            pass
    return tuple(streams)


def _pax_seconds(value):
    """Unix seconds from a PAX header time (decimal text, UTC); None when it does not
    parse or is outside the datetime range."""
    try:
        seconds = float(value)
    except (TypeError, ValueError):
        return None
    return seconds if _EARLIEST_UNIX_SECONDS <= seconds <= _LATEST_UNIX_SECONDS else None


# A GNU-format tar header: the magic and version fields hold "ustar  \0" (OLDGNU_MAGIC
# in GNU tar's tar.h, used by its gnu and oldgnu formats). Where a POSIX header keeps
# its name prefix (bytes 345 to 500), this header keeps atime (345, 12 bytes) and ctime
# (357, 12 bytes), which GNU tar fills only for --incremental (-G) and
# --listed-incremental (-g) archives and leaves as NULs otherwise.
_GNU_TAR_MAGIC = b'ustar  \0'
_GNU_TAR_TIME_FIELDS = (('access', 345), ('change', 357))
# GNU tar's incremental archives store each folder as a dumpdir member (type 'D',
# GNUTYPE_DUMPDIR in tar.h: "a dir entry that contains the names of files that were
# in the dir at the time the dump was made"). tarfile does not know the type and
# reads it as a file.
_GNUTYPE_DUMPDIR = b'D'


class _GnuTimesTarInfo(tarfile.TarInfo):
    """A TarInfo that keeps a GNU-format header's atime and ctime fields.

    tarfile reads bytes 345 to 500 of every header as a POSIX name prefix, whatever
    the magic says, so a member whose GNU header holds atime and ctime was staged and
    reported as '<atime digits>/<name>', and the two times were dropped. GNU tar reads
    a prefix only from a POSIX header (magic "ustar" and a NUL). Here a GNU header's
    name is put back as stored and its two time fields are kept, raw, for
    tar_member_times(). Every other header is read exactly as tarfile reads it.

    tarfile builds a member with frombuf(), or on newer patch releases with
    _frombuf(), which frombuf() calls; both are covered and the work is done once.
    """
    __slots__ = ('gnu_time_fields',)

    @classmethod
    def frombuf(cls, buf, encoding, errors):
        return cls._keep_gnu_fields(super().frombuf(buf, encoding, errors), buf, encoding, errors)

    @classmethod
    def _frombuf(cls, buf, encoding, errors, **kwargs):
        built = super()._frombuf(buf, encoding, errors, **kwargs)
        return cls._keep_gnu_fields(built, buf, encoding, errors)

    @staticmethod
    def _keep_gnu_fields(member, buf, encoding, errors):
        if hasattr(member, 'gnu_time_fields'):
            return member
        fields = None
        if bytes(buf[257:265]) == _GNU_TAR_MAGIC:
            raw = bytes(buf[345:369])
            fields = raw if raw.strip(b'\0') else None
            prefix = tarfile.nts(buf[345:500], encoding, errors)
            if (prefix and member.type not in tarfile.GNU_TYPES
                    and member.name.startswith(prefix + '/')):
                member.name = member.name[len(prefix) + 1:]
        member.gnu_time_fields = fields
        return member


def _gnu_header_seconds(member, field_name, field):
    """Unix seconds from a 12-byte GNU header time field, or None.

    GNU tar writes the seconds as 11 octal digits and a NUL, or, when they do not fit,
    a leading 0x80 (0xFF for a negative time) and the other 11 bytes as a big-endian
    base-256 number in two's complement (to_chars in create.c). The octal form is
    read as GNU tar reads it (from_header in list.c): one leading NUL and leading
    spaces skipped, the digits ended by a NUL or a space. An all-NUL field was not
    written and is None. 0 is kept as stored, as the header's mtime is. A field that
    does not parse, or a time outside the datetime range, is logged and None.
    """
    if not field.strip(b'\0'):
        return None
    seconds = None
    if field[0] in (0x80, 0xFF):
        seconds = int.from_bytes(field[1:], 'big')
        if field[0] == 0xFF:
            seconds -= 1 << (8 * (len(field) - 1))
    else:
        text = field[1:] if field[:1] == b'\0' else field
        text = text.lstrip(b' ')
        digits = len(text) - len(text.lstrip(b'01234567'))
        if digits and not text[digits:].strip(b'\0 '):
            seconds = int(text[:digits], 8)
    if seconds is None or not _EARLIEST_UNIX_SECONDS <= seconds <= _LATEST_UNIX_SECONDS:
        what = 'is not a number' if seconds is None else 'is outside the range a date can hold'
        logfunc(f"INFO: Tar member '{member.name}': the {field_name} time field of its "
                f"GNU-format header ({field.hex()}) {what}. That time is not recorded.")
        return None
    return seconds


def _tar_pax_time(member, pax, keyword):
    """(found, seconds) for one PAX time record of a member. A record that is present
    but empty deletes the value (POSIX pax), so it is found with None; a record that
    does not parse is logged and found with None."""
    if keyword not in pax:
        return False, None
    value = pax[keyword]
    if value == '':
        return True, None
    seconds = _pax_seconds(value)
    if seconds is None:
        logfunc(f"INFO: Tar member '{member.name}': its PAX {keyword} record ({value[:40]!r}) "
                "is not a time a date can hold. That time is not recorded.")
    return True, seconds


def tar_member_times(member):
    """The StagedTimes a tar member records, all from its headers.

    modified: the header's mtime, which a PAX mtime record replaces (tarfile reads
    that into member.mtime). accessed and changed: a PAX atime or ctime record, or
    else the atime or ctime field of a GNU-format header (written by GNU tar for
    incremental archives; read here from _GnuTimesTarInfo). A PAX record wins over
    the header field: POSIX pax takes an attribute from an extended header record
    before the header block, and GNU tar decodes its extended header after the header
    block, over it. created:
    the PAX LIBARCHIVE.creationtime record, which libarchive (bsdtar) writes from a
    file's birth time and reads back as one. A ustar header records the modification
    time alone. A time of 0 is kept: tar stores it, and 0 is a legal value.
    """
    pax = member.pax_headers or {}
    gnu = getattr(member, 'gnu_time_fields', None)
    times = []
    for (field_name, start), keyword in zip(_GNU_TAR_TIME_FIELDS, ('atime', 'ctime')):
        found, seconds = _tar_pax_time(member, pax, keyword)
        if not found and gnu:
            seconds = _gnu_header_seconds(member, field_name, gnu[start - 345:start - 333])
        times.append(seconds)
    created = _tar_pax_time(member, pax, 'LIBARCHIVE.creationtime')[1]
    return staged_times(member.mtime, times[0], times[1], created, sources=TIME_SOURCE_TAR,
                        zero_is_unset=False)


class FileSeekerTar(_IndexedNames, FileSeekerBase):
    """
    This is a class that extends FileSeekerBase to facilitate searching and extracting files
    from a tar archive. It supports both gzip and regular tar files.
    Attributes:
        tar_file_path (str): The path to the tar file.
        data_folder (str): The directory where extracted files will be stored.
        is_gzip (bool): Indicates if the tar file is gzipped (read from its bytes, not its name).
        tar_file (tarfile.TarFile): The opened tar file object.
        searched (dict): A dictionary to keep track of searched file patterns and their results.
        copied (dict): A dictionary to keep track of files that have been copied.
        file_infos (dict): A dictionary to store file information for extracted files.
    Methods:
        __init__(tar_file_path, data_folder):
            Initializes the FileSeekerTar instance with the specified tar file path and data folder.
        search(filepattern, return_on_first_hit=False, force=False):
            Searches for files matching the given pattern in the tar archive and extracts them to the data folder.
            Returns a list of paths to the extracted files or the first hit if specified.
        cleanup():
            Closes the tar file to free up resources.

    A tar can store one member name more than once (an appended archive does).
    A search matches each name once. Entries holding the same bytes are staged
    once, from the last entry, which is the one tar itself extracts. When the
    entries differ, the entry recording the latest modification time is staged
    under the name (the earlier entry on a tie), and every other version is
    staged beside it as <name>~tar-entry-<N><ext>, N being the entry's position
    in the archive, and logged. Those other versions are not returned to
    artifacts, so an artifact reads one version of each name.
    """

    def __init__(self, tar_file_path, data_folder):
        FileSeekerBase.__init__(self)
        # 'r' lets tarfile tell the compression from the archive's own bytes, so a plain
        # tar named .tar.gz, or an xz tar named .tgz, opens as what it is.
        mode = 'r'
        self.tar_file = tarfile.open(tar_file_path, mode, tarinfo=_GnuTimesTarInfo)
        self.is_gzip = isinstance(self.tar_file.fileobj, gzip.GzipFile)
        self.data_folder = data_folder
        self._spool_path = None
        if isinstance(self.tar_file.fileobj, _compressed_tar_streams()):
            self._read_from_a_decompressed_copy(tar_file_path, mode)
        self.searched = {}
        self.copied = {}
        self.file_infos = {}
        self._init_dest_guard(self.data_folder)
        self._search_members, self._other_versions = self._index_member_names()
        roots = windows_volume_roots(member.name for member in self._search_members)
        log_windows_volume_roots(roots)
        self._fold_roots = roots

    def _match_entries(self):
        return (self._member_target(member.name) for member in self._search_members)

    def _read_from_a_decompressed_copy(self, tar_file_path, mode):
        """Decompress a compressed tar once and read the plain copy instead.

        A compressed stream can only seek backwards by decompressing again from its
        start. Each search reads its matches in archive order, but artifacts search one
        after another, so reading a compressed tar in place rewinds over and over. On a
        5.36 GB Android extraction that was 56 rewinds and 220 GB decompressed as a
        .tar.gz (347 s against 33 s for the plain tar), and about two hours projected
        as a .tar.xz. The copy sits in the report folder and is deleted by cleanup(),
        or at exit if a run never reaches it. When it cannot be written, the archive is
        read in place as before.
        """
        spool = os.path.join(os.path.dirname(os.path.normpath(self.data_folder)), '_decompressed_input.tar')
        logfunc(f'Decompressing {os.path.basename(tar_file_path)} once so its files can be read in any order')
        started = timex.time()
        written = False
        try:
            self.tar_file.fileobj.seek(0)
            with open(spool, 'wb') as out:
                copyfileobj(self.tar_file.fileobj, out, 16 << 20)
            written = True
        except OSError as ex:
            logfunc(f'Could not write the decompressed copy ({ex.strerror or type(ex).__name__}); '
                    'reading the compressed archive in place, which is much slower')
        finally:
            if not written and os.path.exists(spool):
                os.remove(spool)
        self.tar_file.close()
        if not written:
            self.tar_file = tarfile.open(tar_file_path, mode, tarinfo=_GnuTimesTarInfo)
            return
        self._spool_path = spool
        atexit.register(self._discard_spool)
        self.tar_file = tarfile.open(spool, 'r:', tarinfo=_GnuTimesTarInfo)
        logfunc(f'Decompressed {os.path.getsize(spool):,} bytes in {timex.time() - started:.0f} s')

    def _index_member_names(self):
        """One member per distinct name, in archive order, and the other versions of any name stored twice."""
        by_name = {}
        for index, member in enumerate(self.tar_file.getmembers()):
            by_name.setdefault(member.name, []).append((index, member))
        search_members = []
        other_versions = {}
        repeated = differing = 0
        for name, entries in by_name.items():
            if len(entries) < 2:
                search_members.append(entries[0][1])
                continue
            repeated += 1
            contents = [self._member_content_key(member) for _, member in entries]
            if len(set(contents)) == 1:
                search_members.append(entries[-1][1])
                continue
            differing += 1
            # Latest recorded time wins; on a tie the earlier entry does.
            pick = max(((member.mtime, -position), position)
                       for position, (_, member) in enumerate(entries))[1]
            search_members.append(entries[pick][1])
            seen = {contents[pick]}
            for position, (index, member) in enumerate(entries):
                if position != pick and contents[position] not in seen:
                    seen.add(contents[position])
                    other_versions.setdefault(name, []).append((index, member))
        if repeated:
            versions = sum(len(v) for v in other_versions.values())
            logfunc(f'INFO: {repeated} member name(s) are stored more than once in this archive. '
                    f'{repeated - differing} repeat the same content and are staged once. '
                    f'{differing} hold different content: the entry recording the latest '
                    f'modification time is staged under the name, and {versions} other version(s) '
                    f'are staged beside it as <name>~tar-entry-<N><ext>, N being the entry\'s '
                    f'position in the archive. Artifacts read the version under the name.')
        return search_members, other_versions

    def _member_content(self, member):
        """A file object over what the member holds, None for a folder or a link to
        one, or _NOT_IN_ARCHIVE for a link whose target the archive does not hold.

        A hard link stores no data of its own and a symbolic link only its target's
        name, so both are read as the member they point to, as the folder seeker
        reads a link that stays inside the input. Read as themselves they staged as
        empty files, and a link to a folder staged that way blocked every file under
        its name: in an Android full file system tar, data/user/0 is a hard link to
        data/data. A link whose target the archive does not hold is left out by search
        and logged, as the folder seeker leaves out a link that resolves outside the input.
        A GNU dumpdir member is a folder too: staged as a file, it blocked every
        file under its name."""
        if member.isdir() or member.type == _GNUTYPE_DUMPDIR:
            return None
        if member.islnk() or member.issym():
            try:
                return self.tar_file.extractfile(member)
            except KeyError:
                return _NOT_IN_ARCHIVE
        return tarfile.ExFileObject(self.tar_file, member)

    def _member_content_key(self, member):
        """What a member holds: the digest of a regular file's bytes, else its type and link target."""
        if not member.isreg():
            return (member.type, member.linkname, member.size)
        digest = hashlib.sha256()
        with tarfile.ExFileObject(self.tar_file, member) as fin:
            for chunk in iter(lambda: fin.read(1 << 20), b''):
                digest.update(chunk)
        return (member.size, digest.hexdigest())

    def peek(self, filepattern, size=PEEK_SIZE):
        """Each file member filepattern matches, as search() matches it, read only as far
        as its first size bytes; nothing is written. A compressed tar is read in member
        order, so peek() reads forward through it as search() does."""
        found = []
        pattern = _PathPattern(filepattern)
        for position in self._matching_positions(pattern):
            member = self._search_members[position]
            try:
                content = self._member_content(member)
                if content is None or content is _NOT_IN_ARCHIVE:
                    continue
                with content:
                    head, note = content.read(size), ''
            except (OSError, tarfile.TarError) as ex:
                head, note = None, f'not read: {ex}'
            info = FileInfo(member.name, 0, member.mtime,
                            kind='link' if member.issym() or member.islnk() else 'file',
                            times=tar_member_times(member))
            logfunc(f'Read the first {len(head or b""):,} bytes of {member.name} without staging it'
                    + (f' ({note})' if note else ''))
            found.append(PeekedFile(member.name, member.size, info, head, note))
        return found

    def search(self, filepattern, return_on_first_hit=False, force=False):
        if filepattern in self.searched and not force:
            self._say_links_left_out(filepattern)
            pathlist = self.searched[filepattern]
            return self.searched[filepattern][0] if return_on_first_hit and pathlist else pathlist
        pathlist = []
        pattern = _PathPattern(filepattern)
        for position in self._matching_positions(pattern):
            member = self._search_members[position]
            clean_name = sanitize_file_path(member.name)
            full_path = _path_inside(self.data_folder, clean_name, folder=member.isdir())
            if member.name not in self.copied or force:
                try:
                    content = self._member_content(member)
                    if content is _NOT_IN_ARCHIVE:
                        self._leave_out_link(member.name, member.linkname,
                                             'is not in the archive', filepattern)
                        continue
                    if content is None:
                        # a folder, or a link to one: no file to hand over
                        os.makedirs(full_path, exist_ok=True)
                    else:
                        full_path = self._unique_data_path(str(full_path), member.name)
                        parent_dir = os.path.dirname(full_path)
                        if not os.path.exists(parent_dir):
                            os.makedirs(parent_dir)
                        with content, _in_full(full_path) as target, open(target, "wb") as fout:
                            copyfileobj(content, fout, 1 << 20)
                        file_info = FileInfo(member.name, 0, member.mtime,
                                             kind='link' if member.issym() or member.islnk()
                                             else 'file', times=tar_member_times(member))
                        self.file_infos[full_path] = file_info
                        self.copied[member.name] = full_path
                        self._set_time(full_path, member)
                        self._stage_other_versions(member.name)
                except OSError as ex:
                    line = f'Could not write file to filesystem, path was {member.name} ' + str(ex)
                    if member.isdir():
                        logfunc(line)
                    else:
                        self._say_not_staged(member.name, line)
                    if member.name not in self.copied:
                        continue  # there is no file to hand over
            else:
                full_path = self.copied[member.name]
            pathlist.append(full_path)
            if return_on_first_hit:
                self.searched[filepattern] = pathlist
                return full_path
        self._say_links_left_out(filepattern)
        self.searched[filepattern] = pathlist
        return pathlist

    @staticmethod
    def _set_time(path, member):
        """Give the staged copy its time. Without it the file is there all the same, so it is not lost."""
        try:
            os.utime(path, (member.mtime, member.mtime))
        except OSError as ex:
            logfunc(f'Could not set the time of {path}: {ex}')

    def _stage_other_versions(self, name):
        """Stage each other version of a name whose entries hold different content."""
        for index, member in self._other_versions.get(name, ()):
            base, ext = os.path.splitext(_path_inside(self.data_folder, sanitize_file_path(name)))
            dest_path = self._unique_data_path(
                f'{base}~tar-entry-{index}{ext}', (name, index),
                hash_source=f'{name}~tar-entry-{index}')
            try:
                parent = os.path.dirname(dest_path)
                if parent:
                    os.makedirs(parent, exist_ok=True)
                with _in_full(dest_path) as target, \
                        tarfile.ExFileObject(self.tar_file, member) as fin, open(target, 'wb') as fout:
                    copyfileobj(fin, fout)
                self._set_time(dest_path, member)
                logfunc(f'INFO: {name} is stored more than once with different content; '
                        f'entry {index} ({member.size} bytes) staged as {dest_path}')
            except OSError as ex:
                self._say_not_staged(
                    (name, index),
                    f'Could not write file to filesystem, path was {name} (entry {index}) ' + str(ex))

    def cleanup(self):
        self.tar_file.close()
        if self._spool_path:
            atexit.unregister(self._discard_spool)
            self._discard_spool()

    def _discard_spool(self):
        """Close the archive and delete the decompressed copy made for it."""
        self.tar_file.close()
        if self._spool_path and os.path.exists(self._spool_path):
            os.remove(self._spool_path)
        self._spool_path = None


# A zip member's DOS date and time records no time zone (APPNOTE.TXT 6.3.10,
# 4.4.6). Two extra fields record the times in UTC:
#
# - NTFS (0x000a), APPNOTE.TXT 6.3.10 section 4.5.5: four reserved bytes, then
#   attributes, each a tag, a size and data. Tag 0x0001 holds Mtime, Atime and
#   Ctime (file creation time), 8 bytes each, which Info-ZIP extrafld.txt calls
#   64-bit NTFS file times: 100-nanosecond intervals since 1601-01-01 UTC.
# - Extended timestamp (0x5455), Info-ZIP extrafld.txt: a flags byte, then the
#   times it flags as Unix seconds, UTC. The central directory copy, which is the
#   one zipfile reads into ZipInfo.extra, need hold only the modification time,
#   and its flags still describe the local header copy. A block can also set bit 3
#   and store four values in both copies: modification, access, change (ctime) and
#   birth (creation) time. That layout is documented for GrayKey zips (files_full.zip)
#   by gkls (slo-sleuth, https://github.com/slo-sleuth/gkls,
#   commit 1b8690309c0270ae6f74c83df89ebe976fb83b6b, README.md lines 140 to 152)
#   and read the same way by FFS-Explorer (KlasScripts, commit
#   15a52d0f48847e8387059e07e846bbf2b33f3d50, app/adapters/graykey.py lines 149
#   to 156). So a block with bit 3 set takes its creation time from the fourth
#   value, and its third value, a change time, is never read as one.
#
# The NTFS field is preferred, then the extended timestamp, then the DOS date and
# time. A field that is malformed is logged and skipped, never fatal.
#
# A Cellebrite CLBX zip is told apart by a root member named version that starts
# with CLBX-, beside metadata<suffix>/metadata.msgpack for each filesystem<suffix>/
# it holds. The CLBX specification (https://github.com/cellebrite-labs/clbx,
# commit 3fc10c5f626d75c3265bc745ef0e6ef67a4d6224, README.md) names that file the
# authoritative per-file metadata: a MessagePack map from the path under
# filesystem<suffix>/ to the file's stat values, with mtime, ctime, atime and btime
# in nanoseconds. A CLBX member's times come from that record only, never from its
# extended timestamp field: on the corpus CLBX zips checked on 2026-10-23
# (felix_ios17, otto_ios17, dexter_ios18, iphone11_ios17, felix23_ios16, abe_ios16
# and adams_iphone12mini) the field's three values were equal to each other on
# every file member, and equal to the record's atime on all but 16 members of
# iphone11_ios17 and 18,573 of felix_ios17, whose records hold an atime of INT64_MAX
# or past the year 2100 while the field holds zero (nonzero on 223 of the
# felix_ios17 members).
_NTFS_EXTRA_ID = 0x000a
_NTFS_TIMES_TAG = 0x0001
_EXTENDED_TIMESTAMP_ID = 0x5455
_FILETIME_AT_UNIX_EPOCH = 116444736000000000
_LATEST_UNIX_SECONDS = 253402300799  # 9999-12-31 23:59:59 UTC, the last whole second datetime holds
_EARLIEST_UNIX_SECONDS = -62135596800  # 0001-01-01 00:00:00 UTC, the first second datetime holds
_CLBX_VERSION_MEMBER = 'version'
_CLBX_MAGIC = b'CLBX-'
_CLBX_METADATA_DIR = 'metadata'
_CLBX_METADATA_FILE = '/metadata.msgpack'
_CLBX_FILESYSTEM_DIR = 'filesystem'
# The int64 extremes are read as no time. The specification defines no value for a
# missing time. INT64_MAX was found as an mtime or atime on felix_ios17 (8,993 and
# 10,030 records) and iphone11_ios17 (16 each); INT64_MIN was found in no time field
# of the seven corpus CLBX zips above, which hold zero in some time fields instead.
_CLBX_NO_TIME = -(1 << 63)  # INT64_MIN, also what a time that is not an integer is packed as
_CLBX_NO_TIMES = (_CLBX_NO_TIME, (1 << 63) - 1)
# (btime, mtime, atime, ctime) in nanoseconds, kept per member
_CLBX_PACKED_TIMES = struct.Struct('<qqqq')
_CLBX_TIME_FIELDS = (b'btime', b'mtime', b'atime', b'ctime')


def _filetime_to_unix(value):
    """Unix seconds for an NTFS file time; None for 0, which records no time."""
    if value == 0:
        return None
    seconds = (value - _FILETIME_AT_UNIX_EPOCH) / 10_000_000
    if seconds > _LATEST_UNIX_SECONDS:
        raise ValueError(f'file time {value} is after the year 9999')
    return seconds


def _zip_extra_blocks(extra):
    """Each (header id, data) in a zip extra field, and a problem for a cut block."""
    blocks, offset = [], 0
    while offset + 4 <= len(extra):
        header_id, size = struct.unpack_from('<HH', extra, offset)
        data = extra[offset + 4:offset + 4 + size]
        if len(data) < size:
            return blocks, (f'extra field block 0x{header_id:04x} declares {size} bytes '
                            f'and {len(data)} remain')
        blocks.append((header_id, data))
        offset += 4 + size
    return blocks, None


def _ntfs_extra_times(data):
    """(modified, accessed, changed, created) Unix seconds from an NTFS (0x000a) block's data.

    The field records no change time, so changed is always None.

    Returns None when the block holds no times attribute. Raises ValueError when
    the block or its times attribute is shorter than its layout needs, or a time
    is out of range.
    """
    if len(data) < 4:
        raise ValueError(f'{len(data)} bytes, fewer than its 4 reserved bytes')
    offset = 4
    while offset + 4 <= len(data):
        tag, size = struct.unpack_from('<HH', data, offset)
        if offset + 4 + size > len(data):
            raise ValueError(f'attribute 0x{tag:04x} declares {size} bytes and '
                             f'{len(data) - offset - 4} remain')
        if tag == _NTFS_TIMES_TAG:
            if size < 24:
                raise ValueError(f'times attribute holds {size} bytes, not 24')
            modified, accessed, created = struct.unpack_from('<QQQ', data, offset + 4)
            return (_filetime_to_unix(modified), _filetime_to_unix(accessed), None,
                    _filetime_to_unix(created))
        offset += 4 + size
    return None


def _extended_timestamp_times(data, problems):
    """(modified, accessed, changed, created, four_value) from an extended timestamp
    (0x5455) block's data.

    The times follow the flags byte in flag bit order, 4 bytes each: bit 0
    modification, bit 1 access, bit 2 creation (Info-ZIP extrafld.txt). Some
    writers put all of them in the central directory copy. When bit 3 is set the
    block is read as the four-value layout described above (gkls for the layout,
    FFS-Explorer for the flag reading): bit 2 is then a change time, which is
    read as the change time, and the bit 3 value is the creation (birth) time.
    four_value says the block was read that way. Every read is bounded by the
    block's declared size: a value the block is too short to hold is None (a block too
    short for its flagged modification time is not read at all, and logged). The
    same flag bit order reading of the three-value block is in extract_timestamps.py
    (abrignoni/Misc-Scripts, commit 922d1ab8314790d79e32f616a12562e89bf2dbd0,
    zipMACtimes/extract_timestamps.py lines 12 to 26), the script for Alexis
    Brignoni, 'Full file system extractions in zip: MAC times', 2024-05-24,
    https://abrignoni.blogspot.com/2024/05/full-file-system-extractions-in-zip-mac.html
    """
    if not data:
        problems.append('extended timestamp field (0x5455) not read: it holds no flags byte')
        return None
    flags, offset = data[0], 1
    modified = accessed = changed = created = None

    def value_at(at):
        return struct.unpack_from('<I', data, at)[0] if len(data) >= at + 4 else None

    if flags & 1:
        if len(data) < offset + 4:
            problems.append(f'extended timestamp field (0x5455) not read: flags 0x{flags:02x} '
                            f'name a modification time and it holds {len(data)} bytes')
            return None
        modified, = struct.unpack_from('<I', data, offset)
        offset += 4
    if flags & 2:
        accessed = value_at(offset)
        offset += 4
    four_value = bool(flags & 8)
    if four_value:
        if flags & 4:
            # the change time in the four-value layout, never a creation time
            changed = value_at(offset)
            offset += 4
        created = value_at(offset)
    elif flags & 4:
        created = value_at(offset)
    return modified, accessed, changed, created, four_value


def zip_dos_time_text(info):
    """A zip member's DOS date and time as text, exactly as zipfile decodes it from the
    central directory: no zone, and no check that it is a valid date."""
    return '{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}'.format(*info.date_time)


def _zip_recorded_times(info):
    """Each time the extra fields record, by field, and what could not be read.

    Returns (values, sources, problems): values is [modified, accessed, changed,
    created], sources the field each came from, None where none.
    Each time comes from the NTFS field, else from the extended timestamp field,
    else is None, chosen time by time.
    """
    blocks, cut = _zip_extra_blocks(info.extra or b'')
    problems = [cut] if cut else []
    ntfs = unix = None
    for header_id, data in blocks:
        if header_id == _NTFS_EXTRA_ID and ntfs is None:
            try:
                ntfs = _ntfs_extra_times(data)
            except ValueError as ex:
                problems.append(f'NTFS extra field (0x000a) not read: {ex}')
        elif header_id == _EXTENDED_TIMESTAMP_ID and unix is None:
            unix = _extended_timestamp_times(data, problems)
    fields = []
    if ntfs:
        fields.append((ntfs, TIME_SOURCE_NTFS))
    if unix:
        fields.append((unix[:4], TIME_SOURCE_FOUR_VALUE if unix[4] else TIME_SOURCE_EXTENDED))
    values, sources = [None] * 4, [None] * 4
    for times, source in fields:
        for slot, value in enumerate(times):
            if values[slot] is None and value is not None:
                values[slot], sources[slot] = value, source
    return values, sources, problems


def zip_member_reading(info):
    """Everything FileSeekerZip records about a zip member's times, from one reading.

    Returns (creation, modification, staged, times, problems): the four values
    zip_member_times returns, and times, the StagedTimes of the same reading: the
    four times, their sources and the DOS date and time as text (modified_no_zone). A member of a CLBX
    zip takes its times from the CLBX metadata instead (FileSeekerZip).
    """
    values, sources, problems = _zip_recorded_times(info)
    modified, created = values[0], values[3]
    staged = modified if modified else timex.mktime(info.date_time + (0, 0, -1))
    times = staged_times(*values, sources=sources, modified_no_zone=zip_dos_time_text(info))
    return created, modified, staged, times, problems


def zip_member_times(info):
    """The times FileSeekerZip records for a zip member, and what it could not read.

    Returns (creation, modification, staged, problems). creation and modification
    are the FileInfo times: Unix seconds, UTC, from the NTFS field, else from the
    extended timestamp field, else None. staged is the modification time given to
    the staged copy: the modification time above when it is nonzero, else the DOS
    date and time read as local time. problems describes each field not read.
    """
    created, modified, staged, _times, problems = zip_member_reading(info)
    return created, modified, staged, problems


_ZIP_UTF8_FLAG = 0x800


def _zip_utf8_member_name(info):
    """The name of a zip member whose name is UTF-8 stored without the UTF-8 flag, else None.

    A member without the UTF-8 flag (general purpose bit 11) has its name read by
    zipfile as cp437, as the zip specification says. Some writers store UTF-8 names
    without setting the flag, so a name such as an iOS attachment's CJK file name
    comes out garbled and an artifact asking for the name its database stores never
    finds it. When the flag is not set, the name zipfile read is the cp437 one (no
    Unicode Path extra field replaced it), and its bytes are valid UTF-8 holding a
    character outside ASCII, the UTF-8 name is returned. A name that is not valid
    UTF-8 keeps its cp437 reading. A real cp437 name whose bytes also form valid
    UTF-8 would be read as UTF-8.
    """
    if info.flag_bits & _ZIP_UTF8_FLAG:
        return None
    orig = info.orig_filename
    if not isinstance(orig, str) or orig.isascii():
        return None
    # zipfile cuts the name at a NUL and turns os.sep into '/'; the same is done here.
    def normalised(name):
        name = name.split('\x00', 1)[0]
        return name.replace(os.sep, '/') if os.sep != '/' else name
    if info.filename != normalised(orig):
        return None
    try:
        name = orig.encode('cp437').decode('utf-8')
    except (UnicodeEncodeError, UnicodeDecodeError):
        return None
    if name.isascii():
        return None
    return normalised(name)


def read_zip_utf8_member_names(zip_file):
    """Give each member with a UTF-8 name stored without the UTF-8 flag its UTF-8 name.

    Only ZipInfo.filename changes, so each member still opens by its ZipInfo:
    zipfile checks the local header against orig_filename, which is left as read.
    NameToInfo is rebuilt from the member list as zipfile builds it (a later entry
    of a name wins), so a member also opens by its new name. Returns how many names
    changed. The member list is read in place (filelist, the list infolist()
    returns) and nothing is kept per member, so this pass adds no memory on an
    archive where no name changes.
    """
    members = getattr(zip_file, 'filelist', None)
    if members is None:
        members = zip_file.infolist()
    changed = 0
    for info in members:
        name = _zip_utf8_member_name(info)
        if name is not None and name != info.filename:
            info.filename = name
            changed += 1
    if changed:
        zip_file.NameToInfo = {info.filename: info for info in members}
    return changed


def clbx_metadata_members(zip_file):
    """{filesystem<suffix>/: metadata<suffix>/metadata.msgpack} for a CLBX zip, else None.

    A zip is read as CLBX when its root version member starts with CLBX- and it
    holds at least one metadata<suffix>/metadata.msgpack. A version member that
    cannot be read means the zip is not read as CLBX.
    """
    try:
        with zip_file.open(_CLBX_VERSION_MEMBER) as version:
            if version.read(len(_CLBX_MAGIC)) != _CLBX_MAGIC:
                return None
    except (KeyError, OSError, EOFError) + _ZIP_MEMBER_ERRORS:
        return None
    members = {}
    for name in zip_file.namelist():
        if (name.startswith(_CLBX_METADATA_DIR) and name.endswith(_CLBX_METADATA_FILE)
                and name.count('/') == 1):
            suffix = name[len(_CLBX_METADATA_DIR):-len(_CLBX_METADATA_FILE)]
            members[f'{_CLBX_FILESYSTEM_DIR}{suffix}/'] = name
    return members or None


def _clbx_member_names(prefix, key):
    """The member names a CLBX metadata key can be stored under.

    The key is the path's bytes. The member name is normally those bytes read as
    UTF-8. On felix23_ios16 (369 members) and abe_ios16 (366), checked on
    2026-10-23, every member with no record under that name had the UTF-8 flag
    set and a name equal to the key's bytes read as Latin-1, so that name is tried
    next. With both, every member below filesystem<suffix>/ on the seven corpus
    CLBX zips named above had a record; the filesystem<suffix>/ directory member
    itself has none on five of them.
    """
    try:
        yield prefix + key.decode('utf-8')
    except UnicodeDecodeError:
        pass
    yield prefix + key.decode('latin-1')


def read_clbx_metadata(zip_file, metadata_member, prefix, records, msgpack):
    """Add the (btime, mtime, atime, ctime) of each member a CLBX metadata.msgpack names to records.

    records maps the member name, as zipfile stores it, to the four times in
    nanoseconds packed by _CLBX_PACKED_TIMES; a time the record does not hold as an
    integer is packed as _CLBX_NO_TIME. A record whose path is not a member of the
    zip is skipped: the specification says the file can list files whose content
    was not extracted. The map is streamed one record at a time and only the four
    times are kept, so the other stat values and extended attributes of at most one
    record are held at once.
    Returns the number of records added. Raises what msgpack or zipfile raise for
    a damaged file; the records read before it stay in records.
    """
    by_name = getattr(zip_file, 'NameToInfo', None)
    if by_name is None:
        by_name = {info.filename: info for info in zip_file.infolist()}
    added = 0
    with zip_file.open(metadata_member) as stream:
        unpacker = msgpack.Unpacker(stream, raw=True)
        for _ in range(unpacker.read_map_header()):
            key = unpacker.unpack()
            record = unpacker.unpack()
            if not isinstance(key, bytes) or not isinstance(record, dict):
                continue
            for name in _clbx_member_names(prefix, key):
                info = by_name.get(name) or by_name.get(name + '/')
                if info is not None:
                    break
            else:
                continue
            times = [record.get(field) for field in _CLBX_TIME_FIELDS]
            times = [value if isinstance(value, int) and not isinstance(value, bool)
                     and _CLBX_NO_TIME <= value < (1 << 63) else _CLBX_NO_TIME for value in times]
            records[info.filename] = _CLBX_PACKED_TIMES.pack(*times)
            added += 1
    return added


def _clbx_seconds(nanoseconds):
    """Unix seconds for a CLBX stat time; None for an int64 extreme or a value datetime cannot hold.

    Any other value is returned as stored, including a time past the year 2100
    (9,772 mtimes on felix_ios17, checked 2026-10-23).
    """
    if nanoseconds in _CLBX_NO_TIMES:
        return None
    seconds = nanoseconds / 1_000_000_000
    if not _EARLIEST_UNIX_SECONDS <= seconds <= _LATEST_UNIX_SECONDS:
        return None
    return seconds


class FileSeekerZip(_IndexedNames, FileSeekerBase):
    """
    This is a class that extends FileSeekerBase to facilitate searching and extracting files from a ZIP archive.
    Attributes:
        zip_file (ZipFile): The ZIP file object representing the archive.
        name_list (list): A list of file names contained in the ZIP archive.
        data_folder (str): The directory where extracted files will be stored.
        searched (dict): A dictionary to keep track of searched file patterns and their corresponding paths.
        copied (dict): A dictionary to keep track of files that have been extracted and their paths.
        file_infos (dict): A dictionary to store file information such as creation and modification dates.
    Methods:
        __init__(zip_file_path, data_folder):
            Initializes the FileSeekerZip instance with the specified ZIP file path and data folder.
        search(filepattern, return_on_first_hit=False, force=False):
            Searches for files matching the specified pattern in the ZIP archive and extracts them if found.
        cleanup():
            Closes the ZIP file to free up resources.

    A zip can store one member name more than once. A search matches each name
    once. Entries repeating the same content (same CRC-32 and size) are staged
    once, from the entry ZipFile resolves the name to. When the entries hold
    different content, the entry recording the latest modification time is
    staged under the name (the earlier entry on a tie), and every other
    version is staged beside it as <name>~zip-entry-<N><ext>, N being the
    entry's position in the archive, and logged. Those other versions are not
    returned to artifacts, so an artifact reads one version of each name.

    A staged file's times come from zip_member_reading: the NTFS extra field, else
    the extended timestamp field, else (for the staged copy only) the DOS date and
    time. A malformed field is logged and skipped. In a CLBX zip they come from
    the member's record in the CLBX metadata instead (see _clbx_member_times).
    """

    # How many members' unreadable time fields are logged one by one.
    _TIME_PROBLEMS_LOGGED = 20

    def __init__(self, zip_file_path, data_folder):
        FileSeekerBase.__init__(self)
        self.zip_file = ZipFile(zip_file_path)
        renamed = read_zip_utf8_member_names(self.zip_file)
        if renamed:
            logfunc(f'INFO: {renamed:,} member name(s) are UTF-8 stored without the UTF-8 flag; '
                    f'they are read as UTF-8, not cp437.')
        self.name_list = self.zip_file.namelist()
        self.data_folder = data_folder
        self.searched = {}
        self.copied = {}
        self.file_infos = {}
        self._init_dest_guard(self.data_folder)
        self._clbx = clbx_metadata_members(self.zip_file)
        self._clbx_records = None
        self._clbx_missing_logged = False
        if self._clbx:
            logfunc(f'INFO: CLBX zip: file times are read from {", ".join(sorted(self._clbx.values()))}, '
                    f'not from the zip extra fields.')
        self._search_names, self._chosen, self._other_versions = self._index_member_names()
        # __MACOSX holds Finder metadata, which search and peek skip
        roots = windows_volume_roots(name for name in self._search_names
                                     if not name.startswith("__MACOSX"))
        log_windows_volume_roots(roots)
        self._fold_roots = roots
        self._time_problems = 0

    def _match_entries(self):
        # __MACOSX holds Finder metadata, which search and peek skip
        return (None if name.startswith('__MACOSX') else self._member_target(name)
                for name in self._search_names)

    def _index_member_names(self):
        """Distinct member names, and how to stage a name stored more than once.

        Returns the distinct names in archive order, the entry to stage under
        each name whose copies differ, and the other versions of those names.

        ZipFile keys NameToInfo on the member name while it reads the central
        directory, so that dict is short by exactly the number of names stored more
        than once. Reading its length costs nothing and answers the only question
        the walk below exists to answer. Grouping every member to learn the same
        thing costs a dict entry, a list and a tuple per member: on a 630,560 member
        archive that measured 138 MB, spent to discover that no name repeats.
        NameToInfo is not part of zipfile's documented surface, so an absent one
        falls through to the walk rather than assuming anything.
        """
        by_member_name = getattr(self.zip_file, 'NameToInfo', None)
        if by_member_name is not None and len(self.name_list) == len(by_member_name):
            return list(self.name_list), {}, {}
        by_name = {}
        for index, info in enumerate(self.zip_file.infolist()):
            by_name.setdefault(info.filename, []).append((index, info))
        chosen = {}
        other_versions = {}
        repeated = 0
        for name, entries in by_name.items():
            if len(entries) < 2:
                continue
            repeated += 1
            if len({(info.CRC, info.file_size) for _, info in entries}) == 1:
                continue
            times = self._recorded_mtimes([info for _, info in entries],
                                          ('ntfs', 'dos') if self._clbx else ('ntfs', 'unix', 'dos'))
            # Latest recorded time wins; on a tie the earlier entry does.
            pick = max(((stamp, -i), i) for i, stamp in enumerate(times))[1]
            chosen[name] = entries[pick][1]
            seen = {(entries[pick][1].CRC, entries[pick][1].file_size)}
            for index, info in entries[:pick] + entries[pick + 1:]:
                content = (info.CRC, info.file_size)
                if content not in seen:
                    seen.add(content)
                    other_versions.setdefault(name, []).append((index, info))
        if repeated:
            versions = sum(len(v) for v in other_versions.values())
            logfunc(f'INFO: {repeated} member name(s) are stored more than once in this archive. '
                    f'{repeated - len(chosen)} repeat the same content (CRC-32 and size) and are '
                    f'staged once. {len(chosen)} hold different content: the entry recording the '
                    f'latest modification time is staged under the name, and {versions} other '
                    f'version(s) are staged beside it as <name>~zip-entry-<N><ext>, N being the '
                    f'entry\'s position in the archive. Artifacts read the version under the name.')
        return list(by_name), chosen, other_versions

    @staticmethod
    def _recorded_mtimes(infos, clocks):
        """Modification times recorded for entries of one name, on one clock.

        Uses the first of clocks that every entry carries: the NTFS times
        (0x000a), the extended timestamp (0x5455) or the DOS date and time, so
        entries are only ever compared on the same clock. A CLBX zip leaves out
        the extended timestamp, which does not hold its modification time, and
        its metadata has one record per path, so it cannot order entries of one
        name either.
        """
        def fields(info):
            found = {}
            extra, offset = info.extra, 0
            while offset + 4 <= len(extra):
                header_id, size = struct.unpack_from('<HH', extra, offset)
                body = extra[offset + 4:offset + 4 + size]
                if header_id == 0x5455 and len(body) >= 5 and body[0] & 1:
                    found['unix'] = float(struct.unpack_from('<I', body, 1)[0])
                elif header_id == 0x000a and len(body) >= 16:
                    tag, tag_size = struct.unpack_from('<HH', body, 4)
                    if tag == 1 and tag_size >= 8:
                        found['ntfs'] = struct.unpack_from('<Q', body, 8)[0]
                offset += 4 + size
            found['dos'] = info.date_time
            return found
        recorded = [fields(info) for info in infos]
        for clock in clocks:
            if all(clock in r for r in recorded):
                return [r[clock] for r in recorded]
        return [r['dos'] for r in recorded]

    def _member_times(self, member, info):
        """(creation, modification, staged, times) for one member, from
        zip_member_reading, logging any field it could not read.

        A CLBX member's times come from _clbx_member_times instead.
        """
        if self._clbx:
            return self._clbx_member_times(member, info)
        created, modified, staged, times, problems = zip_member_reading(info)
        if problems:
            self._time_problems += 1
            if self._time_problems <= self._TIME_PROBLEMS_LOGGED:
                logfunc(f'INFO: {member}: {"; ".join(problems)}. Its times come from the '
                        f'next field that holds them, or the zip date and time.')
            if self._time_problems == self._TIME_PROBLEMS_LOGGED:
                logfunc('INFO: further members with time fields that could not be read '
                        'are not logged one by one.')
        return created, modified, staged, times

    def _clbx_times(self):
        """The CLBX records by member name, read from the metadata on first use."""
        if self._clbx_records is not None:
            return self._clbx_records
        self._clbx_records = {}
        try:
            import msgpack  # pylint: disable=import-outside-toplevel
        except ImportError:
            logfunc('INFO: CLBX zip: the msgpack package is not installed, so its metadata is not '
                    'read. Members get no creation or modification time, and staged copies take '
                    'the zip date and time read in this computer\'s time zone. '
                    'Install msgpack (pip install -r requirements.txt) to read them.')
            return self._clbx_records
        for prefix, metadata_member in sorted(self._clbx.items()):
            try:
                read_clbx_metadata(self.zip_file, metadata_member, prefix, self._clbx_records, msgpack)
            except (msgpack.UnpackException, ValueError, OSError, EOFError, KeyError) + _ZIP_MEMBER_ERRORS as ex:
                logfunc(f'INFO: CLBX zip: {metadata_member} could not be read to the end ({ex}); '
                        f'members it did not reach take the zip date and time.')
        return self._clbx_records

    def _clbx_member_times(self, member, info):
        """(creation, modification, staged, times) for a CLBX member, from its metadata record.

        creation is the record's btime and modification its mtime, as Unix seconds.
        times holds those and the record's atime and ctime, with the DOS date and time
        as text; a record's int64 extreme, or a value outside the datetime range, is no
        time there, and 0 is kept.
        staged is that modification time when there is one. A member with no record,
        or a record with no mtime, takes the zip date and time read in this
        computer's zone for its staged copy, as the seeker did before it read extra
        fields. The first member with no record is logged.
        """
        packed = self._clbx_times().get(info.filename)
        created = modified = accessed = changed = None
        if packed is not None:
            btime, mtime, atime, ctime = _CLBX_PACKED_TIMES.unpack(packed)
            created, modified = _clbx_seconds(btime), _clbx_seconds(mtime)
            accessed, changed = _clbx_seconds(atime), _clbx_seconds(ctime)
        elif not self._clbx_missing_logged:
            self._clbx_missing_logged = True
            logfunc(f'INFO: CLBX zip: {member} has no record in the metadata; it and any other '
                    f'member without one get no creation or modification time, and the zip date '
                    f'and time read in this computer\'s time zone for the staged copy.')
        staged = modified if modified else timex.mktime(info.date_time + (0, 0, -1))
        # 0 is kept: the specification does not define it as no time
        times = staged_times(modified, accessed, changed, created, sources=TIME_SOURCE_CLBX,
                             modified_no_zone=zip_dos_time_text(info), zero_is_unset=False)
        return created, modified, staged, times

    @staticmethod
    def _set_staged_time(path, staged, info):
        """Give the staged copy its time, falling back to the DOS date and time. Without either the
        file is there all the same, so it is not lost."""
        try:
            os.utime(path, (staged, staged))
        except (OverflowError, ValueError, OSError) as ex:
            try:
                dos = timex.mktime(info.date_time + (0, 0, -1))
                os.utime(path, (dos, dos))
                logfunc(f'INFO: {path}: time {staged} could not be set ({ex}); '
                        f'the zip date and time is used.')
            except (OverflowError, ValueError, OSError):
                logfunc(f'Could not set the time of {path}: {ex}')

    def peek(self, filepattern, size=PEEK_SIZE):
        """Each file member filepattern matches, as search() matches it, read only as far
        as its first size bytes; nothing is extracted."""
        found = []
        pattern = _PathPattern(filepattern)
        for position in self._matching_positions(pattern):
            member = self._search_names[position]
            if member.startswith("__MACOSX") or member.endswith('/'):
                continue
            source = self._chosen.get(member, member)
            entry = self.zip_file.getinfo(member) if source is member else source
            try:
                with self.zip_file.open(source) as fin:
                    head, note = fin.read(size), ''
            except (OSError, BadZipFile, RuntimeError, NotImplementedError) as ex:
                head, note = None, f'not read: {ex}'
            creation_date, modification_date, _staged, times = self._member_times(member, entry)
            kind = 'link' if stat.S_ISLNK(entry.external_attr >> 16) else 'file'
            info = FileInfo(member, creation_date, modification_date, kind, times=times)
            logfunc(f'Read the first {len(head or b""):,} bytes of {member} without staging it'
                    + (f' ({note})' if note else ''))
            found.append(PeekedFile(member, entry.file_size, info, head, note))
        return found

    def search(self, filepattern, return_on_first_hit=False, force=False):
        if filepattern in self.searched and not force:
            pathlist = self.searched[filepattern]
            return self.searched[filepattern][0] if return_on_first_hit and pathlist else pathlist
        pathlist = []
        pattern = _PathPattern(filepattern)
        for position in self._matching_positions(pattern):
            member = self._search_names[position]
            if member.startswith("__MACOSX"):
                continue
            if member not in self.copied or force:
                source = self._chosen.get(member, member)
                dest_path = None
                try:
                    if member.endswith('/'):
                        # Case-variant directories fold into one on a
                        # case-insensitive volume; their files disambiguate
                        # individually, so directory members take no guard.
                        extracted_path = self._extract_member(member, source=source)
                    else:
                        intended = self._intended_extract_path(member)
                        dest_path = self._unique_data_path(intended, member)
                        extracted_path = self._extract_member(
                            member, dest_path=dest_path, source=source)
                    f = self.zip_file.getinfo(member) if source is member else source
                    creation_date, modification_date, staged, times = self._member_times(member, f)
                    # a zip keeps a symbolic link as a member holding its target's name
                    kind = ('folder' if member.endswith('/') else
                            'link' if stat.S_ISLNK(f.external_attr >> 16) else 'file')
                    file_info = FileInfo(member, creation_date, modification_date, kind,
                                         times=times)
                    self.file_infos[extracted_path] = file_info
                    self._set_staged_time(extracted_path, staged, f)
                    self.copied[member] = extracted_path
                except OSError as ex:
                    line = f'Could not write file to filesystem, path was {member} ' + str(ex)
                    if member.endswith('/'):
                        logfunc(line)
                    else:
                        self._say_not_staged(member, line)
                    if member not in self.copied:
                        _remove_partial(dest_path)
                        continue
                    extracted_path = self.copied[member]
                except _ZIP_MEMBER_ERRORS as ex:
                    # One corrupt member must not abort the whole run.
                    self._say_not_staged(member, f'{_zip_member_skip_reason(ex)}: {member} ({ex})')
                    if member not in self.copied:
                        _remove_partial(dest_path)
                        continue
                    extracted_path = self.copied[member]
                self._stage_other_versions(member)
            else:
                extracted_path = self.copied[member]
            pathlist.append(extracted_path)
            if return_on_first_hit:
                self.searched[filepattern] = pathlist
                return extracted_path
        self.searched[filepattern] = pathlist
        return pathlist

    def _stage_other_versions(self, member):
        """Stage each other version of a name whose copies hold different content."""
        for index, info in self._other_versions.get(member, ()):
            base, ext = os.path.splitext(self._intended_extract_path(member))
            dest_path = self._unique_data_path(
                f'{base}~zip-entry-{index}{ext}', (member, index),
                hash_source=f'{member}~zip-entry-{index}')
            try:
                parent = os.path.dirname(dest_path)
                if parent:
                    os.makedirs(parent, exist_ok=True)
                with _in_full(dest_path) as target, self.zip_file.open(info) as fin, \
                        open(target, 'wb') as fout:
                    copyfileobj(fin, fout)
                self._set_staged_time(dest_path, self._member_times(member, info)[2], info)
                logfunc(f'INFO: {member} is stored more than once with different content; '
                        f'entry {index} ({info.file_size} bytes) staged as {dest_path}')
            except OSError as ex:
                self._say_not_staged(
                    (member, index),
                    f'Could not write file to filesystem, path was {member} (entry {index}) ' + str(ex))
            except _ZIP_MEMBER_ERRORS as ex:
                _remove_partial(dest_path)
                self._say_not_staged(
                    (member, index),
                    f'{_zip_member_skip_reason(ex)}: {member} (entry {index}) ({ex})')

    def _intended_extract_path(self, member):
        clean_member = sanitize_file_path(member)
        parts = [part for part in clean_member.replace('\\', '/').split('/')
                 if part not in ('', '.', '..')]
        if not parts:
            return self.data_folder
        return os.path.join(self.data_folder, *parts)

    def _extract_member(self, member, dest_path=None, source=None):
        """Extract one member, sanitizing names ZipFile.extract() cannot write.

        ZipFile.extract() only replaces a fixed set of printable characters
        (:<>|"?*) and only on Windows; ASCII control characters in the stored
        name (present in real iOS extractions, e.g. chronod icon files) reach
        the OS untouched and Windows rejects them with EINVAL. Members whose
        names need sanitizing are written out manually to a cleaned path.

        dest_path, when given, is the already-disambiguated destination so a
        later case-variant member cannot overwrite an earlier one. source,
        when given, is the entry to read (a ZipInfo) for a name the archive
        stores more than once; otherwise the name resolves as ZipFile resolves it.
        """
        intended = self._intended_extract_path(member)
        if dest_path is None:
            dest_path = intended
        if source is None:
            source = member
        clean_member = sanitize_file_path(member)
        if dest_path == intended and clean_member == member and (
                member.endswith('/') or not os.path.lexists(dest_path)):
            return self.zip_file.extract(source, path=self.data_folder)
        if member.endswith('/'):
            os.makedirs(dest_path, exist_ok=True)
        else:
            parent = os.path.dirname(dest_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with _in_full(dest_path) as target, self.zip_file.open(source) as fin, \
                    open(target, 'wb') as fout:
                fout.write(fin.read())
        return dest_path

    def cleanup(self):
        self.zip_file.close()


class FileSeekerFile(FileSeekerBase):
    """
    This is a class that extends FileSeekerBase to facilitate searching for and copying a specific file
    based on a provided filename pattern. It validates the input file path and manages the copying of the file to a
    designated data folder while keeping track of searched patterns and copied files.
    Attributes:
        single_file_abs_path (str): The absolute path of the single file to be sought.
        data_folder (str): The folder where the file will be copied.
        single_file_basename (str or None): The basename of the file if valid; otherwise None.
        searched (dict): A dictionary to store previously searched patterns and their results.
        copied (dict): A dictionary to track copied files and their destination paths.
        file_infos (dict): A dictionary to store file information objects for copied files.
    Methods:
        search(filepattern, return_on_first_hit=False, force=False):
            Searches for the file based on the provided filename pattern and copies it
            to the data folder if a match is found.
        cleanup():
            Placeholder method for cleanup operations (currently does nothing).

    As for a folder input, the staged-file record's times are left empty (source
    TIME_SOURCE_NONE): os.stat reads the times of the examiner's copy of the file.
    """

    def __init__(self, file_path, data_folder):
        FileSeekerBase.__init__(self)
        self.single_file_abs_path = full_input_path(file_path)
        self.data_folder = data_folder

        if not os.path.isfile(self.single_file_abs_path):
            logfunc(f"Error: Input path '{file_path}' provided to FileSeekerFile is not a valid file.")
            self.single_file_basename = None
        else:
            self.single_file_basename = os.path.basename(self.single_file_abs_path)

        self.searched = {}
        self.copied = {}
        self.file_infos = {}
        self._init_dest_guard(self.data_folder)

    def search(self, filepattern, return_on_first_hit=False, force=False):
        if not self.single_file_basename:
            return []

        if filepattern in self.searched and not force:
            return self.searched[filepattern]

        pattern_to_match_filename_against = None  # The specific filename pattern to use

        if '/' in filepattern or '\\' in filepattern:  # Original pattern contains path separators
            basename_of_pattern = os.path.basename(filepattern)

            # If the original pattern implied a path, we only proceed if its filename component
            # is NOT an overly generic wildcard.
            # Overly generic wildcards for a filename part of a path: '*', '**', '*.*'
            # These suggest matching 'any file' within that path, which isn't specific enough
            # for FileSeekerFile if the user provided one specific file.
            if basename_of_pattern not in ('*', '**', '*.*'):
                pattern_to_match_filename_against = basename_of_pattern
            else:
                # Log that this pattern is too generic for a single file context if it includes paths
                logfunc(f"FileSeekerFile: Artifact pattern '{filepattern}' contains path separators, AND its filename "
                        f"component ('{basename_of_pattern}') is too generic (e.g., '*', '**', '*.*'). "
                        f"FileSeekerFile will not match its single file ('{self.single_file_basename}') "
                        "against such a broad path-based pattern. No match.")
                self.searched[filepattern] = []
                return []
        else:  # Original pattern does not contain path separators (e.g., "*.json", "myfile.db")
            # This is a direct filename pattern.
            pattern_to_match_filename_against = filepattern

        # This safeguard should ideally not be hit if logic above is correct
        if not pattern_to_match_filename_against:
            # logfunc(f"FileSeekerFile: No effective filename pattern was derived from original '{filepattern}' to "
            #         f"match against basename '{self.single_file_basename}'. No match.")
            self.searched[filepattern] = []
            return []

        # One file the examiner chose: its name is matched whatever its case, on every
        # host, since nothing else in the input can be picked up in its place.
        pat = _compile_pattern(match_form(pattern_to_match_filename_against).lower())
        found_data_paths = []

        # logfunc("FileSeekerFile: Attempting to match effective filename pattern "
        #         f"'{pattern_to_match_filename_against}' (derived from artifact pattern "
        #         f"'{filepattern}') against actual file basename '{self.single_file_basename}'")

        if pat(match_form(self.single_file_basename).lower()) is not None:
            # Match successful, proceed to copy
            dest_data_path = os.path.join(self.data_folder, self.single_file_basename)
            if is_platform_windows():
                dest_data_path = dest_data_path.replace('/', '\\')

            if self.single_file_abs_path not in self.copied or force:
                try:
                    dest_data_path = self._unique_data_path(
                        dest_data_path, self.single_file_abs_path,
                        hash_source=self.single_file_basename)
                    os.makedirs(
                        os.path.dirname(dest_data_path) or self.data_folder,
                        exist_ok=True,
                    )
                    s = os.stat(self.single_file_abs_path)
                    _copy_in_full(self.single_file_abs_path, dest_data_path)
                    self.copied[self.single_file_abs_path] = dest_data_path
                    # The file name is all that places this input in the evidence;
                    # the directory it came from is the examiner's, not the device's.
                    file_info_obj = FileInfo(self.single_file_basename, s.st_ctime, s.st_mtime)
                    self.file_infos[dest_data_path] = file_info_obj
                    found_data_paths.append(dest_data_path)
                    # logfunc(f"FileSeekerFile: Matched and copied. Dest: {dest_data_path}")
                except OSError as ex:
                    self._say_not_staged(
                        self.single_file_abs_path, "FileSeekerFile: Could not copy file "
                        f"{self.single_file_abs_path} to {dest_data_path}: {str(ex)}")
            else:  # Already copied
                copied_dest_path = self.copied.get(self.single_file_abs_path)
                if copied_dest_path:
                    found_data_paths.append(copied_dest_path)
                    # logfunc(f"FileSeekerFile: Matched (already copied). Dest: {copied_dest_path}")
        else:
            logfunc("FileSeekerFile: No match for effective filename pattern "
                    f"'{pattern_to_match_filename_against}' against "
                    f"actual file basename '{self.single_file_basename}'")

        self.searched[filepattern] = found_data_paths
        return found_data_paths

    def cleanup(self):
        pass
