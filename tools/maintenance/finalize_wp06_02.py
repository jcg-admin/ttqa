"""Consolida la caracterización RLA y publica el punto de recuperación."""

import argparse
from collections import Counter
import json
from pathlib import Path
import zipfile

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree

REVISION = '0.3.3-wp06-02'
HISTORY = 'history/revisions/0.3.3-wp06-01'
PARENT_SHA = ('d6a94ac91f1dbe0bb7882322ad2950e45'
              'cf3abf64ca64312a6b6ff8c02c0077c')
EVIDENCE = Path('evidence/engineering/wp06_02')


def require(condition, message):
    """Detiene el cierre cuando no se cumple una condición comprobable."""
    if not condition:
        raise ValueError(message)


def json_bytes(value):
    """Serializa metadatos sin perder la revisión anterior."""
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def recover_parent(root, parent):
    """Comprueba la disposición por archivo de todos los miembros padre."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            sha = digest(data)
            target = root / name
            if name != 'manifest.json' and target.is_file() and (
                    file_digest(target) == sha):
                path, status = name, 'retained'
            else:
                path, status = HISTORY + '/' + name, 'historical'
                require((root / path).is_file() and
                        file_digest(root / path) == sha,
                        f'Missing parent member: {name}')
            rows.append({'parent_path': name, 'sha256': sha,
                         'bytes': len(data), 'status': status,
                         'recovered_path': path})
    return rows


def check_evidence(root):
    """Verifica las poblaciones y resultados observados de investigación."""
    e = root / EVIDENCE
    inventory = read_json(e / 'inventory.json')
    require(len(inventory['files']) == 642, 'RLA population mismatch')
    with zipfile.ZipFile(root / 'resources/rla-es-master.zip') as archive:
        for path in (e / 'sources').rglob('*'):
            if path.is_file():
                name = path.relative_to(e / 'sources').as_posix()
                require(path.read_bytes() == archive.read(name),
                        f'RLA source changed: {name}')
    comp = read_json(e / 'characterization_final.json')
    counts = Counter(row['returncode'] for row in comp['compilation'])
    require(len(comp['compilation']) == 32 and counts == {0: 26, 1: 6},
            'Compiler matrix mismatch')
    require(all(row['file'] == 'extraer.c' for row in comp['compilation']
                if row['returncode'] != 0), 'Unexpected compiler error')
    require(len(comp['fixtures']) == 43, 'Fixture population mismatch')
    g = read_json(e / 'generator/report.json')
    require(g['source_count'] == 69 and g['entries'] == 59411 and
            g['wordlist_lines'] == 62241, 'Generated population mismatch')
    for ext in ('aff', 'dic'):
        require(file_digest(e / f'generator/es_MX.{ext}') ==
                g['sha256'][ext], 'Generated identity mismatch')
    require((e / 'regression_final.exit').read_text().strip() == '0' and
            '246 passed' in (e / 'regression_final.log').read_text(),
            'Regression evidence mismatch')
    require('7 passed.' in (e / 'hyphenation_doctest.log').read_text(),
            'Historical hyphenation tests did not pass')
    return inventory, comp, g


def check_tdd(root):
    """Comprueba los contratos WP05 y WP06 y las huellas de snapshots."""
    base = root / 'evidence/engineering/tdd'
    paths = sorted(base.glob('wp05*/cycle.json'))
    paths += sorted(base.glob('wp06*/cycle.json'))
    require(len(paths) == 27, 'Unexpected TDD population')
    rows = []
    for path in paths:
        cycle = read_json(path)
        errors = validate_cycle(path.parent, cycle)
        require(not errors, f'Invalid TDD cycle: {path}: {errors}')
        rows.append({'path': path.relative_to(root).as_posix(),
                     'sha256': file_digest(path), 'status': 'pass'})
    return rows


def update_catalog(root):
    """Anota las observaciones sin sustituir las calificaciones previas."""
    path = 'docs/utilities/catalog.json'
    catalog = read_json(root / path)
    entries = {'linguistic-resources/rla-es', 'commands/gcc',
               'commands/clang', 'linguistic-resources/hunspell-es-mx'}
    updated = []
    for row in catalog['entries']:
        if row['id'] not in entries:
            continue
        row['wp06_02'] = {'status': 'qualified_limited',
                         'evidence': EVIDENCE.as_posix(),
                         'scope': 'RLA source and bounded characterization'}
        text = ('\n\n## WP06-02 — Caracterización RLA-ES\n\n'
                'Consulte `docs/engineering/wp06_02_rla.md` y '
                '`evidence/engineering/wp06_02/`. Se preserva la '
                'calificación previa; no se promueve un conversor C ni '
                'se sustituye el diccionario activo.\n')
        card = row['path']
        preserve_and_replace(root, card, (root / card).read_bytes() +
                             text.encode(), HISTORY)
        updated.append(row['id'])
    require(set(updated) == entries and len(catalog['entries']) == 97,
            'Catalog population mismatch')
    preserve_and_replace(root, path, json_bytes(catalog), HISTORY)
    return updated


def acceptance_rows():
    """Registra el alcance efectivo de las 21 actividades autorizadas."""
    activities = [
        ('pass', 'anchor_registry.json'),
        ('pass', 'inventory.json'),
        ('pass', 'source_inventory.json'),
        ('pass', 'generator/report.json'),
        ('pass', 'characterization_final.json'),
        ('pass', 'characterization_final.json'),
        ('pass', 'characterization_final.json'),
        ('completed_limited', 'generator/report.json'),
        ('completed_limited', 'docs/engineering/wp06_02_rla.md'),
        ('pass', 'characterization_final.json'),
        ('completed_limited', 'inventory.json'),
        ('pass', 'characterization_final.json'),
        ('pass', 'characterization_final.json'),
        ('pass', 'characterization_final.json'),
        ('completed_limited', 'gcc_analyzer.json'),
        ('pass', 'characterization_final.json'),
        ('pass', 'docs/engineering/wp06_02_rla.md'),
        ('pass', 'docs/engineering/wp06_02_rla.md'),
        ('completed_limited', 'tdd_verification.json'),
        ('completed_limited', 'regression_final.log'),
        ('verified_during_publication', 'manifest.json'),
    ]
    return [{'id': f'WP06-02-A{i:02d}', 'status': status,
             'evidence': evidence}
            for i, (status, evidence) in enumerate(activities, 1)]


def main():
    """Publica solamente después de verificar la evidencia y el padre."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root, parent = args.root.resolve(), args.parent.resolve()
    e = root / EVIDENCE
    require(file_digest(parent) == PARENT_SHA, 'Parent identity mismatch')
    verified = verify_manifest(parent)
    _, comp, generator = check_evidence(root)
    cycles = check_tdd(root)
    write_json(e / 'tdd_verification.json', cycles)
    paths = [root / 'tools/research' / (name + '.py') for name in
             ('inventory_rla', 'characterize_rla', 'replay_rla_generator')]
    paths += [root / 'tests/research/test_rla_generator.py',
              Path(__file__).resolve()]
    audit = {p.relative_to(root).as_posix(): inspect_source(p.read_text())
             for p in paths}
    require(not any(audit.values()), f'E10 findings: {audit}')
    write_json(e / 'style_audit.json', audit)
    updated = update_catalog(root)
    cp = read_json(root / 'checkpoint.json')
    require(len(cp['pc03']) == 9 and set(cp['pc03'].values()) == {'open'}
            and cp['accepted_memory_count'] == 0, 'Method state mismatch')
    imp = cp['implementation']
    imp.update({'checkpoint_label': REVISION,
                'next_milestone': 'WP06-03', 'next_activity': 'WP06-L04',
                'wp06_02_status': 'completed_limited',
                'wp06_02_evidence': EVIDENCE.as_posix(),
                'wp06_02_tests': 246, 'wp06_02_subtests': 6,
                'wp06_02_tdd_cycles': 1})
    imp['completed_milestones'].append('WP06-02')
    preserve_and_replace(root, 'checkpoint.json', json_bytes(cp), HISTORY)
    releases = read_json(root / 'history/releases.json')
    require(not any(r['filename'] == parent.name for r in releases),
            'Parent publication already registered')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp06_02',
                     'package': 'WP06-01'})
    preserve_and_replace(root, 'history/releases.json',
                         json_bytes(releases), HISTORY)
    text = ('# TTQA — 0.3.3-wp06-02\n\nWP06-02 caracterizado con '
            'alcance limitado. Siguiente: WP06-03 — Hunspell es-MX.\n\n'
            'Consulte `docs/engineering/wp06_02_rla.md`.\n\n'
            'PC03 abierto; memoria aceptada vacía.\n')
    preserve_and_replace(root, 'README.md', text.encode(), HISTORY)
    preserve_and_replace(root, 'manifest.json',
                         (root / 'manifest.json').read_bytes(), HISTORY)
    rows = recover_parent(root, parent)
    require(len(rows) == verified['members'], 'Parent coverage mismatch')
    write_json(e / 'parent_disposition.json', rows)
    write_json(e / 'acceptance_matrix.json', acceptance_rows())
    summary = {'status': 'completed_limited', 'revision': REVISION,
               'rla_members': 642, 'compilations': len(comp['compilation']),
               'fixtures': len(comp['fixtures']),
               'generated_entries': generator['entries'],
               'tests': 246, 'subtests': 6, 'new_tdd_cycles': 1,
               'tdd_contracts': len(cycles), 'new_src_modules': 0,
               'parent_files': len(rows),
               'retained': sum(r['status'] == 'retained' for r in rows),
               'historical': sum(r['status'] == 'historical' for r in rows),
               'updated_cards': updated, 'catalog_entries': 97,
               'next_milestone': 'WP06-03'}
    write_json(e / 'summary.json', summary)
    print(json.dumps(publish_tree(root, args.output.resolve(), REVISION),
                     indent=2))


if __name__ == '__main__':
    main()
