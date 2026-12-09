"""Consolida la recuperación lingüística y publica WP06-01."""

import argparse
import json
import zipfile
from pathlib import Path

from src.context.recovery import verify_inputs
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree

REVISION = '0.3.3-wp06-01'
PARENT_SHA = ('337497de3dd565e1b058a72f9f641e5a43'
              'ecf7b5f85e5781af1b5eb054d3383f')
EVIDENCE = Path('evidence/engineering/wp06_01')
HISTORY = 'history/revisions/0.3.3-wp05'


def require(condition, message):
    """Interrumpe la publicación ante una condición no satisfecha."""
    if not condition:
        raise ValueError(message)


def json_bytes(value):
    """Serializa metadatos para preservar su versión anterior."""
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def verify_tdd(root):
    """Verifica todos los ciclos WP05 y el nuevo contrato histórico."""
    base = root / 'evidence/engineering/tdd'
    paths = sorted(base.glob('wp05*/cycle.json'))
    paths += [base / 'wp06_gi05_manifest/cycle.json']
    require(len(paths) == 26, 'Unexpected TDD contract population')
    rows = []
    for path in paths:
        errors = validate_cycle(path.parent, read_json(path))
        require(not errors, f'Invalid TDD contract: {path}: {errors}')
        rows.append({'path': path.relative_to(root).as_posix(),
                     'sha256': file_digest(path), 'status': 'pass'})
    cycle = paths[-1].parent
    for name in ('red_initial', 'red', 'green', 'refactor'):
        stage = cycle / name
        for line in (stage / 'inputs.sha256').read_text().splitlines():
            sha, filename = line.split('  ', 1)
            require(filename in ('source.py.txt', 'test.py.txt'),
                    'Unexpected TDD snapshot')
            require(file_digest(stage / filename) == sha,
                    'TDD snapshot identity mismatch')
    return rows


def check_inventory(root):
    """Contrasta el inventario final con las autoridades de identidad."""
    e = root / EVIDENCE
    registry = read_json(e / 'anchor_registry.json')
    verify_inputs(root, registry['inputs'])
    inventory = e / 'inventory'
    summary = read_json(inventory / 'summary.json')
    require(summary['gi05'] == {'verified': 127, 'members': 128,
                               'status': 'pass'}, 'GI05 coverage mismatch')
    require(summary['anchored_inputs'] == len(registry['inputs']),
            'Input anchor coverage mismatch')
    require(summary['historical_resource_matches'] ==
            summary['historical_resource_references'] == 22,
            'Historical resource identity mismatch')
    comparison = read_json(inventory / 'wp04_comparison.json')
    require(len(comparison['libraries']) == 7 and all(
        row['identity_matches'] and row['version_matches'] and
        row['symbols_match'] for row in comparison['libraries']),
        'Native library identity mismatch')
    require(all(row['matching'] == row['historical_count'] ==
                row['current_count'] for row in
                comparison['system_data'].values()),
            'System data identity mismatch')
    require(all(all(row.values()) for row in
                comparison['dictionaries'].values()),
            'Dictionary identity mismatch')
    provenance = read_json(inventory / 'dictionary_provenance.json')
    require(all(all(row.values()) for row in provenance.values()),
            'Missing original dictionary identity')
    return summary


def parent_disposition(root, parent):
    """Comprueba la recuperación de cada archivo del expediente padre."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            sha = digest(data)
            target = root / name
            if (name != 'manifest.json' and target.is_file()
                    and file_digest(target) == sha):
                location = name
                status = 'retained'
            else:
                location = HISTORY + '/' + name
                require((root / location).is_file() and
                        file_digest(root / location) == sha,
                        f'Original revision not recovered: {name}')
                status = 'historical'
            rows.append({'parent_path': name, 'sha256': sha,
                         'bytes': len(data), 'status': status,
                         'recovered_path': location})
    return rows


def main():
    """Verifica las evidencias, actualiza el checkpoint y publica el ZIP."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root, parent = args.root.resolve(), args.parent.resolve()
    require(file_digest(parent) == PARENT_SHA, 'Parent identity mismatch')
    verified = verify_manifest(parent)
    e = root / EVIDENCE
    require((e / 'baseline_regression.exit').read_text().strip() == '0',
            'Baseline regression failed')
    require((e / 'regression_final.exit').read_text().strip() == '0',
            'Final regression failed')
    require((e / 'inventory_run.exit').read_text().strip() == '0',
            'Inventory execution failed')
    log = (e / 'regression_final.log').read_text()
    require('242 passed' in log and '6 subtests passed' in log,
            'Unexpected final regression population')
    inventory = check_inventory(root)
    cycles = verify_tdd(root)
    write_json(e / 'tdd_verification.json', cycles)
    source_paths = [*root.glob('tools/research/*.py'),
                    *root.glob('tests/research/*.py'), Path(__file__)]
    audit = {p.relative_to(root).as_posix(): inspect_source(p.read_text())
             for p in source_paths}
    require(not any(audit.values()), 'New E10 findings detected')
    write_json(e / 'style_audit.json', audit)
    cp = read_json(root / 'checkpoint.json')
    original_pc03 = dict(cp['pc03'])
    require(len(original_pc03) == 9 and
            set(original_pc03.values()) == {'open'} and
            cp['accepted_memory_count'] == 0,
            'Methodological state mismatch')
    implementation = cp['implementation']
    implementation.update({
        'checkpoint_label': REVISION, 'next_package': 'WP06',
        'next_milestone': 'WP06-02', 'next_activity': 'WP06-L02',
        'wp06_status': 'in_progress',
        'wp06_01_status': 'completed_limited',
        'wp06_01_evidence': EVIDENCE.as_posix(),
        'wp06_01_tests': 242, 'wp06_01_subtests': 6,
        'wp06_01_tdd_cycles': 1,
        'wp06_plan': 'docs/engineering/wp06_execution_plan.md',
    })
    implementation['completed_milestones'].append('WP06-01')
    require(cp['pc03'] == original_pc03 and
            cp['accepted_memory_count'] == 0,
            'Methodological state changed')
    preserve_and_replace(root, 'checkpoint.json', json_bytes(cp), HISTORY)
    releases = read_json(root / 'history/releases.json')
    matching = [row for row in releases if row['filename'] == parent.name]
    require(not matching or all(row['sha256'] == PARENT_SHA
                                for row in matching),
            'Conflicting parent publication identity')
    if not matching:
        releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                         'bytes': parent.stat().st_size, 'embedded': False,
                         'availability': 'verified_at_wp06_01',
                         'package': 'WP05'})
        preserve_and_replace(root, 'history/releases.json',
                             json_bytes(releases), HISTORY)
    readme = ('# TTQA — 0.3.3-wp06-01\n\nWP05 consolidado. '
              'WP06-01 inventariado con alcance limitado.\n\n'
              'Siguiente: WP06-02 — RLA-ES y C17.\n\n'
              'Consulte `docs/engineering/wp06_execution_plan.md`, '
              '`docs/engineering/wp06_01_inventory.md` y '
              '`evidence/engineering/wp06_01/`.\n\n'
              'PC03 abierto; memoria aceptada vacía.\n')
    preserve_and_replace(root, 'README.md', readme.encode(), HISTORY)
    preserve_and_replace(root, 'manifest.json',
                         (root / 'manifest.json').read_bytes(), HISTORY)
    rows = parent_disposition(root, parent)
    require(len(rows) == verified['members'], 'Parent coverage mismatch')
    write_json(e / 'parent_disposition.json', rows)
    acceptance = [
        {'id': 'L01-identity', 'status': 'pass',
         'evidence': 'anchor_registry.json'},
        {'id': 'L01-historical', 'status': 'pass',
         'evidence': 'inventory/gi05_verification.json'},
        {'id': 'L01-sources', 'status': 'pass',
         'evidence': 'inventory/source_inventory.json'},
        {'id': 'L01-resources', 'status': 'pass',
         'evidence': 'inventory/linguistic_resources.json'},
        {'id': 'L01-interfaces', 'status': 'completed_limited',
         'evidence': 'inventory/native_inventory.json',
         'limit': 'Symbols are not complete ABI contracts'},
        {'id': 'L01-licenses', 'status': 'completed_limited',
         'evidence': 'inventory/package_inventory.json',
         'limit': 'Declarations only; redistribution review pending'},
        {'id': 'L01-regression', 'status': 'pass',
         'evidence': 'regression_final.log'},
        {'id': 'L01-publication', 'status': 'verified_during_publication',
         'evidence': 'manifest.json'},
    ]
    write_json(e / 'acceptance_matrix.json', acceptance)
    summary = dict(inventory, status='completed_limited',
                   revision=REVISION, tests=242, subtests=6,
                   previous_tdd_cycles=25, new_tdd_cycles=1,
                   tdd_contracts=len(cycles), new_src_modules=0,
                   parent_files=len(rows),
                   retained=sum(r['status'] == 'retained' for r in rows),
                   historical=sum(r['status'] == 'historical' for r in rows),
                   catalog_entries=97, next_milestone='WP06-02')
    write_json(e / 'summary.json', summary)
    result = publish_tree(root, args.output.resolve(), REVISION)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
