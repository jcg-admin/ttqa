"""Clasifica y conserva resultados del censo sin promover código automáticamente."""

import json
import sys
from collections import defaultdict
from pathlib import PurePosixPath

from tools.inspection.code_inventory import (
    CONFIG_LANGUAGES,
    classify_origin,
    digest,
    module_suffix,
)


# Asociaciones recuperadas de los artefactos históricos, no nuevas ejecuciones.
# Cada entrada conserva su alcance y debe contrastarse antes de la promoción.
DIRECT = {
    'tools/hunspell_native.py': (
        'reusable_candidate', 'qualified_limited',
        'src/linguistics/hunspell.py',
        ('evidence/qualification.json', 'evidence/regressions.log',
         'evidence/reorganization/regressions.json'),
        'Reconocimiento, sugerencias, análisis y raíces; generación no cualificada.'),
    'tools/verify.py': (
        'reusable_candidate', 'reference_implementation',
        'src/persistence/integrity.py', ('evidence/qualification_summary.json',),
        'Verificación de manifiestos; contrastar contratos y seguridad de rutas.'),
    'tools/export_exchange.py': (
        'reusable_candidate', 'qualified_limited', 'src/evaluation/exchange.py',
        ('evidence/reorganization/regressions.json',
         'evidence/reorganization/verification.json'),
        'Reconstrucción de dos contratos históricos; parametrizar proyecto.'),
    'tools/receive.py': (
        'reusable_candidate', 'qualified_limited', 'src/evaluation/intake.py',
        ('evidence/receiver_tests.json', 'evidence/reorganization/regressions.json'),
        'Validación contractual del lote 001, sin aceptación semántica.'),
    'tools/qualify_es_mx.py': (
        'qualification_tool', 'qualified_limited', 'tools/qualification/',
        ('evidence/resource_inventory.json', 'evidence/qualification.json',
         'evidence/orthographic_audit.json', 'evidence/regressions.log'),
        'Separar auditoría reutilizable de selección y cualificación de diccionarios.'),
    'tools/qualify.py': (
        'qualification_tool', 'qualified_limited', 'tools/qualification/',
        ('evidence/qualification_summary.json', 'evidence/retrieval_controls.json',
         'evidence/hunspell.json', 'evidence/unicode.json',
         'evidence/pdf_census.json', 'evidence/context_retrieval.json'),
        'Experimentos acotados, no interfaces generales.'),
    'tools/icu.c': (
        'qualification_tool', 'qualified_limited', 'tools/qualification/native/',
        ('evidence/native_build.md', 'evidence/icu.log'),
        'Prueba C de ICU; no biblioteca propia de producción.'),
    'tools/test_hunspell_native.py': (
        'test', 'qualified_limited', 'tests/',
        ('evidence/regressions.log', 'evidence/reorganization/regressions.json'),
        'Pruebas históricas del adaptador y auditoría.'),
    'tools/test_receive.py': (
        'test', 'qualified_limited', 'tests/contracts/',
        ('evidence/receiver_tests.json', 'evidence/reorganization/regressions.json'),
        'Controles sintéticos de recepción.'),
    'tools/verify_structures.py': (
        'project_specific', 'qualified_limited', 'projects/babok/',
        ('evidence/structural_source_checks.json',
         'evidence/reorganization/regressions.json'),
        'Controles de unidades específicas; evaluar extracción de invariantes comunes.'),
    'tools/legacy/build.py': (
        'historical', 'historical', 'tools/legacy/',
        ('evidence/summary.json', 'inventory/blocks.json'),
        'Constructor histórico; rescatar extracción e inventario con caracterización.'),
    'tools/legacy/build020.py': (
        'historical', 'historical', 'tools/legacy/',
        ('evidence/controls.json', 'history/revisions/0.2.0/manifest.json'),
        'Producción histórica; no ejecutar sobre el estado activo.'),
    'tools/legacy/enrich.py': (
        'historical', 'historical', 'tools/legacy/',
        ('evidence/summary.json', 'production/formal_terminology.json'),
        'Constructor histórico de inventario y contratos.'),
    'tools/build_wp01_checkpoint.py': (
        'maintenance_tool', 'qualified_limited', 'tools/maintenance/',
        ('evidence/engineering/baseline/baseline_verification.json',
         'evidence/engineering/baseline/disposition.json'),
        'Publicación de WP01; separar integridad general de la revisión específica.'),
    'tools/complete.py': (
        'maintenance_tool', 'historical', 'tools/legacy/',
        ('evidence/reorganization/verification.json',
         'evidence/reorganization/regressions.json'),
        'Consolidación histórica de la revisión 0.3.3.'),
    'tools/consolidate_archives.py': (
        'maintenance_tool', 'historical', 'tools/legacy/',
        ('evidence/consolidation_provenance.json',),
        'Consolidación histórica 0.3.2; no recuperar ZIP redundantes.'),
    'tools/reorganize.py': (
        'maintenance_tool', 'historical', 'tools/legacy/',
        ('evidence/reorganization/verification.json', 'history/changes.json'),
        'Migración de una versión particular.'),
    'tools/finalize.py': (
        'maintenance_tool', 'historical', 'tools/legacy/',
        ('history/revisions/0.3.1/manifest.json',),
        'Publicación 0.3.1; no ejecutar sobre el estado vigente.'),
    'tools/update_records.py': (
        'maintenance_tool', 'historical', 'tools/legacy/',
        ('evidence/resource_inventory.json',
         'history/revisions/0.3.1/manifest.json'),
        'Actualización histórica de registros y fichas.'),
    'history/revisions/0.1.0/tools/finalize.py': (
        'historical', 'historical', 'history/revisions/0.1.0/',
        ('evidence/qualification_summary.json',),
        'Constructor histórico preservado; no sustituye los controles vigentes.'),
    'production/chapter-01/translate_chapter.py': (
        'project_specific', 'experimental', 'projects/babok/',
        ('production/chapter-01/layout_controls.json',
         'production/chapter-01/render_verification.json'),
        'Texto candidato y composición de capítulo 1; no generalizar sus datos.'),
    'recovered/p24_work_intake_and_evidence/intake/receive_evaluation.py': (
        'reusable_candidate', 'qualified_limited', 'src/evaluation/intake.py',
        ('evidence/p24_receipt/intake_receipt.json',
         'evidence/exchange_replay/test_results.json'),
        'Receptor histórico P24; reconciliar con el contrato del lote 001.'),
    'recovered/p24_work_intake_and_evidence/tests/check_exchange.py': (
        'test', 'qualified_limited', 'tests/contracts/',
        ('evidence/exchange_replay/test_results.json',),
        'Pruebas de recepción de la definición P24.'),
    'recovered/ttqa_140_evidence/experiments/contrast_evaluator.py': (
        'experimental', 'qualified_limited', 'tools/qualification/',
        ('recovered/ttqa_140_evidence/evidence/contrast_observed_v2.json',
         'recovered/ttqa_140_evidence/evidence/holdout_observed_v2.json',
         'recovered/ttqa_140_evidence/evidence/limit_observed_v2.json'),
        'Reglas de contraste acotadas; no equivalen a inferencia semántica.'),
    'recovered/ttqa_140_evidence/experiments/contrast_evaluator_v1.py': (
        'historical', 'historical', 'tools/legacy/',
        ('recovered/ttqa_140_evidence/evidence/contrast_observed.json',),
        'Versión histórica de las reglas de contraste.'),
    'recovered/ttqa_140_evidence/experiments/definition_check.py': (
        'project_specific', 'experimental', 'projects/babok/',
        ('recovered/ttqa_140_evidence/evidence/p24_definition_checks.json',),
        'Controles focalizados de P24, no veredicto general.'),
    'recovered/ttqa_140_evidence/experiments/destination_pilot.py': (
        'experimental', 'qualified_limited', 'tools/qualification/',
        ('evidence/destination_replay/pilot_results.json',
         'recovered/ttqa_140_evidence/evidence/pilot_results.json'),
        'Reconstrucción parcial de tabla e índice; parametrizar antes de reutilizar.'),
    'recovered/ttqa_140_evidence/experiments/gp05_pilot.py': (
        'experimental', 'qualified_limited', 'tools/qualification/',
        ('recovered/ttqa_140_evidence/evidence/gp05_results.json',),
        'Ensayos focalizados de GP05.'),
    'recovered/ttqa_140_evidence/experiments/resume_pilot.py': (
        'reusable_candidate', 'qualified_limited', 'src/continuity/',
        ('evidence/context_replay',
         'recovered/ttqa_140_evidence/evidence/recovered_a19.json'),
        'Recuperación de A19 con identidad y dependencias; desacoplar casos.'),
}


def historical_evidence(paths, by_path):
    """Vincula únicamente resultados presentes y conserva ausencias."""
    refs = []
    missing = []
    for path in paths:
        if path in by_path:
            refs.append({'path': path, 'sha256': by_path[path].sha256,
                         'status': 'historical_not_reexecuted'})
        else:
            missing.append(path)
    return refs, missing


def disposition(entry, by_path):
    """Propone una disposición por ocurrencia sin modificar código histórico."""
    path = entry.path
    origin = classify_origin(path)
    canonical = sorted(item.path for item in by_path.values()
                       if item.depth == 0 and item.language == entry.language
                       and item.path != path and item.sha256 == entry.sha256)
    hint = None
    evidence = ()
    scope = 'Inspección estática; sin nueva cualificación funcional.'
    if origin in ('third_party', 'third_party_resource'):
        classification, maturity, action = ('third_party', 'recovered',
                                             'retain_external_source')
        scope = 'Conservar distribución, procedencia y licencia; no promover.'
        if 'rla-es-master.zip!/' in path:
            evidence = ('evidence/resource_inventory.json',)
    elif origin == 'gi05':
        classification, maturity, action = ('historical', 'historical',
                                             'retain_archive_member')
        prefix = path.split('!/', 1)[0] + '!/'
        relative = path.split('!/', 1)[1]
        if relative.startswith('iteration-'):
            folder = relative.split('/', 1)[0]
            evidence = (prefix + folder + '/summary.json',)
        else:
            evidence = (prefix + 'summary.json', prefix + 'controls.json')
        scope = 'Antecedente GI05; resultados no atribuidos a TTQA.'
    elif entry.depth:
        classification, maturity, action = ('historical', 'historical',
                                             'retain_archive_member')
        if canonical and canonical[0] in DIRECT:
            evidence = DIRECT[canonical[0]][3]
        elif 'p24_evaluation_expediente.zip!/' in path:
            evidence = ('evidence/p24_comparison.json',)
        scope = 'Miembro original de evidencia; no segunda implementación activa.'
    elif path in DIRECT:
        classification, maturity, hint, evidence, scope = DIRECT[path]
        action = ('characterize_before_promotion'
                  if classification == 'reusable_candidate' else
                  'retain_and_review')
    elif entry.language in CONFIG_LANGUAGES:
        classification, maturity, action = ('configuration', 'recovered',
                                             'retain_and_review')
        hint = path
        scope = 'Declaración de configuración; disponibilidad no comprobada aquí.'
    else:
        classification, maturity, action = ('unresolved', 'recovered',
                                             'retain_and_review')
    refs, missing = historical_evidence(evidence, by_path)
    return {'path': path, 'sha256': entry.sha256, 'origin': origin,
            'classification': classification, 'maturity': maturity,
            'action': action, 'proposed_destination': hint,
            'canonical_candidates': canonical, 'scope': scope,
            'evidence_refs': refs, 'missing_evidence': missing,
            'qualification_status': 'not_reexecuted_in_wp02'}


def dependency_rows(reports):
    """Distingue importaciones estándar, internas candidatas y externas."""
    by_module = defaultdict(list)
    for report in reports:
        by_module[module_suffix(report['path'])].append(report['path'])
    rows = []
    for report in reports:
        for imp in report['imports']:
            root = imp['module'].split('.')[0]
            suffix = imp['module'].split('.')[-1]
            candidates = sorted(by_module[suffix])
            if imp['level']:
                category = 'relative_candidate'
            elif root in sys.stdlib_module_names:
                category = 'standard_library'
            elif candidates:
                category = 'internal_candidate'
            else:
                category = 'external_or_unresolved'
            rows.append({'path': report['path'], **imp, 'category': category,
                         'candidate_paths': candidates,
                         'status': 'static_not_runtime_verified'})
    return rows


def verify_disposition(root, original, replacements):
    """Comprueba que cada entrada original siga recuperable byte por byte."""
    rows = []
    for entry in original:
        path = entry['path']
        current = root / path
        action = 'retained'
        if path in replacements:
            current = root / replacements[path]
            action = 'superseded_preserved'
        if not current.is_file():
            raise ValueError(f'Original content missing: {path}')
        data = current.read_bytes()
        if len(data) != entry['bytes'] or digest(data) != entry['sha256']:
            raise ValueError(f'Original content changed: {path}')
        rows.append({**entry, 'action': action,
                     'recovery_path': current.relative_to(root).as_posix()})
    return rows


def write_json(path, value):
    """Persiste un artefacto nuevo y rechaza sobrescrituras."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
