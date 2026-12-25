#!/usr/bin/env python3
"""Runs the unit tests in admin/test/scripts on several processes at once.

Runs the same tests as

    python -m unittest discover -s admin/test/scripts -p 'test_*.py'

which stays the way to run them on one process. The test files are dealt out in
small batches, and each batch is loaded with unittest's own discovery, one file
at a time.

Each worker has its own copy of the checkout, temporary folder and HOME, because
tests change the working directory and stage files under admin/test/temp.

Exit status is 1 if a batch fails or ends without reporting a test count; 0
otherwise.

Usage: python admin/test/scripts/run_unit_tests.py [--jobs N]
"""
import argparse
import os
import queue
import re
import shutil
import site
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
TESTS = Path('admin') / 'test' / 'scripts'
PATTERN = 'test_*.py'
BATCH_SIZE = 12
RAN_RE = re.compile(r'^Ran (\d+) tests? in ', re.M)
SKIPPED_RE = re.compile(r'^(?:OK|FAILED) \(.*?\bskipped=(\d+)', re.M)


def batches(names, size=BATCH_SIZE):
    """Every name once, in batches of at most size."""
    return [names[start:start + size] for start in range(0, len(names), size)]


def run_batch(names):
    """Run the named test files in this process; returns the exit status."""
    # `python -m unittest` can import from the working directory; a script cannot by itself.
    sys.path.insert(0, os.getcwd())
    suite = unittest.TestSuite()
    for name in names:
        suite.addTests(unittest.TestLoader().discover(str(TESTS), pattern=name))
    return 0 if unittest.TextTestRunner().run(suite).wasSuccessful() else 1


def tests_ran(output):
    """The test count unittest printed last, or None when the batch never got that far."""
    counts = RAN_RE.findall(output)
    return int(counts[-1]) if counts else None


def tests_skipped(output):
    counts = SKIPPED_RE.findall(output)
    return int(counts[-1]) if counts else 0


def work(folder, waiting, results):
    """Take batches until none are left, running each in this worker's own checkout."""
    checkout, home, temp = folder / 'checkout', folder / 'home', folder / 'temp'
    shutil.copytree(REPO_ROOT, checkout, symlinks=True)
    home.mkdir()
    temp.mkdir()
    # The user site folder is found from HOME, so it is pinned before HOME changes.
    environment = dict(os.environ, HOME=str(home), PYTHONUSERBASE=site.getuserbase(),
                       TMPDIR=str(temp))
    while True:
        try:
            names = waiting.get_nowait()
        except queue.Empty:
            return
        started = time.monotonic()
        done = subprocess.run([sys.executable, str(TESTS / Path(__file__).name), '--batch', *names],
                              cwd=checkout, env=environment, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                              encoding='utf-8', errors='replace', check=False)
        results.append((names, done.returncode, done.stdout, time.monotonic() - started))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--jobs', type=int, default=os.cpu_count() or 1,
                        help='processes to run at once (default: one per CPU)')
    parser.add_argument('--batch', nargs='+', metavar='FILE', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.batch:
        return run_batch(args.batch)

    names = sorted(path.name for path in (REPO_ROOT / TESTS).glob(PATTERN))
    waiting = queue.Queue()
    for batch in batches(names):
        waiting.put(batch)
    expected, results = waiting.qsize(), []
    started = time.monotonic()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as root:
        workers = []
        for number in range(max(1, args.jobs)):
            folder = Path(root) / f'worker{number}'
            folder.mkdir()
            workers.append(threading.Thread(target=work, args=(folder, waiting, results)))
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join()

    failed = total = skipped = 0
    for batch, status, output, seconds in results:
        count = tests_ran(output)
        total += count or 0
        skipped += tests_skipped(output)
        if status or count is None:
            failed += 1
            print(f'--- failed (exit {status}, {seconds:.0f} s): {" ".join(batch)}\n{output}', flush=True)
    ended = len(results)
    print(f'Ran {total} tests ({skipped} skipped) from {len(names)} files in {time.monotonic() - started:.1f}s: '
          f'{ended - failed} of {expected} batches passed')
    return 0 if names and not failed and ended == expected else 1


if __name__ == '__main__':
    sys.exit(main())
