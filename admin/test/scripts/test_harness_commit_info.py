"""get_last_commit_info must read a commit whose author name or subject holds '|'
or characters outside the Windows code page.

The fields used to be joined and split on '|'. GitHub's merge commit for a pull
request carries the author's display name, and a name with '|' in it made every
test case fail with "too many values to unpack".
"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.append(os.path.dirname(__file__))

import test_module as tm  # noqa: E402  pylint: disable=wrong-import-position


class CommitInfoSeparator(unittest.TestCase):
    def test_pipe_in_name_and_subject(self):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as repo:
            env = dict(os.environ,
                       GIT_AUTHOR_NAME='S\u00f8me | N\u00e2me \u2713', GIT_AUTHOR_EMAIL='a@example.invalid',
                       GIT_COMMITTER_NAME='S\u00f8me | N\u00e2me \u2713', GIT_COMMITTER_EMAIL='a@example.invalid',
                       GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
            def git(*args):
                subprocess.run(['git', *args], cwd=repo, env=env, check=True,
                               stdin=subprocess.DEVNULL, capture_output=True)
            git('init', '-q')
            with open(os.path.join(repo, 'f.txt'), 'w', encoding='utf-8') as fh:
                fh.write('x\n')
            git('add', 'f.txt')
            git('commit', '-q', '-m', 'Subject | with pipes | twice')
            try:
                os.chdir(repo)
                info = tm.get_last_commit_info('f.txt')
            finally:
                os.chdir(cwd)
        self.assertIsNotNone(info)
        self.assertEqual(info['author_name'], 'S\u00f8me | N\u00e2me \u2713')
        self.assertEqual(info['author_email'], 'a@example.invalid')
        self.assertEqual(info['message'], 'Subject | with pipes | twice')
        self.assertEqual(len(info['hash']), 40)


if __name__ == '__main__':
    unittest.main()
