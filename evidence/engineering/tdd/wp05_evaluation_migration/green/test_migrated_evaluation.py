"""Comprueba consumidores migrados y anclas de confianza."""

import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from src.persistence.integrity import digest
from tools.export_exchange import export_exchange
from tools.receive import validate

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = Path('exchange/batch-001/contracts/0.3.0')
ANCHOR = ('72f85c3f8efbfc9e284b159c3ab2f6bb'
          'cf875a5b43fe4be1071ea78bbe0aaa5a')


def batch_fixture(folder):
    """Construye un resultado sintético sin adjudicar significado."""
    data = json.loads((folder / 'evaluation_input.json').read_text())
    dimensions = ('source_to_candidate', 'candidate_to_source',
                  'terminology', 'naturalness', 'invariants')
    units = []
    for unit in data['units']:
        row = {k: unit[k] for k in ('unit_id', 'revision',
               'candidate_sha256', 'context_digest', 'source_sha256')}
        row.update(verdict='pass', blocks=[])
        for block in unit['blocks']:
            row['blocks'].append({
                'block_id': block['block_id'], 'verdict': 'pass',
                **dict.fromkeys(dimensions, 'pass'), 'findings': [],
                'alignment_evidence': [{
                    'source_quote': block['source'],
                    'candidate_quote': block['candidate'],
                    'explanation': 'Synthetic fixture'}]})
        units.append(row)
    return {'schema_version': '0.3.0',
            'input_sha256': digest((folder / 'evaluation_input.json')
                                   .read_bytes()),
            'execution_type': 'synthetic_control',
            'mechanism': 'Synthetic fixture',
            'limitations': ['No semantic evaluation'], 'units': units}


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
            result = batch_fixture(target / 'batch')
            with self.assertRaises((ValueError, TypeError)):
                validate(target / 'batch', result, allow_synthetic=True)
