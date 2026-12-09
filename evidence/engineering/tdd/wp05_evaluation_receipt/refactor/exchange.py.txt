"""Identidad y exportación de contratos de intercambio."""

import io
import stat
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from src.persistence.integrity import digest
from src.persistence.json_io import decode_json
from src.persistence.manifest import (
    expected_records, valid_member, verify_manifest,
)


def exchange_identity(folder: Path, expected_sha256: str) -> dict:
    """Verifica identidad externa y cobertura del expediente."""
    manifest = (folder / 'manifest.json').read_bytes()
    if digest(manifest) != expected_sha256:
        raise ValueError('Exchange manifest identity mismatch')
    result = verify_manifest(folder)
    return {**result, 'manifest_sha256': expected_sha256}


def confined_file(root: Path, name: str) -> Path:
    """Recupera únicamente un archivo regular dentro de la raíz."""
    if not valid_member(name):
        raise ValueError(f'Unsafe exchange path: {name}')
    path = root / name
    if path.resolve() != root.resolve() / name or not path.is_file():
        raise ValueError(f'Invalid exchange file: {name}')
    return path


def export_contract(root, manifest_path, mapping, output, expected_sha256):
    """Exporta los miembros declarados sin incluir información ajena."""
    root, manifest_path, output = map(Path, (root, manifest_path, output))
    manifest = confined_file(
        root, manifest_path.relative_to(root).as_posix()).read_bytes()
    if digest(manifest) != expected_sha256:
        raise ValueError('Exchange manifest identity mismatch')
    records = expected_records(manifest)
    if set(mapping) != set(records):
        raise ValueError('Exchange coverage mismatch')
    payload = {}
    for name, record in records.items():
        data = confined_file(root, mapping[name]).read_bytes()
        if (len(data), digest(data)) != (record['bytes'], record['sha256']):
            raise ValueError(f'Exchange member identity mismatch: {name}')
        payload[name] = data
    payload['manifest.json'] = manifest
    with ZipFile(output, 'x', ZIP_DEFLATED) as archive:
        for name, data in sorted(payload.items()):
            archive.writestr(name, data)
    verify_manifest(output)
    with ZipFile(output) as archive:
        for name, data in payload.items():
            if archive.read(name) != data:
                raise ValueError(f'Exported member mismatch: {name}')
    return len(payload)


def copy_legacy_exchange(source, output, expected_sha256):
    """Preserva un intercambio histórico con manifiesto sin tamaños."""
    data = Path(source).read_bytes()
    if digest(data) != expected_sha256:
        raise ValueError('Legacy exchange identity mismatch')
    with ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or 'manifest.json' not in names:
            raise ValueError('Invalid legacy exchange member coverage')
        for info in archive.infolist():
            mode = stat.S_IFMT(info.external_attr >> 16)
            if (not valid_member(info.filename) or info.is_dir()
                    or (info.create_system == 3
                        and mode not in (0, stat.S_IFREG))):
                raise ValueError(f'Invalid legacy member: {info.filename}')
        rows = decode_json(archive.read('manifest.json'))['files']
        expected = {row['path']: row['sha256'] for row in rows}
        if (len(expected) != len(rows) or 'manifest.json' in expected
                or set(names) != set(expected) | {'manifest.json'}):
            raise ValueError('Legacy manifest coverage mismatch')
        for name, sha in expected.items():
            if digest(archive.read(name)) != sha:
                raise ValueError(f'Legacy member checksum mismatch: {name}')
        if archive.testzip() is not None:
            raise ValueError('Legacy ZIP CRC mismatch')
    with Path(output).open('xb') as stream:
        stream.write(data)
    return len(names)
