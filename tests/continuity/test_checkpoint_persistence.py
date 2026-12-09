"""Pruebas de revisiones inmutables y recuperación tras interrupción."""

import json
import subprocess
import sys

import pytest

from src.continuity.checkpoint import persist_transition, recover
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import write_json


@pytest.fixture
def project(tmp_path):
    """Crea una entrada cuyo ancla se conserva fuera de la recuperación."""
    (tmp_path / 'source').write_bytes(b'original')
    (tmp_path / 'output').write_bytes(b'product')
    sha = digest(b'original')
    state = dict(
        project_id='alpha', revision='r1', source_path='source',
        source_sha256=sha, sequence=0, pc03={'U1': 'open'},
        accepted_memory_count=0,
        products={'A': dict(status='pending', path='output',
                            sha256=digest(b'product'), revision='r1',
                            dependencies={})},
    )
    write_json(tmp_path / 'initial.json', state)
    return tmp_path, state, file_digest(tmp_path / 'initial.json')


def persist(project, output='next.json', anchor=None):
    """Invoca el contrato con identidad explícita."""
    root, state, expected = project
    return persist_transition(
        root, 'initial.json', expected if anchor is None else anchor,
        'alpha', state['source_sha256'], 'r1', 'A', 'produced', output,
    )


def test_persist_revision(project):
    """Preserva el padre y enlaza la revisión mediante su huella."""
    root, state, anchor = project
    result = persist(project)
    assert result['sequence'] == 1
    assert result['previous_checkpoint_sha256'] == anchor
    assert result['previous_checkpoint_path'] == 'initial.json'
    assert result['pc03'] == state['pc03']
    assert json.loads((root / 'next.json').read_text()) == result
    assert file_digest(root / 'initial.json') == anchor


def test_no_overwrite(project):
    """Nunca sustituye un checkpoint previo ni otro archivo."""
    root, _, anchor = project
    with pytest.raises(FileExistsError):
        persist(project, 'initial.json')
    assert file_digest(root / 'initial.json') == anchor


def test_invalid_anchor_no_output(project):
    """Una recuperación inválida no materializa una nueva revisión."""
    root, _, _ = project
    with pytest.raises(ValueError):
        persist(project, anchor='0' * 64)
    assert not (root / 'next.json').exists()


def test_unsafe_output(project):
    """Rechaza rutas fuera de la raíz autorizada."""
    with pytest.raises(ValueError):
        persist(project, '../outside.json')


def test_symlink_parent(project):
    """No permite escribir a través de un directorio enlazado."""
    root, _, _ = project
    (root / 'alias').symlink_to(root, target_is_directory=True)
    with pytest.raises(ValueError):
        persist(project, 'alias/next.json')


def test_partial_file(project):
    """Un estado truncado no reemplaza la última revisión válida."""
    root, state, anchor = project
    (root / 'partial.json').write_bytes(b'{"project_id":')
    with pytest.raises(ValueError):
        recover(root, 'partial.json', anchor, 'alpha',
                state['source_sha256'], 'r1')
    assert recover(root, 'initial.json', anchor, 'alpha',
                   state['source_sha256'], 'r1') == state


def test_cli_transition(project):
    """Ejecuta una transición mediante el punto de entrada reutilizable."""
    root, state, anchor = project
    command = [sys.executable, '-B', '-m', 'scripts.recover_checkpoint',
               str(root), 'initial.json', 'next.json', '--anchor', anchor,
               '--project', 'alpha', '--source-sha256',
               state['source_sha256'], '--revision', 'r1',
               '--product', 'A', '--status', 'produced']
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    output = json.loads(result.stdout)
    assert output['sha256'] == file_digest(root / 'next.json')
    assert output['sequence'] == 1
    command[command.index('--anchor') + 1] = '0' * 64
    failed = subprocess.run(command, capture_output=True, text=True)
    assert failed.returncode != 0


def test_interrupted_producer(project):
    """Persiste y termina anormalmente; otro proceso reanuda el trabajo."""
    root, state, anchor = project
    sha = state['source_sha256']
    expected = dict(state)
    expected['products'] = {'A': dict(state['products']['A'],
                                      status='produced')}
    expected.update(sequence=1, previous_checkpoint_sha256=anchor,
                    previous_checkpoint_path='initial.json')
    # La huella de salida esperada se deriva del fixture, no del productor.
    data = (json.dumps(expected, indent=2, ensure_ascii=False,
                       allow_nan=False) + '\n').encode()
    command = (
        'import os,sys; '
        'from src.continuity.checkpoint import persist_transition; '
        'persist_transition(sys.argv[1],"initial.json",sys.argv[2],'
        '"alpha",sys.argv[3],"r1","A","produced","next.json"); '
        'os._exit(17)'
    )
    interrupted = subprocess.run(
        [sys.executable, '-B', '-c', command, str(root), anchor, sha],
        capture_output=True, text=True,
    )
    assert interrupted.returncode == 17, interrupted.stderr
    assert (root / 'next.json').read_bytes() == data
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'scripts.recover_checkpoint',
         str(root), 'next.json', 'verified.json', '--anchor', digest(data),
         '--project', 'alpha', '--source-sha256', sha, '--revision', 'r1',
         '--product', 'A', '--status', 'verified'],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    final = json.loads((root / 'verified.json').read_text())
    assert final['sequence'] == 2
    assert final['products']['A']['status'] == 'verified'
    assert final['pc03'] == state['pc03']
    assert final['accepted_memory_count'] == 0
    assert final['previous_checkpoint_sha256'] == digest(data)
    assert file_digest(root / 'initial.json') == anchor
