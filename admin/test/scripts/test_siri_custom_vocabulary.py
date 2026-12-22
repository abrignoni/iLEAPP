"""Synthetic checks for siriCustomVocabulary: Sent/Latest merge, App Shortcut skip, odd and bad input."""
import os
import plistlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import siriCustomVocabulary as module

ACCOUNT = '0' * 40
GROUP_ID = '100000000000000001@g.us'
CHAT_ID = 'any;+;0123456789abcdef0123456789abcdef'


class TestSiriCustomVocabulary(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, app, vocab_type, kind, value=None, raw=None):
        path = os.path.join(self.tmp, 'mobile', 'Library', 'Assistant', 'CustomVocabulary', app, ACCOUNT,
                            vocab_type, f'{kind}Vocabulary.plist')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as handle:
            handle.write(raw if raw is not None else plistlib.dumps(value, fmt=plistlib.PlistFormat.FMT_BINARY))
        return path

    @staticmethod
    def vocab(app, vocab_type, items):
        return {'appBundleID': app, 'intentSlot': vocab_type, 'version': 1, 'vocabularyItems': items}

    def run_module(self, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: os.path.relpath(p, self.tmp))
        with mock.patch.object(module, 'logfunc') as log:
            result = module.siriCustomVocabulary.__wrapped__(context)
        return result, log

    def test_sent_and_latest_merge_into_flags(self):
        app, slot = 'com.example.chat', 'ContactGroupNameType'
        both = {'string': 'Group A', 'vocabularyIdentifier': GROUP_ID, 'requiresUserIdentification': False}
        sent_only = {'string': 'Group B', 'vocabularyIdentifier': CHAT_ID, '_siriID': 'x'}
        files = [self.write(app, slot, 'Sent', self.vocab(app, slot, [both, sent_only])),
                 self.write(app, slot, 'Latest', self.vocab(app, slot, [both]))]
        (headers, rows, source), _ = self.run_module(files)
        self.assertEqual(headers[4:], ('In LatestVocabulary.plist', 'In SentVocabulary.plist'))
        self.assertEqual(rows, [(app, slot, 'Group A', GROUP_ID, 'Yes', 'Yes'),
                                (app, slot, 'Group B', CHAT_ID, 'No', 'Yes')])
        self.assertEqual(len(source.split('\n')), 2)

    def test_app_shortcut_phrases_are_skipped_by_identifier_shape(self):
        app = 'com.example.notes'
        files = [
            self.write(app, 'AutoShortcutNameType', 'Latest', self.vocab(app, 'AutoShortcutNameType', [
                {'string': 'Make a note', 'vocabularyIdentifier': 'CreateNoteIntent##Make a ${applicationName} note'},
                {'string': 'Odd entry', 'vocabularyIdentifier': 'not a phrase form'},
            ])),
            self.write(app, 'NotebookItemTitleType', 'Latest', self.vocab(app, 'NotebookItemTitleType', [
                {'string': 'List One'},
            ])),
        ]
        (_, rows, _), log = self.run_module(files)
        self.assertEqual([(r[1], r[2], r[3]) for r in rows],
                         [('AutoShortcutNameType', 'Odd entry', 'not a phrase form'),
                          ('NotebookItemTitleType', 'List One', '')])
        self.assertIn('1 entries whose identifier starts with a name followed by ## not reported',
                      log.call_args_list[-1].args[0])

    def test_bad_file_and_odd_shapes(self):
        bad = self.write('com.example.a', 'ContactNameType', 'Sent', raw=(
            b'<?xml version="1.0"?><plist version="1.0"><dict><key>d</key><date>not-a-date</date>'
            b'</dict></plist>'))
        odd = self.write('com.example.b', 'PhotoAlbumNameType', 'Latest',
                         {'vocabularyItems': ['not a dict', {'string': 7}]})
        not_list = self.write('com.example.c', 'PhotoAlbumNameType', 'Sent',
                              {'appBundleID': 'com.example.c', 'vocabularyItems': 'x'})
        (_, rows, source), log = self.run_module([bad, odd, not_list])
        self.assertEqual(rows, [('com.example.b', 'PhotoAlbumNameType', '', '', 'Yes', 'No')])
        self.assertEqual(source.split('\n'), [odd, not_list])
        self.assertIn('could not read', log.call_args_list[0].args[0])


if __name__ == '__main__':
    unittest.main()
