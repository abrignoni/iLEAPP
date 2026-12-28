"""
leapp_functions.app.heic_check: the advice before a run on a computer that cannot open HEIC photos.
"""

import contextlib
import io
import unittest
from unittest import mock

import heicreader

from leapp_functions.app import heic_check


class HeicCheckTests(unittest.TestCase):

    def setUp(self):
        patch = mock.patch.dict(heic_check._answer, steps=[])  # pylint: disable=protected-access
        patch.start()
        self.addCleanup(patch.stop)

    def check(self, **answer):
        """ The steps after a check, and what its caller was told. """
        told = []
        with mock.patch.object(heicreader, "what_to_install", **answer):
            heic_check.start(told.append).join(10)
        return heic_check.steps(), told

    def test_not_a_word_when_heic_opens(self):
        self.assertEqual(self.check(return_value=[]), ([], []))

    def test_the_steps_when_it_does_not(self):
        self.assertEqual(self.check(return_value=["a", "b"]), (["a", "b"], [["a", "b"]]))

    def test_not_a_word_when_the_check_itself_fails(self):
        self.assertEqual(self.check(side_effect=OSError("no")), ([], []))

    def test_the_command_line_prints_the_line_and_every_step(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            heic_check.print_steps(["first", "second"])
        lines = out.getvalue().splitlines()
        self.assertEqual((lines[0], lines[2:]), (heic_check.LINE, ["  first", "  second"]))


if __name__ == "__main__":
    unittest.main()
