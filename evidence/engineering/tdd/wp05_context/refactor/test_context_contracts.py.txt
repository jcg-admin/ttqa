"""Contratos independientes de un libro particular."""

import copy
import hashlib
from pathlib import Path

import pytest

from src.context.recovery import (
    build_packages, rank_context, signature, verify_context, verify_inputs,
)
from src.terminology.retrieval import index_rows, rank_terms
from src.validation.structures import (
    same_cells, valid_relations, verify_locator,
)


def test_index():
    """Conserva los registros y su identidad."""
    assert index_rows([{'id': 'A'}], 'id') == {'A': {'id': 'A'}}


def test_duplicate_index():
    """Rechaza dos identidades iguales."""
    with pytest.raises(ValueError):
        index_rows([{'id': 'A'}, {'id': 'A'}], 'id')


def test_rank_terms():
    """Una similitud no altera el estado de decisión."""
    terms = {'x': {'source_designation': 'Solution',
                   'decision_state': 'proposed'}}
    assert rank_terms('solutoin', terms)[0][2] == 'x'
    assert terms['x']['decision_state'] == 'proposed'


def test_signature():
    """La identidad no depende del orden de las claves."""
    assert len(signature({'b': 1, 'a': 2})) == 64
    assert signature({'b': 1, 'a': 2}) == signature({'a': 2, 'b': 1})


def test_verify_inputs(tmp_path):
    """Detecta alteraciones y rutas externas."""
    (tmp_path / 'x').write_bytes(b'x')
    sha = hashlib.sha256(b'x').hexdigest()
    verify_inputs(tmp_path, {'x': sha})
    with pytest.raises(ValueError):
        verify_inputs(tmp_path, {'x': '0' * 64})
    with pytest.raises(ValueError):
        verify_inputs(tmp_path, {'../x': sha})


def test_rank_context():
    """Excluye la propia unidad del resultado."""
    result, features = rank_context({'a': 'water pump',
                                    'b': 'water pump repair',
                                    'c': 'accounting'})
    assert features > 0
    assert result['a'][0]['unit_id'] == 'b'
    assert all(row['unit_id'] != 'a' for row in result['a'])


def test_context_identity():
    """Rechaza un contexto alterado o de otra fuente."""
    package = {'source_sha256': 'a' * 64, 'pt03_revision': 'r1'}
    package['context_digest'] = signature(package)
    verify_context(package, 'a' * 64, 'r1')
    with pytest.raises(ValueError):
        verify_context(package, 'b' * 64, 'r1')
    with pytest.raises(ValueError):
        verify_context(package, 'a' * 64, 'r2')
    package['other'] = 1
    with pytest.raises(ValueError):
        verify_context(package, 'a' * 64, 'r1')


def test_cells():
    """Preserva asociaciones y rechaza duplicados."""
    cell = {'row': 0, 'column': 0, 'bounds': [0, 0, 1, 1],
            'text': 'Pump'}
    assert same_cells([cell], [dict(cell, target='Bomba')])
    assert not same_cells([cell], [cell, cell])
    assert not same_cells([cell, cell], [cell, cell])
    assert not same_cells([cell], [dict(cell, row=1)])


def test_relations():
    """Detecta extremos inexistentes, lazos y duplicados."""
    assert valid_relations(['A', 'B'], [['A', 'B']])
    assert not valid_relations(['A', 'B'], [['A', 'C']])
    assert not valid_relations(['A', 'B'], [['A', 'A']])
    assert not valid_relations(['A', 'B'], [['A', 'B'], ['B', 'A']])


def test_locator():
    """Un bloque local queda vinculado a su fuente exacta."""
    inventory = {'identity': {'sha256': 'a' * 64}, 'blocks': [
        {'id': 'P001-B000', 'page': 1, 'sha256': 'b' * 64,
         'bbox': [0, 0, 10, 10]}]}
    locator = {'document_sha256': 'a' * 64, 'block_id': 'P001-B000',
               'page': 1, 'text_sha256': 'b' * 64,
               'bbox': [0, 0, 10, 10]}
    verify_locator(inventory, locator)
    with pytest.raises(ValueError):
        verify_locator(inventory, dict(locator, document_sha256='c'*64))


def test_build_packages():
    """Construye contexto explícito sin decisiones aceptadas implícitas."""
    checkpoint = {'source_sha256': 'a'*64, 'pt03_revision': 'r1',
                  'global_context': {}, 'invariants': [], 'evaluation': []}
    plan = {'activity_id': 'test', 'revision': 'r1', 'units': [
        {'id': 'A', 'terms': ['x'], 'dependencies': []}]}
    elements = {'A': {'id': 'A', 'physical_page': 1, 'content': []}}
    decisions = {'A': {'representation_version': 'r1', 'scope': 'test',
                       'decision': 'satisfied', 'control_evidence': '',
                       'pending_dependency': ''}}
    terms = {'x': {'concept_id': 'x', 'decision_state': 'proposed'}}
    units = build_packages(checkpoint, plan, elements, decisions, terms)
    assert units['A']['pc03'] == 'open_pending_gp05'
    verify_context(units['A'], 'a'*64, 'r1')
    altered = copy.deepcopy(plan)
    altered['units'].append(altered['units'][0])
    with pytest.raises(ValueError):
        build_packages(checkpoint, altered, elements, decisions, terms)
