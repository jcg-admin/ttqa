"""Verifica la recuperación en otro proceso de Python."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from src.continuity.checkpoint import transition
from src.persistence.integrity import digest
from src.persistence.json_io import write_json


def test_restart():
    """Reanuda un producto persistido sin usar memoria del productor."""
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'source').write_bytes(b'source')
        sha = digest(b'source')
        state = dict(project_id='alpha', source_sha256=sha,
                     revision='r1', source_path='source', sequence=0,
                     pc03={'U1': 'open'}, accepted_memory_count=0,
                     products={'A': dict(status='pending', path='source',
                                         sha256=sha, revision='r1',
                                         dependencies={})})
        state = transition(state, 'A', 'produced', root)
        path = root / 'state.json'
        write_json(path, state)
        command = (
            'from pathlib import Path; import sys,json; '
            'from src.continuity.checkpoint import recover,transition; '
            's=recover(Path(sys.argv[1]),"state.json",sys.argv[2],'
            '"alpha",sys.argv[3],"r1"); '
            'print(json.dumps(transition(s,"A","verified",'
            'Path(sys.argv[1]))))'
        )
        result = subprocess.run(
            [sys.executable, '-B', '-c', command, str(root),
             digest(path.read_bytes()), sha], check=True,
            capture_output=True, text=True,
        )
        final = json.loads(result.stdout)
        assert final['sequence'] == 2
        assert final['products']['A']['status'] == 'verified'
        assert final['pc03'] == {'U1': 'open'}
        assert json.loads(path.read_text()) == state
