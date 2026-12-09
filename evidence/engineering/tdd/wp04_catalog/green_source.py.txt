"""Consolida la población observada de utilidades de WP04."""

from copy import deepcopy

from tools.qualification.tool_probe import classify_probe


def merge_catalog(previous: dict, records: list[dict],
                  controls: list[dict]) -> dict:
    """Preserva fichas históricas y agrega el alcance observado de WP04."""
    identifiers = [record['id'] for record in records]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError('Duplicate tool identity in census')
    historical = {entry['id']: entry for entry in previous['entries']}
    if not set(historical).issubset(identifiers):
        raise ValueError('Historical utility missing from census')
    result = deepcopy(previous)
    result['wp04_revision'] = '0.3.3-wp04'
    result['entries'] = []
    for record in records:
        identifier = record['id']
        related = [item for item in controls if identifier in item['tools']]
        status = classify_probe(record['located'],
                                [item['passed'] for item in related])
        # eSpeak mediante CLI e icudata mediante ICU son usos transitivos.
        if status == 'qualified_limited' and identifier in (
            'native/libespeak', 'native/libicudata'
        ):
            status = 'functional_transitive'
        entry = deepcopy(historical.get(identifier, {
            'id': identifier, 'path': f'docs/utilities/{identifier}.md',
            'status': status, 'ttqa_revision': '0.3.3-wp04',
            'ttqa_status': status, 'evidence': [],
        }))
        entry['wp04'] = {
            'status': status, 'located': record['located'],
            'controls': [item['id'] for item in related],
            'version': record.get('version'),
            'location': record.get('location', record.get('locations')),
            'evidence': 'evidence/engineering/wp04/tool_status.json',
        }
        if record.get('package', {}).get('exit_code') == 0:
            entry['wp04']['version'] = record['package']['stdout'].strip()
        if 'version_probe' in record:
            probe = record['version_probe']
            text = (probe.get('stdout') or probe.get('stderr') or '').strip()
            entry['wp04']['version_probe_exit'] = probe.get('exit_code')
            if probe.get('exit_code') == 0 and text:
                entry['wp04']['version_probe'] = text.splitlines()[0]
        result['entries'].append(entry)
    return result
