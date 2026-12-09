"""Contratos de intercambio, identidad y recepción sin adjudicación."""

import copy
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from src.evaluation.exchange import exchange_identity, export_contract
from src.evaluation.intake import validate_batch, validate_p24
from src.persistence.integrity import file_digest

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / 'exchange/batch-001/contracts/0.3.0'
P24 = ROOT / 'recovered/p24_work_intake_and_evidence'


class EvaluationContracts(unittest.TestCase):
    """Comprueba identidades y cobertura contra contratos reales."""

    def setUp(self):
        """Recupera entradas originales sin modificar el proyecto."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / 'batch'
        self.folder.mkdir()
        mapping = json.loads((CONTRACT / 'input_manifest.json').read_text())
        self.mapping = mapping
        for name, path in mapping.items():
            (self.folder / name).write_bytes((ROOT / path).read_bytes())
        manifest = CONTRACT / 'manifest.json'
        (self.folder / 'manifest.json').write_bytes(manifest.read_bytes())
        self.anchor = file_digest(manifest)
        self.p24_anchor = file_digest(P24 / 'intake/registry.json')
        self.schema_anchor = file_digest(P24 / 'intake/result_schema.json')
        self.p24_result = (ROOT / 'evidence/p24_receipt/'
                           'evaluation_result.json').read_bytes()
        data = json.loads((self.folder / 'evaluation_input.json').read_text())
        self.batch = {'schema_version': '0.3.0',
                      'input_sha256': file_digest(
                          self.folder / 'evaluation_input.json'),
                      'execution_type': 'synthetic_control',
                      'mechanism': 'Synthetic fixture',
                      'limitations': ['No semantic evaluation'], 'units': []}
        dimensions = ('source_to_candidate', 'candidate_to_source',
                      'terminology', 'naturalness', 'invariants')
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
            self.batch['units'].append(row)

    def test_identity(self):
        """Vincula el manifiesto a una huella externa."""
        self.assertEqual(exchange_identity(self.folder, self.anchor)
                         ['manifest_sha256'], self.anchor)

    def test_wrong_anchor(self):
        """Rechaza un manifiesto de otro expediente."""
        with self.assertRaises(ValueError):
            exchange_identity(self.folder, '0' * 64)

    def test_export(self):
        """Exporta exactamente los miembros históricos."""
        output = self.folder.parent / 'export.zip'
        count = export_contract(ROOT, CONTRACT / 'manifest.json',
                                self.mapping, output, self.anchor)
        self.assertEqual(count, 13)
        with ZipFile(output) as archive:
            self.assertEqual(set(archive.namelist()),
                             set(self.mapping) | {'manifest.json'})

    def test_export_unsafe(self):
        """Rechaza una ruta externa antes de producir salida."""
        mapping = dict(self.mapping)
        mapping['assignment.md'] = '../outside'
        output = self.folder.parent / 'unsafe.zip'
        with self.assertRaises(ValueError):
            export_contract(ROOT, CONTRACT / 'manifest.json', mapping,
                            output, self.anchor)
        self.assertFalse(output.exists())

    def test_batch(self):
        """Valida cuatro unidades sin promover traducciones."""
        result = validate_batch(self.folder, json.dumps(self.batch).encode(),
                                self.anchor, synthetic=True)
        self.assertEqual(result['units'], 4)
        self.assertFalse(result['memory_promotion'])

    def test_batch_duplicate_json(self):
        """Rechaza claves ambiguas antes de interpretar resultados."""
        with self.assertRaises(ValueError):
            validate_batch(self.folder, b'{"units":[],"units":[]}',
                           self.anchor, synthetic=True)

    def test_batch_wrong_source(self):
        """Rechaza identidades de otra fuente."""
        value = copy.deepcopy(self.batch)
        value['units'][0]['source_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            validate_batch(self.folder, json.dumps(value).encode(),
                           self.anchor, synthetic=True)

    def test_p24(self):
        """Reproduce la recepción histórica sin certificar su semántica."""
        result = validate_p24(P24, self.p24_result, self.p24_anchor,
                              mode='separate_ai_evaluation',
                             expected_schema_sha256=self.schema_anchor)
        self.assertEqual(result['case_count'], 17)
        self.assertEqual(result['quotes_verified'], 60)
        self.assertEqual(result['pc03'], 'open')
        self.assertFalse(result['memory_promotion'])

    def test_p24_wrong_anchor(self):
        """Rechaza un registro no autorizado."""
        with self.assertRaises(ValueError):
            validate_p24(P24, self.p24_result, '0' * 64,
                         mode='separate_ai_evaluation',
                             expected_schema_sha256=self.schema_anchor)

    def test_p24_wrong_revision(self):
        """Rechaza una revisión incompatible."""
        value = json.loads(self.p24_result)
        value['identity']['pt03_revision'] = 'other'
        with self.assertRaises(ValueError):
            validate_p24(P24, json.dumps(value).encode(), self.p24_anchor,
                         mode='separate_ai_evaluation',
                             expected_schema_sha256=self.schema_anchor)

    def test_p24_schema_anchor(self):
        """Rechaza un esquema que no corresponde al contrato autorizado."""
        with self.assertRaises(ValueError):
            validate_p24(P24, self.p24_result, self.p24_anchor,
                         mode='separate_ai_evaluation',
                         expected_schema_sha256='0' * 64)

    def test_p24_missing_schema_anchor(self):
        """No acepta un esquema cuya identidad no se ha declarado."""
        with self.assertRaises(ValueError):
            validate_p24(P24, self.p24_result, self.p24_anchor,
                         mode='separate_ai_evaluation')

    def test_batch_null_finding(self):
        """Rechaza un defecto que no identifica evidencia en ningún lado."""
        value = copy.deepcopy(self.batch)
        unit = value['units'][0]
        block = unit['blocks'][0]
        unit['verdict'] = block['verdict'] = 'fail'
        block['source_to_candidate'] = 'fail'
        block['findings'] = [{'direction': 'source_to_candidate',
                              'severity': 'major', 'source_quote': None,
                              'candidate_quote': None,
                              'explanation': 'No evidence'}]
        with self.assertRaises(ValueError):
            validate_batch(self.folder, json.dumps(value).encode(),
                           self.anchor, synthetic=True)

    def test_batch_manifest_consistent_but_wrong_candidate(self):
        """Rechaza una entrada que no corresponde al candidato incluido."""
        from src.persistence.integrity import digest
        from src.persistence.manifest import manifest_records
        data_path = self.folder / 'evaluation_input.json'
        data = json.loads(data_path.read_text())
        data['units'][0]['blocks'][0]['candidate'] = 'Unrelated text'
        raw = json.dumps(data).encode()
        data_path.write_bytes(raw)
        identity_path = self.folder / 'input_identity.json'
        identity = json.loads(identity_path.read_text())
        identity['input_sha256'] = digest(raw)
        identity_path.write_text(json.dumps(identity))
        schema_path = self.folder / 'result_schema.json'
        schema = json.loads(schema_path.read_text())
        schema['properties']['input_sha256']['const'] = digest(raw)
        schema_path.write_text(json.dumps(schema))
        manifest = self.folder / 'manifest.json'
        manifest.write_text(json.dumps(
            {'files': manifest_records(self.folder)}))
        result = copy.deepcopy(self.batch)
        result['input_sha256'] = digest(raw)
        result['units'][0]['blocks'][0]['alignment_evidence'][0][
            'candidate_quote'] = 'Unrelated text'
        with self.assertRaises(ValueError):
            validate_batch(self.folder, json.dumps(result).encode(),
                           file_digest(manifest), synthetic=True)

    def test_receipt(self):
        """Persiste bytes exactos y rechaza la sustitución de un recibo."""
        from src.evaluation.intake import receive_result
        source = self.folder.parent / 'result.json'
        source.write_bytes(self.p24_result)
        output = self.folder.parent / 'receipt'
        receipt = receive_result(P24, source, output, profile='p24',
                                 anchor=self.p24_anchor,
                                 schema_anchor=self.schema_anchor)
        self.assertEqual(receipt['state'], 'received_pending_adjudication')
        self.assertEqual((output / 'evaluation_result.json').read_bytes(),
                         self.p24_result)
        self.assertEqual(json.loads((output / 'receipt.json').read_text()),
                         receipt)
        with self.assertRaises(FileExistsError):
            receive_result(P24, source, output, profile='p24',
                           anchor=self.p24_anchor,
                           schema_anchor=self.schema_anchor)

    def test_invalid_receipt_no_output(self):
        """Una entrada inválida no crea un directorio de recepción."""
        from src.evaluation.intake import receive_result
        source = self.folder.parent / 'invalid.json'
        source.write_bytes(b'{}')
        output = self.folder.parent / 'invalid'
        with self.assertRaises(Exception) as error:
            receive_result(P24, source, output, profile='p24',
                           anchor=self.p24_anchor,
                           schema_anchor=self.schema_anchor)
        self.assertIn(type(error.exception).__name__,
                      ('ValidationError', 'ValueError'))
        self.assertFalse(output.exists())

    def test_batch_receipt_synthetic(self):
        """Un control sintético no adquiere estado de aceptación."""
        from src.evaluation.intake import receive_result
        source = self.folder.parent / 'batch_result.json'
        source.write_text(json.dumps(self.batch))
        output = self.folder.parent / 'batch_receipt'
        receipt = receive_result(self.folder, source, output, profile='batch',
                                 anchor=self.anchor,
                                 mode='synthetic_control')
        self.assertEqual(receipt['state'], 'exchange_test_only')
        self.assertFalse(receipt['memory_promotion'])

    def test_wrong_mode_receipt(self):
        """No admite una declaración real en una recepción sintética."""
        from src.evaluation.intake import receive_result
        source = self.folder.parent / 'batch_result.json'
        self.batch['execution_type'] = 'separate_ai_evaluation'
        source.write_text(json.dumps(self.batch))
        output = self.folder.parent / 'batch_receipt'
        with self.assertRaises(ValueError):
            receive_result(self.folder, source, output, profile='batch',
                           anchor=self.anchor, mode='synthetic_control')
        self.assertFalse(output.exists())
