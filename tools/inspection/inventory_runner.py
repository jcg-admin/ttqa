"""Genera un censo reproducible desde un expediente original inalterado."""

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

from tools.inspection import code_inventory as census
from tools.inspection import census_reporting as reporting


def code_record(entry):
    """Distingue fuentes de código de sus configuraciones técnicas."""
    row = entry.record()
    row['kind'] = ('configuration' if entry.language in
                   census.CONFIG_LANGUAGES else 'source_code')
    row['role'] = 'code_or_build_configuration'
    return row


def declaration_records(reports, kind):
    """Recupera declaraciones con la identidad de su fuente."""
    return [dict(symbol, path=report['path'], file_sha256=report['sha256'])
            for report in reports for symbol in report['symbols']
            if symbol['kind'] == kind]


def field_records(reports, field):
    """Agrega localizadores de los elementos estáticos de cada archivo."""
    return [dict(row, path=report['path'], file_sha256=report['sha256'])
            for report in reports for row in report[field]]


def symbol_actions(symbols, dispositions):
    """Vincula cada declaración a una propuesta; no implica promoción."""
    lookup = {row['path']: row for row in dispositions}
    rows = []
    for symbol in symbols:
        origin = lookup[symbol['path']]
        rows.append({'id': symbol['id'], 'path': symbol['path'],
                     'qualified_name': symbol['qualified_name'],
                     'kind': symbol['kind'], 'line': symbol['line'],
                     'file_sha256': symbol['file_sha256'],
                     'classification': origin['classification'],
                     'maturity': origin['maturity'],
                     'proposed_destination': origin['proposed_destination'],
                     'action': origin['action'],
                     'scope': origin['scope'],
                     'evidence_refs': origin['evidence_refs'],
                     'disposition_basis': 'file_level_pending_symbol_review'})
    return rows


def config_records(entries):
    """Recupera declaraciones de dependencias, sin resolverlas ni instalarlas."""
    rows = []
    for entry in entries:
        if entry.language not in census.CONFIG_LANGUAGES:
            continue
        row = entry.record()
        row['status'] = 'identified_not_executed'
        if entry.language == 'toml':
            try:
                data = tomllib.loads(entry.data.decode('utf-8'))
                project = data.get('project', {})
                row['project_dependencies'] = project.get('dependencies', [])
                row['optional_dependencies'] = project.get(
                    'optional-dependencies', {})
                row['requires_python'] = project.get('requires-python')
                row['build_requires'] = data.get('build-system', {}).get(
                    'requires', [])
                row['status'] = 'parsed_not_resolved'
            except (UnicodeError, ValueError) as error:
                row['status'] = 'parse_error'
                row['diagnostic'] = str(error)
        elif entry.language == 'requirements':
            row['requirement_lines'] = [
                line.strip() for line in entry.data.decode(
                    'utf-8', errors='replace').splitlines()
                if line.strip() and not line.lstrip().startswith('#')]
        elif entry.language == 'json_configuration':
            try:
                data = json.loads(entry.data)
                row['dependencies'] = data.get('dependencies', {})
                row['dev_dependencies'] = data.get('devDependencies', {})
                row['status'] = 'parsed_not_resolved'
            except (UnicodeError, ValueError) as error:
                row['status'] = 'parse_error'
                row['diagnostic'] = str(error)
        rows.append(row)
    return rows


def test_records(reports, dispositions):
    """Identifica pruebas sintácticas y mecanismos de control históricos."""
    lookup = {row['path']: row for row in dispositions}
    rows = []
    for report in reports:
        role = lookup[report['path']]['classification']
        for symbol in report['symbols']:
            if symbol['kind'] not in ('function', 'method'):
                continue
            if (symbol['name'].startswith('test_')
                    or role == 'test'
                    or Path(report['path']).name.startswith(('test_', 'check_'))):
                rows.append({'path': report['path'], 'symbol_id': symbol['id'],
                             'name': symbol['qualified_name'],
                             'line': symbol['line'],
                             'kind': ('named_test' if symbol['name'].startswith(
                                 'test_') else 'test_helper_or_driver'),
                             'status': 'identified_not_reexecuted'})
    return rows


def python_metrics(reports):
    """Calcula métricas de ocurrencias, no instancias de ejecución."""
    counts = Counter(symbol['kind'] for report in reports
                     for symbol in report['symbols'])
    return {'files': len(reports),
            'unique_file_contents': len({r['sha256'] for r in reports}),
            'parse_status': dict(Counter(r['status'] for r in reports)),
            'classes': counts['class'], 'functions': counts['function'],
            'methods': counts['method'],
            'properties_accessors': sum(
                bool(s.get('property')) for r in reports for s in r['symbols']),
            'property_names': len({(r['path'], s['qualified_name'])
                                   for r in reports for s in r['symbols']
                                   if s.get('property')}),
            'attribute_assignments': sum(len(r['attributes']) for r in reports),
            'constant_assignments': sum(len(r['constants']) for r in reports),
            'import_occurrences': sum(len(r['imports']) for r in reports),
            'call_occurrences': sum(len(r['calls']) for r in reports),
            'coupling_candidates': dict(Counter(
                row['kind'] for r in reports for row in r['coupling']))}


def native_metrics(reports):
    """Resume únicamente declaraciones propias observadas mediante Clang."""
    counts = Counter(s['kind'] for r in reports for s in r['symbols'])
    return {'files': len(reports),
            'unique_file_contents': len({r['sha256'] for r in reports}),
            'parse_status': dict(Counter(r['status'] for r in reports)),
            'declarations': dict(counts),
            'function_definitions': sum(s['kind'] == 'FunctionDecl' and
                                        s['definition'] for r in reports
                                        for s in r['symbols']),
            'macro_directives': sum(len(r['macros']) for r in reports),
            'include_directives': sum(len(r['includes']) for r in reports)}


def tool_identity():
    """Registra versiones y ubicaciones observadas de las herramientas."""
    clang = shutil.which('clang')
    version = None
    if clang:
        result = subprocess.run([clang, '--version'], capture_output=True,
                                text=True, timeout=10, check=False)
        version = {'exit_code': result.returncode, 'stdout': result.stdout,
                   'stderr': result.stderr}
    return {'python': sys.version, 'platform': platform.platform(),
            'clang': {'path': clang, 'version': version},
            'dependencies': ['ast', 'hashlib', 'io', 'json', 're', 'shutil',
                             'stat', 'subprocess', 'sys', 'tarfile', 'tempfile',
                             'tokenize', 'zipfile', 'collections',
                             'dataclasses', 'pathlib', 'tomllib', 'argparse',
                             'platform', 'unittest']}


def create_reports(data, name, output):
    """Materializa los productos de WP02 en un directorio nuevo."""
    manifest_count = census.verify_manifest(data)
    entries, issues = census.inventory(data, name)
    by_path = {entry.path: entry for entry in entries}
    if len(by_path) != len(entries):
        raise ValueError('Inventory path collision')
    code = sorted((entry for entry in entries if entry.language),
                  key=lambda entry: entry.path)
    reports = [census.analyze_python(entry.data, entry.path) for entry in code
               if entry.language in census.PYTHON_LANGUAGES]
    native = [census.analyze_c(entry.data, entry.path) for entry in code
              if entry.language in census.C_LANGUAGES]
    dispositions = [reporting.disposition(entry, by_path) for entry in code]
    classes = declaration_records(reports, 'class')
    functions = declaration_records(reports, 'function')
    methods = declaration_records(reports, 'method')
    dependencies = reporting.dependency_rows(reports)
    consumers = census.consumer_candidates(reports)
    exact = census.exact_duplicates(code)
    structural = census.structural_duplicates(reports)
    tests = test_records(reports, dispositions)
    summary = {
        'package': 'WP02', 'input_archive': name,
        'input_sha256': census.digest(data),
        'manifest_verified': manifest_count,
        'regular_file_occurrences': len(entries),
        'direct_file_occurrences': sum(entry.depth == 0 for entry in entries),
        'nested_file_occurrences': sum(entry.depth > 0 for entry in entries),
        'archive_occurrences': sum(bool(census.archive_kind(e.path))
                                   for e in entries),
        'code_and_configuration_occurrences': len(code),
        'code_and_configuration_unique_contents': len({e.sha256 for e in code}),
        'source_code_occurrences': sum(e.language not in census.CONFIG_LANGUAGES
                                       for e in code),
        'configuration_occurrences': sum(e.language in census.CONFIG_LANGUAGES
                                         for e in code),
        'languages': dict(Counter(e.language for e in code)),
        'languages_direct': dict(Counter(e.language for e in code if not e.depth)),
        'origins': dict(Counter(census.classify_origin(e.path) for e in code)),
        'python': python_metrics(reports),
        'python_direct': python_metrics([r for r in reports if '!/' not in r['path']]),
        'python_ttqa': python_metrics([r for r in reports if
                                       census.classify_origin(r['path']) == 'ttqa']),
        'c': native_metrics(native),
        'exact_duplicate_groups': len(exact),
        'exact_duplicate_additional_occurrences': sum(
            row['occurrences'] - 1 for row in exact),
        'structural_duplicate_groups': len(structural),
        'structural_groups_distinct_contents': sum(
            row['distinct_file_contents'] > 1 for row in structural),
        'call_resolution': dict(Counter(r['resolution'] for r in consumers)),
        'dependency_categories': dict(Counter(r['category'] for r in dependencies)),
        'test_symbols_and_helpers': len(tests),
        'named_test_symbols': sum(r['kind'] == 'named_test' for r in tests),
        'disposition_counts': dict(Counter(r['classification'] for r in dispositions)),
        'dispositions_with_historical_evidence': sum(bool(r['evidence_refs'])
                                                     for r in dispositions),
        'dispositions_with_missing_evidence': sum(bool(r['missing_evidence'])
                                                  for r in dispositions),
        'archive_issues': len(issues),
        'new_code_promoted': 0,
        'historical_functional_tests': 'not_reexecuted_in_wp02',
        'limitations': [
            'Static declarations and literal coupling candidates only.',
            'Call edges are candidates; dynamic dispatch is not resolved.',
            'C AST covers top-level declarations under observed compiler options.',
            'Non-Python/C sources and configuration are inventoried, not parsed fully.',
            'Markdown code snippets and external release archives are not included.',
            'Identical AST does not demonstrate behavioral equivalence.',
        ],
    }
    if (len(code) != len(dispositions) or
            summary['direct_file_occurrences'] != manifest_count + 1):
        raise ValueError('Census coverage mismatch')
    output.mkdir(parents=True, exist_ok=False)
    products = {
        'original_inventory.json': [e.record() for e in entries if not e.depth],
        'expanded_inventory.json': [e.record() for e in entries],
        'files.json': [code_record(e) for e in code],
        'modules.json': [{'path': r['path'], 'sha256': r['sha256'],
                          'module_candidate': census.module_suffix(r['path']),
                          'status': r['status'], 'docstring': r.get('docstring')}
                         for r in reports],
        'python_analysis.json': reports, 'classes.json': classes,
        'functions.json': functions, 'methods.json': methods,
        'attributes.json': field_records(reports, 'attributes'),
        'constants.json': field_records(reports, 'constants'),
        'properties.json': [r for r in methods if r.get('property')],
        'dependencies.json': dependencies, 'configuration.json': config_records(code),
        'coupling.json': field_records(reports, 'coupling'),
        'consumers.json': consumers, 'native_analysis.json': native,
        'test_inventory.json': tests, 'disposition.json': dispositions,
        'symbol_disposition.json': symbol_actions(classes + functions + methods,
                                                  dispositions),
        'duplicates.json': {'exact_file_groups': exact,
                            'structural_symbol_groups': structural},
        'archive_issues.json': issues, 'environment.json': tool_identity(),
        'summary.json': summary,
    }
    for path, value in products.items():
        reporting.write_json(output / path, value)
    return summary


def main():
    """Ejecuta el censo desde CLI y emite un diagnóstico técnico en inglés."""
    parser = argparse.ArgumentParser(description='Create a static code inventory')
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        summary = create_reports(args.parent.read_bytes(), args.parent.name,
                                 args.output)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'Code inventory failed: {error}\n')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if not summary['archive_issues'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
