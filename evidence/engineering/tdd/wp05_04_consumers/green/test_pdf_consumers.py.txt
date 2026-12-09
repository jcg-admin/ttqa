"""Comprueba puntos de entrada y portabilidad de consumidores documentales."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.persistence.integrity import file_digest
from src.persistence.json_io import read_json

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / 'tests/fixtures/documents/mixed.pdf'


def execute(module: str, args: list[str], root: Path):
    """Ejecuta un punto de entrada sin importar su implementación."""
    return subprocess.run([sys.executable, '-B', '-m', module, *args],
                          cwd=root, capture_output=True, text=True,
                          timeout=60)


class InventoryConsumerTests(unittest.TestCase):
    """Verifica creación de resultados sin modificar el PDF original."""

    def test_inventory_cli(self):
        """Genera inventario y rechaza reutilizar el mismo directorio."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'results'
            sha = file_digest(FIXTURE)
            args = [str(FIXTURE), str(output), '--expected-sha256', sha]
            first = execute('scripts.inventory_pdf', args, ROOT)
            self.assertEqual(first.returncode, 0, first.stderr)
            result = read_json(output / 'inventory.json')
            self.assertEqual(result['identity']['sha256'], sha)
            self.assertEqual(len(result['pages']), 4)
            before = file_digest(output / 'inventory.json')
            second = execute('scripts.inventory_pdf', args, ROOT)
            self.assertNotEqual(second.returncode, 0)
            self.assertIn('Output already exists', second.stderr)
            self.assertEqual(file_digest(output / 'inventory.json'), before)
            self.assertEqual(file_digest(FIXTURE), sha)

    def test_wrong_source_cli(self):
        """No publica resultados cuando la identidad no coincide."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'results'
            process = execute('scripts.inventory_pdf', [str(FIXTURE),
                              str(output), '--expected-sha256', '0' * 64],
                              ROOT)
            self.assertNotEqual(process.returncode, 0)
            self.assertIn('identity mismatch', process.stderr)
            self.assertFalse(output.exists())


class StructuralConsumerTests(unittest.TestCase):
    """Comprueba el consumidor BABOK fuera del entorno histórico."""

    def test_structural_consumer(self):
        """Usa el PDF local y conserva el informe histórico exacto."""
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder) / 'project'
            (project / 'tools').mkdir(parents=True)
            for name in ('src', 'production', 'sources'):
                (project / name).symlink_to(ROOT / name,
                                             target_is_directory=True)
            shutil.copyfile(ROOT / 'checkpoint.json',
                            project / 'checkpoint.json')
            shutil.copyfile(ROOT / 'tools/verify_structures.py',
                            project / 'tools/verify_structures.py')
            output = project / 'replayed.json'
            process = execute('tools.verify_structures',
                              ['--output', str(output)], project)
            self.assertEqual(process.returncode, 0, process.stderr)
            historical = ROOT / 'evidence/structural_source_checks.json'
            self.assertEqual(read_json(output), read_json(historical))
            original = output.read_bytes()
            second = execute('tools.verify_structures',
                             ['--output', str(output)], project)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(output.read_bytes(), original)

    def test_structural_consumer_rejects_changed_source(self):
        """Detecta una fuente cambiada antes de interpretar su contenido."""
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder) / 'project'
            (project / 'tools').mkdir(parents=True)
            (project / 'sources').mkdir()
            (project / 'src').symlink_to(ROOT / 'src',
                                         target_is_directory=True)
            (project / 'production').symlink_to(ROOT / 'production',
                                                target_is_directory=True)
            shutil.copyfile(ROOT / 'tools/verify_structures.py',
                            project / 'tools/verify_structures.py')
            checkpoint = read_json(ROOT / 'checkpoint.json')
            (project / 'checkpoint.json').write_text(json.dumps(checkpoint))
            (project / 'sources/BABOK_Guide_v3.pdf').write_bytes(b'changed')
            output = project / 'replayed.json'
            process = execute('tools.verify_structures',
                              ['--output', str(output)], project)
            self.assertNotEqual(process.returncode, 0)
            self.assertIn('identity mismatch', process.stderr)
            self.assertFalse(output.exists())
