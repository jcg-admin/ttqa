"""Consolida el hito ortográfico y publica su expediente acumulativo."""

import argparse
import json
import platform
import shutil
import subprocess
import zipfile
from collections import Counter
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree

PARENT_SHA = ('dcbe79a460f87e81001155d107fe47bd9e'
              '4e58178d1fba599cd4c78369de137b')
REVISION = '0.3.3-wp05-03'
HISTORY = 'history/revisions/0.3.3-wp05-02'
EVIDENCE = 'evidence/engineering/wp05_03'
TDD = 'evidence/engineering/tdd'


def reference(path: Path, root: Path) -> dict:
    """Identifica un archivo de evidencia dentro del expediente."""
    return {'path': path.relative_to(root).as_posix(),
            'bytes': path.stat().st_size, 'sha256': file_digest(path)}


def snapshot(root: Path, folder: Path, paths: list[str]) -> None:
    """Preserva fuentes y sus huellas antes de una etapa de pruebas."""
    folder.mkdir(parents=True, exist_ok=False)
    rows = []
    for name in paths:
        target = folder / (Path(name).name + '.txt')
        shutil.copyfile(root / name, target)
        rows.append(f'{file_digest(target)}  {target.name}')
    (folder / 'inputs.sha256').write_text('\n'.join(rows) + '\n')


def verify_snapshot(folder: Path) -> list[dict]:
    """Comprueba las huellas registradas antes de la ejecución."""
    rows = []
    for line in (folder / 'inputs.sha256').read_text().splitlines():
        sha, name = line.split('  ', 1)
        path = folder / name
        # El RED recuperado registró nombres sin el sufijo de preservación.
        if not path.is_file():
            path = folder / (name + '.txt')
        if file_digest(path) != sha:
            raise ValueError(f'TDD snapshot mismatch: {path}')
        rows.append(reference(path, folder.parent))
    return rows


def record_cycle(root: Path, name: str, source: str, test: str,
                 paths: list[str], reason: str) -> dict:
    """Conserva la regresión posterior y comprueba las etapas TDD."""
    folder = root / TDD / name
    snapshot(root, folder / 'refactor', paths)
    command = ['python', '-B', '-m', 'pytest', '-q', '-p',
               'no:cacheprovider', 'tests/linguistics']
    result = subprocess.run(command, cwd=root, capture_output=True,
                            text=True, timeout=120)
    (folder / 'refactor.log').write_text(result.stdout + result.stderr)
    (folder / 'refactor.exit').write_text(str(result.returncode) + '\n')
    stages = []
    for stage in ('red', 'green', 'refactor'):
        inputs = verify_snapshot(folder / stage)
        stages.append({
            'stage': stage,
            'exit_code': int((folder / f'{stage}.exit').read_text()),
            'source': reference(folder / stage / (source + '.txt'), folder),
            'test': reference(folder / stage / (test + '.txt'), folder),
            'log': reference(folder / f'{stage}.log', folder),
            'inputs': inputs,
        })
    cycle = {'requirement_id': name, 'red_reason': reason,
             'environment': f'Python {platform.python_version()} '
                            f'{platform.platform()}',
             'review': 'Observed RED and GREEN; final regression replayed.',
             'stages': stages}
    errors = validate_cycle(folder, cycle)
    if errors:
        raise ValueError(f'Invalid TDD cycle: {errors}')
    write_json(folder / 'cycle.json', cycle)
    return cycle


def replace_json(root: Path, name: str, value) -> None:
    """Preserva una revisión JSON antes de actualizarla."""
    content = (json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    preserve_and_replace(root, name, content.encode(), HISTORY)


def native_inventory(root: Path) -> dict:
    """Registra la identidad y los símbolos de la biblioteca utilizada."""
    path = Path('/lib/x86_64-linux-gnu/libhunspell-1.7.so.0')
    commands = [['dpkg-query', '-W', 'libhunspell-1.7-0'],
                ['nm', '-D', '--defined-only', str(path)],
                ['readelf', '-d', str(path)]]
    logs = []
    for command in commands:
        process = subprocess.run(command, capture_output=True, text=True,
                                 timeout=30, check=True)
        logs.append({'command': command, 'exit_code': process.returncode,
                     'stdout': process.stdout, 'stderr': process.stderr})
    symbols = ['create', 'destroy', 'get_dic_encoding', 'spell', 'suggest',
               'analyze', 'stem', 'generate', 'free_list']
    found = {line.split()[-1] for line in logs[1]['stdout'].splitlines()
             if line.split()}
    if not all('Hunspell_' + name in found for name in symbols):
        raise ValueError('Missing native interface symbol')
    result = {'path': str(path), 'resolved_path': str(path.resolve()),
              'sha256': file_digest(path), 'symbols': symbols,
              'header_verified': False, 'commands': logs,
              'abi_scope': 'operational ctypes signatures, Linux x86-64'}
    write_json(root / EVIDENCE / 'native_inventory.json', result)
    return result


def update_metadata(root: Path, summary: dict) -> None:
    """Actualiza continuidad y fichas sin modificar resultados del BABOK."""
    checkpoint = read_json(root / 'checkpoint.json')
    implementation = checkpoint['implementation']
    implementation.update({'checkpoint_label': REVISION,
                           'next_milestone': 'WP05-04',
                           'code_promoted': 7,
                           'wp05_03_tests': summary['tests'],
                           'wp05_03_evidence': EVIDENCE,
                           'linguistic_status': 'qualified_limited'})
    implementation['completed_milestones'].append('WP05-03')
    replace_json(root, 'checkpoint.json', checkpoint)
    catalog = read_json(root / 'docs/utilities/catalog.json')
    catalog['wp05_03_revision'] = REVISION
    for entry in catalog['entries']:
        if entry['id'] in ('native/libhunspell',
                           'linguistic-resources/hunspell-es-mx'):
            entry['wp05_03'] = {'status': 'qualified_limited',
                                'evidence': EVIDENCE,
                                'generation': 'not_qualified'}
            path = entry['path']
            previous = (root / path).read_text()
            note = ('\n## WP05-03 — Integración reutilizable\n\n'
                    'Reconocimiento, sugerencias, análisis y raíces '
                    'reproducidos. Generación: 0 de 9 casos con formas. '
                    'Consultar `docs/engineering/wp05_03_linguistics.md` '
                    'y `evidence/engineering/wp05_03/`.\n')
            preserve_and_replace(root, path, (previous + note).encode(),
                                 HISTORY)
    replace_json(root, 'docs/utilities/catalog.json', catalog)
    workspace = root / '.agents/workspace/linguistic-generalization'
    workspace.mkdir(parents=True, exist_ok=False)
    (workspace / 'README.md').write_text(
        '# Generalización lingüística\n\nWP05-03, alcance limitado.\n')
    (workspace / 'assignment.md').write_text(
        '# Asignación\n\nRecuperar y generalizar Hunspell, tokenización y '
        'auditoría. Preservar alertas y estados metodológicos.\n')
    write_json(workspace / 'recovery.json', {
        'task_id': 'linguistic-generalization',
        'status': 'completed_limited', 'next_milestone': 'WP05-04',
        'checkpoint': 'checkpoint.json'})
    paths = ['src/linguistics/hunspell.py',
             'src/linguistics/tokenization.py',
             'src/linguistics/orthography.py',
             'production/orthography_policy.json',
             f'{EVIDENCE}/replay_final/summary.json',
             'docs/engineering/wp05_03_linguistics.md']
    write_json(workspace / 'manifest.json', {
        'task_id': 'linguistic-generalization',
        'input_sha256': PARENT_SHA,
        'references': [reference(root / path, root) for path in paths]})
    readme = ('# TTQA — 0.3.3-wp05-03\n\nPunto de recuperación para 0.3.4. '
              'WP05-03 completado con alcance limitado. Siguiente WP05-04.\n'
              '\nConsultar `docs/engineering/wp05_03_linguistics.md`, '
              '`evidence/engineering/wp05_03/` y `checkpoint.json`.\n'
              '\nPC03 permanece abierto y la memoria aceptada vacía.\n')
    preserve_and_replace(root, 'README.md', readme.encode(), HISTORY)


def parent_disposition(root: Path, parent: Path) -> list[dict]:
    """Comprueba recuperación de todos los miembros del padre."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            sha = digest(data)
            current = root / name
            if (name != 'manifest.json' and current.is_file()
                    and file_digest(current) == sha):
                target, state = current, 'retained'
            else:
                target, state = root / HISTORY / name, 'historical'
                if name == 'manifest.json':
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as stream:
                        stream.write(data)
            if not target.is_file() or file_digest(target) != sha:
                raise ValueError(f'Parent member not preserved: {name}')
            rows.append({'path': name, 'bytes': len(data), 'sha256': sha,
                         'target': target.relative_to(root).as_posix(),
                         'disposition': state})
    return rows


def finalize(root: Path, parent: Path, output: Path) -> dict:
    """Consolida evidencia y publica el expediente verificado."""
    if file_digest(parent) != PARENT_SHA:
        raise ValueError('WP05-02 archive identity mismatch')
    if verify_manifest(parent)['verified'] != 978:
        raise ValueError('WP05-02 manifest count mismatch')
    report = read_json(root / EVIDENCE / 'replay_final/summary.json')
    if not report['audit_equal'] or not report['qualification_equal']:
        raise ValueError('Linguistic parity failed')
    source = ['src/linguistics/' + name for name in
              ('__init__.py', 'hunspell.py', 'orthography.py',
               'tokenization.py')]
    first_test = 'tests/linguistics/test_linguistic_contracts.py'
    second_test = 'tests/linguistics/test_audit_files.py'
    record_cycle(root, 'wp05_hunspell', 'hunspell.py',
                 Path(first_test).name, source + [first_test],
                 'Ten expected failures, two existing behaviors passed.')
    record_cycle(root, 'wp05_audit_policy', 'orthography.py',
                 Path(second_test).name,
                 ['src/linguistics/orthography.py', second_test],
                 'Two missing behaviors; two existing contracts passed.')
    native_inventory(root)
    paths = source + [first_test, second_test,
                      'tests/linguistics/test_audit_replay.py',
                      'tools/qualification/replay_wp05_03.py',
                      str(Path(__file__).relative_to(root))]
    findings = {name: inspect_source((root / name).read_text())
                for name in paths}
    write_json(root / EVIDENCE / 'style_audit.json', findings)
    if any(findings.values()):
        raise ValueError('New linguistic code style checks failed')
    summary = {**report, 'status': 'completed_limited', 'tests': 98,
               'historical_tests': 10, 'new_tests': 17,
               'tdd_cycles': 2, 'generation_nonempty_cases': 0,
               'generation_cases': 9, 'parent_files': 979,
               'next_milestone': 'WP05-04',
               'promotion': 'provisional_until_WP11'}
    update_metadata(root, summary)
    rows = parent_disposition(root, parent)
    write_json(root / EVIDENCE / 'parent_disposition.json', rows)
    summary['parent_disposition'] = dict(Counter(
        row['disposition'] for row in rows))
    write_json(root / EVIDENCE / 'summary.json', summary)
    result = publish_tree(root, output, REVISION)
    with zipfile.ZipFile(output) as archive:
        for row in rows:
            if digest(archive.read(row['target'])) != row['sha256']:
                raise ValueError(f'Published parent mismatch: {row["path"]}')
    result['parent_files_verified'] = len(rows)
    result['parent_disposition'] = summary['parent_disposition']
    return result


def main() -> None:
    """Publica un árbol preparado y verificado previamente."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(finalize(Path.cwd(), args.parent, args.output),
                     indent=2))


if __name__ == '__main__':
    main()
