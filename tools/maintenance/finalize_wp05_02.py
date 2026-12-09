"""Consolida el hito Unicode y verifica la preservación de su expediente."""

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
from tools.inspection.publication import preserve_and_replace, publish_tree

REVISION = '0.3.3-wp05-02'
PARENT_REVISION = '0.3.3-wp05-01'
PARENT_SHA = ('59894acf468ce697aff82264c6d1df3c74'
              'b0fee775c32b7c933a0748cb1d36de')
HISTORY = f'history/revisions/{PARENT_REVISION}'
EVIDENCE = 'evidence/engineering/wp05_02'
TDD = 'evidence/engineering/tdd/wp05_unicode'
DOC = 'docs/engineering/wp05_02_unicode.md'


def reference(path: Path, base: Path) -> dict:
    """Identifica el contenido recuperable de un artefacto."""
    return {'path': path.relative_to(base).as_posix(),
            'bytes': path.stat().st_size, 'sha256': file_digest(path)}


def replace_json(root: Path, path: str, value) -> None:
    """Preserva un registro anterior antes de actualizar sus datos."""
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
    preserve_and_replace(root, path, (text + '\n').encode(), HISTORY)


def append_text(root: Path, path: str, text: str) -> None:
    """Agrega evidencia documental conservando la revisión previa."""
    current = (root / path).read_bytes()
    preserve_and_replace(root, path, current + text.encode(), HISTORY)


def record_cycle(root: Path) -> dict:
    """Valida las huellas de las etapas realmente ejecutadas."""
    folder = root / TDD
    stages = []
    for stage in ('red', 'green', 'refactor'):
        snapshot = folder / stage
        refs = []
        for line in (snapshot / 'inputs.sha256').read_text().splitlines():
            sha, name = line.split('  ', 1)
            ref = reference(snapshot / name, folder)
            if ref['sha256'] != sha:
                raise ValueError(f'TDD snapshot mismatch: {name}')
            refs.append(ref)
        source = next(row for row in refs
                      if row['path'].endswith('unicode.py.txt')
                      and 'test_unicode' not in row['path'])
        test = next(row for row in refs
                    if row['path'].endswith('test_unicode.py.txt'))
        code = int((folder / f'{stage}.exit').read_text())
        command = ['python', '-B', '-m', 'pytest', '-q', '-p',
                   'no:cacheprovider']
        command += (['tests/inspection', 'tests/qualification',
                     'tests/persistence', 'tests/normalization']
                    if stage == 'refactor' else
                    ['tests/normalization/test_unicode.py'])
        stages.append({'stage': stage, 'exit_code': code,
                       'source': source, 'test': test, 'inputs': refs,
                       'log': reference(folder / f'{stage}.log', folder),
                       'command': command})
    cycle = {
        'requirement_id': 'WP05-02-UNICODE',
        'red_reason': '13 missing-behavior failures; empty case passed',
        'environment': f'Python {platform.python_version()} '
                       f'{platform.platform()}',
        'review': ('RED 13 failed and 1 passed; GREEN 14 passed; '
                   'REFACTOR 81 passed. Initial collection failure retained.'),
        'stages': stages,
        'limitations': [
            'Local snapshots and hashes precede the recorded TDD stages; '
            'no independent time attestation.',
            'Historical characterization test snapshot persisted after run.',
            'Qualification and publication harnesses verified by integrated '
            'execution, not separately exhaustive TDD.',
            'Coarse fallback not exercised in qualified population.',
        ],
    }
    if validate_cycle(folder, cycle):
        raise ValueError('Invalid TDD evidence contract')
    write_json(folder / 'cycle.json', cycle)
    return cycle


def update_metadata(root: Path, parent: Path, summary: dict) -> None:
    """Actualiza autoridades derivadas y el punto de recuperación del hito."""
    checkpoint = read_json(root / 'checkpoint.json')
    state = checkpoint['implementation']
    state.update({'checkpoint_label': REVISION,
                  'completed_milestones': ['WP05-01', 'WP05-02'],
                  'next_milestone': 'WP05-03', 'code_promoted': 4,
                  'wp05_02_evidence': EVIDENCE,
                  'wp05_02_tdd': TDD + '/cycle.json',
                  'wp05_02_tests': summary['regression_passed'],
                  'normalization_status': 'qualified_limited'})
    replace_json(root, 'checkpoint.json', checkpoint)
    releases = read_json(root / 'history/releases.json')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp05_02',
                     'package': 'WP05-01'})
    replace_json(root, 'history/releases.json', releases)
    catalog = read_json(root / 'docs/utilities/catalog.json')
    updated = {'python/unicodedata': 'qualified_limited',
               'commands/uconv': 'qualified_limited',
               'native/libicuuc': 'functional_transitive'}
    for entry in catalog['entries']:
        if entry['id'] not in updated:
            continue
        entry['wp05_02'] = {'status': updated[entry['id']],
                            'evidence': f'{EVIDENCE}/unicode_population.json',
                            'scope': ('Four forms; physical blocks '
                                      'and fixtures')}
        append_text(root, entry['path'], (
            '\n\n## TTQA — WP05-02\n\n'
            'Cualificación de cuatro formas Unicode sobre 11,340 bloques y '
            '132 casos controlados. Python Unicode 15.1.0; ICU 76.1 / '
            'Unicode 16.0 mediante `uconv`. Coincidencia del corpus; dos '
            'discrepancias de compatibilidad en U+1CCF0. Estado: '
            f"`{updated[entry['id']]}`. Evidencia: "
            f'`{EVIDENCE}/unicode_population.json`. '
            'No se declara cualificación general de todas las interfaces '
            'nativas ni equivalencia entre versiones.\n'
        ))
    catalog['wp05_02_revision'] = REVISION
    catalog['wp05_02_summary'] = f'{EVIDENCE}/summary.json'
    replace_json(root, 'docs/utilities/catalog.json', catalog)
    append_text(root, 'docs/utilities/CHANGELOG.md', (
        '\n\n## 0.3.3-wp05-02\n\n'
        'Actualizadas tres fichas de normalización; 97 registros preservados. '
        'Verificación de corpus y casos controlados; discrepancia de versión '
        'Unicode registrada.\n'))
    append_text(root, '.agents/workspace/README.md', (
        '\n| `unicode-normalization` | WP05-02 publicado; '
        'continuar con WP05-03. |\n'))
    workspace = root / '.agents/workspace/unicode-normalization'
    workspace.mkdir()
    (workspace / 'README.md').write_text(
        '# Normalización Unicode\n\nWP05-02; cualificación limitada. '
        'Siguiente hito: WP05-03.\n', encoding='utf-8')
    (workspace / 'assignment.md').write_text(
        '# Asignación\n\nRole: software-engineering / QA.\n\n'
        'Recuperar contratos, generalizar sin sustituir originales, aplicar '
        'E10 y TDD, contrastar con ICU y ejecutar regresiones. Consultar '
        f'`{DOC}`. No cerrar PC03.\n', encoding='utf-8')
    write_json(workspace / 'recovery.json', {
        'task_id': 'unicode-normalization', 'status': 'completed_limited',
        'next_milestone': 'WP05-03', 'checkpoint': 'checkpoint.json'})
    paths = [DOC, 'src/normalization/unicode.py',
             f'{EVIDENCE}/unicode_population.json', f'{TDD}/cycle.json',
             f'{EVIDENCE}/historical_regressions.json']
    write_json(workspace / 'manifest.json', {
        'task_id': 'unicode-normalization', 'input_sha256': PARENT_SHA,
        'references': [reference(root / path, root) for path in paths],
        'recovery': 'recovery.json'})
    content = (
        '# TTQA — 0.3.3-wp05-02\n\nPunto de recuperación para 0.3.4. '
        'WP01–WP04 y WP05-01 publicados; WP05-02 completado con alcance '
        'limitado. Próximo hito: WP05-03.\n\n'
        f'- `{DOC}`: contratos, resultados y reproducción.\n'
        f'- `{EVIDENCE}/`: población, regresiones y disposición.\n'
        f'- `{TDD}/`: TDD.\n'
        '- `checkpoint.json`: continuidad; PC03 y memoria sin cambios.\n'
        '- `docs/utilities/catalog.json`: 97 registros.\n\n'
        'No se anidan publicaciones acumulativas anteriores. Los textos '
        'originales y los candidatos del BABOK se preservan.\n'
    )
    preserve_and_replace(root, 'README.md', content.encode(), HISTORY)


def parent_disposition(root: Path, parent: Path) -> list[dict]:
    """Comprueba que cada miembro anterior tenga una ubicación recuperable."""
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
            if not target.is_file() or file_digest(target) != sha:
                raise ValueError(f'Parent member not preserved: {name}')
            rows.append({'path': name, 'bytes': len(data), 'sha256': sha,
                         'target': target.relative_to(root).as_posix(),
                         'disposition': state})
    return rows


def finalize(root: Path, parent: Path, output: Path) -> dict:
    """Verifica evidencia, preserva el padre y publica un expediente nuevo."""
    if file_digest(parent) != PARENT_SHA:
        raise ValueError('WP05-01 archive identity mismatch')
    if verify_manifest(parent)['verified'] != 896:
        raise ValueError('WP05-01 manifest count mismatch')
    evidence = root / EVIDENCE
    report = read_json(evidence / 'unicode_population.json')
    replay = read_json(evidence / 'population_replay_comparison.json')
    historical = read_json(evidence / 'historical_regressions.json')
    cycle = record_cycle(root)
    if not replay['byte_identical'] or not historical['passed']:
        raise ValueError('Normalization regressions did not pass')
    if report['blocks'] != 11340 or any(
        row['icu_mismatches'] for row in report['forms'].values()
    ):
        raise ValueError('Unexpected population qualification result')
    paths = [*sorted((root / 'src/normalization').glob('*.py')),
             *sorted((root / 'tests/normalization').glob('*.py')),
             root / 'tools/qualification/qualify_unicode_wp05.py',
             root / 'tools/qualification/replay_wp05_02.py',
             root / 'tools/inspection/recover_unicode_sources.py',
             Path(__file__)]
    findings = {p.relative_to(root).as_posix(): inspect_source(p.read_text())
                for p in paths}
    write_json(evidence / 'style_audit.json', findings)
    if any(findings.values()):
        raise ValueError('New normalization code style checks failed')
    summary = {'status': 'completed_limited', 'parent_files': 897,
               'regression_passed': 81, 'characterization_tests': 3,
               'red_failed': 13, 'red_passed': 1, 'green_passed': 14,
               'historical_hunspell_tests': 10,
               'structural_positive_controls': 32,
               'structural_negative_controls': 5,
               'orthographic_counts': historical['orthographic_counts'],
               'population_blocks': report['blocks'],
               'population_forms': report['forms'],
               'fixtures': report['fixtures'], 'updated_consumers': 2,
               'population_replay_byte_identical': True,
               'tdd_requirement': cycle['requirement_id'],
               'promotion': 'provisional_until_WP11',
               'next_milestone': 'WP05-03'}
    update_metadata(root, parent, summary)
    rows = parent_disposition(root, parent)
    write_json(evidence / 'parent_disposition.json', rows)
    summary['parent_disposition'] = dict(Counter(
        row['disposition'] for row in rows))
    write_json(evidence / 'summary.json', summary)
    result = publish_tree(root, output, REVISION)
    with zipfile.ZipFile(output) as archive:
        for row in rows:
            if digest(archive.read(row['target'])) != row['sha256']:
                raise ValueError(f'Published parent mismatch: {row["path"]}')
    result['parent_files_verified'] = len(rows)
    result['parent_disposition'] = summary['parent_disposition']
    return result


def main() -> None:
    """Ejecuta el cierre sobre un árbol previamente preparado y probado."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(finalize(Path.cwd(), args.parent, args.output),
                     indent=2))


if __name__ == '__main__':
    main()
