"""Publica un árbol acumulativo y verifica su identidad desde el ZIP."""

import json
import os
import zipfile
from pathlib import Path

from tools.inspection.code_inventory import digest, valid_member, verify_manifest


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


def manifest_records(root):
    """Recupera los archivos regulares de un árbol sin seguir enlaces."""
    records = []
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Symbolic link in release: {path}')
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f'Non-regular release member: {path}')
        relative = path.relative_to(root).as_posix()
        if relative == 'manifest.json':
            continue
        if not valid_member(relative):
            raise ValueError(f'Invalid release member: {relative}')
        data = path.read_bytes()
        records.append({'path': relative, 'bytes': len(data),
                        'sha256': digest(data)})
    return records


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
    (root / 'manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8')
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
