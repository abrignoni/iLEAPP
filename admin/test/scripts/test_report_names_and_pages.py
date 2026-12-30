"""Names from the evidence are text in the HTML report, and no evidence file is one of its pages.

Each test runs the command line on a small archive with an artifact of its own, once with
hostile names and once with harmless ones, and compares the pages the browser would get.
"""
import html
import html.parser
import io
import json
import os
import pathlib
import re
import shutil
import site
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile

from scripts import artifact_report, report

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
CONFIG = json.loads((REPO_ROOT / 'data' / 'leapp_config.json').read_text(encoding='utf-8'))
LEAPP = CONFIG['name'].lower()

# Windows has no file with these characters in its name, so there the copy gets another one
HOSTILE_FOLDERS = ('x<img src=p onerror=alert(1)>', 'x<', 'p><script>alert(1)<', 'script>',
                   'y" onmouseover="alert(1)', "z' onclick='alert(1)", 'Tom & Jerry &lt;b&gt;')
PLAIN_FOLDERS = ('one', 'two', 'three', 'four', 'five', 'six', 'seven')
MARKER = '<!--__INSERT-NAV-BAR-DATA-HERE__-->'
PLANTED = f'<html><body>{MARKER}<script>alert("planted")</script></body></html>'

ARTIFACT = '''
from scripts.artifact_report import ArtifactHtmlReport
from scripts.ilapfuncs import artifact_processor

__artifacts_v2__ = {
    "listed_test_files": {
        "name": "Listed & 'Own' Files", "description": "Lists the files.", "author": "",
        "creation_date": "2026-12-30", "last_update_date": "2026-12-30", "requirements": "none",
        "category": "Names & Pages", "notes": "", "paths": ("*/evidence/**",),
        "output_types": "standard", "artifact_icon": "file"},
    "stopped_test_page": {
        "name": "Stopped Page", "description": "Stops while its page is open.", "author": "",
        "creation_date": "2026-12-30", "last_update_date": "2026-12-30", "requirements": "none",
        "category": "Names & Pages", "notes": "", "paths": ("*/evidence/**",),
        "output_types": "html", "artifact_icon": "file"},
}


@artifact_processor
def listed_test_files(context):
    files = sorted(str(path) for path in context.get_files_found())
    rows = [(context.get_relative_path(path),) for path in files]
    return ("File",), rows, "\\n".join(files)


@artifact_processor
def stopped_test_page(context):
    page = ArtifactHtmlReport("Stopped Page")
    page.start_artifact_report(context.get_report_folder(), "Stopped Page")
    page.write_lead_text("written before the stop")
    page.end_artifact_report()
    raise ValueError("stopped on purpose")
'''


class Elements(html.parser.HTMLParser):
    """The elements of a page with the names of their attributes, and its text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.found = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.found.append((tag, tuple(name for name, _ in attrs)))

    def handle_data(self, data):
        self.text.append(data)


def elements(page):
    parser = Elements()
    parser.feed(page.read_text(encoding='utf-8'))
    parser.close()
    return parser


def write_archive(path, members):
    if path.suffix == '.zip':
        with zipfile.ZipFile(path, 'w') as archive:
            for name, content in members.items():
                archive.writestr(name, content)
        return
    with tarfile.open(path, 'w') as archive:
        for name, content in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(content.encode())
            archive.addfile(info, io.BytesIO(content.encode()))


class ReportNamesAndPagesTests(unittest.TestCase):
    """The report of a command line run."""

    def setUp(self):
        self.folder = pathlib.Path(os.path.realpath(tempfile.mkdtemp()))
        self.addCleanup(shutil.rmtree, self.folder, True)
        artifacts = self.folder / 'artifacts'
        artifacts.mkdir()
        (artifacts / 'listedTestFiles.py').write_text(ARTIFACT, encoding='utf-8')
        self.profile = self.folder / 'profile.json'
        self.profile.write_text(json.dumps({
            'leapp': LEAPP, 'format_version': 1,
            'plugins': ['listed_test_files', 'stopped_test_page']}), encoding='utf-8')

    def run_report(self, name, members, archive_type='zip', case=None):
        """The report folder of a run on an archive with these members."""
        source = self.folder / f'{name}.{archive_type}'
        write_archive(source, members)
        command = [sys.executable, f'{LEAPP}.py', '-t', archive_type, '-i', str(source),
                   '-o', str(self.folder), '--custom_output_folder', name, '-m', str(self.profile),
                   '--custom_artifacts_path', str(self.folder / 'artifacts')]
        if case is not None:
            case_file = self.folder / f'{name}.lcasedata'
            case_file.write_text(json.dumps({'leapp': 'case_data', 'case_data_values': case}),
                                 encoding='utf-8')
            command += ['-d', str(case_file)]
        home = self.folder / 'home'
        home.mkdir(exist_ok=True)
        run = subprocess.run(
            command, cwd=REPO_ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=900, check=False,
            env=dict(os.environ, HOME=str(home), PYTHONUSERBASE=site.getuserbase(),
                     PYTHONIOENCODING='utf-8'))
        self.assertEqual(run.returncode, 0, run.stdout[-3000:] + run.stderr[-3000:])
        self.assertIn('stopped on purpose', run.stdout)
        return self.folder / name

    def pages(self, report_folder):
        return {page.name: page for page in (report_folder / '_HTML').glob('*.html')}

    def assert_same_elements(self, hostile, harmless):
        hostile_pages, harmless_pages = self.pages(hostile), self.pages(harmless)
        self.assertEqual(sorted(hostile_pages), sorted(harmless_pages))
        for name, page in hostile_pages.items():
            self.assertEqual(elements(page).found, elements(harmless_pages[name]).found, name)

    def test_names_are_text(self):
        for archive_type in ('zip', 'tar'):
            with self.subTest(archive_type):
                reports = [
                    self.run_report(f'{kind}-{archive_type}', {
                        f'evidence/{number}/{"/".join(folders)}/{number}.txt': 'content'
                        for number in range(3)}, archive_type)
                    for kind, folders in (('hostile', HOSTILE_FOLDERS), ('harmless', PLAIN_FOLDERS))]
                self.assert_same_elements(*reports)
                page = elements(self.pages(reports[0])["Listed_&_'Own'_Files.html"])
                lead = ''.join(page.text)
                lead = lead[lead.index('located at: '):]
                shown = HOSTILE_FOLDERS if sys.platform != 'win32' else HOSTILE_FOLDERS[-1:]
                for folder in shown:
                    self.assertIn(folder, lead)

    def test_an_evidence_file_is_never_a_page(self):
        own = "Listed & 'Own' Files.temphtml"
        planted = ['evidence/Planted.temphtml', 'evidence/index.temphtml', f'evidence/{own}',
                   'evidence/Stopped Page.temphtml', f'evidence/{HOSTILE_FOLDERS[0]}/In folder.temphtml',
                   f'evidence/Names & Pages/{own}']
        plain = [f'evidence/{number}.txt' for number in range(4)] + [
            'evidence/one/4.txt', 'evidence/Names & Pages/5.txt']
        hostile = self.run_report('planted', dict.fromkeys(planted, PLANTED))
        harmless = self.run_report('plain', dict.fromkeys(plain, PLANTED))
        self.assert_same_elements(hostile, harmless)
        for name, page in self.pages(hostile).items():
            self.assertNotIn('alert("planted")', page.read_text(encoding='utf-8'), name)

        staged = [path for path in (hostile / 'data').rglob('*.temphtml') if path.is_file()]
        self.assertEqual(len(staged), len(planted))
        for path in staged:
            self.assertEqual(path.read_text(encoding='utf-8'), PLANTED)
        rows = ''.join(elements(self.pages(hostile)["Listed_&_'Own'_Files.html"]).text)
        files = ''.join(elements(
            hostile / '_HTML' / '_Script_Logs' / 'ProcessedFilesLog.html').text)
        for name in ('Planted.temphtml', 'index.temphtml', own, 'In folder.temphtml'):
            self.assertIn(name, rows)
            self.assertIn(name, files)

    def test_the_artifacts_pages_are_in_the_navigation(self):
        folder = self.run_report('plain', {'evidence/one.txt': 'content'})
        pages = self.pages(folder)
        self.assertEqual(sorted(pages), ["Listed_&_'Own'_Files.html", 'Stopped_Page.html', 'index.html'])
        for name, page in pages.items():
            text = page.read_text(encoding='utf-8')
            links = re.findall(r'<a class="nav-link ( active)?" href="([^"]*)">', text)
            self.assertEqual([html.unescape(link) for _, link in links],
                             ['index.html', "Listed_&_'Own'_Files.html", 'Stopped_Page.html'])
            self.assertEqual([html.unescape(link) for active, link in links if active], [name])
            self.assertIn('Names &amp; Pages', text)
        self.assertIn('written before the stop', pages['Stopped_Page.html'].read_text(encoding='utf-8'))
        log = (folder / '_HTML' / '_Script_Logs' / 'Screen_Output.html').read_text(encoding='utf-8')
        self.assertNotIn('Error, could not find', log)
        self.assertEqual(list((folder / '_HTML').rglob('*.temphtml')), [])

    def test_the_agency_logo_stays_inside_its_attribute(self):
        attack = 'x" onerror="alert(1)'
        reports = [self.run_report(name, {'evidence/one.txt': 'content'}, case={
            'Agency': 'Test', 'Agency Logo mimetype': value, 'Agency Logo base64': value})
            for name, value in (('hostile', attack), ('harmless', 'plain'))]
        self.assert_same_elements(*reports)


class OpenedPagesTests(unittest.TestCase):
    """Which pages a report is made of."""

    def setUp(self):
        self.folder = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.addCleanup(artifact_report.take_opened_pages, self.folder)
        artifact_report.take_opened_pages(self.folder)

    def open_page(self, folder, name):
        folder = os.path.join(self.folder, folder)
        os.makedirs(folder, exist_ok=True)
        page = artifact_report.ArtifactHtmlReport(name)
        page.start_artifact_report(folder, name)
        page.end_artifact_report()
        return os.path.join(folder, f'{name}.temphtml')

    def test_each_page_once_by_folder_and_name(self):
        expected = [self.open_page(folder, name) for folder, name in (
            ('run/_HTML/A', 'a'), ('run/_HTML/A', 'b'), ('run/_HTML/A B', 'a'), ('run/_HTML/B', 'A'))]
        for folder, name in (('run/_HTML/B', 'A'), ('run/_HTML/A', 'b')):
            self.open_page(folder, name)
        run = os.path.join(self.folder, 'run')
        self.assertEqual(artifact_report.take_opened_pages(run),
                         [os.path.normpath(page) for page in expected])
        self.assertEqual(artifact_report.take_opened_pages(run), [])

    def test_a_page_of_another_run_or_gone_is_left_out(self):
        self.open_page('run-1/_HTML/A', 'a')
        os.remove(self.open_page('run/_HTML/A', 'gone'))
        kept = self.open_page('run/_HTML/A', 'kept')
        self.assertEqual(artifact_report.take_opened_pages(os.path.join(self.folder, 'run')),
                         [os.path.normpath(kept)])

    def test_the_active_page_is_found_by_its_written_name(self):
        link = '<a class="nav-link " href="A_&amp;_B.html">'
        self.assertIn('nav-link  active" href="A_&amp;_B.html"', report.mark_item_active(link, 'A_&_B.html'))


if __name__ == '__main__':
    unittest.main()
