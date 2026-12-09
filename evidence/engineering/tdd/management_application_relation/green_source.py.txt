"""Validación e índices derivados del registro vigente de gestión de TTQA."""
from collections import Counter
from pathlib import Path
import re

from jsonschema import Draft202012Validator

from src.persistence.integrity import file_digest
from src.persistence.json_io import decode_json, read_json, write_json
from src.persistence.manifest import valid_member

INDEX_FIELDS = ('id', 'record_type', 'title', 'version', 'record_status',
                'scope', 'tags', 'relations')
RECORD_ID = re.compile(r'(LL|LA|ISS|RSK|ASM|CR|DEC|ACT|REQ|CAP)-\d{4}')


def read_record(path):
    """Recupera metadatos estrictos y cuerpo Markdown sin pérdida."""
    if path.is_symlink():
        raise ValueError(f'Symbolic record: {path}')
    parts = path.read_text(encoding='utf-8').split('---\n', 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError(f'Invalid front matter: {path}')
    meta = decode_json(parts[1])
    if not isinstance(meta, dict):
        raise ValueError(f'Invalid record metadata: {path}')
    return meta, parts[2]


def check_evidence(root, meta):
    """Comprueba identidad y recuperación física, no interpretación."""
    for evidence in meta.get('evidence', []):
        name = evidence['path']
        if not valid_member(name):
            raise ValueError(f'Unsafe evidence path: {name}')
        path = root / name
        if (not path.is_file() or path.is_symlink()
                or not path.resolve().is_relative_to(root.resolve())
                or file_digest(path) != evidence['sha256']
                or not evidence['locator'].strip()):
            raise ValueError(f'Invalid evidence: {name}')


def historical_versions(root, records):
    """Localiza revisiones históricas estructuradas y no ambiguas."""
    versions = {(key, meta['version']) for key, meta in records.items()}
    identities = {}
    history = root / 'history/revisions'
    if not history.is_dir():
        return versions
    for path in history.rglob('*.md'):
        if not RECORD_ID.fullmatch(path.stem):
            continue
        meta, _ = read_record(path)
        if meta.get('id') != path.stem or not meta.get('version'):
            raise ValueError(f'Invalid historical record: {path}')
        key = (meta['id'], meta['version'])
        sha = file_digest(path)
        # Las revisiones heredadas pueden compartir versión sin ser canónicas.
        # No se resuelve una versión histórica ambigua por mera coincidencia.
        identities.setdefault(key, set()).add(sha)
    versions.update(key for key, hashes in identities.items()
                    if len(hashes) == 1)
    return versions


def collect(root):
    """Descubre registros activos y verifica sus contratos estructurales."""
    root = Path(root)
    base = root / 'docs/project_management/registers'
    records, indexes, locations = {}, {}, {}
    for directory in sorted(base.iterdir()):
        if not directory.is_dir():
            continue
        if directory.is_symlink():
            raise ValueError(f'Symbolic registry: {directory}')
        schema_path = directory / 'schema.json'
        candidates = sorted(p for p in directory.glob('*.md')
                            if p.name not in ('README.md', 'template.md'))
        if not schema_path.is_file():
            if candidates:
                raise ValueError(f'Missing registry schema: {directory}')
            continue
        schema = read_json(schema_path)
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(
            schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        entries = []
        for path in candidates:
            meta, body = read_record(path)
            errors = list(validator.iter_errors(meta))
            if errors:
                raise ValueError(f'Invalid metadata: {path.name}: '
                                 f'{errors[0].message}')
            ident = meta['id']
            if not RECORD_ID.fullmatch(ident) or path.stem != ident:
                raise ValueError(f'Record identity mismatch: {path}')
            if ident in records:
                raise ValueError(f'Duplicate record: {ident}')
            if not body.lstrip().startswith('# ' + meta['title'] + '\n'):
                raise ValueError(f'Record title mismatch: {path}')
            check_evidence(root, meta)
            records[ident] = meta
            locations[ident] = path
            entries.append({key: meta[key] for key in INDEX_FIELDS} | {
                'path': path.name, 'sha256': file_digest(path)})
        indexes[directory / 'index.json'] = {
            'schema_version': '1.0.0', 'derived': True, 'entries': entries}
    versions = historical_versions(root, records)
    for ident, meta in records.items():
        for relation in meta['relations']:
            target = relation['target']
            if target not in records:
                raise ValueError(f'Unknown related record: {ident}: {target}')
            version = relation.get('version', records[target]['version'])
            if (target, version) not in versions:
                raise ValueError(f'Unknown related revision: {target} {version}')
        if meta['record_type'] == 'lesson_application':
            target, version = meta['lesson_id'], meta['lesson_version']
            applies = {'type': 'applies', 'target': target, 'version': version}
            if (target not in records
                    or records[target]['record_type'] != 'lesson_learned'
                    or (target, version) not in versions
                    or [relation for relation in meta['relations']
                        if relation['type'] == 'applies'] != [applies]):
                raise ValueError(f'Invalid lesson application: {ident}')
    return records, indexes, locations


def build_indexes(root):
    """Regenera índices solo después de validar toda la población."""
    _, indexes, _ = collect(root)
    for path, content in indexes.items():
        write_json(path, content, overwrite=path.exists())


def validate_records(root):
    """Valida registros, relaciones, evidencia e índices de la población."""
    records, indexes, locations = collect(root)
    for path, expected in indexes.items():
        if not path.is_file() or read_json(path) != expected:
            raise ValueError(f'Index mismatch: {path}')
    return {'status': 'pass', 'records': len(records),
            'types': dict(Counter(m['record_type'] for m in records.values())),
            'relations': sum(len(m['relations']) for m in records.values()),
            'evidence_references': sum(len(m.get('evidence', []))
                                       for m in records.values()),
            'indexes': len(indexes),
            'limitations': ['Structural verification only; authorization and '
                            'semantic effectiveness require separate evidence.']}
