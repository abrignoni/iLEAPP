#!/usr/bin/env python3
"""Install iLEAPP's requirements with the heicreader wheel downloaded and checked first.

requirements.txt names heicreader by the URL of a wheel on its GitHub release, with the wheel's
sha256 after the '#'. On GitHub's runners that download sometimes comes back as a body of about
430 bytes that pip takes as the wheel, and pip stops with "Wheel 'heicreader' ... is invalid"
(iLEAPP CI, 30 November to 1 December 2026). pip retries a download only on a failed connection
or a 500, 502, 503, 520 or 527 status (pip/_internal/network/session.py), so it never tries
again, and the job fails.

So this has pip download the wheel for this platform on its own (``pip download``, which keeps
pip's proxy, certificate and configuration settings), checks the file against the sha256, and
tries again after a pause when the download fails or the file differs. It then installs
requirements.txt without its heicreader lines, and after that the checked wheel from the local
file. pip would download a URL requirement again even with the same wheel installed, which is
why the lines are left out rather than installed over.

Any arguments are passed to both pip installs, for example
``--only-binary=:all: --no-binary=biplist,pgpy,nska-deserialize`` or ``-r other.txt``, which is
then resolved together with requirements.txt. Of them, only the network and output options
(``--proxy``, ``--cert``, ``-q`` and the like) are passed to ``pip download``.
A plain ``pip install -r requirements.txt`` still works and checks the same sha256.

In a GitHub Actions job the wheel is also kept in RUNNER_TEMP/heicreader-wheel, which
.github/actions/heicreader-wheel saves and restores with actions/cache. A restored wheel is
used only when its sha256 is the one in requirements.txt.

Usage: python admin/scripts/install_requirements.py [pip options]
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REQUIREMENTS = os.path.join(ROOT, 'requirements.txt')
HEICREADER_LINE = re.compile(r'^\s*heicreader\s*@\s*(?P<url>[^\s;]+)\s*(?:;\s*(?P<marker>.*\S))?\s*$', re.I)
SHA256_FRAGMENT = re.compile(r'^sha256=([0-9a-f]{64})$')
PAUSES = (10, 30, 60, 120)
# pip options that take a value and apply to `pip download` as they do to `pip install`.
NETWORK_OPTIONS = frozenset({'--proxy', '--cert', '--client-cert', '--trusted-host', '--timeout',
                             '--retries', '--keyring-provider'})
OUTPUT_FLAGS = frozenset({'--quiet', '--verbose', '--disable-pip-version-check', '--isolated',
                          '--no-input', '--no-color'})


def heicreader_lines(text):
    """(line, url, marker) for each heicreader line in a requirements file."""
    found = []
    for line in text.splitlines():
        match = HEICREADER_LINE.match(line)
        if match:
            found.append((line, match.group('url'), match.group('marker')))
    return found


def without_heicreader(text):
    """The requirements with the heicreader lines left out; fails if there are none."""
    lines = {line for line, _url, _marker in heicreader_lines(text)}
    if not lines:
        raise SystemExit('requirements.txt names no heicreader wheel; nothing to download')
    return '\n'.join(line for line in text.splitlines() if line not in lines) + '\n'


def marker_matches(marker, environment=None):
    """Whether a marker holds here (or in environment), evaluated by pip's own copy of packaging."""
    if not marker:
        return True
    try:
        from pip._vendor.packaging.markers import Marker  # pylint: disable=import-outside-toplevel
    except ImportError:
        from packaging.markers import Marker  # pylint: disable=import-outside-toplevel
    return Marker(marker).evaluate(environment)


def wheel_for_this_platform(text, matches=None):
    """The URL of the heicreader wheel whose marker holds here, or None. Fails if several hold."""
    matches = matches or marker_matches
    urls = [url for _line, url, marker in heicreader_lines(text) if matches(marker)]
    if len(urls) > 1:
        raise SystemExit(f'requirements.txt names {len(urls)} heicreader wheels for this platform: {urls}')
    return urls[0] if urls else None


def split_sha256(url):
    """(url without its fragment, the sha256 in the fragment). Fails when there is no sha256."""
    base, _hash_mark, fragment = url.partition('#')
    found = SHA256_FRAGMENT.match(fragment)
    if not found:
        raise SystemExit(f'the heicreader URL carries no #sha256=<64 hex digits>: {url}')
    return base, found.group(1)


def download_options(pip_options):
    """The pip options that also apply to `pip download`: network settings and output level."""
    kept = []
    options = iter(pip_options)
    for option in options:
        name = option.split('=', 1)[0]
        if name in NETWORK_OPTIONS:
            kept.append(option)
            if '=' not in option:
                kept.append(next(options))
        elif name in OUTPUT_FLAGS or re.fullmatch(r'-[qv]+', option):
            kept.append(option)
    return kept


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def download_checked(url, sha256, folder, pip_options=(), run=subprocess.run, sleep=time.sleep, pauses=PAUSES):
    """Have pip download url into folder until the file's sha256 matches; try again after each pause."""
    destination = os.path.join(folder, os.path.basename(urllib.parse.urlparse(url).path))
    command = ([sys.executable, '-m', 'pip', 'download', '--no-deps', '--no-cache-dir', '--dest', folder]
               + download_options(list(pip_options)) + [f'heicreader @ {url}#sha256={sha256}'])
    for attempt in range(len(pauses) + 1):
        if os.path.exists(destination):
            os.remove(destination)
        returncode = run(command, cwd=ROOT, check=False).returncode
        if returncode == 0 and os.path.exists(destination):
            found = file_sha256(destination)
            if found == sha256:
                print(f'heicreader download {attempt + 1}: sha256 matches', flush=True)
                return destination
            print(f'heicreader download {attempt + 1}: the file has sha256 {found}, not {sha256}', flush=True)
        else:
            print(f'heicreader download {attempt + 1}: pip download exited {returncode}', flush=True)
        if attempt < len(pauses):
            print(f'trying again in {pauses[attempt]} s', flush=True)
            sleep(pauses[attempt])
    if os.path.exists(destination):
        os.remove(destination)
    raise SystemExit(f'heicreader: no download of {url} matched sha256 {sha256} in {len(pauses) + 1} tries')


def checked_wheel(url, sha256, folder, pip_options=()):
    """The wheel with this sha256: the one kept by a GitHub Actions job, or a checked download."""
    kept = None
    if os.environ.get('RUNNER_TEMP'):
        kept = os.path.join(os.environ['RUNNER_TEMP'], 'heicreader-wheel',
                            os.path.basename(urllib.parse.urlparse(url).path))
        if os.path.exists(kept) and file_sha256(kept) == sha256:
            print('heicreader: the wheel from the cache matches the sha256, not downloading it', flush=True)
            return kept
    wheel = download_checked(url, sha256, folder, pip_options)
    if kept:
        os.makedirs(os.path.dirname(kept), exist_ok=True)
        shutil.copyfile(wheel, kept)
    return wheel


def main(pip_options):
    pip = [sys.executable, '-m', 'pip', 'install'] + pip_options
    with open(REQUIREMENTS, encoding='utf-8') as handle:
        text = handle.read()
    trimmed_text = without_heicreader(text)
    url = wheel_for_this_platform(text)
    with tempfile.TemporaryDirectory() as folder:
        wheel = None
        if url is None:
            print('requirements.txt has no heicreader wheel for this platform; installing without it')
        else:
            base, sha256 = split_sha256(url)
            wheel = checked_wheel(base, sha256, folder, pip_options)
        # The file stays in the repository root so the relative whl_files/ paths in it resolve.
        with tempfile.NamedTemporaryFile('w', suffix='.txt', dir=ROOT, delete=False, encoding='utf-8') as handle:
            handle.write(trimmed_text)
            trimmed = handle.name
        try:
            subprocess.run(pip + ['-r', trimmed], cwd=ROOT, check=True)
        finally:
            os.remove(trimmed)
        if wheel:
            subprocess.run(pip + [wheel], cwd=ROOT, check=True)


if __name__ == '__main__':
    main(sys.argv[1:])
