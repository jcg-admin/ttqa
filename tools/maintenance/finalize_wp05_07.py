"""Consolida la continuidad y publica el expediente acumulativo WP05-07."""

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from src.context.recovery import verify_inputs
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import decode_json, read_json, write_json
from src.persistence.manifest import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import publish_tree
from tools.qualification.replay_wp05_07 import ANCHORED, replay

PARENT_SHA = ('10d9a0a0094d4106d1c7643c04947231'
              'e3906d0fdc099f87fa97068ba6d24ded')
AUDIT_SHA = ('12300b8acadef35dbc3214cbcee9d89c'
             'd4a6edb9be02a99ac32a95b01db045f0')
REVISION = '0.3.3-wp05-07'
EVIDENCE = Path('evidence/engineering/wp05_07')
TDD = Path('evidence/engineering/tdd')
HISTORY = Path('history/revisions/0.3.3-wp05-06')
CYCLES = {
    'wp05_continuity': (
        'checkpoint.py', 'test_checkpoint_contracts.py', 'red',
        'Missing project, dependency and transition contracts',
    ),
    'wp05_continuity_hardening': (
        'checkpoint.py', 'test_checkpoint_hardening.py', 'red',
        'Invalid schemas and missing fields were accepted',
    ),
    'wp05_continuity_persistence': (
        'checkpoint.py', 'test_checkpoint_persistence.py', 'red',
        'Missing persistent transitions and restart consumer',
    ),
    'wp05_continuity_legacy': (
        'legacy.py', 'test_legacy_pt16.py', 'red',
        'Missing historical PT16 identity reconciliation',
    ),
    'wp05_continuity_lineage': (
        'checkpoint.py', 'test_checkpoint_lineage.py', 'red_extended',
        'Altered predecessors and methodological states accepted',
    ),
}
RELEASES = {
    'WP05-02': ('dcbe79a460f87e81001155d107fe47bd'
                '9e4e58178d1fba599cd4c78369de137b'),
    'WP05-03': ('8fe4c5e04b766521460a28452bc82df'
                '5346cd1e147123251229ff3a8369ec7ce'),
    'WP05-04': ('cd614b7b8ae89544ae51e1d40890a00'
                '7c7cff4b82ade69fd6a230fd4540b9f3a'),
    'WP05-06': PARENT_SHA,
}


def require(condition, message):
    """Detiene la consolidación ante una comprobación insatisfecha."""
    if not condition:
        raise ValueError(message)


def reference(path, root):
    """Registra la identidad de un archivo en una raíz explícita."""
    return {'path': path.relative_to(root).as_posix(),
            'bytes': path.stat().st_size, 'sha256': file_digest(path)}


def source_paths(root):
    """Enumera las fuentes nuevas sometidas a regresión y control E10."""
    return sorted([*root.glob('src/continuity/*.py'),
                   *root.glob('tests/continuity/*.py'),
                   root / 'scripts/recover_checkpoint.py',
                   root / 'tools/qualification/replay_wp05_07.py',
                   root / 'tools/maintenance/finalize_wp05_07.py'])


def snapshot(root, folder):
    """Persiste las fuentes finales y sus huellas antes de la ejecución."""
    stage = folder / 'refactor_final'
    stage.mkdir()
    lines = []
    for path in source_paths(root):
        target = stage / (path.name + '.txt')
        with target.open('xb') as stream:
            stream.write(path.read_bytes())
        lines.append(f'{file_digest(target)}  '
                     f'{target.relative_to(folder).as_posix()}\n')
    (folder / 'refactor_final.inputs.sha256').write_text(''.join(lines))


def verify_snapshot(folder, stage):
    """Comprueba las huellas previas y la cobertura de una etapa TDD."""
    manifest = folder / (stage + '.inputs.sha256')
    rows = []
    names = set()
    for line in manifest.read_text().splitlines():
        sha, name = line.split('  ', 1)
        path = folder / name
        require(path.parent == folder / stage and name not in names,
                'Invalid TDD snapshot path')
        require(file_digest(path) == sha, 'TDD snapshot identity mismatch')
        rows.append(reference(path, folder))
        names.add(name)
    actual = {p.relative_to(folder).as_posix()
              for p in (folder / stage).iterdir() if p.is_file()}
    require(names == actual, 'TDD snapshot coverage mismatch')
    return rows


def stage_reference(folder, stage, logical, source, test):
    """Construye una referencia de etapa a partir de evidencia observada."""
    rows = verify_snapshot(folder, stage)
    files = {Path(row['path']).name: row for row in rows}
    return {'stage': logical, 'source': files[source + '.txt'],
            'test': files[test + '.txt'], 'inputs': rows,
            'exit_code': int((folder / (stage + '.exit')).read_text()),
            'log': reference(folder / (stage + '.log'), folder)}


def run_regression(root):
    """Ejecuta regresión final y consolida los cinco ciclos TDD."""
    for name in CYCLES:
        snapshot(root, root / TDD / name)
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'pytest', '-q', '-p',
         'no:cacheprovider', 'tests'], cwd=root, capture_output=True,
        text=True, timeout=180,
    )
    log = result.stdout + result.stderr
    evidence = root / EVIDENCE
    (evidence / 'regression_final.log').write_text(log)
    (evidence / 'regression_final.exit').write_text(
        str(result.returncode) + '\n')
    result.check_returncode()
    tests = re.search(r'(\d+) passed', log)
    subtests = re.search(r'(\d+) subtests passed', log)
    require(tests is not None and subtests is not None,
            'Missing regression counts')
    for name, (source, test, red, reason) in CYCLES.items():
        folder = root / TDD / name
        (folder / 'refactor_final.log').write_text(log)
        (folder / 'refactor_final.exit').write_text('0\n')
        stages = [stage_reference(folder, stage, logical, source, test)
                  for stage, logical in [(red, 'red'), ('green', 'green'),
                                         ('refactor_final', 'refactor')]]
        cycle = {'requirement_id': name, 'red_reason': reason,
                 'environment': 'Python ' + platform.python_version(),
                 'review': 'Observed RED and GREEN; final integrated '
                           'regression from preserved inputs.',
                 'stages': stages}
        require(not validate_cycle(folder, cycle), 'Invalid TDD contract')
        write_json(folder / 'cycle.json', cycle)
    return int(tests.group(1)), int(subtests.group(1))


def recover_sources(root, parent, audit, candidate):
    """Conserva fuentes de continuidad y la auditoría previa verificadas."""
    evidence = root / EVIDENCE
    with zipfile.ZipFile(parent) as archive:
        records = {row['path']: row['sha256'] for row in
                   decode_json(archive.read('manifest.json'))['files']}
    paths = {p.as_posix() for p in ANCHORED}
    paths.update(name for name in records if (
        'pt16' in Path(name).name and name.endswith('.json')
        and not name.startswith('history/revisions/')))
    paths.update(['src/context/recovery.py', 'src/evaluation/intake.py',
                  'history/releases.json', 'checkpoint.json',
                  '.agents/workspace/README.md'])
    hashes = {name: records[name] for name in sorted(paths)}
    verify_inputs(root, hashes)
    write_json(evidence / 'source_recovery.json', {
        'parent_sha256': PARENT_SHA, 'sources': hashes,
        'purpose': 'Historical continuity contracts and consumers',
    })
    registry = {'parent_sha256': PARENT_SHA,
                'pt03_revision': '1.3.0-document-closure',
                'files': {p.as_posix(): records[p.as_posix()]
                          for p in ANCHORED}}
    require(read_json(evidence / 'anchor_registry.json') == registry,
            'Anchor registry differs from verified parent')
    require(file_digest(audit) == AUDIT_SHA, 'Audit identity mismatch')
    verification = verify_manifest(audit)
    shutil.copyfile(audit, evidence / audit.name)
    write_json(evidence / 'audit_recovery.json', {
        'sha256': AUDIT_SHA, 'verification': verification,
        'path': (EVIDENCE / audit.name).as_posix(),
    })
    if candidate is not None:
        folder = evidence / 'recovery_candidates'
        folder.mkdir()
        target = folder / 'library_p111_table_es_mx.pdf'
        shutil.copyfile(candidate, target)
        search = read_json(evidence / 'attempt_recovery_search.json')
        require(file_digest(target) == search['library_candidate']['sha256'],
                'Recovered candidate identity mismatch')


def reconcile_releases(root, parent):
    """Recupera las publicaciones omitidas verificando sus archivos."""
    path = root / 'history/releases.json'
    releases = read_json(path)
    added = []
    for package, sha in RELEASES.items():
        archive = parent.parent / ('ttqa-production-0.3.3-'
                                   + package.lower() + '.zip')
        require(file_digest(archive) == sha, 'Release identity mismatch')
        verification = verify_manifest(archive)
        require(not any(row.get('filename') == archive.name
                        for row in releases), 'Duplicate release')
        row = {'filename': archive.name, 'sha256': sha,
               'bytes': archive.stat().st_size, 'embedded': False,
               'availability': 'verified_at_wp05_07', 'package': package}
        # Inserta cada revisión antes de una revisión posterior de WP05.
        position = next((i for i, old in enumerate(releases)
                         if old.get('package', '').startswith('WP05-')
                         and old['package'] > package), len(releases))
        releases.insert(position, row)
        added.append({**row, 'verification': verification})
    write_json(path, releases, overwrite=True)
    write_json(root / EVIDENCE / 'release_reconciliation.json', added)
    return len(added)


def update_checkpoint(root, tests, subtests):
    """Actualiza el avance técnico y conserva los estados metodológicos."""
    path = root / 'checkpoint.json'
    checkpoint = read_json(path)
    method = (checkpoint['pc03'].copy(), checkpoint['accepted_memory_count'])
    state = checkpoint['implementation']
    require(state['next_milestone'] == 'WP05-07', 'Unexpected milestone')
    state['completed_milestones'].append('WP05-07')
    state.update({
        'checkpoint_label': REVISION,
        'completed_scope': 'WP01-WP04; WP05-01 through WP05-07; '
                           'limited qualification; WP05 consolidation next',
        'next_milestone': 'WP05-consolidation',
        'wp05_status': 'in_progress',
        'promotion_status': 'provisional',
        'wp05_07_tests': tests, 'wp05_07_subtests': subtests,
        'wp05_07_evidence': EVIDENCE.as_posix(),
        'continuity_status': 'qualified_limited',
        'code_promoted': sum(p.name != '__init__.py'
                             for p in (root / 'src').rglob('*.py')),
        'wp05_06_independent_audit': (EVIDENCE /
            'ttqa-wp05-06-independent-audit.zip').as_posix(),
    })
    require(method == (checkpoint['pc03'],
                       checkpoint['accepted_memory_count']),
            'Methodological state changed')
    write_json(path, checkpoint, overwrite=True)
    return state['code_promoted']


def update_workspace(root):
    """Registra el nuevo punto de recuperación dentro de .agents."""
    base = root / '.agents/workspace'
    folder = base / 'continuity-generalization'
    folder.mkdir()
    readme = base / 'README.md'
    readme.write_text(readme.read_text() + '\n| '
                      '`continuity-generalization` | WP05-07 publicado; '
                      'consolidación WP05 siguiente. |\n')
    (folder / 'README.md').write_text(
        '# Continuidad técnica\n\nConsultar assignment.md y recovery.json.\n')
    (folder / 'assignment.md').write_text(
        '# WP05-07\n\nRecuperar estados con identidad, verificar '
        'dependencias y preservar decisiones metodológicas.\n')
    write_json(folder / 'recovery.json', {
        'task_id': folder.name, 'status': 'completed_limited',
        'checkpoint': 'checkpoint.json',
        'next_milestone': 'WP05-consolidation',
        'attempt_identity_discrepancies': 2,
    })
    paths = ['checkpoint.json', 'docs/engineering/wp05_07_continuity.md',
             (EVIDENCE / 'historical_replay_final.json').as_posix()]
    write_json(folder / 'manifest.json',
               [reference(root / name, root) for name in paths])
    (root / 'README.md').write_text(
        '# TTQA — ' + REVISION + '\n\nWP05-07 publicado con alcance '
        'limitado; consolidación integral WP05 siguiente.\n\n'
        'Consultar `docs/engineering/wp05_07_continuity.md`, '
        '`checkpoint.json` y `evidence/engineering/wp05_07/`.\n\n'
        'PC03 permanece abierto; memoria aceptada sin promoción.\n')


def preserve_parent(root, parent):
    """Preserva cada miembro original y registra su disposición."""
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
                target = root / HISTORY / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as stream:
                    stream.write(data)
                state = 'historical'
            require(file_digest(target) == sha, 'Parent preservation failed')
            rows.append({'path': name, 'bytes': len(data), 'sha256': sha,
                         'target': target.relative_to(root).as_posix(),
                         'disposition': state})
    write_json(root / EVIDENCE / 'parent_disposition.json', rows)
    return rows


def finalize(root, parent, audit, output, candidate):
    """Consolida, ejecuta y publica el expediente verificable."""
    require(file_digest(parent) == PARENT_SHA, 'Parent identity mismatch')
    parent_verification = verify_manifest(parent)
    recover_sources(root, parent, audit, candidate)
    historical = replay(root)
    require(historical == read_json(root / EVIDENCE /
                                    'historical_replay_final.json'),
            'Historical reproduction differs')
    added = reconcile_releases(root, parent)
    tests, subtests = run_regression(root)
    modules = update_checkpoint(root, tests, subtests)
    update_workspace(root)
    findings = [{'path': p.relative_to(root).as_posix(),
                 'findings': inspect_source(p.read_text())}
                for p in source_paths(root)]
    write_json(root / EVIDENCE / 'style_audit.json', findings)
    rows = preserve_parent(root, parent)
    summary = {
        'status': 'completed_limited', 'parent': parent_verification,
        'tests': tests, 'subtests': subtests, 'tdd_cycles': len(CYCLES),
        'modules': modules, 'historical_inputs': historical['inputs_verified'],
        'historical_evidence': historical['evidence_verified'],
        'contexts': historical['contexts_verified'],
        'pc02_satisfied': sum(x == 'satisfied' for x in
                              historical['pc02'].values()),
        'pc03_open': sum(x == 'open' for x in historical['pc03'].values()),
        'accepted_memory_count': historical['accepted_memory_count'],
        'attempt_identity_matches': sum(a['identity_verified']
                                        for a in historical['attempts']),
        'attempt_identity_discrepancies': sum(not a['identity_verified']
                                              for a in historical['attempts']),
        'release_records_added': added,
        'parent_retained': sum(r['disposition'] == 'retained' for r in rows),
        'parent_historical': sum(r['disposition'] == 'historical'
                                 for r in rows),
        'style_findings': sum(len(r['findings']) for r in findings),
        'next_milestone': 'WP05-consolidation',
    }
    write_json(root / EVIDENCE / 'summary.json', summary)
    return {**publish_tree(root, output, REVISION), **summary}


def main():
    """Ejecuta la consolidación con rutas explícitas."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'parent', 'audit', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--candidate', type=Path)
    args = parser.parse_args()
    result = finalize(args.root.resolve(), args.parent.resolve(),
                      args.audit.resolve(), args.output.resolve(),
                      args.candidate)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
