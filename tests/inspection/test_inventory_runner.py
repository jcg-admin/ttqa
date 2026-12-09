"""Comprueba los resultados integrados del censo sobre un paquete sintético."""

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.inspection.code_inventory import digest
from tools.inspection import inventory_runner


class RunnerTests(unittest.TestCase):
    """Verifica cobertura, conservación y distinción de la evidencia."""

    def test_report_covers_all_sources_and_symbols(self):
        """Relaciona entradas, funciones, consumidores y disposición."""
        contents = {'tools/a.py': b'def f(x): return x\nf(2)\n',
                    'tools/b.py': b'from a import f\nf(3)\n',
                    'pyproject.toml': b'[project]\nname="fixture"\n'}
        rows = [{'path': path, 'bytes': len(data), 'sha256': digest(data)}
                for path, data in contents.items()]
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as archive:
            for path, data in contents.items():
                archive.writestr(path, data)
            archive.writestr('manifest.json', json.dumps({'files': rows}))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'report'
            inventory_runner.create_reports(stream.getvalue(), 'fixture.zip',
                                            output)
            def read(name):
                """Recupera un resultado de prueba."""
                return json.loads((output / name).read_text())
            self.assertEqual(len(read('original_inventory.json')), 4)
            self.assertEqual(len(read('files.json')), 3)
            self.assertEqual(len(read('disposition.json')), 3)
            self.assertEqual(len(read('functions.json')), 1)
            self.assertEqual(len(read('symbol_disposition.json')), 1)
            self.assertEqual(read('summary.json')['python']['functions'], 1)
            self.assertTrue(any(r['resolution'] == 'import_candidate'
                                for r in read('consumers.json')))
            self.assertTrue(all(r['qualification_status'] ==
                                'not_reexecuted_in_wp02'
                                for r in read('disposition.json')))
            with self.assertRaises(FileExistsError):
                inventory_runner.create_reports(stream.getvalue(), 'fixture.zip',
                                                output)


if __name__ == '__main__':
    unittest.main()
