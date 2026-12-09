"""Consolida los contratos de evaluación y publica WP05-06."""

import argparse
import json
import platform
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import publish_tree
from tools.maintenance.finalize_wp05_03 import (
    reference, snapshot, verify_snapshot,
)
from tools.qualification.replay_wp05_06 import (
    ANCHORS, P24, P24_REGISTRY, P24_SCHEMA, run as replay,
)

PARENT_SHA = ('a7485c6428a636148952d970156a289bc'
              '4784800b70c1907aaf035b5f92b4eb8')
REVISION = '0.3.3-wp05-06'
HISTORY = Path('history/revisions/0.3.3-wp05-05')
EVIDENCE = Path('evidence/engineering/wp05_06')
TDD = Path('evidence/engineering/tdd')
CONTRACTS = 'tests/evaluation/test_evaluation_contracts.py'
EXCHANGE = 'src/evaluation/exchange.py'
INTAKE = 'src/evaluation/intake.py'
CYCLES = {
    'wp05_evaluation': ([EXCHANGE, INTAKE, CONTRACTS],
                        'Missing exchange and receipt contracts'),
    'wp05_evaluation_hardening': ([EXCHANGE, INTAKE, CONTRACTS],
                                  'Missing anchored schema and evidence'),
    'wp05_evaluation_receipt': ([EXCHANGE, INTAKE, CONTRACTS],
                                'Missing receipt persistence and mode checks'),
    'wp05_evaluation_cli': (['scripts/evaluation_exchange.py',
                             'tests/evaluation/test_evaluation_consumer.py'],
                            'Missing CLI output and error contracts'),
    'wp05_evaluation_legacy': ([EXCHANGE,
                                'tests/evaluation/test_legacy_exchange.py'],
                               'Missing legacy archive validation'),
    'wp05_evaluation_migration': (['tools/export_exchange.py',
                                   'tools/receive.py', 'tools/test_receive.py',
                                   'tests/evaluation/'
                                   'test_migrated_evaluation.py'],
                                  'Unanchored contracts accepted by legacy '
                                  'consumers'),
}


def require(condition, message):
    """Detiene la consolidación si no se satisface una condición."""
    if not condition:
        raise ValueError(message)


def run_regression(root, evidence):
    """Preserva la revisión final y ejecuta la regresión acumulada."""
    for name, (paths, _) in CYCLES.items():
        snapshot(root, root / TDD / name / 'refactor', paths)
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'pytest', '-q', '-p',
         'no:cacheprovider', 'tests'], cwd=root, capture_output=True,
        text=True, timeout=180)
    log = result.stdout + result.stderr
    (evidence / 'regression_final.log').write_text(log)
    (evidence / 'regression_final.exit').write_text(
        f'{result.returncode}\n')
    result.check_returncode()
    tests = re.search(r'(\d+) passed', log)
    subtests = re.search(r'(\d+) subtests passed', log)
    require(tests is not None, 'Missing regression count')
    for name, (paths, reason) in CYCLES.items():
        folder = root / TDD / name
        (folder / 'refactor.log').write_text(log)
        (folder / 'refactor.exit').write_text('0\n')
        stages = []
        for stage in ('red', 'green', 'refactor'):
            inputs = verify_snapshot(folder / stage)
            source = next(row for row in inputs if Path(row['path']).name
                          .removesuffix('.txt') == Path(paths[0]).name)
            test = next(row for row in inputs if Path(row['path']).name
                        .removesuffix('.txt') == Path(paths[-1]).name)
            stages.append({
                'stage': stage, 'source': source, 'test': test,
                'inputs': inputs,
                'exit_code': int((folder / f'{stage}.exit').read_text()),
                'log': reference(folder / f'{stage}.log', folder)})
        cycle = {'requirement_id': name, 'red_reason': reason,
                 'environment': 'Python ' + platform.python_version(),
                 'review': 'Recovered observed RED/GREEN; final refactor '
                           'and integrated regression executed.',
                 'stages': stages}
        require(not validate_cycle(folder, cycle),
                f'Invalid TDD contract: {name}')
        write_json(folder / 'cycle.json', cycle)
    return int(tests.group(1)), int(subtests.group(1)) if subtests else 0


def anchor_registry(root, parent):
    """Relaciona las anclas con bytes de la publicación padre verificada."""
    rows = []
    paths = {f'exchange/batch-001/contracts/{rev}/manifest.json': sha
             for rev, sha in ANCHORS.items()}
    paths[str(P24 / 'intake/registry.json')] = P24_REGISTRY
    paths[str(P24 / 'intake/result_schema.json')] = P24_SCHEMA
    with zipfile.ZipFile(parent) as archive:
        for name, sha in paths.items():
            require(digest(archive.read(name)) == sha
                    and file_digest(root / name) == sha,
                    f'Pinned identity mismatch: {name}')
            rows.append({'path': name, 'sha256': sha,
                         'origin': 'verified_parent_archive'})
    return {'parent_sha256': PARENT_SHA, 'anchors': rows}


def parent_disposition(root, parent):
    """Preserva exactamente cada revisión sustituida del expediente padre."""
    rows = []
    with zipfile.ZipFile(parent) as archive:
        for name in archive.namelist():
            raw = archive.read(name)
            sha = digest(raw)
            current = root / name
            if (name != 'manifest.json' and current.is_file()
                    and file_digest(current) == sha):
                target, state = current, 'retained'
            else:
                target = root / HISTORY / name
                target.parent.mkdir(parents=True, exist_ok=True)
                if not target.exists():
                    with target.open('xb') as stream:
                        stream.write(raw)
                state = 'historical'
            require(file_digest(target) == sha,
                    f'Parent file not preserved: {name}')
            rows.append({'path': name, 'bytes': len(raw), 'sha256': sha,
                         'target': target.relative_to(root).as_posix(),
                         'disposition': state})
    return rows


def update_metadata(root, parent, tests, subtests):
    """Registra la frontera técnica, sin cambiar las decisiones PC03."""
    cp = read_json(root / 'checkpoint.json')
    state = cp['implementation']
    state.update({'checkpoint_label': REVISION,
                  'next_milestone': 'WP05-07',
                  'wp05_06_tests': tests,
                  'wp05_06_subtests': subtests,
                  'wp05_06_evidence': str(EVIDENCE),
                  'evaluation_status': 'qualified_limited',
                  'code_promoted': 14})
    state['completed_milestones'].append('WP05-06')
    write_json(root / 'checkpoint.json', cp, overwrite=True)
    (root / 'README.md').write_text(
        '# TTQA — ' + REVISION + '\n\n'
        'WP05-06 publicado con alcance limitado. Siguiente WP05-07.\n\n'
        'Consultar `docs/engineering/wp05_06_evaluation.md`, '
        '`checkpoint.json` y `evidence/engineering/wp05_06/`.\n\n'
        'PC03 permanece abierto; memoria aceptada sin promoción.\n')
    releases = read_json(root / 'history/releases.json')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp05_06',
                     'package': 'WP05-05'})
    write_json(root / 'history/releases.json', releases, overwrite=True)
    catalog = read_json(root / 'docs/utilities/catalog.json')
    for row in catalog['entries']:
        if row['id'] == 'python/jsonschema':
            row['wp05_06'] = {'status': 'qualified_limited',
                              'evidence': str(EVIDENCE / 'replay_final')}
            fiche = root / row['path']
            fiche.write_text(fiche.read_text() + '\n\n## WP05-06\n\n'
                             '24 controles históricos reproducidos; '
                             'no adjudicación semántica.\n')
    write_json(root / 'docs/utilities/catalog.json', catalog, overwrite=True)
    changelog = root / 'docs/utilities/CHANGELOG.md'
    changelog.write_text(changelog.read_text() + '\n\n## WP05-06\n\n'
                         'Actualizada la ficha de JSON Schema.\n')
    agent = root / '.agents/workspace/README.md'
    agent.write_text(agent.read_text() + '\n| `evaluation-generalization` | '
                     'WP05-06 publicado; WP05-07 siguiente. |\n')
    work = root / '.agents/workspace/evaluation-generalization'
    work.mkdir()
    (work / 'README.md').write_text('# Intercambio contractual\n\n'
                                  'Consultar assignment.md y recovery.json.\n')
    (work / 'assignment.md').write_text(
        '# WP05-06\n\nRecuperar y validar expedientes y resultados sin '
        'aceptar traducciones ni adjudicar su significado.\n')
    write_json(work / 'recovery.json', {
        'task_id': work.name, 'status': 'completed_limited',
        'next_milestone': 'WP05-07', 'checkpoint': 'checkpoint.json'})
    names = ['checkpoint.json', 'docs/engineering/wp05_06_evaluation.md',
             str(EVIDENCE / 'replay_final/summary.json')]
    write_json(work / 'manifest.json', [reference(root / name, root)
                                        for name in names])


def style_audit(root):
    """Aplica los controles E10 a código nuevo y consumidores modificados."""
    paths = [*root.glob('src/evaluation/*.py'),
             *root.glob('tests/evaluation/*.py'),
             root / 'scripts/evaluation_exchange.py',
             root / 'tools/export_exchange.py', root / 'tools/receive.py',
             root / 'tools/test_receive.py',
             root / 'tools/qualification/replay_wp05_06.py',
             root / 'tools/maintenance/finalize_wp05_06.py']
    return [{'path': path.relative_to(root).as_posix(),
             'findings': inspect_source(path.read_text())}
            for path in sorted(paths)]


def finalize(root, parent, output):
    """Genera el expediente acumulativo y verifica sus miembros."""
    require(file_digest(parent) == PARENT_SHA, 'Parent identity mismatch')
    parent_verification = verify_manifest(parent)
    evidence = root / EVIDENCE
    write_json(evidence / 'anchor_registry.json',
               anchor_registry(root, parent))
    tests, subtests = run_regression(root, evidence)
    report = replay(root, evidence / 'replay_final')
    update_metadata(root, parent, tests, subtests)
    findings = style_audit(root)
    write_json(evidence / 'style_audit.json', findings)
    rows = parent_disposition(root, parent)
    write_json(evidence / 'parent_disposition.json', rows)
    summary = {**report, 'status': 'completed_limited',
               'parent': parent_verification, 'tests': tests,
               'subtests': subtests, 'tdd_cycles': len(CYCLES),
               'parent_retained': sum(row['disposition'] == 'retained'
                                      for row in rows),
               'parent_historical': sum(row['disposition'] == 'historical'
                                        for row in rows),
               'style_findings': sum(len(row['findings']) for row in findings),
               'next_milestone': 'WP05-07'}
    write_json(evidence / 'summary.json', summary)
    publication = publish_tree(root, output, REVISION)
    return {**publication, **summary}


def main():
    """Ejecuta la consolidación usando rutas explícitas."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'parent', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(finalize(args.root.resolve(), args.parent,
                              args.output), indent=2))


if __name__ == '__main__':
    main()
