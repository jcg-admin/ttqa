"""Contratos de exportación de archivos históricos sin tamaños."""

import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from src.evaluation.exchange import copy_legacy_exchange
from src.persistence.integrity import digest, file_digest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'sources/p24_codex_evaluation_input.zip'


class LegacyExchange(unittest.TestCase):
    """Preserva el ZIP evaluador y excluye datos no declarados."""

    def setUp(self):
        """Crea destinos independientes de ejecución."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / 'copy.zip'

    def test_copy_exact(self):
        """Conserva los seis miembros y los bytes de la publicación."""
        self.assertEqual(copy_legacy_exchange(SOURCE, self.output,
                                              file_digest(SOURCE)), 6)
        self.assertEqual(self.output.read_bytes(), SOURCE.read_bytes())

    def test_wrong_archive(self):
        """Rechaza otra identidad antes de crear el destino."""
        with self.assertRaises(ValueError):
            copy_legacy_exchange(SOURCE, self.output, '0' * 64)
        self.assertFalse(self.output.exists())

    def test_extra_member(self):
        """Rechaza material no declarado por el manifiesto histórico."""
        path = self.output.parent / 'invalid.zip'
        with ZipFile(path, 'w') as archive:
            archive.writestr('input.json', b'{}')
            archive.writestr('answer_key.json', b'{}')
            archive.writestr('manifest.json', json.dumps({'files': [
                {'path': 'input.json', 'sha256': digest(b'{}')}]}))
        with self.assertRaises(ValueError):
            copy_legacy_exchange(path, self.output, file_digest(path))
        self.assertFalse(self.output.exists())
