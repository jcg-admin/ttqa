"""Consolida los resultados WP04 y reutiliza la publicación comprobada."""

import argparse
import hashlib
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
from tools.qualification.catalog_update import merge_catalog
from tools.qualification.qualify_wp04 import EXTRA
from tools.qualification.tool_probe import run_command

PARENT_SHA = ('9fc774af75b2f27a136334d58fbe333975'
              '3f5337c0a45cf694361ee71e68cd54')
REVISION = '0.3.3-wp04'
EVIDENCE = 'evidence/engineering/wp04'
HISTORY = 'history/revisions/0.3.3-wp03'
CYCLES = {
    'wp04_probe': ('tool_probe.py', 'test_tool_probe.py',
                   'Missing behavior in initial stubs'),
    'wp04_census': ('qualify_wp04.py', 'test_wp04_census.py',
                    'Missing resource and distribution alias defects'),
    'wp04_replay': ('qualify_wp04.py', 'test_wp04_census.py',
                    'Repeated census produced duplicate identities'),
    'wp04_catalog': ('catalog_update.py', 'test_catalog_update.py',
                     'Missing catalog merge contracts'),
}


def digest(data: bytes) -> str:
    """Calcula una huella de los bytes recibidos."""
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    """Recupera JSON persistido."""
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path: Path, value) -> None:
    """Persiste JSON sin alterar el significado de los valores."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n',
                    encoding='utf-8')


def ref(path: Path, base: Path) -> dict:
    """Relaciona un artefacto con su identidad."""
    return {'path': path.relative_to(base).as_posix(),
            'sha256': digest(path.read_bytes()), 'bytes': path.stat().st_size}


def cycle_records(root: Path) -> list[dict]:
    """Verifica snapshots anteriores a RED y GREEN y regresión final."""
    results = []
    for name, (source, test, reason) in CYCLES.items():
        folder = root / 'evidence/engineering/tdd' / name
        for stage in ('red', 'green'):
            for line in (folder / f'{stage}_pre.sha256').read_text().splitlines():
                expected, relative = line.split(maxsplit=1)
                if digest((root / relative).read_bytes()) != expected:
                    raise ValueError(f'Snapshot mismatch: {relative}')
        source_file = root / 'tools/qualification' / source
        test_file = root / 'tests/qualification' / test
        shutil.copyfile(source_file, folder / 'refactor_source.py.txt')
        shutil.copyfile(test_file, folder / 'refactor_test.py.txt')
        before = [ref(folder / f'refactor_{kind}.py.txt', folder)
                  for kind in ('source', 'test')]
        write_json(folder / 'refactor_pre.json', before)
        command = [sys.executable, '-B', '-m', 'unittest', 'discover',
                   '-s', 'tests/qualification', '-v']
        run = run_command(command, timeout=90)
        (folder / 'refactor.log').write_text(run['stdout'] + run['stderr'])
        (folder / 'refactor_exit.txt').write_text(str(run['exit_code']))
        if run['exit_code'] != 0:
            raise ValueError(f'Final regression failed: {name}')
        cycle = {'requirement_id': name, 'environment': sys.version + ' | '
                 + platform.platform(), 'red_reason': reason,
                 'review': 'same_session_mechanical_and_log_review',
                 'stages': []}
        for stage in ('red', 'green', 'refactor'):
            cycle['stages'].append({
                'stage': stage,
                'exit_code': int((folder / f'{stage}_exit.txt').read_text()),
                'source': ref(folder / f'{stage}_source.py.txt', folder),
                'test': ref(folder / f'{stage}_test.py.txt', folder),
                'log': ref(folder / f'{stage}.log', folder),
            })
        cycle['refactor_disposition'] = (
            'Final snapshot and regression; no extra refactor required. '
            'Census source includes separately tested replay correction.')
        cycle['limitations'] = (
            'Local pre-execution hashes, no independent timestamp. '
            'RED includes missing-result errors in initial stubs.')
        errors = validate_cycle(folder, cycle)
        if errors:
            raise ValueError(f'TDD cycle invalid: {name}: {errors}')
        write_json(folder / 'cycle.json', cycle)
        results.append(ref(folder / 'cycle.json', root))
    return results


def update_catalog(root: Path, controls: list[dict]) -> dict:
    """Amplía las fichas conservando su autoridad y estado histórico."""
    path = root / 'docs/utilities/catalog.json'
    previous = read_json(path)
    records = read_json(root / EVIDENCE / 'tool_status.json')
    catalog = merge_catalog(previous, records, controls)
    if len(previous['entries']) != 76 or len(catalog['entries']) != 97:
        raise ValueError('Unexpected utility population')
    catalog['wp04_summary'] = dict(Counter(
        entry['wp04']['status'] for entry in catalog['entries']))
    for entry in catalog['entries']:
        identifier, wp04 = entry['id'], entry['wp04']
        file = root / entry['path']
        if file.is_file():
            text = file.read_text(encoding='utf-8')
        else:
            text = (f'# {identifier.split("/", 1)[1]}\n\n'
                    f'**ID:** `{identifier}`\n\n'
                    f'## Propósito y aplicación\n\n{EXTRA[identifier]}\n')
        related = [control for control in controls
                   if control['id'] in wp04['controls']]
        version = (wp04.get("version") or wp04.get("version_probe")
                   or "not_determined")
        lines = [f'\n## TTQA — {REVISION}\n',
                 f'- Estado observado: `{wp04["status"]}`.',
                 f'- Versión: `{version}`.',
                 f'- Ubicación: `{wp04["location"]}`.',
                 '- Evidencia: `evidence/engineering/wp04/tool_status.json`.',
                 '- Controles: `functional_controls.json` y '
                 '`supplement/functional_controls.json` bajo WP04.']
        lines += [f'- `{c["id"]}`: {c["expected"]} — '
                  f'{"PASS" if c["passed"] else "FAIL"}.' for c in related]
        if not related:
            lines.append('- Sin nueva prueba funcional individual en WP04.')
        lines += ['- No se sustituye la cualificación histórica. La '
                  'localización no implica funcionamiento general.\n']
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text.rstrip() + '\n' + '\n'.join(lines),
                        encoding='utf-8')
    write_json(path, catalog)
    return catalog


def finalize(root: Path, parent: Path, output: Path) -> dict:
    """Consolida evidencia y preserva todos los miembros del padre."""
    data = parent.read_bytes()
    if digest(data) != PARENT_SHA or verify_manifest(data) != 627:
        raise ValueError('WP03 identity mismatch')
    with zipfile.ZipFile(parent) as archive:
        original = {name: archive.read(name) for name in archive.namelist()}
    if len(original) != 628:
        raise ValueError('Unexpected WP03 member count')
    evidence = root / EVIDENCE
    cycles = cycle_records(root)
    controls = (read_json(evidence / 'functional_controls.json') +
                read_json(evidence / 'supplement/functional_controls.json'))
    if len(controls) != 25 or not all(c['passed'] for c in controls):
        raise ValueError('WP04 qualification controls not satisfied')
    tests = run_command([sys.executable, '-B', '-m', 'pytest', '-q',
                         '-p', 'no:cacheprovider', 'tests/inspection',
                         'tests/qualification'], timeout=180)
    write_json(evidence / 'final_regression.json', tests)
    if tests['exit_code'] != 0:
        raise ValueError('Final WP04 regression failed')
    catalog = update_catalog(root, controls)
    style = {}
    for file in sorted((root / 'tools/qualification').glob('*.py')):
        style[file.relative_to(root).as_posix()] = inspect_source(
            file.read_text(encoding='utf-8'))
    for file in sorted((root / 'tests/qualification').glob('*.py')):
        style[file.relative_to(root).as_posix()] = inspect_source(
            file.read_text(encoding='utf-8'))
    write_json(evidence / 'style_audit.json', style)
    report = {
        'package': 'WP04', 'status': 'completed_limited',
        'parent_sha256': PARENT_SHA, 'catalog_count': len(catalog['entries']),
        'status_counts': catalog['wp04_summary'],
        'controls': len(controls), 'passed': sum(c['passed'] for c in controls),
        'cycles': cycles, 'regression': ref(evidence/'final_regression.json',root),
        'limits': ['No complete PEP 8 or PEP 257 certification',
                   'No new C implementation or src promotion',
                   'Hunspell generation unqualified',
                   'Native headers absent at inspected paths',
                   'Orchestration scripts use integrated regression; '
                   'TDD cycles cover specific new contracts'],
        'next': 'WP05', 'linguistic_capabilities': 'prepared_for_wp06',
    }
    write_json(evidence / 'summary.json', report)
    # Conserva la primera medición; remite copias idénticas a su ruta canónica.
    initial = root / 'evidence/engineering/wp04_initial'
    duplicates = []
    for file in sorted(initial.glob('*')):
        target = evidence / file.name
        if file.is_file() and target.is_file() and file.read_bytes() == target.read_bytes():
            duplicates.append({'initial': file.relative_to(root).as_posix(),
                               'canonical': ref(target, root)})
            file.unlink()
    write_json(initial / 'identical_members.json', duplicates)
    plan = root / 'docs/engineering/wp06_preparation.md'
    plan.write_text(
        '# Preparación de capacidades lingüísticas — WP06\n'
        '\n'
        'Autoridad: `linguistic_capabilities_plan.md` (WP06-L01–L11).\n'
        '\n'
        '| Capacidad | Evidencia de WP04 | Disposición |\n'
        '|---|---|---|\n'
        '| RLA-ES | `linguistic_resources.json`; '
        '`supplement/rla_source_observations.json` | Caracterizar extraer.c; '
        'reproducir C17/GNU89; adaptar copia solo con TDD y justificación |\n'
        '| Hunspell | Tres parejas, 66,663/59,093/58,263 entradas; análisis y '
        'raíces; generación vacía en caso observado | Caracterizar generación '
        'y afijos; no modificar originales |\n'
        '| ICU | Control histórico y control ASan/UBSan | Investigar '
        'normalización, regiones, límites y equivalencias según necesidad |\n'
        '| eSpeak | 275 archivos identificados, voces, CLI fonética | '
        'Investigar contratos, ABI y recursos; comprobar datos reales antes de '
        'implementar |\n'
        '| PocketSphinx | 11 archivos, diccionario inglés | No asumir español '
        'de México ni reconocimiento nativo cualificado |\n'
        '| Pyphen | Separación genérica es; no es_MX específico | No declarar '
        'cualificación regional |\n'
        '\n'
        'Los resultados están bajo `evidence/engineering/wp04/`. No se '
        'introdujo código C\n'
        'nuevo ni se redistribuyeron binarios del sistema. Las fuentes RLA-ES '
        'y los\n'
        'recursos Hunspell originales siguen preservados. La revisión de '
        'licencias para\n'
        'redistribución de adaptaciones sigue abierta. WP06 exige brecha '
        'demostrada,\n'
        'contrato, TDD y pruebas de integración antes de promover una '
        'implementación.\n',
        encoding='utf-8')
    docs = root / 'docs/utilities/CHANGELOG.md'
    with docs.open('a',encoding='utf-8') as stream:
        stream.write('\n## 0.3.3-wp04\n\n76 fichas recuperadas; 21 nuevas; '
                     '97 registros. 25 controles focalizados satisfactorios. '
                     'Estados históricos preservados.\n')
    docs = root / 'docs/utilities/README.md'
    with docs.open('a',encoding='utf-8') as stream:
        stream.write('\nWP04: consultar `catalog.json`, campo `wp04`, para '
                     'estado observado y evidencia. Los campos anteriores '
                     'conservan su alcance histórico.\n')
    checkpoint = read_json(root / 'checkpoint.json')
    implementation = checkpoint['implementation']
    implementation.update({'checkpoint_label': REVISION,
        'completed_scope': 'WP01-WP04; qualification limited',
        'next_package': 'WP05', 'wp04_status': 'completed_limited',
        'wp04_evidence': EVIDENCE, 'utility_catalog_count': 97,
        'wp04_controls': 25, 'wp04_tdd': cycles,
        'wp06_preparation': 'docs/engineering/wp06_preparation.md'})
    implementation['completed_packages'].append('WP04')
    write_json(root / 'checkpoint.json', checkpoint)
    releases = read_json(root / 'history/releases.json')
    releases.append({'filename': parent.name, 'sha256': PARENT_SHA,
                     'bytes': len(data), 'embedded': False,
                     'availability': 'verified_at_wp04', 'package': 'WP03'})
    write_json(root / 'history/releases.json', releases)
    workspace = root / '.agents/workspace/tool-qualification'
    (workspace / 'README.md').write_text('# tool-qualification\n\nWP04 '
        'completado con alcance limitado. Continuar WP05. Capacidades '
        'lingüísticas adicionales en WP06.\n',encoding='utf-8')
    write_json(workspace/'manifest.json',{'task_id':'tool-qualification',
        'result':ref(evidence/'summary.json',root), 'recovery':'recovery.json',
        'provenance':'WP04 local execution; historical evidence retained'})
    write_json(workspace/'recovery.json',{'task_id':'tool-qualification',
        'status':'completed_limited','next':'WP05','checkpoint':'checkpoint.json',
        'linguistic_preparation':'docs/engineering/wp06_preparation.md'})
    (root / 'README.md').write_text('''# TTQA — 0.3.3-wp04

Punto de recuperación de la implementación 0.3.4. WP01–WP04 publicados.
Siguiente paquete WP05: generalización incremental de código con TDD.

- `checkpoint.json`: estado recuperable; PC03 permanece abierto.
- `docs/utilities/catalog.json`: 97 fichas; campo `wp04` para estados actuales.
- `evidence/engineering/wp04/`: censo, 25 controles y resultados.
- `docs/engineering/wp06_preparation.md`: preparación lingüística WP06.
- `tools/qualification/`: código utilizado; `tests/qualification/`: pruebas.

Reproducción desde raíz, en directorios nuevos:

```bash
python -B -m tools.qualification.qualify_wp04 /tmp/ttqa-wp04-new
python -B -m tools.qualification.supplement_wp04 /tmp/ttqa-wp04-supplement-new
python -B -m pytest -q -p no:cacheprovider tests/inspection tests/qualification
```

No se promovió código a src ni se alteraron candidatos de traducción.
No se incluye un ZIP acumulativo anterior dentro de esta publicación.
''',encoding='utf-8')
    dispositions = []
    for name, content in original.items():
        current = root / name
        if not current.is_file():
            raise ValueError(f'Missing parent file: {name}')
        same = current.read_bytes() == content and name != 'manifest.json'
        target = current if same else root / HISTORY / name
        if not same:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(content)
        if target.read_bytes() != content:
            raise ValueError(f'Parent disposition mismatch: {name}')
        dispositions.append({'path':name,'sha256':digest(content),
            'disposition':'retained' if same else 'historical',
            'target':target.relative_to(root).as_posix()})
    write_json(evidence/'parent_disposition.json',dispositions)
    protected = ('production/', 'inventory/', 'sources/', 'resources/')
    if any(x['disposition'] != 'retained' for x in dispositions
           if x['path'].startswith(protected)):
        raise ValueError('Project content changed unexpectedly')
    info = publish_tree(root, output, REVISION)
    info.update({'parent_files_verified': len(dispositions),
                 'retained':sum(x['disposition']=='retained' for x in dispositions),
                 'historical':sum(x['disposition']=='historical' for x in dispositions),
                 'catalog_count':97, 'functional_controls':25,
                 'status_counts':catalog['wp04_summary'],
                 'regression_stdout':tests['stdout']})
    return info


def main() -> None:
    """Ejecuta el cierre sobre el directorio preparado de WP04."""
    parser = argparse.ArgumentParser(description='Finalize WP04 checkpoint')
    parser.add_argument('root', type=Path)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = finalize(args.root.resolve(), args.parent, args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f'WP04 publication failed: {error}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
