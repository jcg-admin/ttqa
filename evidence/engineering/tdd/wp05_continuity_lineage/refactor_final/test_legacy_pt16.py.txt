"""Contratos de reconciliación del perfil histórico PT16."""

import json

import pytest

from src.context.recovery import signature
from src.continuity.legacy import recover_pt16
from src.persistence.integrity import digest


@pytest.fixture
def historical(tmp_path):
    """Prepara un intento con evidencia y contexto históricos."""
    for name, data in [('source', b'original'), ('input', b'input'),
                       ('candidate', b'new candidate')]:
        (tmp_path / name).write_bytes(data)
    source_sha = digest(b'original')
    context = dict(unit_id='U1', source_sha256=source_sha,
                   pt03_revision='r1', local_content='context')
    context['context_digest'] = signature(context)
    state = dict(
        revision='r1', pt03_revision='r1', source_sha256=source_sha,
        inputs={'input': digest(b'input')}, pc03={'U1': 'open'},
        result_evidence={'candidate': digest(b'new candidate')},
        pilot_attempts={'U1': dict(
            attempt='a1', context_digest=context['context_digest'],
            candidate_or_evidence='candidate', status='provisional',
            sha256=digest(b'old candidate'),
        )},
    )
    return tmp_path, state, {'U1': context}


def inspect(historical, **changes):
    """Recupera el fixture usando identidades externas explícitas."""
    root, state, contexts = historical
    data = json.dumps(state).encode()
    (root / 'pt16.json').write_bytes(data)
    args = dict(root=root, name='pt16.json', anchor=digest(data),
                source=root / 'source', source_sha256=state['source_sha256'],
                revision='r1', contexts=contexts)
    args.update(changes)
    return recover_pt16(**args)


def test_stale_attempt(historical):
    """Distingue evidencia disponible e identidad histórica del intento."""
    _, state, _ = historical
    report = inspect(historical)
    assert report['inputs_verified'] == 1
    assert report['evidence_verified'] == 1
    assert report['pc03'] == state['pc03']
    assert report['attempts'][0]['identity_verified'] is False
    assert report['attempts'][0]['available_evidence_verified'] is True
    assert report['attempts'][0]['historical_status'] == 'provisional'


def test_exact_attempt(historical):
    """Recupera una identidad de intento cuando sí coincide."""
    _, state, _ = historical
    state['pilot_attempts']['U1']['sha256'] = state['result_evidence'][
        'candidate']
    assert inspect(historical)['attempts'][0]['identity_verified']


def test_anchor(historical):
    """Rechaza una huella no autorizada."""
    with pytest.raises(ValueError):
        inspect(historical, anchor='0' * 64)


def test_source_changed(historical):
    """Contrasta el documento efectivo y no solo el identificador."""
    root, _, _ = historical
    (root / 'source').write_bytes(b'other')
    with pytest.raises(ValueError):
        inspect(historical)


def test_context_changed(historical):
    """Rechaza un contexto alterado aunque conserve su identificador."""
    _, _, contexts = historical
    contexts['U1']['local_content'] = 'changed'
    with pytest.raises(ValueError):
        inspect(historical)


def test_evidence_changed(historical):
    """No confunde un registro existente con evidencia verificada."""
    root, _, _ = historical
    (root / 'candidate').write_bytes(b'changed')
    with pytest.raises(ValueError):
        inspect(historical)


def test_attempt_path(historical):
    """Rechaza una referencia de intento fuera de su raíz."""
    _, state, _ = historical
    state['pilot_attempts']['U1']['candidate_or_evidence'] = '../outside'
    with pytest.raises(ValueError):
        inspect(historical)


def test_missing_context(historical):
    """No permite la omisión de una unidad en el paquete contextual."""
    _, _, contexts = historical
    contexts.clear()
    with pytest.raises(ValueError):
        inspect(historical)
