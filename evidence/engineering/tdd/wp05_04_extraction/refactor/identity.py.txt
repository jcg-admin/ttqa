"""Contratos de identidad sobre una instantánea de bytes."""

import re
from dataclasses import dataclass
from pathlib import Path

from src.persistence.integrity import digest


@dataclass(frozen=True)
class DocumentIdentity:
    """Identifica bytes exactos, independientemente de su ubicación."""

    sha256: str
    size_bytes: int


@dataclass(frozen=True)
class DocumentSnapshot:
    """Conserva el contenido leído y su identidad documental."""

    identity: DocumentIdentity
    content: bytes


def read_document(
    path: Path, expected_sha256: str | None = None,
) -> DocumentSnapshot:
    """Recupera una instantánea de entrada con identidad comprobada."""
    if expected_sha256 is not None and (
        not isinstance(expected_sha256, str)
        or re.fullmatch(r'[0-9a-f]{64}', expected_sha256) is None
    ):
        raise ValueError('Invalid expected SHA-256')
    path = Path(path)
    if not path.is_file():
        raise ValueError(f'Expected a regular file: {path}')
    content = path.read_bytes()
    actual = digest(content)
    if expected_sha256 is not None and actual != expected_sha256:
        raise ValueError(f'Document identity mismatch: {path}')
    return DocumentSnapshot(DocumentIdentity(actual, len(content)), content)
