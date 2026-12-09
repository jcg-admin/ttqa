"""Consolida evidencia, revisiones y publicación acumulativa WP05-05."""

import json
import platform
import re
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import preserve_and_replace, publish_tree
from tools.maintenance.finalize_wp05_03 import (
    reference, snapshot, verify_snapshot,
)

REVISION = '0.3.3-wp05-05'
HISTORY = 'history/revisions/0.3.3-wp05-04'
EVIDENCE = 'evidence/engineering/wp05_05'
PARENT_SHA = ('cd614b7b8ae89544ae51e1d40890a007c'
              '7cff4b82ade69fd6a230fd4540b9f3a')
CYCLES = {
    'wp05_context': (
        ['src/context/recovery.py', 'src/terminology/retrieval.py',
         'src/validation/structures.py',
         'tests/context/test_context_contracts.py'],
        'Missing initial context and terminology contracts'),
    'wp05_context_identity': (
        ['src/context/recovery.py', 'src/terminology/retrieval.py',
         'tests/context/test_context_recovery.py'],
        'Missing checkpoint recovery and strict input validation'),
    'wp05_context_consumer': (
        ['src/context/recovery.py', 'scripts/recover_context.py',
         'tests/context/test_context_recovery.py'],
        'Missing pinned context identity and recovery entry point'),
    'wp05_structure_consumer': (
        ['tools/verify_structures.py', 'src/validation/structures.py',
         'tests/context/test_structure_context_consumer.py'],
        'Modified packet and duplicate cells accepted'),
    'wp05_structure_source': (
        ['tools/verify_structures.py',
         'tests/context/test_structure_context_consumer.py'],
        'Missing explicit source identity at the structural consumer'),
}


def require(condition, message):
    """Interrumpe la publicación ante un contrato insatisfecho."""
    if not condition:
        raise ValueError(message)


def replace(root, name, value):
    """Preserva los bytes anteriores y actualiza una autoridad activa."""
    if not isinstance(value, str):
        value = json.dumps(value, indent=2, ensure_ascii=False) + '\n'
    preserve_and_replace(root, name, value.encode(), HISTORY)


def run_cycles(root, evidence):
    """Persiste revisiones finales antes de ejecutar la regresión común."""
    tdd = root / 'evidence/engineering/tdd'
    for name, (paths, _) in CYCLES.items():
        snapshot(root, tdd / name / 'refactor', paths)
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'pytest', '-q', '-p',
         'no:cacheprovider', 'tests'], cwd=root, capture_output=True,
        text=True, timeout=180)
    log = result.stdout + result.stderr
    (evidence / 'regression_final.log').write_text(log)
    result.check_returncode()
    match = re.search(r'(\d+) passed', log)
    subtests = re.search(r'(\d+) subtests passed', log)
    require(match is not None, 'Missing test count')
    for name, (_, reason) in CYCLES.items():
        folder = tdd / name
        (folder / 'refactor.log').write_text(log)
        (folder / 'refactor.exit').write_text('0\n')
        stages = []
        for stage in ('red', 'green', 'refactor'):
            inputs = verify_snapshot(folder / stage)
            source = next(row for row in inputs
                          if not Path(row['path']).name.startswith('test_'))
            test = next(row for row in inputs
                        if Path(row['path']).name.startswith('test_'))
            stages.append({
                'stage': stage, 'source': source, 'test': test,
                'inputs': inputs,
                'exit_code': int((folder / f'{stage}.exit').read_text()),
                'log': reference(folder / f'{stage}.log', folder)})
        cycle = {'requirement_id': name, 'red_reason': reason,
                 'environment': 'Python ' + platform.python_version(),
                 'review': 'Recovered RED/GREEN; final shared regression.',
                 'stages': stages}
        require(not validate_cycle(folder, cycle),
                f'Invalid TDD cycle: {name}')
        write_json(folder / 'cycle.json', cycle)
    return int(match.group(1)), int(subtests.group(1)) if subtests else 0


def update_metadata(root, tests, subtests):
    """Actualiza el punto de recuperación sin alterar estados metodológicos."""
    cp = read_json(root / 'checkpoint.json')
    state = cp['implementation']
    state.update({'checkpoint_label': REVISION, 'next_milestone': 'WP05-06',
                  'wp05_05_tests': tests, 'wp05_05_subtests': subtests,
                  'wp05_05_evidence': EVIDENCE, 'code_promoted': 12,
                  'context_status': 'qualified_limited'})
    state['completed_milestones'].append('WP05-05')
    replace(root, 'checkpoint.json', cp)
    replace(root, 'README.md', '# TTQA — ' + REVISION + '\n\n'
            'WP05-05 completado con alcance limitado. Siguiente WP05-06.\n\n'
            'Consultar `docs/engineering/wp05_05_context.md`, '
            '`checkpoint.json` y `evidence/engineering/wp05_05/`.\n\n'
            'PC03 permanece abierto; memoria aceptada vacía.\n')
    catalog = read_json(root / 'docs/utilities/catalog.json')
    for row in catalog['entries']:
        if row['id'] not in ('python/rapidfuzz', 'python/scikit-learn'):
            continue
        row['wp05_05'] = {'status': 'qualified_limited',
                          'evidence': EVIDENCE + '/replay_final'}
        name = row['path']
        replace(root, name, (root / name).read_text() + '\n\n## WP05-05\n\n'
                'Paridad léxica histórica; no equivalencia semántica. '
                'Consultar `evidence/engineering/wp05_05/replay_final/`.\n')
    replace(root, 'docs/utilities/catalog.json', catalog)
    name = 'docs/utilities/CHANGELOG.md'
    replace(root, name, (root / name).read_text() + '\n\n## WP05-05\n\n'
            'Dos fichas actualizadas; recuperación léxica reproducida.\n')
    name = '.agents/workspace/README.md'
    replace(root, name, (root / name).read_text() + '\n'
            '| `context-generalization` | WP05-05 publicado; '
            'WP05-06 siguiente. |\n')
    work = root / '.agents/workspace/context-generalization'
    work.mkdir()
    (work / 'README.md').write_text('# Generalización de contexto\n\n'
                                 'Consultar assignment.md y recovery.json.\n')
    (work / 'assignment.md').write_text('# WP05-05\n\n'
        'Recuperar PT05, PT03 y A19; verificar identidad, variantes y '
        'controles estructurales sin aceptar traducciones.\n')
    write_json(work / 'recovery.json', {
        'task_id': work.name, 'status': 'completed_limited',
        'next_milestone': 'WP05-06', 'checkpoint': 'checkpoint.json'})
    names = ['checkpoint.json', 'docs/engineering/wp05_05_context.md',
             EVIDENCE + '/replay_final/summary.json']
    write_json(work / 'manifest.json', [reference(root / n, root)
                                        for n in names])


def disposition(root, parent):
    """Concilia todos los archivos del expediente padre."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            sha = digest(data)
            current = root / name
            if name != 'manifest.json' and current.is_file() and (
                file_digest(current) == sha
            ):
                target, state = current, 'retained'
            else:
                target, state = root / HISTORY / name, 'historical'
                if name == 'manifest.json':
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as stream:
                        stream.write(data)
            require(target.is_file() and file_digest(target) == sha,
                    f'Parent member not preserved: {name}')
            rows.append({'path': name, 'bytes': len(data), 'sha256': sha,
                         'target': target.relative_to(root).as_posix(),
                         'disposition': state})
    return rows


def source_recovery(root):
    """Relaciona fuentes históricas y originales recuperados."""
    pilot = root / 'recovered/ttqa_140_evidence'
    cp = read_json(pilot / 'workspace/pt16_checkpoint.json')
    files = [*cp['inputs'], 'workspace/pt16_checkpoint.json',
             'experiments/resume_pilot.py', 'evidence/context_packages.json',
             'evidence/context_impact.json']
    with zipfile.ZipFile(root / 'sources/ttqa_140_evidence.zip') as archive:
        rows = []
        for name in files:
            path = pilot / name
            require(path.read_bytes() == archive.read(name),
                    f'Historical source differs: {name}')
            rows.append(reference(path, root))
    for name in ('evidence/context_retrieval.json',
                 'evidence/terminology_retrieval.json',
                 'production/glossary_candidates.json',
                 'inventory/blocks.json', 'evidence/structural_source_checks.json',
                 'history/revisions/0.3.3-wp05-04/tools/verify_structures.py'):
        rows.append(reference(root / name, root))
    return rows


def finalize(root, parent, output):
    """Publica el expediente y comprueba la preservación del padre."""
    require(file_digest(parent) == PARENT_SHA, 'Parent archive mismatch')
    require(verify_manifest(parent)['verified'] == 1240,
            'Parent manifest mismatch')
    evidence = root / EVIDENCE
    summary = read_json(evidence / 'replay_final/summary.json')
    require(summary['baseline_full_parity'], 'Missing A19 parity')
    tests, subtests = run_cycles(root, evidence)
    summary.update({'status': 'completed_limited', 'tests': tests,
                    'subtests': subtests, 'new_tests': tests - 136,
                    'tdd_cycles': len(CYCLES), 'next_milestone': 'WP05-06',
                    'synthetic_pdf_isolation': 'passed_in_regression'})
    write_json(evidence / 'source_recovery.json', source_recovery(root))
    update_metadata(root, tests, subtests)
    rows = disposition(root, parent)
    write_json(evidence / 'parent_disposition.json', rows)
    summary['parent_disposition'] = dict(Counter(
        row['disposition'] for row in rows))
    old_paths = {row['path'] for row in rows}
    candidates = [p for p in root.rglob('*.py')
                  if p.relative_to(root).parts[0] in
                  ('src', 'tests', 'tools', 'scripts')
                  and p.relative_to(root).as_posix() not in old_paths]
    candidates += [root / row['path'] for row in rows
                   if row['disposition'] == 'historical'
                   and row['path'].endswith('.py')]
    findings = {p.relative_to(root).as_posix(): inspect_source(p.read_text())
                for p in sorted(candidates)}
    write_json(evidence / 'style_audit.json', findings)
    summary['style_findings'] = sum(map(len, findings.values()))
    write_json(evidence / 'summary.json', summary)
    result = publish_tree(root, output, REVISION)
    with zipfile.ZipFile(output) as archive:
        for row in rows:
            require(digest(archive.read(row['target'])) == row['sha256'],
                    f'Published parent mismatch: {row["path"]}')
    result['parent_files_verified'] = len(rows)
    result['parent_disposition'] = summary['parent_disposition']
    result['tests'] = tests
    result['subtests'] = subtests
    return result


if __name__ == '__main__':
    print(json.dumps(finalize(Path.cwd(), Path(sys.argv[1]),
                              Path(sys.argv[2])), indent=2))
