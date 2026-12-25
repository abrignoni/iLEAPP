"""Duet Locations: the software simulation flag and the vertical accuracy (SYNTHETIC records)."""
import plistlib
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import duetLocations

KEY = 'kCLLocationCodingKey'


def record(simulated=None, **values):
    """An archived location; simulated None leaves out the simulation parameters."""
    root = {'$class': plistlib.UID(2), KEY + 'CoordinateLatitude': 1.5, KEY + 'CoordinateLongitude': 2.5,
            KEY + 'Timestamp': 700000000.0}
    root.update({KEY + name: value for name, value in values.items()})
    objects = ['$null', root, {'$classname': 'CLLocation', '$classes': ['CLLocation', 'NSObject']}]
    if simulated is not None:
        root[KEY + 'SimulationParams'] = plistlib.UID(3)
        objects += [{'$class': plistlib.UID(4), KEY + 'FromSoftwareSimulator': simulated},
                    {'$classname': 'CLLocationSourceInformation',
                     '$classes': ['CLLocationSourceInformation', 'NSObject']}]
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver',
                           '$top': {'root': plistlib.UID(1)}, '$objects': objects}, fmt=plistlib.FMT_BINARY)  # pylint: disable=no-member


def rows_of(*records):
    stream = b'SEGB'
    for data in records:
        stream += struct.pack('<i', len(data)) + bytes(28) + data + bytes(-len(data) % 8)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'local' / '1'
        path.parent.mkdir()
        path.write_bytes(stream)
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda value: Path(value).relative_to(folder).as_posix())
        headers, rows, _ = duetLocations.duetlocations.__wrapped__(context)
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row, strict=True)) for row in rows]


class DuetLocations(unittest.TestCase):
    def test_the_simulation_flag_is_reported_and_blank_when_not_stored(self):
        rows = rows_of(record(True), record(False), record())
        self.assertEqual([row['Simulated Location'] for row in rows], [True, False, ''])

    def test_each_value_is_under_its_own_header(self):
        row, = rows_of(record(False, HorizontalAccuracy=5.0, Altitude=30.0, VerticalAccuracy=-1.0, Speed=2.0))
        self.assertEqual([row[name] for name in ('Latitude', 'Longitude', 'Horizontal Accuracy', 'Altitude',
                                                 'Vertical Accuracy', 'Speed')], [1.5, 2.5, 5.0, 30.0, -1.0, 2.0])

    def test_the_flag_is_named_for_the_kml_points(self):
        info = duetLocations.__artifacts_v2__['duetlocations']
        self.assertEqual(info['kml_columns'], ('Simulated Location',))


if __name__ == '__main__':
    unittest.main()
