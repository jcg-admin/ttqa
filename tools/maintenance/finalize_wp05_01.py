"""Consolida el primer hito WP05 a partir de sus resultados ejecutados."""

import argparse
import json
import platform
import zipfile
from collections import Counter
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import publish_tree

REVISION = '0.3.3-wp05-01'
PARENT_SHA = ('8581bd1bf2d2fed2e927e70a60c925b081'
              'bf3157d4975ef5778e0a0a1886dc80')
HISTORY = 'history/revisions/0.3.3-wp04'
EVIDENCE = 'evidence/engineering/wp05_01'
TDD = 'evidence/engineering/tdd/wp05_persistence'


def reference(path: Path, base: Path) -> dict:
    """Relaciona un artefacto con su ubicación y huella."""
    return {'path': path.relative_to(base).as_posix(),
            'bytes': path.stat().st_size, 'sha256': file_digest(path)}


def record_cycle(root: Path) -> dict:
    """Verifica las huellas previas y registra el ciclo ejecutado."""
    folder = root / TDD
    stages = []
    for stage, snapshot in [('red', 'red'), ('green', 'green'),
                            ('refactor', 'refactor_final')]:
        stage_dir = folder / snapshot
        refs = []
        for line in (stage_dir / 'inputs.sha256').read_text().splitlines():
            sha, name = line.split('  ', 1)
            ref = reference(stage_dir / name, folder)
            if ref['sha256'] != sha:
                raise ValueError(f'Snapshot mismatch: {name}')
            refs.append(ref)
        log = folder / f'{snapshot}.log'
        code = int((folder / f'{snapshot}.exit').read_text())
        source = next(x for x in refs
                      if x['path'].endswith('manifest.py.txt'))
        test = next(x for x in refs
                    if x['path'].endswith('test_persistence.py.txt'))
        stages.append({'stage': stage, 'exit_code': code, 'source': source,
                       'test': test, 'log': reference(log, folder),
                       'inputs': refs,
                       'command': ['python', '-B', '-m', 'pytest', '-q',
                                   '-p', 'no:cacheprovider'] + (
                           ['tests/inspection', 'tests/qualification',
                            'tests/persistence'] if stage == 'refactor' else
                           ['tests/persistence/test_persistence.py'])})
    cycle = {
        'requirement_id': 'WP05-01-PERSISTENCE',
        'red_reason': '13 assertion failures from missing stub behavior',
        'environment': (f'Python {platform.python_version()} '
                        f'{platform.platform()}'),
        'review': '13 RED failures; 13 GREEN passes; 62 regression passes. '
                  'No collection failure in RED.',
        'stages': stages,
        'limitations': [
            'Snapshots and hashes precede each executed stage locally; '
            'there is no independent time attestation.',
            'The unchanged root package marker is included in final snapshot.',
            'Finalizer is orchestration, not a separately qualified library.',
        ],
    }
    errors = validate_cycle(folder, cycle)
    if errors:
        raise ValueError(f'TDD evidence mismatch: {errors}')
    write_json(folder / 'cycle.json', cycle)
    return cycle


def preserve_parent(root: Path, parent: Path) -> list[dict]:
    """Conserva los bytes de cada miembro sustituido y registra su destino."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            content = archive.read(name)
            current = root / name
            sha = digest(content)
            if (name != 'manifest.json' and current.is_file()
                    and file_digest(current) == sha):
                target = current
                status = 'retained'
            else:
                target = root / HISTORY / name
                target.parent.mkdir(parents=True, exist_ok=True)
                if not target.exists():
                    with target.open('xb') as stream:
                        stream.write(content)
                status = 'historical'
            if file_digest(target) != sha:
                raise ValueError(f'Parent preservation mismatch: {name}')
            rows.append({'path': name,
                         'target': target.relative_to(root).as_posix(),
                         'sha256': sha, 'bytes': len(content),
                         'disposition': status})
    return rows


def finalize(root: Path, parent: Path, output: Path) -> dict:
    """Publica un hito preparado, sin alterar el estado metodológico."""
    if file_digest(parent) != PARENT_SHA:
        raise ValueError('WP04 archive identity mismatch')
    if verify_manifest(parent)['verified'] != 830:
        raise ValueError('WP04 manifest count mismatch')
    evidence = root / EVIDENCE
    cycle = record_cycle(root)
    checkpoint = read_json(root / 'checkpoint.json')
    checkpoint['implementation'].update({
        'checkpoint_label': REVISION, 'next_package': 'WP05',
        'next_milestone': 'WP05-02', 'completed_milestones': ['WP05-01'],
        'wp05_status': 'in_progress',
        'code_promoted': 3, 'promotion_status': 'provisional',
        'wp05_01_evidence': EVIDENCE, 'wp05_01_tests': 62,
        'wp05_01_tdd': TDD + '/cycle.json',
    })
    write_json(root / 'checkpoint.json', checkpoint, overwrite=True)
    releases = read_json(root / 'history/releases.json')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp05_01', 'package': 'WP04'})
    write_json(root / 'history/releases.json', releases, overwrite=True)
    paths = sorted((root / 'src').rglob('*.py'))
    paths += sorted((root / 'tests/persistence').glob('*.py'))
    audit = {p.relative_to(root).as_posix(): inspect_source(p.read_text())
             for p in paths}
    if any(audit.values()):
        raise ValueError('New persistence code style checks failed')
    write_json(evidence / 'style_audit.json', audit)
    rows = preserve_parent(root, parent)
    write_json(evidence / 'parent_disposition.json', rows)
    counts = dict(Counter(row['disposition'] for row in rows))
    write_json(evidence / 'summary.json', {
        'status': 'completed_limited', 'parent_files': len(rows),
        'parent_disposition': counts, 'new_modules': 3,
        'adapted_consumers': 4, 'characterization_tests': 3,
        'red_tests_failed': 13, 'green_tests_passed': 13,
        'regression_passed': 62, 'optimized_tests_passed': 13,
        'tdd_status': 'mechanically_verified',
        'tdd_requirement': cycle['requirement_id'],
        'promotion': 'provisional_until_WP11',
        'next_milestone': 'WP05-02',
    })
    result = publish_tree(root, output, REVISION)
    with zipfile.ZipFile(output) as archive:
        for row in rows:
            if digest(archive.read(row['target'])) != row['sha256']:
                raise ValueError(f'Published parent mismatch: {row["path"]}')
    result.update({'parent_files_verified': len(rows),
                   'parent_disposition': counts})
    return result


def main() -> None:
    """Ejecuta el cierre sobre un árbol preparado y un padre identificado."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(finalize(Path.cwd(), args.parent, args.output), indent=2))


if __name__ == '__main__':
    main()
