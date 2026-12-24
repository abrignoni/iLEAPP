"""dhcpd_leases lines, using invented leases."""
import os
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import dhcphp as module


class DhcpHotspotLeasesTests(unittest.TestCase):

    def _run(self, *contents):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for number, content in enumerate(contents):
                paths.append(os.path.join(folder, f'{number}_dhcpd_leases'))
                with open(paths[-1], 'wb') as handle:
                    handle.write(content)
            headers, rows, source = module.dhcpHotspotClients.__wrapped__(SimpleNamespace(
                get_files_found=lambda: paths, get_relative_path=os.path.basename))
        self.assertEqual(headers, ('Key Name', 'Value Data', 'Source File'))
        self.assertEqual(source, '\n'.join(os.path.basename(path) for path in paths))
        return rows

    def test_each_line_with_an_equals_sign_is_a_row(self):
        rows = self._run(b'{\n\tname=Example\n\tip_address=192.0.2.2\n\tlease=0x10\n}\n')
        self.assertEqual([row[:2] for row in rows],
                         [('name', 'Example'), ('ip_address', '192.0.2.2'), ('lease', '0x10')])

    def test_a_value_keeps_its_own_equals_signs(self):
        rows = self._run(b'{\n\tname=Example=One=\n\tip_address=192.0.2.2\n}\n')
        self.assertEqual([row[:2] for row in rows],
                         [('name', 'Example=One='), ('ip_address', '192.0.2.2')])

    def test_a_name_that_is_not_utf8_does_not_lose_the_other_rows(self):
        rows = self._run(b'{\n\tname=Caf\xe9\n\tip_address=192.0.2.2\n}\n', b'{\n\tip_address=192.0.2.3\n}\n')
        self.assertEqual(rows, [
            ('name', 'Caf\\xe9', '0_dhcpd_leases'),
            ('ip_address', '192.0.2.2', '0_dhcpd_leases'),
            ('ip_address', '192.0.2.3', '1_dhcpd_leases'),
        ])


if __name__ == '__main__':
    unittest.main()
