"""Contratos de verificación de manifiestos acumulativos."""

import io
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath

from .integrity import digest, file_digest
from .json_io import decode_json

MANIFEST_NAME = 'manifest.json'


def valid_member(name: str) -> bool:
    """Comprueba la forma canónica de una ruta relativa de archivo."""
    if not isinstance(name, str) or not name or name == '.':
        return False
    path = PurePosixPath(name)
    return (not path.is_absolute() and '..' not in path.parts
            and '\\' not in name and '\x00' not in name and '!/' not in name
            and not re.match(r'^[A-Za-z]:', name)
            and path.as_posix() == name)


def tree_files(root: Path) -> dict[str, Path]:
    """Recupera archivos regulares sin seguir enlaces simbólicos."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f'Invalid project directory: {root}')
    files = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Symbolic link in project: {path}')
        if path.is_dir():
            continue
        name = path.relative_to(root).as_posix()
        if not path.is_file() or not valid_member(name):
            raise ValueError(f'Invalid project member: {name}')
        files[name] = path
    return files


def manifest_records(root: Path) -> list[dict]:
    """Inventaría archivos regulares con excepción del manifiesto raíz."""
    return [{'path': name, 'bytes': path.stat().st_size,
             'sha256': file_digest(path)}
            for name, path in tree_files(root).items()
            if name != MANIFEST_NAME]


def expected_records(data: bytes) -> dict:
    """Valida la forma, tipos e identidad declarada de cada registro."""
    manifest = decode_json(data)
    if (not isinstance(manifest, dict)
            or manifest.get('algorithm', 'SHA-256') != 'SHA-256'
            or not isinstance(manifest.get('files'), list)):
        raise ValueError('Invalid SHA-256 manifest')
    expected = {}
    for row in manifest['files']:
        if not isinstance(row, dict):
            raise ValueError('Invalid manifest record')
        name = row.get('path')
        size = row.get('bytes')
        sha = row.get('sha256')
        if (not valid_member(name) or name in expected
                or name == MANIFEST_NAME or type(size) is not int
                or size < 0 or not isinstance(sha, str)
                or re.fullmatch(r'[0-9a-f]{64}', sha) is None):
            raise ValueError(f'Invalid manifest record: {name}')
        expected[name] = row
    return expected


def verify_records(names, read, identity) -> dict:
    """Comprueba cobertura, tamaño e identidad sin alterar los archivos."""
    if MANIFEST_NAME not in names:
        raise ValueError('Missing root manifest')
    expected = expected_records(read(MANIFEST_NAME))
    if set(names) != set(expected) | {MANIFEST_NAME}:
        raise ValueError('Manifest coverage mismatch')
    for name, row in expected.items():
        size, sha = identity(name)
        if size != row['bytes'] or sha != row['sha256']:
            raise ValueError(f'Manifest hash or size mismatch: {name}')
    return {'verified': len(expected), 'members': len(names),
            'status': 'pass'}


def zip_identity(archive: zipfile.ZipFile, name: str) -> tuple[int, str]:
    """Recupera la identidad del contenido y comprueba su CRC al leerlo."""
    data = archive.read(name)
    return len(data), digest(data)


def verify_zip(source) -> dict:
    """Valida miembros ZIP regulares sin extraerlos al sistema de archivos."""
    with zipfile.ZipFile(source) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Duplicate ZIP member')
        for entry in archive.infolist():
            mode = stat.S_IFMT(entry.external_attr >> 16)
            if (not valid_member(entry.filename) or entry.is_dir()
                    or (entry.create_system == 3
                        and mode not in (0, stat.S_IFREG))):
                raise ValueError(f'Invalid ZIP member: {entry.filename}')
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC mismatch')
        return verify_records(names, archive.read,
                              lambda name: zip_identity(archive, name))


def verify_manifest(source: Path | bytes) -> dict:
    """Verifica un árbol o ZIP contra su manifiesto, sin usar assert."""
    if isinstance(source, bytes):
        return verify_zip(io.BytesIO(source))
    if source.is_symlink():
        raise ValueError(f'Symbolic link in project: {source}')
    if source.is_file():
        return verify_zip(source)
    files = tree_files(source)
    return verify_records(
        files, lambda name: files[name].read_bytes(),
        lambda name: (files[name].stat().st_size, file_digest(files[name])))
