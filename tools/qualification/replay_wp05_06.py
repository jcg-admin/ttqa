"""Reproduce contratos históricos sin emitir veredictos semánticos."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from jsonschema import ValidationError

from src.evaluation.exchange import copy_legacy_exchange
from src.evaluation.intake import receive_result
from src.persistence.integrity import file_digest
from src.persistence.json_io import read_json, write_json
from tools.export_exchange import ANCHORS, export_exchange
from tools.test_receive import run as run_batch

P24_REGISTRY = ('870fa4f7a664ae839afe99ffc5ba69f636'
                '09ff36123c2af1bf32f64f649be9ee')
P24_SCHEMA = ('711131db6b5f36bb06b557f4c99ca236'
              'c8c144bd44ab822818e427a4d88dcd04')
EVIDENCE = Path('evidence/engineering/wp05_06')
P24 = Path('recovered/p24_work_intake_and_evidence')


def require(condition, message):
    """Detiene la reproducción ante una diferencia efectiva."""
    if not condition:
        raise ValueError(message)


def replay_p24(root, output):
    """Ejecuta las diez devoluciones originales con anclas preservadas."""
    historical = root / EVIDENCE / 'p24_characterization'
    tests = read_json(historical / 'test_results.json')['tests']
    rows = []
    accepted = output / 'valid_synthetic_intake'
    original_checkpoint = (root / P24 / 'history/pt16_140.json').read_bytes()
    for test in tests:
        name = test['test']
        source = historical / f'{name}.json'
        destination = (accepted if name in ('valid_synthetic', 'overwrite')
                       else output / f'{name}_intake')
        mode = ('separate_ai_evaluation' if name == 'synthetic_as_real'
                else 'synthetic_exchange_test')
        before = None
        if name == 'overwrite':
            before = (accepted / 'evaluation_result.json').read_bytes()
        try:
            receipt = receive_result(
                root / P24, source, destination, profile='p24',
                anchor=P24_REGISTRY, schema_anchor=P24_SCHEMA, mode=mode)
            observed, detail = 0, 'Contract valid'
            require(receipt['state'] == 'exchange_test_only'
                    and receipt['case_count'] == 17
                    and receipt['pc03'] == 'open'
                    and not receipt['memory_promotion'],
                    'Synthetic receipt contaminated production state')
        except (ValueError, ValidationError, FileExistsError) as error:
            observed = 1
            detail = ('Output already exists' if isinstance(
                error, FileExistsError) else str(error).splitlines()[0])
        require(observed == test['exit'], f'P24 mismatch: {name}')
        if observed and name != 'overwrite':
            require(not destination.exists(), f'Invalid output: {name}')
        if before is not None:
            require(before == (accepted / 'evaluation_result.json')
                    .read_bytes(), 'Receipt was overwritten')
        rows.append({'test': name, 'expected_exit': test['exit'],
                     'observed_exit': observed, 'diagnostic': detail,
                     'input_sha256': file_digest(source), 'passed': True})
    require(original_checkpoint == (root / P24 / 'history/pt16_140.json')
            .read_bytes(), 'Historical checkpoint was changed')
    write_json(output / 'p24_controls.json',
               {'tests': rows, 'passed': len(rows),
                                            'semantic_evaluation': False})
    source = root / 'evidence/p24_receipt/evaluation_result.json'
    receipt = receive_result(root / P24, source, output / 'p24_received',
                             profile='p24', anchor=P24_REGISTRY,
                             schema_anchor=P24_SCHEMA)
    old = read_json(root / 'evidence/p24_receipt/intake_receipt.json')
    for key in ('identity', 'state', 'result_sha256', 'case_count', 'pc03'):
        require(receipt[key] == old[key],
                f'Historical receipt mismatch: {key}')
    require(receipt['verdict_counts'] == {'pass': 6, 'fail': 11}
            and receipt['quotes_verified'] == 60,
            'Historical verdict or quote count mismatch')
    return receipt


def replay_exports(root, output):
    """Contrasta cada miembro de las revisiones contra su fuente declarada."""
    rows = []
    for revision in sorted(ANCHORS):
        target = output / f'batch-{revision}.zip'
        count = export_exchange(root, revision, target)
        contract = root / 'exchange/batch-001/contracts' / revision
        mapping = read_json(contract / 'input_manifest.json')
        with ZipFile(target) as archive:
            require(archive.testzip() is None, 'Export CRC failed')
            require(set(archive.namelist())
                    == set(mapping) | {'manifest.json'},
                    'Export member coverage mismatch')
            for name, path in mapping.items():
                require(archive.read(name) == (root / path).read_bytes(),
                        f'Export member mismatch: {name}')
            require(archive.read('manifest.json') == (
                contract / 'manifest.json').read_bytes(),
                'Export manifest mismatch')
        rows.append({'revision': revision, 'members': count,
                     'manifest_sha256': ANCHORS[revision],
                     'all_members_byte_identical': True})
    source = root / 'sources/p24_codex_evaluation_input.zip'
    parent_manifest = read_json(root / 'history/revisions/0.3.3-wp05-04/'
                                'manifest.json')
    anchor = next(row['sha256'] for row in parent_manifest['files']
                  if row['path'] == 'sources/p24_codex_evaluation_input.zip')
    with TemporaryDirectory() as temp:
        target = Path(temp) / 'p24.zip'
        count = copy_legacy_exchange(source, target, anchor)
        require(target.read_bytes() == source.read_bytes(),
                'P24 archive bytes mismatch')
    rows.append({'revision': 'p24-1.0', 'members': count,
                 'archive_sha256': anchor, 'archive_byte_identical': True})
    write_json(output / 'exports.json', rows)
    return rows


def run(root, output):
    """Reproduce las poblaciones y conserva resultados en otra carpeta."""
    output.mkdir()
    receipt = replay_p24(root, output)
    batch = run_batch(root, output / 'batch_controls.json')
    old = read_json(root / EVIDENCE / 'batch_characterization.json')
    keys = ('name', 'expected', 'observed', 'status')
    require([{k: row[k] for k in keys} for row in batch['cases']]
            == [{k: row[k] for k in keys} for row in old['cases']],
            'Historical Batch-001 controls differ')
    exports = replay_exports(root, output)
    report = {'p24_controls': 10, 'batch_controls': batch['passed'],
              'p24_cases': receipt['case_count'],
              'p24_quotes': receipt['quotes_verified'],
              'p24_verdict_counts': receipt['verdict_counts'],
              'export_members': [row['members'] for row in exports],
              'semantic_evaluation': False, 'memory_promotion': False,
              'pc03': 'open'}
    write_json(output / 'summary.json', report)
    return report


def main():
    """Ejecuta la reproducción con rutas proporcionadas explícitamente."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.root, args.output), indent=2))


if __name__ == '__main__':
    main()
