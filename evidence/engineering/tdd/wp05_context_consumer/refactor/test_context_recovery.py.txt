"""Contratos de recuperación explícita para documentos independientes."""

import subprocess
import sys
from pathlib import Path

import pytest

from src.context import recovery
from src.persistence.integrity import file_digest
from src.persistence.json_io import read_json, write_json
from src.terminology.retrieval import read_rows


def make_project(root: Path, text: str):
    """Construye una frontera PT16 pequeña e independiente."""
    for directory in ('workspace', 'basis', 'revision'):
        (root / directory).mkdir(parents=True)
    source = root / 'source.dat'
    source.write_text(text, encoding='utf-8')
    sha = file_digest(source)
    plan = {'activity_id': 'A19', 'revision': 'r1', 'units': [
        {'id': 'U1', 'terms': ['C1'], 'dependencies': []}]}
    representation = {'source_sha256': sha, 'representation_version': 'r1',
                      'sections': [{'id': 'U1', 'physical_page': 1,
                                    'content': [{'text': text}]}],
                      'regular_table': {'id': 'T1'},
                      'figure': {'id': 'F1'}, 'appendix': []}
    files = ['workspace/unit_plan.json', 'revision/work.json',
             'revision/decisions.csv', 'basis/terminology_pilot.csv']
    write_json(root / files[0], plan)
    write_json(root / files[1], representation)
    (root / files[2]).write_text(
        'span_id,representation_version,scope,decision,control_evidence,'
        'pending_dependency\nU1,r1,test,satisfied,test,\n')
    (root / files[3]).write_text(
        f'concept_id,source_designation,proposed_es_mx,decision_state\n'
        f'C1,{text},provisional,proposed\n')
    checkpoint = {'source_sha256': sha, 'revision': 'r1',
                  'pt03_revision': 'r1', 'pt03_path': files[1],
                  'pc02_path': files[2],
                  'inputs': {name: file_digest(root / name) for name in files},
                  'global_context': {}, 'invariants': [], 'evaluation': []}
    path = root / 'workspace/pt16_checkpoint.json'
    write_json(path, checkpoint)
    return source, file_digest(path)


def recover(root, source, identity, **options):
    """Invoca el contrato que deberá implementarse después de RED."""
    function = getattr(recovery, 'recover_packages', None)
    assert callable(function), 'Recovery contract not implemented'
    return function(root, source, checkpoint_sha256=identity, **options)


def test_recover_identity(tmp_path):
    """Reproduce un paquete con sus entradas verificadas."""
    source, sha = make_project(tmp_path / 'a', 'Pump')
    report = recover(source.parent, source, sha)
    assert report['source_verified'] is True
    assert report['terminology_mode'] == 'checkpoint_verified'
    content = report['units']['U1']['local_content']['content']
    assert content[0]['text'] == 'Pump'


def test_checkpoint_tampering(tmp_path):
    """Rechaza un checkpoint que no coincide con la identidad autorizada."""
    source, sha = make_project(tmp_path / 'a', 'Pump')
    cp = source.parent / 'workspace/pt16_checkpoint.json'
    cp.write_bytes(cp.read_bytes() + b' ')
    with pytest.raises(ValueError, match='Checkpoint'):
        recover(source.parent, source, sha)


def test_declared_variant(tmp_path):
    """Admite solo variantes explícitas con identidad comprobada."""
    source, sha = make_project(tmp_path / 'a', 'Pump')
    root = source.parent
    variant = root / 'variant.csv'
    variant.write_text((root / 'basis/terminology_pilot.csv').read_text()
                       .replace('provisional', 'bomba'))
    baseline = recover(root, source, sha)
    changed = recover(root, source, sha, variant_path=variant,
                      variant_sha256=file_digest(variant))
    assert changed['terminology_mode'] == 'experimental'
    assert changed['units']['U1']['context_digest'] != (
        baseline['units']['U1']['context_digest'])
    assert changed['units']['U1']['pc02'] == baseline['units']['U1']['pc02']
    with pytest.raises(ValueError):
        recover(root, source, sha, variant_path=variant)
    with pytest.raises(ValueError):
        recover(root, source, sha, variant_path=variant,
                variant_sha256='0' * 64)


def test_variant_cannot_bypass_baseline(tmp_path):
    """Una variante no autoriza sustituir PT05 inadvertidamente."""
    source, sha = make_project(tmp_path / 'a', 'Pump')
    root = source.parent
    original = root / 'basis/terminology_pilot.csv'
    variant = root / 'variant.csv'
    variant.write_bytes(original.read_bytes())
    original.write_bytes(original.read_bytes() + b' ')
    with pytest.raises(ValueError, match='checksum'):
        recover(root, source, sha, variant_path=variant,
                variant_sha256=file_digest(variant))


def test_isolation(tmp_path):
    """Dos documentos pueden compartir IDs sin compartir contexto."""
    a, sha_a = make_project(tmp_path / 'a', 'Pump')
    b, sha_b = make_project(tmp_path / 'b', 'Contract')
    first = recover(a.parent, a, sha_a)['units']['U1']
    second = recover(b.parent, b, sha_b)['units']['U1']
    assert first['context_digest'] != second['context_digest']
    with pytest.raises(ValueError):
        recover(a.parent, b, sha_a)
    with pytest.raises(ValueError):
        recovery.verify_context(first, file_digest(b), 'r1')


def test_csv_duplicate_columns(tmp_path):
    """Rechaza encabezados que ocultan valores de una decisión."""
    path = tmp_path / 'duplicate.csv'
    path.write_text('id,id\na,b\n')
    with pytest.raises(ValueError):
        read_rows(path, 'id')


def test_csv_incomplete_record(tmp_path):
    """Rechaza una fila con campos faltantes o excedentes."""
    path = tmp_path / 'incomplete.csv'
    path.write_text('id,term\na\n')
    with pytest.raises(ValueError):
        read_rows(path, 'id')
    path.write_text('id,term\na,b,c\n')
    with pytest.raises(ValueError):
        read_rows(path, 'id')


def test_empty_vocabulary():
    """No inventa candidatos cuando el corpus carece de vocabulario."""
    result, features = recovery.rank_context({'a': '', 'b': 'x'})
    assert result == {'a': [], 'b': []}
    assert features == 0


def test_zero_similarity():
    """Distingue la falta de coincidencia de una sugerencia pertinente."""
    result, _ = recovery.rank_context({'a': 'pump', 'b': 'contract'})
    assert result == {'a': [], 'b': []}


def test_empty_excerpt():
    """Representa ausencia de pasaje sin inventar contenido."""
    assert recovery.context_excerpt({'physical_page': 1, 'content': []}) == {
        'physical_page': 1, 'passage': None}


def test_context_expected_identity(tmp_path):
    """Un contenido vuelto a firmar no sustituye la revisión autorizada."""
    source, sha = make_project(tmp_path / 'a', 'Pump')
    package = recover(source.parent, source, sha)['units']['U1']
    expected = package['context_digest']
    recovery.verify_context(package, file_digest(source), 'r1',
                            expected_digest=expected, unit_id='U1',
                            plan_revision='r1')
    altered = dict(package, local_content={'text': 'Other'})
    altered.pop('context_digest')
    altered['context_digest'] = recovery.signature(altered)
    with pytest.raises(ValueError):
        recovery.verify_context(altered, file_digest(source), 'r1',
                                expected_digest=expected)
    with pytest.raises(ValueError):
        recovery.verify_context(package, file_digest(source), 'r1',
                                unit_id='U2')
    with pytest.raises(ValueError):
        recovery.verify_context(package, file_digest(source), 'r1',
                                plan_revision='r2')


def test_context_cli(tmp_path):
    """Ejecuta una recuperación real y rechaza sobrescribir su evidencia."""
    source, sha = make_project(tmp_path / 'a', 'Pump')
    output = tmp_path / 'result.json'
    command = [sys.executable, '-B', '-m', 'scripts.recover_context',
               str(source.parent), str(source), str(output),
               '--checkpoint-sha256', sha]
    completed = subprocess.run(command, capture_output=True, text=True)
    assert completed.returncode == 0, completed.stderr
    assert read_json(output)['units']['U1']['pc03'] == 'open_pending_gp05'
    before = file_digest(output)
    completed = subprocess.run(command, capture_output=True, text=True)
    assert completed.returncode != 0
    assert file_digest(output) == before
