"""Out-of-range versions must name the artifact's range and leave the database unread."""
import importlib
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

# module, function, artifact, range, file label, versions stopped by the first
# check, versions that pass the first check but match no query branch
CASES = (
    ('Ph017GenAIDetected', 'Ph017_1GenAIDetectedPhDaPsql', 'Ph017.1', 'iOS 18 to 27',
     'PhotoData-Photos.sqlite', ('10.3.4', '28.0'), ('15.0.2',)),
    ('Ph017GenAIDetected', 'Ph017_2GenAIDetectedSyndPL', 'Ph017.2', 'iOS 18 to 27',
     'Syndication.photoslibrary', ('10.3.4', '28.0'), ('15.0.2',)),
    ('Ph017GenAIDetected', 'Ph017_3GenAIDetectedGenPlayPsql', 'Ph017.3', 'iOS 18 to 27',
     'GenPlay-Photos.sqlite', ('10.3.4', '28.0'), ('15.0.2',)),
    ('Ph032AssetsIniCldSPLwContrib', 'Ph032iCloudSPLAssetswithContributorPhDaPsql', 'Ph032',
     'iOS 16 to 27', 'PhotoData-Photos.sqlite', ('15.0.2', '28.0'), ()),
    ('Ph033AssetsIniCldSPLfromOtherContrib', 'Ph033iCldSPLAssetsfromothercontribPhDaPsql',
     'Ph033', 'iOS 16 to 27', 'PhotoData-Photos.sqlite', ('15.0.2', '28.0'), ('15.9',)),
    ('Ph094Ios14REFforAssetAnalysis', 'Ph094_1iOS14RefforAssetAnalysisPhDaPsql', 'Ph094.1',
     'iOS 14 only', 'PhotoData-Photos.sqlite', ('13.7', '15.0.2'), ('13.8',)),
    ('Ph094Ios14REFforAssetAnalysis', 'Ph094_2iOS14RefforAssetAnalysisSyndPL', 'Ph094.2',
     'iOS 14 only', 'Syndication.photoslibrary', ('13.7', '15.0.2'), ('13.8',)),
    ('Ph096iOS16REFforAssetAnalysis', 'Ph096_1iOS16RefforAssetAnalysisPhDaPsql', 'Ph096.1',
     'iOS 16 only', 'PhotoData-Photos.sqlite', ('15.0.2', '17.0'), ('15.9',)),
    ('Ph096iOS16REFforAssetAnalysis', 'Ph096_2iOS16RefforAssetAnalysisSyndPL', 'Ph096.2',
     'iOS 16 only', 'Syndication.photoslibrary', ('15.0.2', '17.0'), ('15.9',)),
    ('Ph097iOS17REFforAssetAnalysis', 'Ph097_1iOS17RefforAssetAnalysisPhDaPsql', 'Ph097.1',
     'iOS 17 only', 'PhotoData-Photos.sqlite', ('16.7.7', '18.0'), ('16.8',)),
    ('Ph097iOS17REFforAssetAnalysis', 'Ph097_2iOS17RefforAssetAnalysisSyndPL', 'Ph097.2',
     'iOS 17 only', 'Syndication.photoslibrary', ('16.7.7', '18.0'), ('16.8',)),
    ('Ph098iOS18REFforAssetAnalysis', 'Ph098_1iOS18RefforAssetAnalysisPhDaPsql', 'Ph098.1',
     'iOS 18 only', 'PhotoData-Photos.sqlite', ('17.8', '19.0'), ('17.9',)),
    ('Ph098iOS18REFforAssetAnalysis', 'Ph098_2iOS18RefforAssetAnalysisSyndPL', 'Ph098.2',
     'iOS 18 only', 'Syndication.photoslibrary', ('17.8', '19.0'), ('17.9',)),
    ('Ph098iOS18REFforAssetAnalysis', 'Ph098_3iOS18RefforAssetAnalysisGenPlayPsql', 'Ph098.3',
     'iOS 18 only', 'GenPlay-Photos.sqlite', ('17.8', '19.0'), ('17.9',)),
    ('Ph126iOS26REFforAssetAnalysis', 'Ph126_1iOS26RefforAssetAnalysisPhDaPsql', 'Ph126.1',
     'iOS 26 to 27', 'PhotoData/Photos.sqlite', ('18.7.8', '28.0'), ('19.0', '25.0')),
    ('Ph126iOS26REFforAssetAnalysis', 'Ph126_2iOS26RefforAssetAnalysisSyndPL', 'Ph126.2',
     'iOS 26 to 27', 'Syndication.photoslibrary/database/Photos.sqlite',
     ('18.7.8', '28.0'), ('19.0', '25.0')),
    ('Ph126iOS26REFforAssetAnalysis', 'Ph126_3iOS26RefforAssetAnalysisGenPlayPsql', 'Ph126.3',
     'iOS 26 to 27', 'com.apple.GenerativePlayground Photos.sqlite',
     ('18.7.8', '28.0'), ('19.0', '25.0')),
)


class TestPhotosVersionMessages(unittest.TestCase):
    def _run(self, module, function, version, main, directory):
        parser = importlib.import_module('scripts.artifacts.' + module)
        context = SimpleNamespace(
            get_files_found=lambda: [str(main) + '-wal', str(main)],
            get_report_folder=lambda: directory)
        with patch.object(parser.iOS, 'get_version', return_value=version), \
                patch.object(parser, 'logfunc') as logger, \
                patch.object(parser, 'get_file_path') as finder, \
                patch.object(parser, 'null_absent_columns') as compiler, \
                patch.object(parser, 'get_sqlite_db_records') as reader:
            result = getattr(parser, function).__wrapped__(context)
        finder.assert_not_called()
        compiler.assert_not_called()
        reader.assert_not_called()
        return result, logger

    def test_out_of_range_versions_name_the_range_and_read_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / 'Photos.sqlite'
            db = sqlite3.connect(main)
            db.execute('CREATE TABLE unrelated(value)')
            db.close()
            for module, function, artifact, reach, label, early, fallback in CASES:
                for version in early + fallback:
                    with self.subTest(function=function, version=version):
                        result, logger = self._run(module, function, version, main, directory)
                        self.assertEqual(result, ((), [], str(main)))
                        logger.assert_called_once_with(
                            f'{artifact} reads {reach}. This extraction is iOS {version}, '
                            f'so {label} was not queried by this artifact.')

    def test_every_function_of_the_eight_modules_is_covered(self):
        modules = {case[0] for case in CASES}
        functions = {case[1] for case in CASES}
        self.assertEqual(len(modules), 8)
        self.assertEqual(len(functions), 17)
        for module in modules:
            parser = importlib.import_module('scripts.artifacts.' + module)
            self.assertLessEqual(set(parser.__artifacts_v2__), functions)


if __name__ == '__main__':
    unittest.main()
