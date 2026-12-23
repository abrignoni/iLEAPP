"""The HTML report links only to media types on a short list."""
import unittest

from scripts.ilapfuncs import html_media_tag


class ReportMediaLinksTests(unittest.TestCase):

    def test_svg_keeps_its_thumbnail_without_a_link(self):
        for name in ('a.svg', 'a.SVG', 'a.svgz'):
            tag = html_media_tag(f'media/{name}', 'image/svg+xml', '', 'logo')
            self.assertIn(f'<img title="logo"  src="media/{name}"', tag)
            self.assertNotIn('<a ', tag)

    def test_the_extension_decides_not_the_stored_type(self):
        for name in ('a.html', 'a.None', 'a'):
            self.assertNotIn('<a ', html_media_tag(f'media/{name}', 'image/png', ''))

    def test_web_pages_and_unknown_files_are_named_not_linked(self):
        for name in ('a.html', 'a.HTM', 'a.xhtml', 'a.xml', 'a.None', 'a.dat', 'a'):
            for mimetype in (None, 'text/html'):
                tag = html_media_tag(f'media/{name}', mimetype, '')
                self.assertNotIn('<', tag)
                self.assertTrue(tag.startswith(f'media/{name} (not linked'), tag)

    def test_only_a_kml_file_the_tool_wrote_is_linked(self):
        self.assertIn('<a href="media/a.kml"', html_media_tag(
            'media/a.kml', 'application/vnd.google-earth.kml+xml', ''))
        self.assertNotIn('<a ', html_media_tag('media/a.kml', None, ''))

    def test_an_unlinked_name_is_escaped(self):
        tag = html_media_tag('media/<b>&.html', None, '')
        self.assertTrue(tag.startswith('media/&lt;b&gt;&amp;.html (not linked'), tag)

    def test_other_media_is_written_as_before(self):
        self.assertEqual(
            html_media_tag('media/a.JPG', 'image/jpeg', '', 'x'),
            '<a href="media/a.JPG" target="_blank"><img title="x"  src="media/a.JPG" '
            'style="max-height:300px; max-width:400px;"></img></a>')
        for name in ('a.pdf', 'a.docx', 'a.txt', 'a.vcf', 'a.zip'):
            self.assertEqual(html_media_tag(f'media/{name}', None, ''),
                             f'<a href="media/{name}" target="_blank"> Link to {name} file</a>')
        self.assertIn('<video', html_media_tag('media/a.mp4', 'video/mp4', ''))
        self.assertIn('<audio', html_media_tag('media/a.caf', 'audio/x-caf', ''))


if __name__ == '__main__':
    unittest.main()
