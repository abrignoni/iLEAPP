"""Downloads in the unifiedlog_iterator fetch script are tried again when they fail.

GitHub's release download redirects to a signed link, and in CI that link has answered
HTTP 618 "jwt:expired" and failed the build. A new request a little later works, so a
failed or cut-short download is tried again, while a missing file, a refused certificate
and a digest that never matches still stop the run with nothing written.
"""
import hashlib
import http.client
import importlib.util
import pathlib
import ssl
import sys
import unittest
import urllib.error
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

_SPEC = importlib.util.spec_from_file_location(
    'fetch_unifiedlog_iterator',
    REPO_ROOT / 'admin' / 'scripts' / 'fetch_unifiedlog_iterator.py')
fetch = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(fetch)

ARCHIVE = b'the pinned archive'
URL = 'https://example.invalid/archive.tar.gz'


def _response(body):
    response = mock.MagicMock()
    response.__enter__.return_value.read.return_value = body
    return response


class TestDownloadRetries(unittest.TestCase):

    def _fetch(self, outcomes):
        """fetch() over a test asset pinned to ARCHIVE, with urlopen giving each outcome
        in turn, no real pauses and nothing written. Returns the urlopen, sleep and
        _extract mocks and whether the run stopped."""
        assets = {'test-platform': ('archive.tar.gz', hashlib.sha256(ARCHIVE).hexdigest())}
        stopped = False
        with mock.patch.dict(fetch.ASSETS, assets), \
                mock.patch.object(fetch.urllib.request, 'urlopen',
                                  side_effect=outcomes) as urlopen, \
                mock.patch.object(fetch.time, 'sleep') as sleep, \
                mock.patch.object(fetch, '_extract') as extract:
            try:
                fetch.fetch('test-platform')
            except SystemExit:
                stopped = True
        return urlopen, sleep, extract, stopped

    def test_an_expired_download_link_is_fetched_again(self):
        expired = urllib.error.HTTPError(URL, 618, 'jwt:expired', {}, None)
        urlopen, sleep, extract, stopped = self._fetch([expired, _response(ARCHIVE)])
        self.assertFalse(stopped)
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(fetch.DOWNLOAD_PAUSES[0])
        self.assertEqual(extract.call_args.args[0], ARCHIVE)

    def test_a_download_cut_short_is_fetched_again(self):
        for first in (_response(ARCHIVE[:4]),
                      http.client.IncompleteRead(ARCHIVE[:4], len(ARCHIVE) - 4)):
            with self.subTest(first=type(first).__name__):
                urlopen, sleep, extract, stopped = self._fetch([first, _response(ARCHIVE)])
                self.assertFalse(stopped)
                self.assertEqual(urlopen.call_count, 2)
                sleep.assert_called_once_with(fetch.DOWNLOAD_PAUSES[0])
                self.assertEqual(extract.call_args.args[0], ARCHIVE)

    def test_a_digest_that_never_matches_is_refused_after_every_try(self):
        tries = len(fetch.DOWNLOAD_PAUSES) + 1
        urlopen, sleep, extract, stopped = self._fetch(
            [_response(b'not the archive') for _ in range(tries)])
        self.assertTrue(stopped)
        self.assertEqual(urlopen.call_count, tries)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], list(fetch.DOWNLOAD_PAUSES))
        extract.assert_not_called()

    def test_a_download_that_keeps_failing_stops_after_every_try(self):
        tries = len(fetch.DOWNLOAD_PAUSES) + 1
        urlopen, sleep, extract, stopped = self._fetch(
            [urllib.error.HTTPError(URL, 503, 'Service Unavailable', {}, None)] * tries)
        self.assertTrue(stopped)
        self.assertEqual(urlopen.call_count, tries)
        self.assertEqual(sleep.call_count, len(fetch.DOWNLOAD_PAUSES))
        extract.assert_not_called()

    def test_a_missing_file_or_a_refused_certificate_is_not_tried_again(self):
        missing = urllib.error.HTTPError(URL, 404, 'Not Found', {}, None)
        refused = urllib.error.URLError(ssl.SSLCertVerificationError('certificate verify failed'))
        for error in (missing, refused):
            with self.subTest(error=str(error)):
                urlopen, sleep, extract, stopped = self._fetch([error])
                self.assertTrue(stopped)
                self.assertEqual(urlopen.call_count, 1)
                sleep.assert_not_called()
                extract.assert_not_called()


if __name__ == '__main__':
    unittest.main()
