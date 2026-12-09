"""Demuestra aislamiento de contratos con identificadores locales iguales."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from src.evaluation.intake import receive_result, validate_p24
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from tools.qualification.replay_wp05_06 import P24, P24_SCHEMA

ROOT = Path(__file__).resolve().parents[2]
CRITERIA = ('semantic_fidelity', 'coverage', 'terminology',
            'invariants', 'es_mx')


def make_project(root, word, translated):
    """Crea una fuente y un contrato sintéticos con anclas independientes."""
    root.mkdir()
    (root / 'intake').mkdir()
    (root / 'history').mkdir()
    source = root / 'source.txt'
    text = f'{word} is an example.'
    source.write_text(text, encoding='utf-8')
    source_sha = file_digest(source)
    policy = {'term': word, 'target': translated, 'status': 'proposed'}
    context = {'unit_id': 'U1', 'source_sha256': source_sha,
               'source': text, 'revision': 'r1'}
    write_json(root / 'policy.json', policy)
    write_json(root / 'context.json', context)
    identity = {'exchange_id': 'synthetic-exchange',
                'exchange_revision': '1.0', 'protocol_revision': '1.4.0',
                'unit_id': 'U1', 'attempt_id': 'attempt-1',
                'pt03_revision': 'r1', 'source_sha256': source_sha,
                'a19_context_digest': file_digest(root / 'context.json'),
                'pt05_sha256': file_digest(root / 'policy.json')}
    cases = [{'case_id': f'item-{i:02d}',
              'segments': {'heading': translated,
                           'paragraph': f'{translated} es un ejemplo.'}}
             for i in range(1, 18)]
    payload = {'identity': identity,
               'source': {'segments': {'block-8': word, 'block-9': text}},
               'cases': cases}
    write_json(root / 'intake/evaluation_input.json', payload)
    full_identity = dict(identity, input_sha256=file_digest(
        root / 'intake/evaluation_input.json'))
    checkpoint = {'source_sha256': source_sha, 'pt03_revision': 'r1',
                  'pc03': {'U1': 'open'}}
    write_json(root / 'history/pt16_140.json', checkpoint)
    registry = {'identity': full_identity,
                'historical_pt16_sha256': file_digest(
                    root / 'history/pt16_140.json')}
    write_json(root / 'intake/registry.json', registry)
    schema = (ROOT / P24 / 'intake/result_schema.json').read_bytes()
    (root / 'intake/result_schema.json').write_bytes(schema)
    anchor = file_digest(root / 'intake/registry.json')
    result = {'schema_version': '1.0', 'identity': full_identity,
              'execution': {'kind': 'synthetic_exchange_test',
                            'session_id': None, 'mechanism': 'JSON fixture',
                            'model_or_build': None, 'tokenization': None,
                            'configuration': 'isolation control',
                            'limitations': ['No semantic evaluation']},
              'cases': []}
    for case in cases:
        result['cases'].append({
            'case_id': case['case_id'], 'verdict': 'inconclusive',
            'criteria': {key: {'verdict': 'inconclusive',
                              'reason': 'Synthetic control'}
                         for key in CRITERIA},
            'source_to_candidate': {'status': 'inconclusive', 'findings': []},
            'candidate_to_source': {'status': 'inconclusive', 'findings': []},
            'alignment_evidence': []})
    write_json(root / 'result.json', result)
    return anchor


class ProjectIsolation(unittest.TestCase):
    """Comprueba dos contratos válidos y el rechazo de su intercambio."""

    def test_isolation(self):
        """Impide cruzar resultados aunque coincidan unidad y revisión."""
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            projects = [folder / 'a', folder / 'b']
            anchors = [make_project(projects[0], 'Valve', 'Válvula'),
                       make_project(projects[1], 'Locale', 'Configuración')]
            self.assertNotEqual(*anchors)
            receipts = []
            for project, anchor in zip(projects, anchors):
                receipt = receive_result(
                    project, project / 'result.json', project / 'receipt',
                    profile='p24', anchor=anchor, schema_anchor=P24_SCHEMA,
                    mode='synthetic_exchange_test')
                self.assertEqual(receipt['state'], 'exchange_test_only')
                self.assertFalse(receipt['memory_promotion'])
                receipts.append(receipt)
            self.assertEqual(receipts[0]['identity']['unit_id'],
                             receipts[1]['identity']['unit_id'])
            self.assertNotEqual(receipts[0]['identity']['source_sha256'],
                                receipts[1]['identity']['source_sha256'])
            for i in range(2):
                target = projects[1 - i] / 'wrong_receipt'
                with self.assertRaisesRegex(ValueError,
                                            'Result identity mismatch'):
                    receive_result(
                        projects[1 - i], projects[i] / 'result.json', target,
                        profile='p24', anchor=anchors[1 - i],
                        schema_anchor=P24_SCHEMA,
                        mode='synthetic_exchange_test')
                self.assertFalse(target.exists())
                with self.assertRaisesRegex(ValueError,
                                            'Registry identity mismatch'):
                    validate_p24(
                        projects[i],
                        (projects[i] / 'result.json').read_bytes(),
                        anchors[1 - i], mode='synthetic_exchange_test',
                        expected_schema_sha256=P24_SCHEMA)

    def test_revision_and_context(self):
        """Rechaza un cambio de revisión o contexto en un resultado."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'project'
            anchor = make_project(root, 'Valve', 'Válvula')
            original = read_json(root / 'result.json')
            for field in ('pt03_revision', 'a19_context_digest',
                          'pt05_sha256', 'input_sha256'):
                candidate = copy.deepcopy(original)
                candidate['identity'][field] = digest(field.encode())
                with self.assertRaisesRegex(ValueError,
                                            'Result identity mismatch'):
                    validate_p24(root, json.dumps(candidate).encode(),
                                 anchor, mode='synthetic_exchange_test',
                                 expected_schema_sha256=P24_SCHEMA)
