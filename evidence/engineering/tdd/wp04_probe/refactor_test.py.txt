"""Pruebas de los contratos de identificación y ejecución controlada."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.qualification.tool_probe import (
    identify_file, run_command, classify_probe, dictionary_inventory,
)


class ToolProbeTests(unittest.TestCase):
    """Comprueba estados y preservación de recursos."""

    def test_identity(self):
        """Identifica bytes sin alterar el archivo."""
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'sample'
            path.write_bytes(b'abc')
            result = identify_file(path)
            self.assertEqual(result['bytes'], 3)
            self.assertEqual(result['sha256'],
                             'ba7816bf8f01cfea414140de5dae2223'
                             'b00361a396177a9cb410ff61f20015ad')
            self.assertEqual(path.read_bytes(), b'abc')

    def test_missing_file(self):
        """Una ausencia no se convierte en identidad válida."""
        with TemporaryDirectory() as folder:
            self.assertIsNone(identify_file(Path(folder) / 'missing'))

    def test_command_exit(self):
        """Conserva el código de salida y los flujos."""
        result = run_command([sys.executable, '-c',
                              'import sys; print("ok"); sys.exit(7)'])
        self.assertEqual(result['exit_code'], 7)
        self.assertEqual(result['stdout'].strip(), 'ok')
        self.assertEqual(result['status'], 'executed')

    def test_missing_command(self):
        """Distingue herramienta no localizada de una ejecución."""
        result = run_command(['/nonexistent/ttqa-test-command'])
        self.assertEqual(result['status'], 'not_located')
        self.assertIsNone(result['exit_code'])

    def test_timeout(self):
        """Un límite de tiempo no se declara éxito."""
        result = run_command([sys.executable, '-c',
                              'import time; time.sleep(2)'], timeout=0.05)
        self.assertEqual(result['status'], 'timeout')
        self.assertIsNone(result['exit_code'])

    def test_classification(self):
        """Localización no equivale a cualificación."""
        self.assertEqual(classify_probe(False, []), 'not_located')
        self.assertEqual(classify_probe(True, []), 'located_not_retested')
        self.assertEqual(classify_probe(True, [True]), 'qualified_limited')
        self.assertEqual(classify_probe(True, [True, False]),
                         'functional_partial')
        self.assertEqual(classify_probe(True, [False]), 'failed_control')

    def test_dictionary_count(self):
        """Conserva cabecera y conteo sin interpretar formas flexionadas."""
        with TemporaryDirectory() as folder:
            base = Path(folder)
            (base / 'es_MX.aff').write_bytes(b'SET UTF-8\n')
            (base / 'es_MX.dic').write_bytes(b'2\nuno\ndos/S\n')
            result = dictionary_inventory(base)
            self.assertEqual(result['declared_entries'], 2)
            self.assertEqual(result['actual_entries'], 2)
            self.assertTrue(result['count_matches'])
            self.assertEqual(result['encoding'], 'UTF-8')

    def test_dictionary_mismatch(self):
        """Un conteo discrepante conserva su diagnóstico."""
        with TemporaryDirectory() as folder:
            base = Path(folder)
            (base / 'es_MX.aff').write_bytes(b'SET UTF-8\n')
            (base / 'es_MX.dic').write_bytes(b'3\nuno\n')
            self.assertFalse(dictionary_inventory(base)['count_matches'])
