"""Contratos negativos de esquema y persistencia de revisiones."""

import copy

import pytest

from src.continuity.checkpoint import validate_state, transition
from src.persistence.integrity import digest


@pytest.fixture
def project(tmp_path):
    """Prepara un proyecto mínimo con producto recuperado."""
    (tmp_path / 'source').write_bytes(b'source')
    sha = digest(b'source')
    return tmp_path, dict(
        project_id='alpha', source_sha256=sha, revision='r1',
        source_path='source', sequence=0, pc03={'U1': 'open'},
        accepted_memory_count=0,
        products={'A': dict(status='recovered', path='source',
                            sha256=sha, revision='r1', dependencies={})},
    )


@pytest.mark.parametrize('key,value', [
    ('project_id', 123), ('revision', []), ('pc03', []),
    ('accepted_memory_count', -1), ('products', []),
])
def test_invalid_schema(project, key, value):
    """Rechaza tipos incompatibles con diagnóstico contractual."""
    root, state = project
    state[key] = value
    with pytest.raises(ValueError):
        validate_state(state, root)


def test_missing_fields(project):
    """No permite errores de acceso a claves como diagnóstico."""
    root, state = project
    del state['products']['A']['dependencies']
    with pytest.raises(ValueError):
        validate_state(state, root)


def test_pending_digest(project):
    """Incluso un producto pendiente debe declarar identidad válida."""
    root, state = project
    state['products']['A'].update(status='pending', sha256='bad')
    with pytest.raises(ValueError):
        validate_state(state, root)


def test_transition_does_not_alias(project):
    """Una revisión derivada no comparte decisiones mutables."""
    root, state = project
    previous = copy.deepcopy(state)
    derived = transition(state, 'A', 'verified', root)
    derived['pc03']['U1'] = 'closed'
    assert state == previous
