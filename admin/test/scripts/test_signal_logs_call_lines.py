"""Signal logs: the source file is reported as logged and both Ice Updates layouts are read."""
import inspect
import tempfile
import unittest
from pathlib import Path

from scripts.artifacts import signalLogs as module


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
    return [dict(zip(names, row)) for row in rows]

LOG = 'Library/Caches/Logs/org.whispersystems.signal 2023-01-02--03-04-05-000.log'


def line(source, message):
    return f'2023/01/02 03:04:05:100  \U0001f49a [{source}:12 handle]: {message}\n'


def received(kind):
    return f'handling content: <Content: <CallMessage type: {kind}, id: 42 />>'


class SignalLogCallLines(unittest.TestCase):
    def run_module(self, function, lines):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / LOG
            path.parent.mkdir(parents=True)
            path.write_text(''.join(lines), encoding='utf-8')
            return named(inspect.unwrap(function)(Context(root)))

    def test_twin_lines_keep_their_own_source(self):
        rows = self.run_module(module.signalLogCallEvents, [
            line('OWSMessageManager.swift', received('Offer')),
            line('OWSMessageManager.m', received('Offer')),
            line('Other.m', received('Offer'))])
        self.assertEqual([row['Logged Source File'] for row in rows],
                         ['OWSMessageManager.swift', 'OWSMessageManager.m'])

    def test_ice_update_count_layouts(self):
        rows = self.run_module(module.signalLogCallEvents, [
            line('OWSMessageManager.m', received(kind))
            for kind in ('Ice Updates 3', 'Ice Updates (12)', 'legacyHangup')])
        self.assertEqual([row['Detail (as stored)'] for row in rows],
                         ['Ice Updates 3', 'Ice Updates (12)', 'legacyHangup'])
        self.assertEqual({row['Call ID (as stored)'] for row in rows}, {'42'})

    def test_launch_block(self):
        row, = self.run_module(module.signalLogLaunches, [
            line('AppVersion.swift', 'firstAppVersion: 1.0'),
            line('AppVersion.swift', 'lastCompletedLaunchMainAppVersion: 1.1'),
            line('Other.swift', 'x')])
        self.assertEqual(row['First App Version'], '1.0')
        self.assertEqual(row['Last Completed Launch Version (main app)'], '1.1')


if __name__ == '__main__':
    unittest.main()
