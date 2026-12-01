#!/usr/bin/env python3
"""Install iLEAPP's requirements with the heicreader wheel downloaded and checked first.

requirements.txt names heicreader by the URL of a wheel on its GitHub release, with the wheel's
sha256 after the '#'. On GitHub's runners that download sometimes comes back as a body of about
430 bytes that pip takes as the wheel, and pip stops with "Wheel 'heicreader' ... is invalid"
(iLEAPP CI, 30 November to 1 December 2026). pip retries a download only on a failed connection
or a 500, 502, 503, 520 or 527 status (pip/_internal/network/session.py), so it never tries
again, and the job fails.

So this downloads the wheel for this platform itself, compares it with the sha256 in its URL,
and on a mismatch prints what came back and tries again after a pause. It then installs
requirements.txt without its heicreader lines, and after that the checked wheel from the local
file. pip would download a URL requirement again even with the same wheel installed, which is
why the lines are left out rather than installed over.

Any arguments are passed to both pip installs, for example
``--only-binary=:all: --no-binary=biplist,pgpy,nska-deserialize``.
A plain ``pip install -r requirements.txt`` still works and checks the same sha256.

Usage: python admin/scripts/install_requirements.py [pip options]
"""
import hashlib
import http.client
import os
import re
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REQUIREMENTS = os.path.join(ROOT, 'requirements.txt')
HEICREADER_LINE = re.compile(r'^\s*heicreader\s*@\s*(?P<url>[^\s;]+)\s*(?:;\s*(?P<marker>.*\S))?\s*$', re.I)
SHA256_FRAGMENT = re.compile(r'^sha256=([0-9a-f]{64})$')
PAUSES = (10, 30, 60, 120)
SHOWN_BYTES = 200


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


def marker_matches(marker):
    """Whether a requirement marker holds here, evaluated by the packaging copy pip itself uses."""
    if not marker:
        return True
    try:
        from pip._vendor.packaging.markers import Marker  # pylint: disable=import-outside-toplevel
    except ImportError:
        from packaging.markers import Marker  # pylint: disable=import-outside-toplevel
    return Marker(marker).evaluate()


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


def describe(status, content_type, body):
    """One line saying what a download returned, with the start of the body."""
    return (f'status {status}, {len(body)} bytes, Content-Type {content_type!r}, '
            f'first bytes {body[:SHOWN_BYTES]!r}')


def ssl_context():
    """A verifying SSL context that also works on a python.org install with no CA store.

    Those ship without one until 'Install Certificates.command' is run, and requirements are not
    installed yet, so certifi may be missing; pip always carries its own copy of certifi's bundle.
    """
    try:
        import certifi  # pylint: disable=import-outside-toplevel
    except ImportError:
        try:
            from pip._vendor import certifi  # pylint: disable=import-outside-toplevel
        except ImportError:
            return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


def fetch(url, timeout=120):
    """(status, content type, body) of one GET."""
    request = urllib.request.Request(url, headers={'User-Agent': 'leapp-install-requirements'})
    with urllib.request.urlopen(request, timeout=timeout, context=ssl_context()) as response:  # nosec B310: https URL from requirements.txt
        return response.status, response.headers.get('Content-Type'), response.read()


def download_checked(url, sha256, destination, get=fetch, sleep=time.sleep, pauses=PAUSES):
    """Write the body of url to destination once its sha256 matches; try again after each pause."""
    for attempt in range(len(pauses) + 1):
        try:
            status, content_type, body = get(url)
        except (urllib.error.URLError, http.client.HTTPException, OSError) as error:
            print(f'heicreader download {attempt + 1}: {error}', flush=True)
        else:
            if hashlib.sha256(body).hexdigest() == sha256:
                with open(destination, 'wb') as handle:
                    handle.write(body)
                print(f'heicreader download {attempt + 1}: sha256 matches ({len(body)} bytes)', flush=True)
                return destination
            print(f'heicreader download {attempt + 1}: sha256 differs; {describe(status, content_type, body)}',
                  flush=True)
        if attempt < len(pauses):
            print(f'trying again in {pauses[attempt]} s', flush=True)
            sleep(pauses[attempt])
    raise SystemExit(f'heicreader: no download of {url} matched sha256 {sha256} in {len(pauses) + 1} tries')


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
            name = os.path.basename(urllib.parse.urlparse(base).path)
            wheel = download_checked(base, sha256, os.path.join(folder, name))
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
