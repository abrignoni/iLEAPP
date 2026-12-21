"""Voice Triggers reports trainingType as stored and the utteranceWav path under its own name."""
import inspect
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.artifacts import voiceTriggers as module


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def named(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row, strict=True)) for row in rows]


class VoiceTriggersTrainingType(unittest.TestCase):
    def run_module(self, record):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / 'Library/VoiceTrigger/SAT/x/td/audio'
            folder.mkdir(parents=True)
            (folder / 'sample.json').write_text(json.dumps(record), encoding='utf-8')
            (folder / 'sample.wav').write_bytes(b'RIFF')
            with mock.patch.object(module, 'check_in_media', side_effect=lambda path: Path(path).name):
                return named(inspect.unwrap(module.voiceTriggers)(Context(root)))

    def test_values_are_reported_as_stored(self):
        row, = self.run_module({'grainedDate': '20230102', 'trainingType': 'implicit',
                                'utteranceWav': '/other/folder/sample.wav'})
        self.assertEqual(row['Date (grainedDate, no time or zone)'], '2023-01-02')
        self.assertEqual(row['Training Type'], 'implicit')
        self.assertEqual(row['Utterance Wav Path'], '/other/folder/sample.wav')
        self.assertEqual(row['Audio File'], 'sample.wav')

    def test_missing_key_is_blank(self):
        row, = self.run_module({'grainedDate': 'other'})
        self.assertEqual(row['Date (grainedDate, no time or zone)'], 'other')
        self.assertEqual(row['Training Type'], '')


if __name__ == '__main__':
    unittest.main()
