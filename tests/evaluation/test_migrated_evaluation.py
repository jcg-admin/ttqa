"""Comprueba consumidores migrados y anclas de confianza."""

import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from src.persistence.integrity import digest
from tools.export_exchange import export_exchange
from tools.receive import validate
from tools.test_receive import synthetic_result

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = Path('exchange/batch-001/contracts/0.3.0')


class MigratedEvaluation(unittest.TestCase):
    """Comprueba las interfaces de compatibilidad."""

    def test_export_pinned(self):
        """Rechaza un contrato alterado con manifiesto coherente."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            mapping = json.loads((ROOT / CONTRACT / 'input_manifest.json')
                                 .read_text())
            manifest = json.loads((ROOT / CONTRACT / 'manifest.json')
                                  .read_text())
            for name, path in mapping.items():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((ROOT / path).read_bytes())
                if name == 'assignment.md':
                    data = b'Modified assignment'
                    target.write_bytes(data)
                    for entry in manifest['files']:
                        if entry['path'] == name:
                            entry.update(bytes=len(data), sha256=digest(data))
            (root / CONTRACT / 'input_manifest.json').write_text(
                json.dumps(mapping))
            (root / CONTRACT / 'manifest.json').write_text(
                json.dumps(manifest))
            output = root / 'out.zip'
            with self.assertRaises(ValueError):
                export_exchange(root, '0.3.0', output)
            self.assertFalse(output.exists())

    def test_receive_anchor(self):
        """No autoriza automáticamente la identidad de una entrada."""
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            output = target / 'out.zip'
            export_exchange(ROOT, '0.3.0', output)
            with ZipFile(output) as archive:
                archive.extractall(target / 'batch')
            result = synthetic_result(target / 'batch')
            with self.assertRaises((ValueError, TypeError)):
                validate(target / 'batch', result, allow_synthetic=True)
