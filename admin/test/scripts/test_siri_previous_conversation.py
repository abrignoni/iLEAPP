"""Synthetic checks for siriPreviousConversation: utterance indices, item classes, nesting and bad input."""
import os
import plistlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import siriPreviousConversation as module


def tokens(*words):
    return [{'$class': 'Token', 'text': w, 'removeSpaceBefore': False, 'removeSpaceAfter': False} for w in words]


def phrase(*interpretations):
    return {'$class': 'Phrase', 'interpretations': [{'tokens': tokens(*words)} for words in interpretations]}


def node(item_type, ace, children=()):
    return {'Item': {'Type': item_type, 'AceObject': ace}, 'ChildNodes': list(children)}


def recognized(phrases, utterances=None, title=None):
    recognition = {'$class': 'Recognition', 'phrases': phrases}
    if utterances is not None:
        recognition['utterances'] = [{'interpretationIndices': u} for u in utterances]
    ace = {'$class': 'SpeechRecognized', 'recognition': recognition}
    if title:
        ace['title'] = title
    return node('RecognizedSpeech', ace)


class TestSiriPreviousConversation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, children, raw=None, name='mobile'):
        path = os.path.join(self.tmp, name, 'Library', 'Assistant', 'PreviousConversation')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        value = {'Version': 1, 'LanguageCode': 'en-US', 'RootNode': {'Version': 1, 'ChildNodes': children}}
        with open(path, 'wb') as handle:
            handle.write(raw if raw is not None else plistlib.dumps(value, fmt=plistlib.PlistFormat.FMT_BINARY))
        return path

    def run_module(self, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: os.path.relpath(p, self.tmp))
        with mock.patch.object(module, 'logfunc') as log:
            result = module.siriPreviousConversation.__wrapped__(context)
        return result, log

    def test_first_utterance_follows_its_indices(self):
        phrases = [phrase(['call'], ['fall']), phrase(['the', 'shop'], ['a', 'shop'])]
        path = self.write([recognized(phrases, [[1, 0], [0, 1]], title='Maybe you said')])
        (headers, rows, source), _ = self.run_module([path])
        self.assertEqual(headers[9], ('Latitude', 'latitude'))
        row = rows[0]
        self.assertEqual(row[:6], ('1', 'RecognizedSpeech', 'SpeechRecognized', 'fall the shop',
                                   'call a shop', 'Maybe you said'))
        self.assertEqual(row[12], 'en-US')
        self.assertEqual(source, path)

    def test_missing_utterances_and_out_of_range_index(self):
        phrases = [phrase(['open'], ['often']), phrase(['notes'])]
        path = self.write([recognized(phrases), recognized(phrases, [[0, 5]])])
        (_, rows, _), log = self.run_module([path])
        self.assertEqual(rows[0][3], 'open notes')
        self.assertEqual(rows[1][3], 'open')
        self.assertIn('out of range for phrase 2', log.call_args_list[0].args[0])

    def test_partial_reply_snippet_and_nesting(self):
        partial = node('PartialSpeechResult', {'$class': 'SpeechPartialResult', 'tokens': tokens('set', 'a')})
        reply = node('View', {'$class': 'AssistantUtteranceView', 'speakableText': 'Done.',
                              'dialogIdentifier': 'Example#done'})
        snippet = node('View', {'$class': 'Snippet', 'cardData': b'\x1a\x00',
                                'sash': {'title': 'Maps', 'applicationBundleIdentifier': 'com.example.maps'},
                                'referencedCommands': [{'$class': 'RecordLocationActivity', 'location': {
                                    'label': 'Example Park', 'latitude': 10.5, 'longitude': -20.25,
                                    'street': '1 Example Way', 'subThoroughfare': '1',
                                    'thoroughfare': 'Example Way', 'city': 'Town', 'stateCode': 'ST',
                                    'postalCode': '00000', 'countryCode': 'XX'}}]})
        path = self.write([partial, node('View', reply['Item']['AceObject'], [snippet])])
        (_, rows, _), _ = self.run_module([path])
        self.assertEqual([(r[0], r[2], r[3]) for r in rows],
                         [('1', 'SpeechPartialResult', 'set a'), ('2', 'AssistantUtteranceView', 'Done.'),
                          ('2.1', 'Snippet', 'Maps')])
        self.assertEqual(rows[1][6], 'Example#done')
        self.assertEqual(rows[2][7:12], ('com.example.maps', 'Example Park', 10.5, -20.25,
                                         '1 Example Way, Town, ST, 00000, XX'))

    def test_bad_file_is_logged_and_others_still_read(self):
        bad = self.write([], raw=(b'<?xml version="1.0"?><plist version="1.0"><dict><key>d</key>'
                                  b'<date>not-a-date</date></dict></plist>'), name='a')
        good = self.write([node('View', {'$class': 'AssistantUtteranceView', 'text': 'Hi.'})], name='b')
        (_, rows, source), log = self.run_module([bad, good])
        self.assertEqual([r[3] for r in rows], ['Hi.'])
        self.assertEqual(source, good)
        self.assertIn('could not read', log.call_args_list[0].args[0])


if __name__ == '__main__':
    unittest.main()
