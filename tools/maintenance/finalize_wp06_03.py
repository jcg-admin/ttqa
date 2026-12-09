"""Consolida la cualificación Hunspell y preserva el expediente padre."""

import argparse
import json
from pathlib import Path
import zipfile

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree

REVISION = '0.3.3-wp06-03'
HISTORY = 'history/revisions/0.3.3-wp06-02'
EVIDENCE = Path('evidence/engineering/wp06_03')
PARENT_SHA = ('b30780c24546adb5b18d3185b6383ee7b2'
              'cb8a3badbaf3d885e10fc1c7dcc5f1')


def require(condition, message):
    """Detiene la publicación ante una inconsistencia."""
    if not condition:
        raise ValueError(message)


def json_bytes(value):
    """Conserva el formato JSON legible del expediente."""
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def replace(root, name, content):
    """Preserva el archivo original antes de actualizarlo."""
    return preserve_and_replace(root, name, content, HISTORY)


def verify_parent(root, parent):
    """Localiza todos los miembros padre por su identidad exacta."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            sha = digest(data)
            target = root / name
            if name != 'manifest.json' and target.is_file() and (
                    file_digest(target) == sha):
                recovered, status = name, 'retained'
            else:
                recovered = HISTORY + '/' + name
                status = 'historical'
                require((root / recovered).is_file() and
                        file_digest(root / recovered) == sha,
                        f'Parent member missing: {name}')
            rows.append({'parent_path': name, 'sha256': sha,
                         'bytes': len(data), 'status': status,
                         'recovered_path': recovered})
    return rows


def compare_trees(first, second):
    """Compara las poblaciones completas de informes reproducidos."""
    a = {p.relative_to(first): file_digest(p)
         for p in first.rglob('*') if p.is_file()}
    b = {p.relative_to(second): file_digest(p)
         for p in second.rglob('*') if p.is_file()}
    require(a == b, f'Replay differs: {first}')
    return len(a)


def acceptance_rows():
    """Registra el alcance real de las 24 actividades."""
    descriptions = [
        ('pass', 'morphology_final/inputs.json'),
        ('pass', 'native/gi05_replay.json'),
        ('pass', 'src/linguistics/hunspell.py'),
        ('completed_limited', 'native/native.json'),
        ('completed_limited', 'native/native.json'),
        ('completed_limited', 'tests/linguistics/test_native_response.py'),
        ('completed_limited', 'morphology_final/expanded.json'),
        ('pass', 'morphology_final/expanded.json'),
        ('completed_limited', 'morphology_final/factorial.json'),
        ('pass', 'morphology_final/comparison.json'),
        ('pass', 'morphology_final/expanded.json'),
        ('completed_limited', 'morphology_final/expanded.json'),
        ('completed_limited', 'morphology_final/expanded.json'),
        ('completed_limited', 'morphology_final/expanded.json'),
        ('completed_limited', 'morphology_final/factorial.json'),
        ('completed_limited', 'morphology_final/expanded.json'),
        ('completed_limited', 'morphology_final/factorial.json'),
        ('pass', 'morphology_final/factorial.json'),
        ('completed_limited', 'morphology_final/expanded.json'),
        ('pass', 'docs/engineering/wp06_03_hunspell.md'),
        ('pass', 'tdd_verification.json'),
        ('pass', 'orthography_final/summary.json'),
        ('completed_limited', 'regression_final.log'),
        ('verified_during_publication', 'manifest.json'),
    ]
    return [{'id': f'WP06-03-A{i:02d}', 'status': status,
             'evidence': path}
            for i, (status, path) in enumerate(descriptions, 1)]


def update_metadata(root, parent):
    """Actualiza catálogo y checkpoint sin cerrar PC03."""
    catalog_path = 'docs/utilities/catalog.json'
    catalog = read_json(root / catalog_path)
    updated = []
    for row in catalog['entries']:
        if row['id'] not in ('native/libhunspell',
                             'linguistic-resources/hunspell-es-mx'):
            continue
        row['wp06_03'] = {'status': 'qualified_limited',
                          'evidence': EVIDENCE.as_posix(),
                          'scope': 'Four dictionaries; bounded morphology'}
        card = row['path']
        text = ('\n\n## WP06-03 — Cualificación morfológica\n\n'
                'Cuatro variantes, 37 consultas por variante y 24 '
                'generaciones vacías. Fixture etiquetado positivo. '
                'Consulte `docs/engineering/wp06_03_hunspell.md`. '
                'No se cambia el diccionario activo.\n')
        replace(root, card, (root / card).read_bytes() + text.encode())
        updated.append(row['id'])
    require(len(updated) == 2 and len(catalog['entries']) == 97,
            'Catalog population mismatch')
    replace(root, catalog_path, json_bytes(catalog))
    cp = read_json(root / 'checkpoint.json')
    require(len(cp['pc03']) == 9 and set(cp['pc03'].values()) == {'open'}
            and cp['accepted_memory_count'] == 0, 'Method state mismatch')
    imp = cp['implementation']
    imp.update({'checkpoint_label': REVISION,
                'next_milestone': 'WP06-04', 'next_activity': 'WP06-L05',
                'wp06_03_status': 'completed_limited',
                'wp06_03_evidence': EVIDENCE.as_posix(),
                'wp06_03_tests': 251, 'wp06_03_subtests': 6,
                'wp06_03_tdd_cycles': 2})
    imp['completed_milestones'].append('WP06-03')
    replace(root, 'checkpoint.json', json_bytes(cp))
    releases = read_json(root / 'history/releases.json')
    require(not any(r['filename'] == parent.name for r in releases),
            'Parent already registered')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp06_03',
                     'package': 'WP06-02'})
    replace(root, 'history/releases.json', json_bytes(releases))
    text = ('# TTQA — 0.3.3-wp06-03\n\nWP06-03 cualificado con '
            'alcance limitado. Siguiente: WP06-04 — ICU.\n\n'
            'Consulte `docs/engineering/wp06_03_hunspell.md`.\n\n'
            'PC03 abierto; memoria aceptada vacía.\n')
    replace(root, 'README.md', text.encode())
    replace(root, 'manifest.json', (root / 'manifest.json').read_bytes())
    return updated


def main():
    """Publica solo tras verificar las regresiones y el expediente."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root, parent = args.root.resolve(), args.parent.resolve()
    e = root / EVIDENCE
    require(file_digest(parent) == PARENT_SHA, 'Parent identity mismatch')
    verified = verify_manifest(parent)
    require((e / 'regression_final.exit').read_text().strip() == '0'
            and '251 passed' in (e / 'regression_final.log').read_text(),
            'Regression did not pass')
    replays = {name: compare_trees(e / name, e / (name + '_final'))
               for name in ('morphology', 'orthography')}
    require(read_json(e / 'native/gi05_replay.json')['equal'],
            'GI05 replay mismatch')
    require(len(read_json(e / 'native/native.json')['symbols']) == 17,
            'Native symbol count mismatch')
    cycles = []
    for path in sorted((root / 'evidence/engineering/tdd').glob(
            'wp0[56]*/cycle.json')):
        errors = validate_cycle(path.parent, read_json(path))
        require(not errors, f'Invalid TDD: {path}: {errors}')
        cycles.append({'path': path.relative_to(root).as_posix(),
                       'sha256': file_digest(path), 'status': 'pass'})
    require(len(cycles) == 29, 'TDD population mismatch')
    write_json(e / 'tdd_verification.json', cycles)
    names = ['src/linguistics/hunspell.py',
             'tools/research/qualify_morphology.py',
             'tools/research/inspect_hunspell_wp06.py',
             'tests/linguistics/test_native_response.py',
             'tools/maintenance/finalize_wp06_03.py']
    audit = {name: inspect_source((root / name).read_text())
             for name in names}
    require(not any(audit.values()), f'E10 findings: {audit}')
    write_json(e / 'style_audit.json', audit)
    updated = update_metadata(root, parent)
    rows = verify_parent(root, parent)
    require(len(rows) == verified['members'], 'Parent coverage mismatch')
    write_json(e / 'parent_disposition.json', rows)
    write_json(e / 'acceptance_matrix.json', acceptance_rows())
    summary = {'status': 'completed_limited', 'revision': REVISION,
               'tests': 251, 'subtests': 6, 'new_tdd_cycles': 2,
               'tdd_contracts': len(cycles), 'variants': 4,
               'queries_per_variant': 37, 'generation_cases': 24,
               'generation_nonempty': 0, 'orthographic_alerts': 78,
               'parent_files': len(rows),
               'retained': sum(r['status'] == 'retained' for r in rows),
               'historical': sum(r['status'] == 'historical' for r in rows),
               'updated_cards': updated, 'catalog_entries': 97,
               'replay_files': replays, 'new_src_modules': 0,
               'next_milestone': 'WP06-04'}
    write_json(e / 'summary.json', summary)
    print(json.dumps(publish_tree(root, args.output.resolve(), REVISION),
                     indent=2))


if __name__ == '__main__':
    main()
