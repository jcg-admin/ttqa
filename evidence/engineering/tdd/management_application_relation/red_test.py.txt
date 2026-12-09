"""Contratos de validación evolutiva de registros de gestión."""
import copy
import json
from pathlib import Path
import shutil

import pytest

from tools.inspection.management_records import build_indexes, validate_records

SOURCE = Path(__file__).resolve().parents[2] / 'docs/project_management/registers'


@pytest.fixture
def project(tmp_path):
    """Crea una población independiente con contratos reales."""
    base = tmp_path / 'docs/project_management/registers'
    for folder, filename in [('lessons_learned', 'LL-0001.md'),
                             ('lesson_applications', 'LA-0002.md')]:
        dest = base / folder
        dest.mkdir(parents=True)
        shutil.copyfile(SOURCE / folder / 'schema.json', dest / 'schema.json')
        original = (SOURCE / folder / filename).read_text()
        meta = json.loads(original.split('---\n', 2)[1])
        meta['evidence'] = []
        # Conserva evidencia real de la prueba, independiente del proyecto BABOK.
        evidence = tmp_path / 'origin.txt'
        evidence.write_text('test', encoding='utf-8')
        from src.persistence.integrity import file_digest
        meta['evidence'].append({'path': 'origin.txt', 'sha256': file_digest(evidence),
                                 'locator': 'fixture', 'evidence_kind': 'direct_file'})
        write_record(dest / filename, meta)
    build_indexes(tmp_path)
    return tmp_path


def write_record(path, meta):
    """Escribe un registro sintético conforme al formato acordado."""
    path.write_text('---\n' + json.dumps(meta) + '\n---\n\n# '
                    + meta.get('title', 'Missing title') + '\n', encoding='utf-8')


def mutate(project, folder, filename, change):
    """Modifica solo una copia temporal."""
    path = project / 'docs/project_management/registers' / folder / filename
    meta = json.loads(path.read_text().split('---\n', 2)[1])
    change(meta)
    write_record(path, meta)
    return path


def test_dynamic_population(project):
    """No impone cantidades ni identificadores particulares."""
    assert validate_records(project)['records'] == 2
    path = project / 'docs/project_management/registers/lessons_learned/LL-0001.md'
    meta = json.loads(path.read_text().split('---\n', 2)[1])
    meta['id'] = 'LL-0042'
    meta['record_status'] = 'reviewed'
    write_record(path.with_name('LL-0042.md'), meta)
    build_indexes(project)
    assert validate_records(project)['records'] == 3


@pytest.mark.parametrize('change', [
    lambda m: m.update(recorded_at=None),
    lambda m: m.update(recorded_at='yesterday'),
    lambda m: m.update(record_status='qualified_limited'),
    lambda m: m.pop('title'),
    lambda m: m.update(id='LL-0042'),
])
def test_invalid_metadata(project, change):
    """Rechaza fechas, estados, campos e identidad inválidos."""
    mutate(project, 'lessons_learned', 'LL-0001.md', change)
    with pytest.raises(ValueError):
        validate_records(project)


@pytest.mark.parametrize('change', [
    lambda m: m.update(lesson_id='LL-0042'),
    lambda m: m['relations'][0].update(target='LL-0042'),
    lambda m: m['relations'][0].update(version='9.0.0'),
    lambda m: m.update(lesson_version='9.0.0'),
    lambda m: m.update(relations=[]),
])
def test_application_contract(project, change):
    """Comprueba relación, revisión y lección de una aplicación."""
    mutate(project, 'lesson_applications', 'LA-0002.md', change)
    with pytest.raises(ValueError):
        build_indexes(project)


def test_stale_index(project):
    """No acepta un índice que no representa los archivos."""
    path = project / 'docs/project_management/registers/lessons_learned/index.json'
    path.write_text('{}')
    with pytest.raises(ValueError, match='Index mismatch'):
        validate_records(project)


@pytest.mark.parametrize('change', [
    lambda m: m['evidence'][0].update(path='../origin.txt'),
    lambda m: m['evidence'][0].update(sha256='0' * 64),
    lambda m: m['evidence'][0].update(path='missing.txt'),
])
def test_evidence(project, change):
    """Rechaza evidencia no recuperable o inconsistente."""
    mutate(project, 'lessons_learned', 'LL-0001.md', change)
    with pytest.raises(ValueError):
        build_indexes(project)


def test_duplicate_across_folders(project):
    """Rechaza identidades repetidas incluso entre carpetas."""
    base = project / 'docs/project_management/registers'
    shutil.copytree(base / 'lessons_learned', base / 'duplicate')
    with pytest.raises(ValueError, match='Duplicate record'):
        build_indexes(project)


def test_new_schema(project):
    """Descubre un tipo adicional con esquema sin cambiar el verificador."""
    base = project / 'docs/project_management/registers'
    directory = base / 'issues'
    directory.mkdir()
    schema = json.loads((SOURCE / 'decisions/schema.json').read_text())
    schema['properties']['id']['pattern'] = '^ISS-[0-9]{4}$'
    schema['properties']['record_type']['const'] = 'issue'
    (directory / 'schema.json').write_text(json.dumps(schema))
    meta = json.loads((SOURCE / 'decisions/DEC-0001.md').read_text().split('---\n', 2)[1])
    meta.update(id='ISS-0001', record_type='issue', record_status='proposed')
    write_record(directory / 'ISS-0001.md', meta)
    build_indexes(project)
    assert validate_records(project)['types']['issue'] == 1


def test_conflicting_application_relations(project):
    """Una aplicación no puede declarar dos lecciones como destino applies."""
    base = project / 'docs/project_management/registers/lessons_learned'
    source = json.loads((base / 'LL-0001.md').read_text().split('---\n', 2)[1])
    source['id'] = 'LL-0042'
    write_record(base / 'LL-0042.md', source)
    mutate(project, 'lesson_applications', 'LA-0002.md',
           lambda m: m['relations'].append({'type': 'applies',
                                            'target': 'LL-0042',
                                            'version': '0.1.0'}))
    with pytest.raises(ValueError, match='Invalid lesson application'):
        build_indexes(project)
