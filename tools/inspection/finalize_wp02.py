"""Integra la evidencia de WP02 y publica el punto acumulativo recuperable."""

import argparse
import ast
import json
import sys
from pathlib import Path
from zipfile import ZipFile

from tools.inspection.code_inventory import digest, verify_manifest
from tools.inspection.census_reporting import verify_disposition, write_json
from tools.inspection.publication import preserve_and_replace, publish_tree


REVISION = '0.3.3-wp02'
PARENT_SHA = 'ca0a909194948e2855f65b6b56e61ee69658cf1238172d84b3bdfc748fde1540'
HISTORY = 'history/revisions/0.3.3-wp01'
EVIDENCE = 'evidence/engineering/code_inventory'
TDD = 'evidence/engineering/tdd'

# Las fichas describen capacidades ejercidas, no una cualificación exhaustiva.
UTILITIES = {
    'ast': ('python', 'Análisis estructural de fuentes Python sin importarlas.',
            'parse, NodeVisitor, unparse, dump, get_docstring',
            'python_analysis.json', 'qualified_limited',
            'No resuelve ejecución dinámica, tipos efectivos ni equivalencia.'),
    'tokenize': ('python', 'Identificación de la codificación declarada.',
                 'detect_encoding', 'python_analysis.json', 'qualified_limited',
                 'Solo se utiliza para decodificar fuentes antes del AST.'),
    'zipfile': ('python', 'Recuperación y publicación de ZIP y OXT.',
                'ZipFile, infolist, read, testzip, writestr, write',
                'expanded_inventory.json', 'qualified_limited',
                'Controlar duplicados, rutas, enlaces, CRC y límites de tamaño.'),
    'tarfile': ('python', 'Lectura de distribuciones lingüísticas TAR comprimidas.',
                'open, getmembers, extractfile, TarInfo.isfile',
                'expanded_inventory.json', 'qualified_limited',
                'No extraer automáticamente enlaces ni rutas no confiables.'),
    'tomllib': ('python', 'Lectura de requisitos declarados en pyproject.toml.',
                'loads', 'configuration.json', 'qualified_limited',
                'No instala ni resuelve dependencias.'),
    'unittest': ('python', 'Ejecución de pruebas de contrato RED/GREEN y regresión.',
                 'TestCase, discover, assertEqual, assertRaises, skipUnless',
                 '../tdd/refactor_regression.log', 'qualified_limited',
                 'No equivale a cobertura integral ni revisión independiente.'),
    'clang': ('commands', 'Análisis sintáctico de declaraciones C mediante AST.',
              '-std=c17, -std=gnu89, -fsyntax-only, -Xclang -ast-dump=json',
              'native_analysis.json', 'qualified_limited',
              'No enlaza ni ejecuta. GNU89 se usó por una incompatibilidad C17.'),
    'pathlib': ('python', 'Identidad de rutas y localizadores de evidencia.',
                'Path, PurePosixPath, relative_to, is_relative_to, read_bytes',
                'original_inventory.json', 'functional_transitive',
                'Separar rutas físicas de localizadores de archivo anidado.'),
    'json': ('python', 'Serialización de informes, manifiestos y metadatos.',
             'loads, load, dumps, dump', 'summary.json',
             'functional_transitive', 'No sustituye validación de esquemas.'),
    'io': ('python', 'Lectura de archivos comprimidos desde bytes inalterados.',
           'BytesIO', 'expanded_inventory.json', 'functional_transitive',
           'Los límites del lector son responsabilidad del consumidor.'),
    're': ('python', 'Detección heurística de literales y directivas.',
           'match, search, fullmatch', 'coupling.json',
           'functional_transitive', 'Coincidencias no prueban acoplamiento.'),
    'collections': ('python', 'Agrupación y conteo de ocurrencias.',
                    'Counter, defaultdict', 'duplicates.json',
                    'functional_transitive', 'Distinguir ocurrencias y contenidos.'),
    'dataclasses': ('python', 'Representación inmutable de entradas censadas.',
                    'dataclass(frozen=True)', 'files.json',
                    'functional_transitive', 'No valida automáticamente los tipos.'),
    'stat': ('python', 'Identificación de enlaces en metadatos ZIP.',
             'S_ISLNK', 'archive_issues.json', 'functional_transitive',
             'Los miembros especiales requieren tratamiento explícito.'),
    'shutil': ('python', 'Localización de Clang en el entorno.',
               'which', 'environment.json', 'functional_transitive',
               'Localizar un ejecutable no demuestra su funcionalidad.'),
    'tempfile': ('python', 'Aislamiento temporal de fuentes C y pruebas.',
                 'TemporaryDirectory', 'native_analysis.json',
                 'functional_transitive', 'No sustituye persistencia de evidencia.'),
    'sys': ('python', 'Identificación de versión y módulos estándar.',
            'version, stdlib_module_names', 'dependencies.json',
            'functional_transitive', 'La clasificación depende del intérprete.'),
    'argparse': ('python', 'Contratos CLI de inspección y publicación.',
                 'ArgumentParser, add_argument, parse_args, exit',
                 '../tdd/inventory_runner/real_run.log',
                 'functional_transitive', 'El consumidor valida sus entradas.'),
    'platform': ('python', 'Registro de la plataforma observada.',
                 'platform', 'environment.json', 'functional_transitive',
                 'No demuestra compatibilidad en otros sistemas.'),
    'os': ('python', 'Publicación sin reemplazar un ZIP previamente existente.',
           'link', '../tdd/wp02_publication/green.log',
           'functional_transitive', 'El enlace duro exige soporte del sistema.'),
}


def json_bytes(value):
    """Serializa una revisión con codificación explícita."""
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def reference(root, path):
    """Relaciona una ruta existente con su identidad actual."""
    data = (root / path).read_bytes()
    return {'path': path, 'bytes': len(data), 'sha256': digest(data)}


def update_file(root, path, content, replacements):
    """Conserva el archivo original antes de actualizar una autoridad."""
    if isinstance(content, str):
        content = content.encode('utf-8')
    replacements[path] = preserve_and_replace(root, path, content, HISTORY)


def utility_fiches(root, replacements):
    """Amplía el catálogo con el alcance demostrado durante el censo."""
    catalog_path = 'docs/utilities/catalog.json'
    catalog = json.loads((root / catalog_path).read_text())
    existing = {row['id'] for row in catalog['entries']}
    added = []
    for name, values in UTILITIES.items():
        group, purpose, interfaces, result, status, limitations = values
        uid = f'{group}/{name}'
        if uid in existing:
            continue
        path = f'docs/utilities/{uid}.md'
        evidence = (Path(EVIDENCE) / result).as_posix()
        # Normaliza únicamente el localizador documental, no los datos fuente.
        evidence = (root / evidence).resolve().relative_to(root.resolve()).as_posix()
        if not (root / evidence).is_file():
            raise ValueError(f'Utility evidence missing: {evidence}')
        version = '17.0.0' if name == 'clang' else sys.version.split()[0]
        location = ('/usr/local/swift/usr/bin/clang' if name == 'clang'
                    else 'Python standard library')
        text = f'''# {name}

**ID:** `{uid}`  
**Revisión TTQA:** {REVISION}  
**Estado:** `{status}`

## Identificación

Versión observada: {version}. Alcance: WP02, censo del código.

## Propósito y aplicación

{purpose}

## Ubicación y procedencia

`{location}`. Identidad del entorno en `{EVIDENCE}/environment.json`.

## Dependencias

Intérprete Python y sistema local; Clang requiere los encabezados de la
plataforma para analizar fuentes que los incluyen.

## Interfaces, configuración y uso

`{interfaces}`.

## Integración

`tools/inspection/code_inventory.py`, `census_reporting.py`,
`inventory_runner.py` o `publication.py`, según la responsabilidad.

## Ejemplo de reproducción

Desde la raíz, `python -m unittest discover -s tests/inspection -v`.
Para el censo real, `python -m tools.inspection.inventory_runner PARENT.zip OUTPUT`.

## Contratos

Conservar identidad de entrada, resultados localizados y diagnósticos.
La cualificación se limita al comportamiento utilizado en WP02.

## Pruebas funcionales

Consultar `{evidence}` y `{TDD}/refactor_regression.log`.
`functional_transitive` indica uso integrado, no una batería individual.

## Restricciones y limitaciones

{limitations}

## Licenciamiento

Se registra la procedencia de la herramienta local; no se redistribuye su
binario. La revisión legal de futuras distribuciones queda pendiente.

## Evidencia y recuperación

- `{evidence}`
- `{EVIDENCE}/environment.json`
- `{TDD}/manifest.json`

## Disposición

Reutilizar únicamente las capacidades verificadas; revisar nuevos requisitos
antes de promoverlas a una implementación general.
'''
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('x', encoding='utf-8') as stream:
            stream.write(text)
        catalog['entries'].append({
            'id': uid, 'path': path, 'version': version, 'status': status,
            'evidence': [], 'ttqa_revision': REVISION, 'ttqa_status': status,
            'ttqa_purpose': purpose, 'ttqa_evidence': [evidence],
            'ttqa_priority': 'WP02; scope limited to observed behavior',
            'current_version': version, 'current_location': location,
        })
        added.append((uid, status, evidence))
    catalog['ttqa_revision'] = REVISION
    catalog['additional_count'] = len(catalog['entries']) - catalog['historical_count']
    update_file(root, catalog_path, json_bytes(catalog), replacements)
    index = 'docs/utilities/README.md'
    table = '\n\n## TTQA WP02 — censo estructural\n\n'
    table += '| Recurso | Estado | Evidencia |\n|---|---|---|\n'
    for uid, status, result in added:
        table += f'| [{uid}]({uid}.md) | {status} | `{result}` |\n'
    update_file(root, index, (root / index).read_text() + table, replacements)
    changelog = 'docs/utilities/CHANGELOG.md'
    note = f'\n\n## {REVISION}\n\n'
    note += (f'Se agregaron {len(added)} fichas sobre recursos usados en WP02. '
             'Las 56 fichas previas y sus estados se conservan. '
             'No se declaran capacidades generales no probadas.\n')
    update_file(root, changelog, (root / changelog).read_text() + note,
                replacements)
    return len(catalog['entries'])


def tdd_evidence(root):
    """Relaciona pruebas, revisiones conservadas y códigos de salida."""
    files = sorted(p for p in (root / TDD).rglob('*')
                   if p.is_file() and p.name != 'manifest.json')
    source_files = sorted((root / 'tools/inspection').glob('*.py'))
    test_files = sorted((root / 'tests/inspection').glob('*.py'))
    cycles = [
        ('code_inventory', 'red.exitcode', 'green.exitcode'),
        ('code_inventory', 'extension_red.exitcode', 'extension_green.exitcode'),
        ('census_reporting', 'red.exitcode', 'green.exitcode'),
        ('inventory_runner', 'red.exitcode', 'green.exitcode'),
        ('wp02_publication', 'red.exitcode', 'green.exitcode'),
    ]
    checks = []
    for folder, red, green in cycles:
        location = root / TDD / folder
        red_code = int((location / red).read_text())
        green_code = int((location / green).read_text())
        if red_code == 0 or green_code != 0:
            raise ValueError(f'TDD cycle invalid: {folder}')
        checks.append({'mechanism': folder, 'red': red_code,
                       'green': green_code, 'status': 'observed'})
    final_log = (root / TDD / 'refactor_regression.log').read_text()
    if ('Ran 24 tests' not in final_log or not final_log.rstrip().endswith('OK')
            or int((root / TDD / 'refactor_regression.exitcode').read_text()) != 0):
        raise ValueError('Refactor regression not verified')
    replay = json.loads((root / TDD / 'census_replay_comparison.json').read_text())
    if len(replay) != 23 or not all(row['byte_identical'] for row in replay):
        raise ValueError('Census replay not verified')
    write_json(root / TDD / 'manifest.json', {
        'cycles': checks, 'final_tests': 24, 'final_exit_code': 0,
        'replayed_reports': 23, 'byte_identical_reports': 23,
        'files': [reference(root, p.relative_to(root).as_posix()) for p in files],
        'source_and_tests': [reference(root, p.relative_to(root).as_posix())
                             for p in source_files + test_files],
        'limitations': [
            'Initial test snapshot reconstructed from the recorded extension patch; '
            'its hash was not recorded before the initial RED run.',
            'Historical functional tests were not rerun in WP02.',
            'New inspection and publication contracts tested; no general coverage claim.',
        ],
    })


def style_report(root):
    """Comprueba sintaxis y límites de línea del código nuevo, sin certificarlos."""
    files = sorted((root / 'tools/inspection').glob('*.py'))
    files += sorted((root / 'tests/inspection').glob('*.py'))
    rows = []
    for path in files:
        text = path.read_text()
        tree = ast.parse(text)
        missing = [node.name for node in ast.walk(tree)
                   if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                        ast.ClassDef)) and not ast.get_docstring(node)]
        rows.append({'path': path.relative_to(root).as_posix(),
                     'syntax': 'pass', 'lines_over_79': sum(
                         len(line) > 79 for line in text.splitlines()),
                     'lines_over_99': [i for i, line in
                                       enumerate(text.splitlines(), 1) if len(line) > 99],
                     'missing_docstrings': missing})
    write_json(root / EVIDENCE / 'engineering_style.json', {
        'files': rows, 'syntax_all_pass': True,
        'full_pep8_pep257_certification': False,
        'scope': 'AST syntax, docstrings and line lengths; no full style analyzer',
    })


def finalize(root, parent, output):
    """Cierra WP02 tras comprobar los resultados y preservar el expediente padre."""
    parent_data = parent.read_bytes()
    if digest(parent_data) != PARENT_SHA or verify_manifest(parent_data) != 467:
        raise ValueError('WP01 parent identity mismatch')
    original = json.loads((root / EVIDENCE / 'original_inventory.json').read_text())
    if len(original) != 468:
        raise ValueError('Original census population mismatch')
    with ZipFile(parent) as archive:
        for row in original:
            data = archive.read(row['path'])
            if digest(data) != row['sha256'] or len(data) != row['bytes']:
                raise ValueError(f'Parent census mismatch: {row["path"]}')
    verify_disposition(root, original, {})
    summary = json.loads((root / EVIDENCE / 'summary.json').read_text())
    if (summary['archive_issues'] or summary['code_and_configuration_occurrences'] != 105
            or summary['python']['parse_status'] != {'parsed': 49}):
        raise ValueError('Census closure criteria not satisfied')
    replacements = {}
    tdd_evidence(root)
    style_report(root)
    utility_count = utility_fiches(root, replacements)
    checkpoint = json.loads((root / 'checkpoint.json').read_text())
    pc03 = checkpoint['pc03'].copy()
    accepted = checkpoint['accepted_memory_count']
    checkpoint['implementation'].update({
        'checkpoint_label': REVISION,
        'completed_scope': 'WP01 verified; WP02 static code census completed',
        'completed_packages': ['WP01', 'WP02'], 'next_package': 'WP03',
        'wp02_evidence': EVIDENCE, 'wp02_tdd': TDD,
        'wp02_status': 'completed_limited', 'code_promoted': 0,
        'historical_functional_tests': 'not_reexecuted_in_wp02',
        'utility_catalog_count': utility_count,
    })
    checkpoint['implementation']['publication_policy'] = (
        'publish each package before next package; no nested historical releases')
    update_file(root, 'checkpoint.json', json_bytes(checkpoint), replacements)
    readme = '''# TTQA — punto de recuperación 0.3.3-wp02

Objetivo de la implementación: 0.3.4. WP01 recuperó la línea base y WP02
realizó el censo estructural. El próximo paquete es WP03 — E10 y TDD.
No existe aún una promoción de código a `src/` en este expediente.

## Recuperación

1. Verificar `manifest.json` con la utilidad de publicación o `tools/verify.py`.
2. Leer `checkpoint.json` y `.agents/README.md`.
3. Consultar `.agents/workspace/code-inventory/` y
   `docs/reports/code_inventory_wp02.md`.
4. Revisar `evidence/engineering/code_inventory/summary.json`, `disposition.json`
   y `symbol_disposition.json` antes de elegir mecanismos para WP05.
5. No modificar traducciones, veredictos, PT05, PC03 ni memoria aceptada por la
   reorganización. WP03 es la siguiente frontera, no un cierre metodológico.

## Reproducción

Desde la raíz, `python -m unittest discover -s tests/inspection -v`.
Para reproducir el censo congelado, usar el ZIP WP01 publicado como entrada:
`python -m tools.inspection.inventory_runner PARENT.zip NEW_OUTPUT_DIR`.
El directorio de salida debe ser nuevo. El ZIP padre no se vuelve a anidar.

Los 23 resultados del censo se reprodujeron byte por byte después del refactor.
Los registros históricos se conservan; sus pruebas funcionales no se
reejecutaron durante WP02. Las copias externas de publicaciones anteriores
mantienen sus identidades en `history/releases.json`.
'''
    update_file(root, 'README.md', readme, replacements)
    releases_path = 'history/releases.json'
    releases = json.loads((root / releases_path).read_text())
    releases.append({'filename': parent.name, 'bytes': len(parent_data),
                     'sha256': PARENT_SHA, 'availability': 'verified_at_wp02',
                     'embedded': False, 'package': 'WP01'})
    update_file(root, releases_path, json_bytes(releases), replacements)
    workspace = '.agents/workspace/code-inventory'
    (root / workspace).mkdir(parents=True, exist_ok=False)
    (root / workspace / 'README.md').write_text(
        '# Censo estructural WP02\n\nEstado: `completed_limited`. '
        'Población congelada: WP01. Resultado: censo y disposición propuesta; '
        'no promoción funcional. Continuar con WP03.\n', encoding='utf-8')
    (root / workspace / 'assignment.md').write_text('''# Asignación — code-inventory

- Role: research, knowledge-management, QA técnico en la misma sesión.
- Task ID: code-inventory.
- Objective: censar código, dependencias y evidencia del expediente WP01.
- Scope: WP02-A01–WP02-A13; no modificar las traducciones.
- Authorities: E10 existente; `.agents/context/common.md`; plan 0.3.4.
- Dependencies: WP01 verificado y Python; Clang para censo C.
- Allowed operations: inspección estática, pruebas TDD propias y persistencia.
- Write scope: informes WP02, herramientas de inspección y documentación.
- Constraints: no ejecutar código histórico ni de terceros; conservar identidad.
- Acceptance criteria: cobertura del censo, disposición, pruebas, manifiesto.
- Evidence: `evidence/engineering/code_inventory/` y `evidence/engineering/tdd/`.
- Reviewer: controles ejecutados en la misma sesión, sin independencia afirmada.
- Continuation: WP03, formalización E10 y TDD.
''', encoding='utf-8')
    write_json(root / workspace / 'recovery.json', {
        'task_id': 'code-inventory', 'status': 'completed_limited',
        'package': 'WP02', 'next_package': 'WP03', 'checkpoint': 'checkpoint.json',
        'remaining': ['characterize reusable candidates', 'formalize E10 and TDD',
                      'generalize code in WP05', 'historical regressions in WP07/WP12'],
    })
    refs = [f'{EVIDENCE}/summary.json', f'{EVIDENCE}/disposition.json',
            f'{EVIDENCE}/symbol_disposition.json', f'{TDD}/manifest.json']
    write_json(root / workspace / 'manifest.json', {
        'task_id': 'code-inventory', 'status': 'completed_limited',
        'input_sha256': PARENT_SHA,
        'references': [reference(root, p) for p in refs],
        'recovery': 'recovery.json',
    })
    wi = '.agents/workspace/README.md'
    addition = ('\n| `code-inventory` | WP02 publicado: censo estático; '
                'continuar con WP03. |\n')
    update_file(root, wi, (root / wi).read_text() + addition, replacements)
    recovery = '.agents/workspace/implementation-recovery/recovery.json'
    update_file(root, recovery, json_bytes(checkpoint['implementation']), replacements)
    rr = '.agents/workspace/implementation-recovery/README.md'
    update_file(root, rr, (root / rr).read_text() +
                '\n## Actualización WP02\n\nCenso reproducido y publicado; '
                'retomar WP03 desde `checkpoint.json`.\n', replacements)
    # El manifiesto histórico del workspace conserva sus referencias originales.
    # Se añade una referencia a la frontera nueva mediante una revisión explícita.
    rm = '.agents/workspace/implementation-recovery/manifest.json'
    old = json.loads((root / rm).read_text())
    old['status'] = 'wp02_completed_limited'
    old['references'].append(reference(root, f'{EVIDENCE}/summary.json'))
    update_file(root, rm, json_bytes(old), replacements)
    report_path = root / 'docs/reports/code_inventory_wp02.md'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text('''# WP02 — Censo estructural y clasificación del código

## Alcance y resultados

Se analizaron 468 archivos directos del expediente WP01 y 1,039 miembros
regulares internos (13 contenedores comprimidos, sin incidencias). Se
identificaron 68 ocurrencias de código fuente y 37 de configuración técnica;
105 ocurrencias corresponden a 82 contenidos distintos.

Python: 49 ocurrencias (41 contenidos), 207 funciones, 25 métodos, 3 clases,
397 importaciones y 4,057 llamadas sintácticas; las 49 fuentes se analizaron
sin errores AST. No se declara resolución dinámica. 98 literales de ruta y
145 relacionados con el proyecto son candidatos heurísticos, no dependencias
confirmadas. El censo de C recuperó 7 definiciones en 7 ocurrencias; 6
análisis C17 y 1 GNU89. `extraer.c` requiere revisión por la declaración
faltante de `strncmp`; no se modificó código de terceros.

## Disposición y dependencias

13 grupos de contenido idéntico (23 copias adicionales) y 44 grupos AST de
símbolos iguales; nueve abarcan archivos de contenido diferente. Los
símbolos `digest`, `sha`, `sha256`, lectura/escritura JSON y `require` son
candidatos a caracterización, no equivalencia funcional acreditada.
Se identificaron seis archivos candidatos a reutilización: `tools/verify.py`,
`tools/hunspell_native.py`, `tools/export_exchange.py`, `tools/receive.py`,
`recovered/p24_work_intake_and_evidence/intake/receive_evaluation.py` y
`recovered/ttqa_140_evidence/experiments/resume_pilot.py`. La auditoría
ortográfica, extracción e inventario se investigarán como responsabilidades
extraíbles de los experimentos. No se promovió código durante WP02.

## Evidencia

Los 105 registros tienen disposición; 81 cuentan con referencias históricas
existentes, 24 se sustentan únicamente por identidad e inspección estática.
Las referencias son asociaciones de alcance, no pruebas nuevas. Se identifican
770 llamadas locales candidatas, 64 por importación y 3,223 no resueltas.
Las 24 pruebas de inspección/publicación pasan. Los 23 informes del censo se
reprodujeron byte por byte después del refactor.

## Límites

No se importaron ni ejecutaron los módulos históricos. Las fuentes no
Python/C y los archivos de configuración se inventariaron; su análisis
semántico completo no es parte de este resultado. No se inspeccionaron
fragmentos de código en Markdown ni ZIP externos de versiones antiguas.
La clasificación de símbolos hereda inicialmente el análisis del archivo;
requiere caracterización individual en WP05. La prueba C es sintáctica,
no prueba de enlace, ejecución ni seguridad de memoria. No se afirma
certificación integral PEP 8/257 ni evaluación independiente.

## Continuidad

WP03 formalizará E10, TDD y desarrollo C; WP05 seleccionará y caracterizará
mecanismos antes de promoverlos. PC03 y la memoria aceptada permanecen sin
modificación. Este expediente es acumulativo y no anida el ZIP de WP01.
''', encoding='utf-8')
    status = []
    names = [
        ('A01', 'inventory_languages', 'completed', 'files.json'),
        ('A02', 'python_ast', 'completed', 'python_analysis.json'),
        ('A03', 'classes_functions_methods', 'completed', 'functions.json'),
        ('A04', 'signatures_annotations', 'completed', 'methods.json'),
        ('A05', 'imports_dependencies', 'completed_limited', 'dependencies.json'),
        ('A06', 'c_declarations', 'completed_limited', 'native_analysis.json'),
        ('A07', 'coupling_literals', 'completed_limited', 'coupling.json'),
        ('A08', 'exact_duplicates', 'completed', 'duplicates.json'),
        ('A09', 'structural_candidates', 'completed_limited', 'duplicates.json'),
        ('A10', 'consumer_candidates', 'completed_limited', 'consumers.json'),
        ('A11', 'evidence_links', 'completed_limited', 'disposition.json'),
        ('A12', 'maturity_classification', 'completed_limited', 'disposition.json'),
        ('A13', 'proposed_disposition', 'completed_limited', 'symbol_disposition.json'),
    ]
    for number, name, state, result in names:
        status.append({'activity_id': 'WP02-' + number, 'name': name,
                       'status': state, 'evidence': f'{EVIDENCE}/{result}'})
    write_json(root / EVIDENCE / 'activity_status.json', status)
    # El manifiesto original se conserva antes de que publish_tree lo sustituya.
    previous_manifest = root / HISTORY / 'manifest.json'
    previous_manifest.parent.mkdir(parents=True, exist_ok=True)
    with previous_manifest.open('xb') as stream:
        stream.write((root / 'manifest.json').read_bytes())
    replacements['manifest.json'] = previous_manifest.relative_to(root).as_posix()
    disposition = verify_disposition(root, original, replacements)
    write_json(root / EVIDENCE / 'parent_disposition.json', disposition)
    retained = sum(row['action'] == 'retained' for row in disposition)
    write_json(root / EVIDENCE / 'closure.json', {
        'package': 'WP02', 'status': 'completed_limited',
        'parent_paths': len(disposition), 'verified_parent_paths': len(disposition),
        'retained': retained, 'superseded_preserved': len(disposition) - retained,
        'pc03': pc03, 'accepted_memory_count': accepted,
        'source_sha256': checkpoint['source_sha256'], 'utility_catalog_count': utility_count,
        'controls': {'EC01': 'pass', 'EC02': 'pass_with_scope',
                     'EC03': 'proposed_disposition_complete',
                     'EC04': 'pending_wp03', 'EC06': 'wp02_new_contracts_tested'},
        'next_package': 'WP03', 'no_historical_release_embedded': True,
    })
    if digest((root / 'sources/BABOK_Guide_v3.pdf').read_bytes()) != checkpoint['source_sha256']:
        raise ValueError('BABOK source identity mismatch')
    current = json.loads((root / 'checkpoint.json').read_text())
    if current['pc03'] != pc03 or current['accepted_memory_count'] != accepted:
        raise ValueError('Methodological state changed')
    # Ningún archivo original se pierde; la publicación se verifica nuevamente.
    info = publish_tree(root, output, REVISION)
    info.update({'parent_paths_verified': len(disposition), 'retained': retained,
                 'superseded_preserved': len(disposition) - retained,
                 'utility_catalog_count': utility_count, 'next_package': 'WP03'})
    return info


def main():
    """Ejecuta el cierre con diagnóstico técnico y estado distinto de cero."""
    parser = argparse.ArgumentParser(description='Publish WP02 checkpoint')
    parser.add_argument('root', type=Path)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = finalize(args.root.resolve(), args.parent.resolve(),
                          args.output.resolve())
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'WP02 publication failed: {error}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
