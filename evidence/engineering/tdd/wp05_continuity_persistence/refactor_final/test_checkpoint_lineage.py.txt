"""Contratos de vinculación con la revisión anterior del checkpoint."""

import pytest

from src.continuity.checkpoint import persist_transition, recover
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import write_json


@pytest.fixture
def lineage(tmp_path):
    """Materializa dos revisiones encadenadas."""
    (tmp_path / 'source').write_bytes(b'original')
    sha = digest(b'original')
    state = dict(
        project_id='alpha', revision='r1', source_path='source',
        source_sha256=sha, sequence=0, pc03={'U1': 'open'},
        accepted_memory_count=0,
        products={'A': dict(status='recovered', path='source',
                            sha256=sha, revision='r1', dependencies={})},
    )
    write_json(tmp_path / 'initial.json', state)
    anchor = file_digest(tmp_path / 'initial.json')
    derived = persist_transition(
        tmp_path, 'initial.json', anchor, 'alpha', sha, 'r1', 'A',
        'verified', 'next.json',
    )
    return tmp_path, sha, derived


def recover_next(lineage):
    """Recupera con la identidad autorizada del fixture."""
    root, sha, state = lineage
    write_json(root / 'next.json', state, overwrite=True)
    return recover(root, 'next.json', file_digest(root / 'next.json'),
                   'alpha', sha, 'r1')


def test_previous_modified(lineage):
    """Detecta alteraciones de la revisión anterior."""
    root, _, _ = lineage
    (root / 'initial.json').write_bytes(b'changed')
    with pytest.raises(ValueError):
        recover_next(lineage)


def test_previous_sequence(lineage):
    """Rechaza un salto de secuencia en una revisión encadenada."""
    _, _, state = lineage
    state['sequence'] = 4
    with pytest.raises(ValueError):
        recover_next(lineage)


def test_incomplete_link(lineage):
    """Un enlace parcial no constituye una revisión recuperable."""
    _, _, state = lineage
    del state['previous_checkpoint_path']
    with pytest.raises(ValueError):
        recover_next(lineage)


def test_correct_link(lineage):
    """Reconoce una revisión con predecesor y secuencia coherentes."""
    assert recover_next(lineage)['sequence'] == 1


def test_method_changed(lineage):
    """La cadena técnica no autoriza una decisión metodológica nueva."""
    _, _, state = lineage
    state['pc03']['U1'] = 'closed'
    with pytest.raises(ValueError):
        recover_next(lineage)
