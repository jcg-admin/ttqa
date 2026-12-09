"""Comprueba la publicación acumulativa sin sustituir evidencia previa."""

import tempfile
import unittest
from pathlib import Path

from tools.inspection.code_inventory import digest, verify_manifest
from tools.inspection import publication


class PublicationTests(unittest.TestCase):
    """Controla preservación, colisiones y recuperación del ZIP publicado."""

    def test_preserve_before_replace(self):
        """Conserva los bytes anteriores antes de actualizar una autoridad."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'checkpoint.json').write_bytes(b'old')
            path = publication.preserve_and_replace(
                root, 'checkpoint.json', b'new', 'history/previous')
            self.assertEqual((root / path).read_bytes(), b'old')
            self.assertEqual((root / 'checkpoint.json').read_bytes(), b'new')
            with self.assertRaises(FileExistsError):
                publication.preserve_and_replace(
                    root, 'checkpoint.json', b'other', 'history/previous')
            self.assertEqual((root / 'checkpoint.json').read_bytes(), b'new')

    def test_archive_manifest_covers_every_regular_file(self):
        """Relee la publicación, verifica la cobertura y evita sobrescribirla."""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / 'root'
            root.mkdir()
            (root / 'data.txt').write_bytes(b'payload')
            (root / '.agents').mkdir()
            (root / '.agents/README.md').write_bytes(b'context')
            output = base / 'release.zip'
            info = publication.publish_tree(root, output, 'fixture')
            self.assertEqual(info['manifest_entries'], 2)
            self.assertEqual(verify_manifest(output.read_bytes()), 2)
            self.assertEqual(info['sha256'], digest(output.read_bytes()))
            with self.assertRaises(FileExistsError):
                publication.publish_tree(root, output, 'fixture')

    def test_archive_refuses_symlink(self):
        """No publica una ruta que resuelve un archivo externo al árbol."""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / 'root'
            root.mkdir()
            (base / 'external').write_bytes(b'outside')
            (root / 'link').symlink_to(base / 'external')
            with self.assertRaises(ValueError):
                publication.publish_tree(root, base / 'release.zip', 'fixture')
            self.assertFalse((base / 'release.zip').exists())


if __name__ == '__main__':
    unittest.main()
