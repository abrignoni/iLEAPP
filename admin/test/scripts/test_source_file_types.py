"""
The Browse file dialog offers All files when the LEAPP reads a single file (-t file), since a log,
a CSV or a database has none of the archive or disk image extensions the other choices list.
"""
import unittest

from leapp_functions.app import input_type
from leapp_functions.app.gui.source import ALL_FILES, FILE_TYPES, source_file_types


class TestSourceFileTypes(unittest.TestCase):
    def test_all_files_is_offered_with_single_file_reading(self):
        self.assertEqual(source_file_types({"fs", "zip", "file"}), FILE_TYPES + (ALL_FILES,))

    def test_supported_choices_stay_first(self):
        self.assertEqual(source_file_types({"fs", "zip", "file"})[0][0], "All supported files")

    def test_not_offered_without_single_file_reading(self):
        self.assertEqual(source_file_types({"fs", "zip"}), FILE_TYPES)

    def test_this_leapp_offers_it_when_it_reads_single_files(self):
        self.assertEqual(ALL_FILES in source_file_types(), "file" in input_type.SUPPORTED)


if __name__ == '__main__':
    unittest.main()
