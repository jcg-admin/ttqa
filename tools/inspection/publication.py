"""Publica un árbol acumulativo y verifica su identidad desde el ZIP."""

import os
import zipfile
from pathlib import Path

from src.persistence.integrity import digest
from src.persistence.json_io import write_json
from src.persistence.manifest import manifest_records, valid_member
from tools.inspection.code_inventory import verify_manifest


def preserve_and_replace(root, path, content, history):
    """Conserva la revisión anterior antes de escribir una nueva."""
    if not valid_member(path) or not valid_member(history):
        raise ValueError('Unsafe revision path')
    current = root / path
    previous = root / history / path
    previous.parent.mkdir(parents=True, exist_ok=True)
    if current.is_symlink() or not current.is_file():
        raise ValueError(f'Invalid original file: {path}')
    with previous.open('xb') as stream:
        stream.write(current.read_bytes())
    if digest(previous.read_bytes()) != digest(current.read_bytes()):
        raise ValueError(f'Historical revision mismatch: {path}')
    current.write_bytes(content)
    return previous.relative_to(root).as_posix()


def publish_tree(root, output, revision):
    """Genera el manifiesto, publica el ZIP y verifica todos sus miembros."""
    root, output = Path(root), Path(output)
    if output.exists():
        raise FileExistsError(f'Output already exists: {output}')
    if output.resolve().is_relative_to(root.resolve()):
        raise ValueError('Output archive must be outside the source tree')
    records = manifest_records(root)
    manifest = {'revision': revision, 'algorithm': 'SHA-256',
                'files': records}
    write_json(root / 'manifest.json', manifest, overwrite=True)
    # No se publica el nombre definitivo hasta verificar el archivo temporal.
    pending = output.with_name(output.name + '.pending')
    with zipfile.ZipFile(pending, 'x', zipfile.ZIP_DEFLATED,
                         compresslevel=6) as archive:
        for row in records:
            archive.write(root / row['path'], row['path'])
        archive.write(root / 'manifest.json', 'manifest.json')
    content = pending.read_bytes()
    count = verify_manifest(content)
    if count != len(records):
        raise ValueError('Release manifest count mismatch')
    # Un enlace duro evita sobrescribir una publicación concurrente.
    os.link(pending, output)
    pending.unlink()
    return {'archive': output.name, 'bytes': len(content),
            'sha256': digest(content), 'manifest_entries': count,
            'files': count + 1, 'crc': 'pass', 'coverage': 'pass'}
