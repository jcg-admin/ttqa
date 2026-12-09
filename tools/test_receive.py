"""Reproduce los 14 controles históricos con el receptor canónico."""

import argparse
import copy
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jsonschema import ValidationError

from src.persistence.json_io import write_json
from tools.export_exchange import ANCHORS, export_exchange
from tools.receive import DIMENSIONS, sha, validate


def synthetic_result(folder):
    """Construye el mismo control contractual histórico."""
    raw = (folder / 'evaluation_input.json').read_bytes()
    data = json.loads(raw)
    base = {'schema_version': '0.3.0', 'input_sha256': sha(raw),
            'execution_type': 'synthetic_control',
            'mechanism': 'fixture sintético; NO evaluación IA',
            'limitations': ['Solo control contractual'], 'units': []}
    for unit in data['units']:
        result = {k: unit[k] for k in ('unit_id', 'revision',
                  'candidate_sha256', 'context_digest', 'source_sha256')}
        result.update(verdict='pass', blocks=[])
        for block in unit['blocks']:
            result['blocks'].append({
                'block_id': block['block_id'],
                **dict.fromkeys(DIMENSIONS, 'pass'), 'verdict': 'pass',
                'alignment_evidence': [{
                    'source_quote': block['source'],
                    'candidate_quote': block['candidate'],
                    'explanation': ('control sintético de citas; '
                                    'no afirma equivalencia')}],
                'findings': []})
        base['units'].append(result)
    return base


def run(root, output):
    """Ejecuta los mismos escenarios sin sobrescribir evidencia."""
    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory() as temp:
        path = Path(temp)
        export_exchange(root, '0.3.0', path / 'batch.zip')
        folder = path / 'batch'
        with ZipFile(path / 'batch.zip') as archive:
            archive.extractall(folder)
        base = synthetic_result(folder)
        cases = []

        def check(name, transform, expected, allow=True):
            """Comprueba el resultado y conserva el diagnóstico."""
            item = copy.deepcopy(base)
            transform(item)
            try:
                validate(folder, item, allow_synthetic=allow,
                         expected_sha256=ANCHORS['0.3.0'])
                observed, detail = 'accept', 'Contract valid'
            except (ValueError, ValidationError) as error:
                observed, detail = 'reject', str(error).splitlines()[0]
            cases.append({'name': name, 'expected': expected,
                          'observed': observed,
                          'status': 'pass' if observed == expected else 'fail',
                          'detail': detail})

        check('fixture válido', lambda x: None, 'accept')
        check('sintético no admisible en recepción real', lambda x: None,
              'reject', False)
        check('unidad omitida', lambda x: x['units'].pop(), 'reject')
        check('unidad duplicada', lambda x: x['units'].__setitem__(
            1, copy.deepcopy(x['units'][0])), 'reject')
        check('revisión incorrecta', lambda x: x['units'][0].__setitem__(
            'revision', 'other'), 'reject')
        check('huella de candidato incorrecta',
              lambda x: x['units'][0].__setitem__(
                  'candidate_sha256', '0' * 64), 'reject')
        check('huella de entrada incorrecta', lambda x: x.__setitem__(
            'input_sha256', '0' * 64), 'reject')
        check('bloque omitido', lambda x: x['units'][0]['blocks'].pop(),
              'reject')
        check('bloque duplicado', lambda x: x['units'][0]['blocks'].append(
            copy.deepcopy(x['units'][0]['blocks'][0])), 'reject')
        check('dirección faltante', lambda x: x['units'][0]['blocks'][0].pop(
            'candidate_to_source'), 'reject')
        check('cita inexistente', lambda x: x['units'][0]['blocks'][0][
            'alignment_evidence'][0].__setitem__(
                'source_quote', 'fabricated quote 123XYZ'), 'reject')
        check('alineación omitida', lambda x: x['units'][0]['blocks'][0]
              .__setitem__('alignment_evidence', []), 'reject')
        check('veredicto inconsistente', lambda x: x['units'][0]['blocks'][0]
              .__setitem__('source_to_candidate', 'fail'), 'reject')
        check('misma sesión', lambda x: x.__setitem__(
            'execution_type', 'same_session_review'), 'reject')
    report = {'synthetic_only': True, 'cases': cases,
              'passed': sum(c['status'] == 'pass' for c in cases),
              'total': len(cases)}
    write_json(output, report)
    if report['passed'] != report['total']:
        raise ValueError('Historical receiver control failed')
    return report


def main():
    """Ejecuta la regresión histórica en una salida explícita."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--root', type=Path,
                        default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        report = run(args.root, args.output)
        print(f"Receiver tests: {report['passed']}/{report['total']}")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'Receiver tests failed: {error}\n')


if __name__ == '__main__':
    main()
