"""Resuelve y verifica el modelo instalado sin duplicar sus recursos."""
import json
import os
from pathlib import Path

from src.persistence.integrity import digest, file_digest

DEFAULT_MODEL = Path('/usr/share/pocketsphinx/model/en-us')
INVENTORY = Path('evidence/engineering/wp06_06/model_inventory.json')
INVENTORY_SHA = ('018f057088d475007b750659e770c64ec'
                 '064ad5456d6d3652d0ecffca33f1372')


def resolve_model(root: Path, model: Path | None = None) -> Path:
    """Valida los once recursos contra la identidad histórica anclada."""
    inventory = root / INVENTORY
    if not inventory.is_file():
        raise ValueError(f'Missing model inventory: {inventory}')
    data = inventory.read_bytes()
    if digest(data) != INVENTORY_SHA:
        raise ValueError('Model inventory identity mismatch')
    if model is None:
        model = os.environ.get("TTQA_POCKETSPHINX_MODEL") or DEFAULT_MODEL
    base = Path(model).resolve()
    if not base.is_dir():
        raise ValueError(f'Missing model directory: {base}')
    for row in json.loads(data):
        relative = Path(row['path']).relative_to(DEFAULT_MODEL)
        path = base / relative
        components = (relative, *relative.parents)
        if any((base / part).is_symlink() for part in components):
            raise ValueError(f'Symbolic model member: {relative}')
        if not path.is_file():
            raise ValueError(f'Missing model member: {relative}')
        if (path.stat().st_size != row['bytes']
                or file_digest(path) != row['sha256']):
            raise ValueError(f'Model identity mismatch: {relative}')
    return base
