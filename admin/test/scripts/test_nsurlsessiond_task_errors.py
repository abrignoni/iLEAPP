"""Background URL Session Tasks reports the NSError archived with a task.

The session_tasks table and the error archive layout are the ones in tasks.sqlite of a public
iOS 17.3 extraction (iphone11_ios17); every value is invented."""
import pathlib
import plistlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import nsurlsessiondTasks as module

SESSION_TASKS = (
    'CREATE TABLE session_tasks ( identifier int NOT NULL, task_kind int, creation_time real, state '
    'int, suspend_count int, task_description text, original_request blob, current_request blob, '
    'response blob, earliest_begin_date real, responded_to_will_begin_delayed_request_callback int, '
    'error blob, retry_error blob, file_url text, download_file_url text, bundle_id text, session_id '
    'text NOT NULL, has_started int, should_cancel_on_disconnect int, base_priority int, '
    'base_priority_set_explicitly int, discretionary int, discretionary_override int, '
    'unique_identifier blob NOT NULL, storage_partition_identifier text, '
    'count_of_bytes_client_expects_to_send int, count_of_bytes_client_expects_to_receive int, '
    'count_of_bytes_received int, count_of_bytes_sent int, count_of_bytes_expected_to_send int, '
    'count_of_bytes_expected_to_receive int, bytes_per_second_limit int, persona_unique_string text, '
    'expected_progress_target int, may_be_demoted_to_discretionary int, '
    'tls_minimum_supported_protocol_version int, tls_maximum_supported_protocol_version int, '
    'has_sz_extractor int, does_sz_extractor_consume_extracted_data int, '
    'updated_streaming_zip_modification_date int, started_user_initiated int, additional_properties '
    'blob, path_to_download_task_file text, retry_count int, loading_priority real, qos int, '
    'background_trailers blob, task_metrics blob, av_url text, av_destination_url text, av_options '
    'blob, av_initialized_with_av_asset int, av_temporary_destination_url text, av_asset_title text, '
    'av_asset_artwork_data blob, av_asset_url text, av_asset_download_token int, '
    'av_asset_download_child_download_session_identifier text, av_enable_spi_delegate_callbacks int, '
    'av_download_config blob, av_asset_options_plist blob, resumable_upload_data blob, '
    'UNIQUE(identifier, session_id))')


def ns_error(domain, code, description):
    def cls(name, *parents):
        return {'$classname': name, '$classes': [name, *parents, 'NSObject']}
    objects = ['$null',
               {'NSCode': code, 'NSDomain': plistlib.UID(2), 'NSUserInfo': plistlib.UID(3),
                 '$class': plistlib.UID(6)},
               domain,
               {'NS.keys': [plistlib.UID(4)], 'NS.objects': [plistlib.UID(5)], '$class': plistlib.UID(7)},
               'NSLocalizedDescription', description,
               cls('NSURLError', 'NSError'), cls('NSDictionary')]
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver',
                           '$top': {'root': plistlib.UID(1)}, '$objects': objects},
                          fmt=plistlib.PlistFormat.FMT_BINARY)


class NsurlsessiondTaskErrorTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        folder = self.root / 'private/var/mobile/Library/com.apple.nsurlsessiond'
        folder.mkdir(parents=True)
        self.db = str(folder / 'tasks.sqlite')
        con = sqlite3.connect(self.db)
        con.execute(SESSION_TASKS)
        con.executemany('INSERT INTO session_tasks (identifier, creation_time, session_id, unique_identifier, '
                        'bundle_id, error) VALUES (?, ?, ?, ?, ?, ?)',
                        [(1, 700000000.0, 'session-a', b'\x01', 'com.example.app',
                          ns_error('NSURLErrorDomain', -1001, 'The request timed out.')),
                         (2, 700000100.0, 'session-a', b'\x02', 'com.example.app', None)])
        con.commit()
        con.close()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _run(self):
        context = SimpleNamespace(get_files_found=lambda: [self.db])
        return module.nsurlsessiondTasks.__wrapped__(context)

    def test_the_archived_error_and_a_row_without_one(self):
        headers, rows, _ = self._run()
        self.assertEqual(headers[-3:], ('Error Domain', 'Error Code', 'Error Description'))
        self.assertEqual([len(row) for row in rows], [len(headers)] * 2)
        self.assertEqual(rows[0][-3:], ('NSURLErrorDomain', -1001, 'The request timed out.'))
        self.assertEqual(rows[1][-3:], ('', '', ''))

    def test_an_error_that_is_not_an_archive_is_logged_by_type(self):
        con = sqlite3.connect(self.db)
        con.execute('UPDATE session_tasks SET error = ? WHERE identifier = 1', (b'not a plist',))
        con.commit()
        con.close()
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, _ = self._run()
        self.assertEqual(rows[0][-3:], ('', '', ''))
        self.assertNotIn(str(self.root), log.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
