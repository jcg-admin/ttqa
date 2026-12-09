"""Comprueba consumidores migrados e independencia de contratos."""

import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tools.export_exchange import export_exchange
from tools.receive import validate

ROOT = Path(__file__).resolve().parents[2]
ANCHOR = ('72f85c3f8efbfc9e284b159c3ab2f6bb'
          'cf875a5b43fe4be1071ea78bbe0aaa5a')


class MigratedEvaluation(unittest.TestCase):
    """Comprueba las interfaces de compatibilidad."""

    def test_export_pinned(self):
        """Rechaza una identidad externa incorrecta antes de escribir."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'out.zip'
            with self.assertRaises(ValueError):
                export_exchange(ROOT, '0.3.0', output,
                                expected_sha256='0' * 64)
            self.assertFalse(output.exists())

    def test_receive_anchor(self):
        """La recepción requiere un ancla externa explícita."""
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            output = target / 'out.zip'
            export_exchange(ROOT, '0.3.0', output)
            with ZipFile(output) as archive:
                archive.extractall(target / 'batch')
            with self.assertRaises(ValueError):
                validate(target / 'batch', {}, expected_sha256='0' * 64)
            with self.assertRaises(TypeError):
                validate(target / 'batch', {})
