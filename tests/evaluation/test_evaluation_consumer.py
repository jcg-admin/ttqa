"""Pruebas del punto de entrada de intercambio."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.persistence.integrity import file_digest

ROOT = Path(__file__).resolve().parents[2]
P24 = ROOT / 'recovered/p24_work_intake_and_evidence'
CONTRACT = ROOT / 'exchange/batch-001/contracts/0.3.0'
RESULT = ROOT / 'evidence/p24_receipt/evaluation_result.json'


class EvaluationConsumer(unittest.TestCase):
    """Comprueba códigos de salida y preservación del resultado."""

    def setUp(self):
        """Asigna un directorio independiente de ejecución."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / 'result'

    def invoke(self, *args):
        """Ejecuta el consumidor desde la raíz del expediente."""
        return subprocess.run(
            [sys.executable, '-B', '-m', 'scripts.evaluation_exchange',
             *map(str, args)], cwd=ROOT, capture_output=True, text=True,
            timeout=30)

    def test_export(self):
        """Publica un ZIP que no contiene el resultado del evaluador."""
        result = self.invoke('export', ROOT, CONTRACT / 'manifest.json',
                             CONTRACT / 'input_manifest.json', self.output,
                             '--anchor',
                             file_digest(CONTRACT / 'manifest.json'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.output.is_file())

    def test_receipt(self):
        """Registra recepción pendiente y conserva bytes exactos."""
        result = self.invoke('receive', 'p24', P24, RESULT, self.output,
                             '--anchor',
                             file_digest(P24 / 'intake/registry.json'),
                             '--schema-anchor',
                             file_digest(P24 / 'intake/result_schema.json'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.output.is_dir())
        self.assertEqual(json.loads((self.output / 'receipt.json').read_text())
                         ['pc03'], 'open')

    def test_invalid_anchor(self):
        """Devuelve error sin producir salida ante identidad incompatible."""
        result = self.invoke('receive', 'p24', P24, RESULT, self.output,
                             '--anchor', '0' * 64, '--schema-anchor',
                             file_digest(P24 / 'intake/result_schema.json'))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Registry identity mismatch', result.stderr)
        self.assertFalse(self.output.exists())
