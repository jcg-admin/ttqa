"""Contratos de identidad de archivos y bytes."""

import hashlib
from pathlib import Path

DEFAULT_CHUNK_SIZE = 1024 * 1024


def digest(data: bytes) -> str:
    """Calcula la identidad SHA-256 de los bytes."""
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path, chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
    """Calcula la identidad de un archivo por bloques."""
    if type(chunk_size) is not int or chunk_size <= 0:
        raise ValueError('Chunk size must be a positive integer')
    with path.open('rb') as stream:
        result = hashlib.sha256()
        while chunk := stream.read(chunk_size):
            result.update(chunk)
    return result.hexdigest()
