"""Consolida WP03 mediante el mecanismo de publicación cualificado en WP02."""

import argparse
import hashlib
import importlib.util
import json
import platform
import shutil
import sys
import zipfile
from collections import Counter
from pathlib import Path

from tools.inspection.code_inventory import verify_manifest
from tools.inspection.engineering_policy import inspect_source, validate_cycle
from tools.inspection.publication import publish_tree


PARENT_SHA = ('66442e7a721e04530ad1a30e71f230eda83c2c493820dc158c16fd86dd5e9808')
REVISION = '0.3.3-wp03'
HISTORY = 'history/revisions/0.3.3-wp02'
EVIDENCE = 'evidence/engineering/wp03'
TDD = 'evidence/engineering/tdd/wp03_policy'


def digest(data: bytes) -> str:
    """Reutiliza hashlib para identificar bytes de las entradas."""
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value) -> None:
    """Persiste un registro de la ejecución en UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n',
                    encoding='utf-8')


def ref(path: Path, base: Path) -> dict:
    """Vincula un artefacto a una ubicación y huella."""
    return {'path': path.relative_to(base).as_posix(),
            'sha256': digest(path.read_bytes()), 'bytes': path.stat().st_size}


def read_json(path: Path):
    """Recupera un registro existente sin reinterpretar sus valores."""
    return json.loads(path.read_text(encoding='utf-8'))


def write_text(path: Path, text: str) -> None:
    """Persiste documentación propia con codificación explícita."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def finalize(root: Path, parent: Path, output: Path) -> dict:
    """Aplica los registros de cierre y verifica las revisiones originales."""
    data = parent.read_bytes()
    if digest(data) != PARENT_SHA or verify_manifest(data) != 578:
        raise ValueError('WP02 identity or manifest mismatch')
    # El directorio de entrada es la extracción nueva preparada por WP03.
    with zipfile.ZipFile(parent) as archive:
        original = {name: archive.read(name) for name in archive.namelist()}
    if len(original) != 579:
        raise ValueError('Unexpected parent population')
    evidence = root / EVIDENCE
    cycle_root = root / TDD
    steps = [('red', 'red_corrected'), ('green', 'green'),
             ('refactor', 'refactor_final')]
    stages = []
    for name, suffix in steps:
        source = 'red_source' if name == 'red' else suffix + '_source'
        test = suffix + '_test'
        stages.append({
            'stage': name,
            'exit_code': int((cycle_root / (suffix + '.exitcode')).read_text()),
            'source': ref(cycle_root / (source + '.py.txt'), cycle_root),
            'test': ref(cycle_root / (test + '.py.txt'), cycle_root),
            'log': ref(cycle_root / (suffix + '.log'), cycle_root),
            'command': ('python -m unittest discover -s tests/inspection -v'
                        if name == 'refactor' else
                        'python -m unittest discover -s tests/inspection '
                        '-p test_engineering_policy.py -v'),
        })
    cycle = {
        'requirement_id': 'WP03-A06-A08',
        'environment': sys.version + ' | ' + platform.platform(),
        'red_reason': ('Six expected assertion failures with empty stub; '
                       'initial test had an indexing error, corrected and '
                       'rerun before implementation.'),
        'review': 'same_session_mechanical_and_log_review',
        'stages': stages,
        'initial_red_disposition': 'preserved_invalid_test_error_then_rerun',
        'snapshot_limitation': ('Files copied before execution; SHA-256 '
                                'computed at finalization, not timestamped '
                                'or independently attested before execution.'),
    }
    errors = validate_cycle(cycle_root, cycle)
    if errors:
        raise ValueError(f'TDD evidence invalid: {errors}')
    for stage, marker in zip(stages, ['FAILED (failures=6)', 'OK', 'OK']):
        log = (cycle_root / stage['log']['path']).read_text()
        if not log.rstrip().endswith(marker):
            raise ValueError(f'Unexpected test result: {stage["stage"]}')
    write_json(cycle_root / 'cycle.json', cycle)
    write_json(cycle_root / 'manifest.json', {
        'files': [ref(p, cycle_root) for p in sorted(cycle_root.iterdir())
                  if p.is_file() and p.name != 'manifest.json'],
        'mechanical_validation': 'pass', 'independent_review': False,
    })
    tools = ['ruff', 'pycodestyle', 'pydocstyle', 'mypy', 'pytest',
             'coverage', 'clang', 'gcc', 'file', 'readelf', 'nm', 'objdump',
             'strings', 'xxd', 'gdb', 'valgrind', 'pkg-config', 'ldconfig']
    environment = {'python': sys.version, 'platform': platform.platform(),
                   'commands': {name: shutil.which(name) for name in tools},
                   'modules': {name: importlib.util.find_spec(name) is not None
                               for name in ['ast', 'tokenize', 'unittest',
                                            'pytest', 'coverage', 'jsonschema',
                                            'ruff', 'pycodestyle', 'pydocstyle',
                                            'mypy']},
                   'scope': 'availability_only_except_executed_controls'}
    write_json(evidence / 'environment.json', environment)
    old_files = sorted(p for p in original if p.endswith('.py') and
                       p.startswith(('tools/inspection/', 'tests/inspection/')))
    new_files = ['tools/inspection/engineering_policy.py',
                 'tests/inspection/test_engineering_policy.py',
                 'tools/inspection/finalize_wp03.py']
    rows = []
    for name in old_files + new_files:
        source = (root / name).read_text(encoding='utf-8')
        findings = inspect_source(source)
        counts = Counter(x['rule'] for x in findings)
        lines = source.splitlines()
        for finding in findings:
            line = finding.get('line')
            if line and 0 < line <= len(lines):
                finding['source_line'] = lines[line - 1]
            if finding['rule'] == 'line_over_79':
                finding['disposition'] = 'review_before_promotion'
                finding['reason'] = ('Legacy code retained without blanket '
                                     'line-length exemption.' if name in old_files
                                     else 'Review required; not auto-accepted.')
        rows.append({'path': name, 'scope': 'wp02' if name in old_files else
                     'wp03', 'counts': dict(counts), 'findings': findings})
    write_json(evidence / 'style_audit.json', {
        'files': rows, 'full_pep8_pep257_certification': False,
        'scope': 'syntax, line length, whitespace and docstring presence',
        'historical_exceptions_auto_approved': 0,
    })
    checkpoint = read_json(root / 'checkpoint.json')
    implementation = checkpoint['implementation']
    implementation.update({
        'checkpoint_label': REVISION,
        'completed_scope': 'WP01, WP02, WP03 engineering policy limited',
        'completed_packages': ['WP01', 'WP02', 'WP03'],
        'wp03_status': 'completed_limited', 'next_package': 'WP04',
        'engineering_authority': 'docs/engineering/engineering_conventions.md',
        'linguistic_plan': 'docs/engineering/linguistic_capabilities_plan.md',
        'linguistic_implementation': 'planned_for_wp06_if_justified',
        'wp03_evidence': EVIDENCE, 'wp03_tests': 31,
        'wp03_tdd': TDD + '/cycle.json',
        'engineering_controls': {'EC04': 'documented',
                                 'EC06': 'wp03_checker_cycle_verified'},
        'remaining_style_review': 'historical findings retained by locator',
    })
    write_json(root / 'checkpoint.json', checkpoint)
    releases = read_json(root / 'history/releases.json')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': parent.stat().st_size, 'embedded': False,
                     'availability': 'verified_at_wp03', 'package': 'WP02'})
    write_json(root / 'history/releases.json', releases)
    write_text(root / '.agents/context/engineering-conventions.md',
               '# Convenciones de ingeniería\n\n'
               'Leer la autoridad canónica '
               '[E10](../../docs/engineering/engineering_conventions.md) '
               'y las ampliaciones aplicables antes de ejecutar cambios. '
               'TDD, código Python/C, criterios de promoción y publicación '
               'por WP son obligatorios conforme a su alcance.\n')
    authorities = root / '.agents/context/methodological-authorities.md'
    with authorities.open('a', encoding='utf-8') as stream:
        stream.write('\nAutoridad de ingeniería E10: '
                     '`docs/engineering/engineering_conventions.md`. '
                     'Ampliación lingüística: '
                     '`docs/engineering/linguistic_capabilities_plan.md`.\n')
    common = root / '.agents/context/common.md'
    with common.open('a', encoding='utf-8') as stream:
        stream.write('\nTDD obligatorio para comportamiento nuevo; '
                     'preservar y publicar cada WP. '
                     'Usar C solo con necesidad demostrada. '
                     'No asignar nombre de producto.\n')
    work = root / '.agents/workspace/engineering-policy'
    work.mkdir(parents=True, exist_ok=False)
    write_text(work / 'README.md', '# Engineering policy\n\n'
               'WP03: autoridad E10, TDD y plan lingüístico. '
               'Siguiente paquete: WP04.\n')
    write_text(work / 'assignment.md', '# Asignación — engineering-policy\n\n'
               '- Role: coordinator, QA técnico, knowledge-management.\n'
               '- Task ID: engineering-policy.\n'
               '- Objective: formalizar E10, TDD y desarrollo nativo.\n'
               '- Scope: WP03-A01–A08; no modificar traducciones.\n'
               '- Dependencies: WP02 verificado.\n'
               '- Authorities: E10 y ampliaciones autorizadas.\n'
               '- Allowed operations: documentación, inspección, pruebas.\n'
               '- Write scope: docs/engineering, evidencia WP03, '
               'herramientas de inspección y continuidad.\n'
               '- Constraints: no código lingüístico nuevo en WP03; '
               'conservar terceros.\n'
               '- Acceptance criteria: autoridad canónica, contrato TDD, '
               'pruebas y publicación.\n'
               '- Evidence: evidence/engineering/wp03 y TDD wp03_policy.\n'
               '- Reviewer: misma sesión, no revisión independiente.\n'
               '- Continuation: WP04, después WP05/WP06.\n')
    write_json(work / 'recovery.json', {
        'task_id': 'engineering-policy', 'status': 'completed_limited',
        'next_package': 'WP04', 'checkpoint': 'checkpoint.json',
        'remaining': ['qualify_required_tools', 'review_style_on_promotion',
                      'execute_wp06_linguistic_plan']})
    references = [root / 'docs/engineering/engineering_conventions.md',
                  root / 'docs/engineering/linguistic_capabilities_plan.md',
                  root / 'docs/engineering/test_driven_development.md',
                  cycle_root / 'cycle.json', evidence / 'style_audit.json']
    write_json(work / 'manifest.json', {
        'task_id': 'engineering-policy', 'status': 'completed_limited',
        'input_sha256': PARENT_SHA,
        'references': [ref(path, root) for path in references],
        'recovery': 'recovery.json'})
    index = root / '.agents/workspace/README.md'
    with index.open('a', encoding='utf-8') as stream:
        stream.write('\n| `engineering-policy` | WP03: E10 y TDD; '
                     'WP04 siguiente; capacidades lingüísticas en WP06. |\n')
    write_text(root / 'README.md', '# TTQA — punto de recuperación '
               '0.3.3-wp03\n\nObjetivo: 0.3.4. WP01 y WP02 publicados; '
               'WP03 establece E10, TDD y desarrollo nativo. '
               'Siguiente paquete: WP04.\n\n'
               '1. Verificar manifest.json y checkpoint.json.\n'
               '2. Leer .agents/README.md y docs/engineering/README.md.\n'
               '3. Consultar el censo de WP02 antes de promover código.\n'
               '4. Consultar el plan lingüístico antes de WP06.\n'
               '5. Ejecutar `python -m unittest discover -s tests/inspection -v` '
               'desde la raíz.\n\nNo se ha promovido código a src/ ni '
               'modificado traducciones o PC03. No anidar ZIP históricos. '
               'Las limitaciones de verificación E10 quedan registradas.\n')
    write_json(evidence / 'activity_status.json', {
        'package': 'WP03', 'status': 'completed_limited', 'activities': [
            {'id': 'WP03-A01', 'status': 'completed', 'result': 'E10 user text'},
            {'id': 'WP03-A02', 'status': 'completed', 'result': 'canonical doc'},
            {'id': 'WP03-A03', 'status': 'completed', 'result': 'TDD policy'},
            {'id': 'WP03-A04', 'status': 'completed', 'result': 'C policy'},
            {'id': 'WP03-A05', 'status': 'completed', 'result': 'promotion policy'},
            {'id': 'WP03-A06', 'status': 'completed_limited',
             'result': 'static checks, no full style certification'},
            {'id': 'WP03-A07', 'status': 'completed', 'result': 'characterization'},
            {'id': 'WP03-A08', 'status': 'completed_limited',
             'result': 'TDD evidence contract and mechanical validator'}]})
    # Las versiones originales se conservan, incluidas las del manifiesto.
    dispositions = []
    for name, content in original.items():
        current = root / name
        if not current.is_file():
            raise ValueError(f'Missing parent path: {name}')
        same = current.read_bytes() == content and name != 'manifest.json'
        target = current if same else root / HISTORY / name
        if not same:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(content)
        if target.read_bytes() != content:
            raise ValueError(f'Parent disposition mismatch: {name}')
        dispositions.append({'path': name, 'sha256': digest(content),
                             'disposition': 'retained' if same else 'historical',
                             'target': target.relative_to(root).as_posix()})
    write_json(evidence / 'parent_disposition.json', dispositions)
    if any(x['disposition'] != 'retained' for x in dispositions
           if x['path'].startswith(('production/', 'inventory/', 'sources/'))):
        raise ValueError('Project content unexpectedly changed')
    retained = sum(x['disposition'] == 'retained' for x in dispositions)
    write_json(evidence / 'closure.json', {
        'parent_sha256': PARENT_SHA, 'parent_files_verified': len(dispositions),
        'retained': retained, 'historical': len(dispositions) - retained,
        'tests': 31, 'tdd_cycle': 'pass_mechanical', 'next_package': 'WP04',
        'pc03': checkpoint['pc03'], 'accepted_memory_count': 0,
        'linguistic_implementation': 'not_executed_wp03'})
    info = publish_tree(root, output, REVISION)
    info.update({'parent_files_verified': len(dispositions),
                 'retained': retained, 'historical': len(dispositions)-retained})
    return info


def main() -> None:
    """Ejecuta el cierre sobre un directorio preparado y un padre exacto."""
    parser = argparse.ArgumentParser(description='Finalize WP03 checkpoint')
    parser.add_argument('root', type=Path)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        info = finalize(args.root.resolve(), args.parent, args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f'WP03 publication failed: {error}\n')
    print(json.dumps(info, indent=2))


if __name__ == '__main__':
    main()
