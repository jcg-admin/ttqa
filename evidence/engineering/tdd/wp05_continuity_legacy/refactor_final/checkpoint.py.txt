"""Contratos de recuperación y transición técnica."""

import copy
import re
from pathlib import Path

from src.context.recovery import verify_inputs
from src.persistence.integrity import digest
from src.persistence.json_io import decode_json, write_json
from src.persistence.manifest import valid_member

TRANSITIONS = {
    'pending': {'recovered', 'produced'},
    'recovered': {'verified'},
    'produced': {'verified'},
    'verified': set(),
}


def valid_identity(value):
    """Comprueba que una identidad textual no esté vacía."""
    return isinstance(value, str) and bool(value.strip())


def valid_digest(value):
    """Comprueba la forma de una huella SHA-256."""
    return (isinstance(value, str)
            and re.fullmatch(r'[0-9a-f]{64}', value) is not None)


def validate_schema(state):
    """Comprueba la forma del contrato antes de recorrer dependencias."""
    if (not isinstance(state, dict)
            or not valid_identity(state.get('project_id'))
            or not valid_identity(state.get('revision'))
            or not valid_member(state.get('source_path'))
            or not valid_digest(state.get('source_sha256'))
            or type(state.get('sequence')) is not int
            or state['sequence'] < 0
            or type(state.get('accepted_memory_count')) is not int
            or state['accepted_memory_count'] < 0
            or not isinstance(state.get('pc03'), dict)
            or not isinstance(state.get('products'), dict)):
        raise ValueError('Invalid checkpoint schema')
    for unit, status in state['pc03'].items():
        if not valid_identity(unit) or not valid_identity(status):
            raise ValueError('Invalid methodological state')
    for key, row in state['products'].items():
        if (not valid_identity(key) or not isinstance(row, dict)
                or not valid_identity(row.get('revision'))
                or not valid_identity(row.get('status'))
                or row['status'] not in TRANSITIONS
                or not valid_member(row.get('path'))
                or not valid_digest(row.get('sha256'))
                or not isinstance(row.get('dependencies'), dict)):
            raise ValueError('Invalid product schema')
        for dep, sha in row['dependencies'].items():
            if not valid_identity(dep) or not valid_digest(sha):
                raise ValueError('Invalid dependency identity')


def validate_state(state, root):
    """Comprueba dependencias, revisiones y productos materializados."""
    validate_schema(state)
    root = Path(root)
    verify_inputs(root, {state['source_path']: state['source_sha256']})
    products = state['products']
    visited = set()
    active = set()

    def visit(key):
        """Detecta ciclos y dependencias incompatibles."""
        if key in active or key not in products:
            raise ValueError('Invalid dependency graph')
        if key in visited:
            return
        active.add(key)
        row = products[key]
        if row['revision'] != state['revision']:
            raise ValueError('Invalid product contract')
        for dep, sha in row['dependencies'].items():
            visit(dep)
            if products[dep]['sha256'] != sha:
                raise ValueError('Dependency identity mismatch')
            if (row['status'] != 'pending'
                    and products[dep]['status'] != 'verified'):
                raise ValueError('Dependency not verified')
        if row['status'] != 'pending':
            verify_inputs(root, {row['path']: row['sha256']})
        active.remove(key)
        visited.add(key)

    for key in products:
        visit(key)


def validate_predecessor(state, root):
    """Comprueba el enlace inmediato sin atribuir validez a toda la cadena."""
    name = state.get('previous_checkpoint_path')
    anchor = state.get('previous_checkpoint_sha256')
    if ('previous_checkpoint_path' not in state
            and 'previous_checkpoint_sha256' not in state):
        return
    if not valid_member(name) or not valid_digest(anchor):
        raise ValueError('Invalid predecessor reference')
    verify_inputs(root, {name: anchor})
    data = (root / name).read_bytes()
    if digest(data) != anchor:
        raise ValueError('Predecessor identity mismatch')
    previous = decode_json(data)
    validate_schema(previous)
    keys = ('project_id', 'source_sha256', 'source_path', 'revision',
            'pc03', 'accepted_memory_count')
    if (previous['sequence'] + 1 != state['sequence']
            or any(previous[key] != state[key] for key in keys)):
        raise ValueError('Predecessor sequence or state mismatch')


def recover(root, name, anchor, project_id, source_sha256, revision):
    """Recupera un checkpoint con identidad externa y fuente efectiva."""
    root = Path(root)
    verify_inputs(root, {name: anchor})
    data = (root / name).read_bytes()
    if digest(data) != anchor:
        raise ValueError('Checkpoint identity mismatch')
    state = decode_json(data)
    if (not isinstance(state, dict)
            or state.get('project_id') != project_id
            or state.get('source_sha256') != source_sha256
            or state.get('revision') != revision):
        raise ValueError('Checkpoint project or revision mismatch')
    validate_state(state, root)
    validate_predecessor(state, root)
    return state


def transition(state, product_id, status, root):
    """Deriva un estado técnico sin modificar decisiones metodológicas."""
    root = Path(root)
    validate_state(state, root)
    if product_id not in state['products']:
        raise ValueError('Unknown product')
    row = state['products'][product_id]
    if status not in TRANSITIONS[row['status']]:
        raise ValueError('Invalid technical transition')
    result = copy.deepcopy(state)
    result['products'][product_id]['status'] = status
    result['sequence'] += 1
    validate_state(result, root)
    return result


def persist_transition(root, name, anchor, project_id, source_sha256,
                       revision, product_id, status, output):
    """Persiste una revisión derivada en una ruta nueva."""
    root = Path(root)
    if not valid_member(output):
        raise ValueError('Invalid checkpoint output path')
    path = root / output
    if path.resolve() != root.resolve() / output:
        raise ValueError('Invalid checkpoint output location')
    state = recover(root, name, anchor, project_id, source_sha256,
                    revision)
    result = transition(state, product_id, status, root)
    result['previous_checkpoint_sha256'] = anchor
    result['previous_checkpoint_path'] = name
    write_json(path, result)
    return result
