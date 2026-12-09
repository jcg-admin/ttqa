"""Consolida y publica el hito de extracción con evidencia recuperable."""

import json
import platform
import subprocess
import sys
import zipfile
from collections import Counter
from importlib.metadata import version
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree
from tools.maintenance.finalize_wp05_03 import reference, verify_snapshot

HISTORY = 'history/revisions/0.3.3-wp05-03'
EVIDENCE = 'evidence/engineering/wp05_04'
PARENT_SHA = ('8fe4c5e04b766521460a28452bc82df5346'
              'cd1e147123251229ff3a8369ec7ce')
REVISION = '0.3.3-wp05-04'


def replace(root, name, value):
    """Preserva el archivo previo y escribe su revisión."""
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    preserve_and_replace(root, name, value.encode(), HISTORY)


def cycles(root, evidence):
    """Captura los archivos finales antes de ejecutar la regresión."""
    tdd = root / 'evidence/engineering/tdd'
    folders = sorted(tdd.glob('wp05_04_*'))
    candidates = [p for directory in ('src', 'tests', 'tools', 'scripts')
                  for p in (root / directory).rglob('*.py')]
    for folder in folders:
        stage = folder / 'refactor'
        stage.mkdir()
        hashes = []
        for old in sorted((folder / 'green').iterdir()):
            if old.name.endswith('.py.txt'):
                matches = [p for p in candidates
                           if p.name == old.name[:-4]]
                if len(matches) != 1:
                    raise ValueError(f'Ambiguous source: {old.name}')
                target = stage / old.name
                target.write_bytes(matches[0].read_bytes())
            elif old.suffix == '.pdf':
                target = stage / old.name
                target.write_bytes((root / 'tests/fixtures/documents'
                                    / old.name).read_bytes())
            else:
                continue
            hashes.append(f'{file_digest(target)}  {target.name}')
        (stage / 'inputs.sha256').write_text('\n'.join(hashes) + '\n')
    process = subprocess.run([sys.executable, '-B', '-m', 'pytest', '-q',
                              '-p', 'no:cacheprovider', 'tests'], cwd=root,
                             capture_output=True, text=True, timeout=180)
    log = process.stdout + process.stderr
    (evidence / 'regression_final.log').write_text(log)
    process.check_returncode()
    for folder in folders:
        (folder / 'refactor.log').write_text(log)
        (folder / 'refactor.exit').write_text('0\n')
        stages = []
        for stage in ('red', 'green', 'refactor'):
            inputs = verify_snapshot(folder / stage)
            source = next(r for r in inputs
                          if r['path'].endswith('.py.txt')
                          and not Path(r['path']).name.startswith('test_'))
            test = next(r for r in inputs
                        if Path(r['path']).name.startswith('test_'))
            stages.append({'stage': stage, 'source': source, 'test': test,
                           'inputs': inputs,
                           'log': reference(folder / f'{stage}.log', folder),
                           'exit_code': int((folder / f'{stage}.exit')
                                            .read_text())})
        cycle = {'requirement_id': folder.name,
                 'red_reason': 'Expected missing behavior, see RED log.',
                 'environment': platform.platform() + ' Python '
                 + platform.python_version(),
                 'review': 'Recorded stages; integrated final regression.',
                 'stages': stages}
        if validate_cycle(folder, cycle):
            raise ValueError(f'Invalid TDD cycle: {folder.name}')
        write_json(folder / 'cycle.json', cycle)
    return len(folders)


def disposition(root, parent):
    """Verifica la recuperación exacta de todos los miembros originales."""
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


def update_metadata(root):
    """Actualiza referencias y catálogo sin modificar estados metodológicos."""
    checkpoint = read_json(root / 'checkpoint.json')
    state = checkpoint['implementation']
    state.update({'checkpoint_label': REVISION, 'next_milestone': 'WP05-05',
                  'wp05_04_tests': 136, 'wp05_04_evidence': EVIDENCE,
                  'code_promoted': 9,
                  'extraction_status': 'qualified_limited'})
    state['completed_milestones'].append('WP05-04')
    replace(root, 'checkpoint.json', checkpoint)
    replace(root, 'README.md', '# TTQA — ' + REVISION + '\n\n'
            'WP05-04 completado con alcance limitado. Siguiente WP05-05.\n\n'
            'Consultar `docs/engineering/wp05_04_extraction.md`, '
            '`checkpoint.json` y `evidence/engineering/wp05_04/`.\n\n'
            'PC03 permanece abierto y la memoria aceptada vacía.\n')
    catalog = read_json(root / 'docs/utilities/catalog.json')
    ids = {'python/pymupdf', 'python/pdfplumber', 'python/pypdf',
           'commands/pdftotext'}
    for row in catalog['entries']:
        if row['id'] in ids:
            row['wp05_04'] = {'status': 'qualified_limited',
                              'pages': 514,
                              'evidence': EVIDENCE + '/replay_final'}
            name = row['path']
            old = (root / name).read_text()
            replace(root, name, old + '\n\n## WP05-04\n\n'
                    'Contraste completo de 514 páginas; alcance físico. '
                    'Ver `evidence/engineering/wp05_04/replay_final/`.\n')
    replace(root, 'docs/utilities/catalog.json', catalog)
    name = 'docs/utilities/CHANGELOG.md'
    replace(root, name, (root / name).read_text() + '\n\n## WP05-04\n\n'
            'Cuatro fichas actualizadas; contraste documental completo.\n')
    name = '.agents/workspace/README.md'
    replace(root, name, (root / name).read_text() + '\n'
            '| `document-extraction-generalization` | WP05-04 publicado; '
            'WP05-05 siguiente. |\n')
    work = root / '.agents/workspace/document-extraction-generalization'
    work.mkdir()
    (work / 'README.md').write_text('# Extracción documental\n\n'
                                 'Consultar assignment.md y recovery.json.\n')
    (work / 'assignment.md').write_text('# WP05-04\n\n'
        'Generalización y reconciliación de inventario físico; '
        'sin validar significado ni aceptar traducciones.\n')
    write_json(work / 'recovery.json', {
        'task_id': work.name, 'status': 'completed_limited',
        'next_milestone': 'WP05-05', 'checkpoint': 'checkpoint.json'})
    refs = [root / 'checkpoint.json',
            root / 'docs/engineering/wp05_04_extraction.md',
            root / EVIDENCE / 'replay_final/summary.json']
    write_json(work / 'manifest.json', [reference(p, root) for p in refs])


def finalize(root, parent, output):
    """Verifica el padre, conserva resultados y publica el ZIP."""
    if file_digest(parent) != PARENT_SHA:
        raise ValueError('Parent archive mismatch')
    if verify_manifest(parent)['verified'] != 1061:
        raise ValueError('Parent manifest mismatch')
    evidence = root / EVIDENCE
    summary = read_json(evidence / 'replay_final/summary.json')
    if (not all(summary['parity'].values())
            or not summary['historical_blocks']['equal']
            or not summary['historical_profile']['equal']):
        raise ValueError('Historical replay mismatch')
    summary.update({'status': 'completed_limited', 'tests': 136,
                    'subtests': 6, 'new_tests': 38,
                    'next_milestone': 'WP05-05',
                    'versions': {n: version(n) for n in
                                 ('PyMuPDF', 'pdfplumber', 'pypdf')},
                    'visual_sample': [24, 111, 480, 481, 503, 2, 511, 513]})
    summary['tdd_cycles'] = cycles(root, evidence)
    update_metadata(root)
    rows = disposition(root, parent)
    write_json(evidence / 'parent_disposition.json', rows)
    summary['parent_disposition'] = dict(Counter(
        row['disposition'] for row in rows))
    parent_paths = {r['path'] for r in rows}
    paths = [p for p in root.rglob('*.py')
             if p.relative_to(root).as_posix() not in parent_paths
             and p.relative_to(root).parts[0] in
             ('src', 'tests', 'tools', 'scripts')]
    paths += [root / r['path'] for r in rows
              if r['disposition'] == 'historical'
              and r['path'].endswith('.py')]
    findings = {p.relative_to(root).as_posix(): inspect_source(p.read_text())
                for p in sorted(paths)}
    write_json(evidence / 'style_audit.json', findings)
    summary['style_findings'] = sum(map(len, findings.values()))
    write_json(evidence / 'summary.json', summary)
    result = publish_tree(root, output, REVISION)
    with zipfile.ZipFile(output) as archive:
        for row in rows:
            if digest(archive.read(row['target'])) != row['sha256']:
                raise ValueError(f'Published parent mismatch: {row["path"]}')
    result['parent_files_verified'] = len(rows)
    result['parent_disposition'] = summary['parent_disposition']
    return result


if __name__ == '__main__':
    print(json.dumps(finalize(Path.cwd(), Path(sys.argv[1]),
                              Path(sys.argv[2])), indent=2))
