"""Consolida los controles ICU y publica el expediente acumulativo."""

import argparse
import json
import re
import zipfile
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree

REVISION = '0.3.3-wp06-04'
HISTORY = 'history/revisions/0.3.3-wp06-03'
EVIDENCE = Path('evidence/engineering/wp06_04')
PARENT_SHA = ('79ea4745711c25ef8a626238717eb56b75'
              '00c6430e5fc4a1c692719b2e616ad5')


def require(condition, message):
    """Interrumpe la publicación si un control no se satisface."""
    if not condition:
        raise ValueError(message)


def replace_json(root, path, value):
    """Conserva la revisión previa de los metadatos JSON."""
    data = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    preserve_and_replace(root, path, data, HISTORY)


def historical_sources(root, parent):
    """Comprueba la procedencia de las fuentes recuperadas."""
    base = root / EVIDENCE / 'historical'
    source_path = root / 'sources/gi05-11-0.11.7-evidence.zip'
    rows = []
    with zipfile.ZipFile(parent) as archive:
        require(archive.read(source_path.relative_to(root).as_posix()) ==
                source_path.read_bytes(), 'GI05 archive mismatch')
    with zipfile.ZipFile(source_path) as archive:
        pairs = [('iteration-0.11.6/native_icu.c', 'native_icu.c'),
                 ('iteration-0.11.7/icu.c', 'icu.c'),
                 ('native_probe.py', 'native_probe.py.txt'),
                 ('iteration-0.11.6/icu_controls.log',
                  'native_icu.expected.txt'),
                 ('iteration-0.11.7/icu.log', 'icu.expected.txt')]
        for member, name in pairs:
            data = archive.read(member)
            require(data == (base / name).read_bytes(),
                    f'Historical source mismatch: {member}')
            rows.append({'member': member, 'sha256': digest(data),
                         'path': (base / name).relative_to(root).as_posix()})
    return {'archive_sha256': file_digest(source_path), 'members': rows,
            'ttqa_icu_same_as_gi05': (root / 'tools/icu.c').read_bytes() ==
            (base / 'icu.c').read_bytes()}


def validate_controls(root):
    """Comprueba poblaciones y contratos con las salidas efectivas."""
    e = root / EVIDENCE
    old = root / 'evidence/engineering/wp05_02/unicode_population.json'
    require(file_digest(old) == file_digest(e / 'unicode_population.json'),
            'Historical normalization report mismatch')
    report = read_json(e / 'unicode_population.json')
    require(report['blocks'] == 11340 and report['fixtures'] == 132,
            'Normalization population mismatch')
    require(sum(v['icu_matches'] for v in report['forms'].values()) == 45360,
            'Normalization parity mismatch')
    control = read_json(e / 'native_final/controls.json')
    require(len(control['normalizations']) == 4, 'Missing forms')
    require({k: len(v) for k, v in control['breaks'].items()} ==
            {'character': 16, 'word': 9, 'sentence': 2}, 'Boundary mismatch')
    require(control['search'] == {'utf16': [7, 14], 'python': [6, 13],
                                  'text': 'canción'}, 'Search mismatch')
    require(control['transliteration'] == 'Mexico, nino, cafe',
            'Transliteration mismatch')
    native = read_json(e / 'native_final/native.json')
    require(len(native['headers']) == 203 and len(native['records']) == 4,
            'Native population mismatch')
    for row in native['records']:
        require(row['compilation']['exit_code'] == 0 and
                row['execution']['exit_code'] == 0, 'Native control failed')
    require(re.search(r'264 passed, 1 warning, 6 subtests passed',
                      (e / 'regression_final.log').read_text()),
            'Regression did not pass')
    return report['forms']


def verify_tdd(root):
    """Verifica referencias de los ciclos y sus códigos de salida."""
    rows = []
    for path in sorted((root / 'evidence/engineering/tdd').glob(
            'wp0[56]*/cycle.json')):
        errors = validate_cycle(path.parent, read_json(path))
        require(not errors, f'Invalid TDD: {path}: {errors}')
        rows.append({'path': path.relative_to(root).as_posix(),
                     'sha256': file_digest(path), 'status': 'pass'})
    require(len(rows) == 30, 'TDD population mismatch')
    return rows


def update_metadata(root, parent):
    """Actualiza fichas y continuidad sin modificar estados metodológicos."""
    catalog_path = 'docs/utilities/catalog.json'
    catalog = read_json(root / catalog_path)
    selected = {'native/libicuuc', 'native/libicui18n', 'native/libicudata',
                'python/unicodedata', 'commands/uconv'}
    updated = []
    for row in catalog['entries']:
        if row['id'] not in selected:
            continue
        row['wp06_04'] = {'status': 'qualified_limited',
                          'evidence': EVIDENCE.as_posix(),
                          'scope': 'ICU 76.1 and UTF-16 bounded controls'}
        card = row['path']
        text = ('\n\n## WP06-04 — ICU y coordenadas textuales\n\n'
                'Cualificación acotada de interfaces y comparación Unicode '
                '15.1/16.0. Consulte `docs/engineering/wp06_04_icu.md`. '
                'No sustituye la normalización productiva de Python.\n')
        preserve_and_replace(root, card,
                             (root / card).read_bytes() + text.encode(),
                             HISTORY)
        updated.append(row['id'])
    require(set(updated) == selected and len(catalog['entries']) == 97,
            'Catalog population mismatch')
    replace_json(root, catalog_path, catalog)
    cp = read_json(root / 'checkpoint.json')
    require(len(cp['pc03']) == 9 and set(cp['pc03'].values()) == {'open'}
            and cp['accepted_memory_count'] == 0, 'Method state mismatch')
    imp = cp['implementation']
    require(imp['next_milestone'] == 'WP06-04', 'Wrong predecessor')
    imp.update({'checkpoint_label': REVISION,
                'next_milestone': 'WP06-05', 'next_activity': 'WP06-L06',
                'wp06_04_status': 'completed_limited',
                'wp06_04_evidence': EVIDENCE.as_posix(),
                'wp06_04_tests': 264, 'wp06_04_subtests': 6,
                'wp06_04_tdd_cycles': 1})
    imp['completed_milestones'].append('WP06-04')
    replace_json(root, 'checkpoint.json', cp)
    releases = read_json(root / 'history/releases.json')
    require(not any(r['filename'] == parent.name for r in releases),
            'Parent already registered')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp06_04',
                     'package': 'WP06-03'})
    replace_json(root, 'history/releases.json', releases)
    text = ('# TTQA — 0.3.3-wp06-04\n\nWP06-04 cualificado con '
            'alcance limitado. Siguiente: WP06-05 — eSpeak.\n\n'
            'Consulte `docs/engineering/wp06_04_icu.md`.\n\n'
            'PC03 abierto; memoria aceptada vacía.\n')
    preserve_and_replace(root, 'README.md', text.encode(), HISTORY)
    return updated


def preserve_modified_source(root, parent):
    """Recupera los bytes originales del módulo antes de su modificación."""
    name = 'src/normalization/unicode.py'
    target = root / HISTORY / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(parent) as archive:
        with target.open('xb') as stream:
            stream.write(archive.read(name))


def verify_parent(root, parent):
    """Localiza cada miembro del padre por su identidad exacta."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            sha = digest(data)
            recovered = name
            status = 'retained'
            if name == 'manifest.json' or not (root / name).is_file() or (
                    file_digest(root / name) != sha):
                recovered = HISTORY + '/' + name
                status = 'historical'
            require((root / recovered).is_file() and
                    file_digest(root / recovered) == sha,
                    f'Parent member missing: {name}')
            rows.append({'parent_path': name, 'sha256': sha,
                         'bytes': len(data), 'status': status,
                         'recovered_path': recovered})
    return rows


def acceptance_rows():
    """Relaciona las 25 actividades con sus evidencias y limitaciones."""
    entries = [
        ('pass', 'source_recovery.json'),
        ('pass', 'native_final/native.json'),
        ('pass', 'headers/; native_final/native.json'),
        ('completed_limited', 'native_final/; headers/urename.h'),
        ('completed_limited', 'headers/; native_final/controls.json'),
        ('pass', 'native_final/native.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('pass', 'unicode_population.json'),
        ('pass', 'unicode_population.json'),
        ('completed_limited', 'unicode_string.log'),
        ('completed_limited', 'native_final/controls.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('completed_limited', 'native_final/historical_python.json'),
        ('completed_limited', 'native_final/controls.json'),
        ('pass', 'native_final/controls.json; tdd_verification.json'),
        ('pass', 'docs/engineering/wp06_04_icu.md'),
        ('pass', 'tdd_verification.json'),
        ('pass', 'unicode_population.json'),
        ('completed_limited', 'regression_final.log; style_audit.json'),
        ('verified_during_publication', 'manifest.json'),
    ]
    return [{'id': f'WP06-04-A{i:02d}', 'status': status,
             'evidence': path} for i, (status, path) in enumerate(entries, 1)]


def main():
    """Consolida evidencia comprobada y genera una publicación nueva."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root, parent = args.root.resolve(), args.parent.resolve()
    e = root / EVIDENCE
    require(file_digest(parent) == PARENT_SHA, 'Parent identity mismatch')
    verified = verify_manifest(parent)
    forms = validate_controls(root)
    cycles = verify_tdd(root)
    write_json(e / 'tdd_verification.json', cycles)
    write_json(e / 'source_recovery.json', historical_sources(root, parent))
    names = ['src/normalization/unicode.py',
             'tools/research/qualify_icu.py',
             'tests/normalization/test_utf16.py',
             'tools/maintenance/finalize_wp06_04.py']
    audit = {name: inspect_source((root / name).read_text())
             for name in names}
    write_json(e / 'style_audit.json', audit)
    require(not any(audit.values()), f'E10 findings: {audit}')
    preserve_modified_source(root, parent)
    updated = update_metadata(root, parent)
    preserve_and_replace(root, 'manifest.json',
                         (root / 'manifest.json').read_bytes(), HISTORY)
    rows = verify_parent(root, parent)
    require(len(rows) == verified['members'], 'Parent coverage mismatch')
    write_json(e / 'parent_disposition.json', rows)
    write_json(e / 'acceptance_matrix.json', acceptance_rows())
    write_json(e / 'summary.json', {
        'revision': REVISION, 'status': 'completed_limited',
        'tests': 264, 'subtests': 6, 'new_tests': 13,
        'new_tdd_cycles': 1, 'tdd_contracts': len(cycles),
        'parent_files': len(rows),
        'retained': sum(r['status'] == 'retained' for r in rows),
        'historical': sum(r['status'] == 'historical' for r in rows),
        'catalog_entries': 97, 'updated_cards': updated,
        'forms': forms, 'blocks': 11340, 'native_headers': 203,
        'new_src_modules': 0, 'modified_src_modules': 1,
        'next_milestone': 'WP06-05'})
    print(json.dumps(publish_tree(root, args.output.resolve(), REVISION),
                     indent=2))


if __name__ == '__main__':
    main()
