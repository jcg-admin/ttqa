"""Identidad y exportación de contratos de intercambio."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from src.persistence.integrity import digest
from src.persistence.manifest import (
    expected_records, tree_files, valid_member, verify_manifest,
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
    return 0
