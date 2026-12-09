"""Perfil de recuperación histórica PT16."""

from pathlib import Path

from src.context.recovery import verify_context, verify_inputs
from src.continuity.checkpoint import valid_digest, valid_identity
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import decode_json
from src.persistence.manifest import valid_member


def inspect_attempt(root, unit, attempt, evidence, context, source, revision):
    """Distingue el producto histórico de la evidencia disponible."""
    name = attempt.get('candidate_or_evidence')
    expected = attempt.get('sha256')
    if (not valid_member(name) or not valid_digest(expected)
            or not valid_digest(attempt.get('context_digest'))
            or not valid_identity(attempt.get('attempt'))
            or not valid_identity(attempt.get('status'))):
        raise ValueError('Invalid historical attempt contract')
    verify_context(context, source, revision, unit_id=unit,
                   expected_digest=attempt['context_digest'])
    path = root / name
    if path.resolve() != root.resolve() / name:
        raise ValueError('Invalid historical attempt path')
    actual = file_digest(path) if path.is_file() else None
    declared = evidence.get(name)
    return {
        'unit_id': unit, 'attempt': attempt['attempt'], 'path': name,
        'expected': expected, 'actual': actual,
        'identity_verified': actual == expected,
        'available_evidence_sha256': declared,
        'available_evidence_verified': (declared is not None
                                        and actual == declared),
        'historical_status': attempt['status'],
    }


def recover_pt16(root, name, anchor, source, source_sha256, revision,
                 contexts):
    """Recupera decisiones y referencias sin resolver su adjudicación."""
    root = Path(root)
    verify_inputs(root, {name: anchor})
    data = (root / name).read_bytes()
    if digest(data) != anchor:
        raise ValueError('PT16 identity mismatch')
    state = decode_json(data)
    if (not isinstance(state, dict)
            or state.get('source_sha256') != source_sha256
            or state.get('pt03_revision') != revision
            or not isinstance(state.get('pc03'), dict)
            or not isinstance(state.get('inputs'), dict)
            or not isinstance(state.get('result_evidence'), dict)
            or not isinstance(state.get('pilot_attempts'), dict)
            or not isinstance(contexts, dict)
            or set(contexts) != set(state['pc03'])):
        raise ValueError('PT16 source, revision or coverage mismatch')
    if file_digest(Path(source)) != source_sha256:
        raise ValueError('PT16 source file identity mismatch')
    verify_inputs(root, state['inputs'])
    evidence = state['result_evidence']
    verify_inputs(root, evidence)
    for unit, context in contexts.items():
        verify_context(context, source_sha256, revision, unit_id=unit)
    attempts = []
    for unit, attempt in state['pilot_attempts'].items():
        if unit not in contexts or not isinstance(attempt, dict):
            raise ValueError('Invalid PT16 attempt unit')
        attempts.append(inspect_attempt(
            root, unit, attempt, evidence, contexts[unit], source_sha256,
            revision,
        ))
    return {
        'inputs_verified': len(state['inputs']),
        'evidence_verified': len(evidence),
        'contexts_verified': len(contexts), 'pc03': state['pc03'],
        'attempts': attempts, 'source_sha256': source_sha256,
        'pt03_revision': revision, 'checkpoint_sha256': anchor,
    }
