"""Verifica la identidad del expediente histórico GI05."""

import io
import stat
from pathlib import Path
from zipfile import ZipFile

from src.persistence.integrity import digest
from src.persistence.json_io import decode_json
from src.persistence.manifest import valid_member


def verify_gi05_archive(source: Path, expected_sha256: str) -> dict:
    """Verifica el mapa original bajo una identidad externa autorizada."""
    data = source.read_bytes()
    if digest(data) != expected_sha256:
        raise ValueError('Historical archive identity mismatch')
    with ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Duplicate historical member')
        for info in archive.infolist():
            mode = stat.S_IFMT(info.external_attr >> 16)
            if (not valid_member(info.filename) or info.is_dir()
                    or (info.create_system == 3
                        and mode not in (0, stat.S_IFREG))):
                raise ValueError(f'Invalid historical member: {info.filename}')
        if 'manifest.json' not in names:
            raise ValueError('Missing historical manifest')
        manifest = decode_json(archive.read('manifest.json'))
        if not isinstance(manifest, dict):
            raise ValueError('Invalid historical manifest')
        expected = manifest.get('files')
        if not isinstance(expected, dict) or 'manifest.json' in expected:
            raise ValueError('Invalid historical manifest')
        if set(names) != set(expected) | {'manifest.json'}:
            raise ValueError('Historical manifest coverage mismatch')
        for name, sha in expected.items():
            if digest(archive.read(name)) != sha:
                raise ValueError(
                    f'Historical member checksum mismatch: {name}')
    return {'verified': len(expected), 'members': len(names),
            'status': 'pass'}
