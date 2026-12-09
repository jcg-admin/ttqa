"""Caracteriza los contratos históricos antes de su sustitución."""

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools import verify
from tools.inspection import code_inventory, publication
from tools.qualification import review_wp04_publication


class CharacterizationTests(unittest.TestCase):
    """Verifica los comportamientos anteriores que deben conservarse."""

    def test_digest(self):
        """Compara ambas funciones sobre bytes exactos."""
        for data in (b'', b'\x00\xff', 'México'.encode()):
            expected = hashlib.sha256(data).hexdigest()
            self.assertEqual(verify.digest(data), expected)
            self.assertEqual(code_inventory.digest(data), expected)

    def test_json_bytes(self):
        """Conserva el formato JSON empleado en WP04."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'data.json'
            value = {'word': 'México', 'count': 2}
            review_wp04_publication.write_json(path, value)
            expected = json.dumps(value, indent=2, ensure_ascii=False)
            self.assertEqual(path.read_bytes(), (expected + '\n').encode())
            self.assertEqual(review_wp04_publication.read_json(path), value)

    def test_manifest(self):
        """Caracteriza el resultado de los verificadores y su rechazo."""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / 'project'
            root.mkdir()
            (root / 'source.txt').write_bytes(b'original')
            output = base / 'release.zip'
            publication.publish_tree(root, output, 'fixture')
            self.assertEqual(code_inventory.verify_manifest(
                output.read_bytes()), 1)
            self.assertEqual(verify.verify(root)['verified'], 1)
            self.assertEqual(verify.verify(output)['verified'], 1)
            (root / 'source.txt').write_bytes(b'changed!')
            with self.assertRaises((AssertionError, ValueError)):
                verify.verify(root)
            invalid = base / 'invalid.zip'
            with zipfile.ZipFile(invalid, 'w') as archive:
                archive.write(root / 'manifest.json', 'manifest.json')
                archive.write(root / 'source.txt', 'source.txt')
            with self.assertRaises(ValueError):
                code_inventory.verify_manifest(invalid.read_bytes())
