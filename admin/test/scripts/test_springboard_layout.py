"""iOS Home Screen Layout types each entry by its shape and reads the Today View.

SYNTHETIC input only: the plist below is made up and uses com.example.* identifiers.
"""
import plistlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import springboard

CLIP = '0123456789ABCDEF0123456789ABCDEF'
NOT_A_CLIP = 'FEDCBA9876543210FEDCBA9876543210'


def _widget(name, **extra):
    return {'elementType': 'widget', 'widgetIdentifier': f'com.example.{name}.kind',
            'bundleIdentifier': f'com.example.{name}.extension', **extra}


LAYOUT = {
    'iconLists': [[
        'com.example.app', CLIP, NOT_A_CLIP, 7,
        {'listType': 'folder', 'displayName': 'Example folder',
         'iconLists': [['com.example.inside', CLIP], ['plain', {'unknown': 1}]]},
        _widget('one', containerBundleIdentifier='com.example.one', gridSize='small'),
        {'gridSize': 'medium', 'elements': [{'elementType': 'batteries'}, _widget('two')]},
        {'unknown': 1}]],
    'buttonBar': ['com.example.dock', CLIP, {'unknown': 1},
                  {'listType': 'folder', 'displayName': 'Dock folder', 'iconLists': [['com.example.x']]}],
    'today': [{'elementType': 'batteries', 'gridSize': 'small'},
              {'gridSize': 'large', 'elements': [
                  _widget('three', containerBundleIdentifier='com.example.three')]}],
    'ignored': ['com.example.ignored'],
}


class SpringboardLayoutTest(unittest.TestCase):

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        library = Path(tmp.name, 'mobile', 'Library')
        self.layout = library / 'SpringBoard' / 'IconState.plist'
        clip = library / 'WebClips' / f'{CLIP}.webclip' / 'Info.plist'
        for path, content in ((self.layout, LAYOUT), (clip, {'Title': 'Example'})):
            path.parent.mkdir(parents=True)
            path.write_bytes(plistlib.dumps(content))
        # the web clip comes first: it must not be taken for the layout
        self.context = SimpleNamespace(get_files_found=lambda: [str(clip), str(self.layout)],
                                       get_relative_path=lambda path: Path(path).name)

    def test_rows(self):
        with mock.patch.object(springboard, 'logfunc') as log:
            headers, rows, source = springboard.icons_screen.__wrapped__(self.context)
        self.assertEqual(headers, ('Screen', 'Type', 'Name', 'Folder', 'Widget Container Bundle ID',
                                   'Grid Size or Folder Count'))
        self.assertEqual(source, 'IconState.plist')
        self.assertEqual(rows, [
            ('Page 0', 'App', 'com.example.app', '', '', ''),
            ('Page 0', 'Web Clip', CLIP, '', '', ''),
            ('Page 0', 'Other (as stored)', NOT_A_CLIP, '', '', ''),
            ('Page 0', 'Folder', 'Example folder', '', '', '3 items'),
            ('Page 0', 'App', 'com.example.inside', 'Example folder', '', ''),
            ('Page 0', 'Web Clip', CLIP, 'Example folder', '', ''),
            ('Page 0', 'Other (as stored)', 'plain', 'Example folder', '', ''),
            ('Page 0', 'Widget', 'com.example.one.kind', '', 'com.example.one', 'small'),
            ('Page 0', 'Stack', 'batteries, com.example.two.kind', '',
             'none stored, com.example.two.extension', 'medium'),
            ('Dock', 'App', 'com.example.dock', '', '', ''),
            ('Dock', 'Web Clip', CLIP, '', '', ''),
            ('Dock', 'Folder', 'Dock folder', '', '', '1 items'),
            ('Dock', 'App', 'com.example.x', 'Dock folder', '', ''),
            ('Today View', 'Widget', 'batteries', '', '', 'small'),
            ('Today View', 'Stack', 'com.example.three.kind', '', 'com.example.three', 'large'),
        ])
        # two entries on the page, one in the folder and one in the dock
        self.assertEqual([call.args[0].split(':')[1].split()[0] for call in log.call_args_list], ['4'])

    def test_drawing_labels_the_types(self):
        drawn = []
        real_draw = springboard.ImageDraw.Draw

        def recording_draw(image):
            draw = real_draw(image)
            text = draw.text
            draw.text = lambda xy, value, **kwargs: (drawn.append(value), text(xy, value, **kwargs))
            return draw

        with mock.patch.object(springboard.ImageDraw, 'Draw', recording_draw), \
                mock.patch.object(springboard, 'check_in_embedded_media', return_value='ref'):
            _, rows, _ = springboard.icons_screen_visual.__wrapped__(self.context)
        self.assertEqual(rows, [('Screen 0', 'ref'), ('Dock', 'ref'), ('Today View', 'ref')])
        self.assertEqual(drawn.count('[Web Clip]'), 2)
        self.assertEqual(drawn.count('[Other (as stored)]'), 1)
        self.assertIn(f'[Web Clip] {CLIP}'[:32], drawn)
        self.assertIn('[Other (as stored)] plain', drawn)
        self.assertEqual(drawn.count('[Stack] medium'), 1)


if __name__ == '__main__':
    unittest.main()
