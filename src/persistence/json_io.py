"""Contratos de persistencia JSON UTF-8."""

import json
from pathlib import Path


def unique_pairs(pairs: list[tuple]) -> dict:
    """Rechaza claves duplicadas para evitar interpretaciones ambiguas."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def reject_constant(value: str):
    """Rechaza números no finitos fuera del contrato JSON."""
    raise ValueError(f'Invalid JSON constant: {value}')


def decode_json(data: bytes | str):
    """Rechaza claves duplicadas y constantes JSON inválidas."""
    return json.loads(data, object_pairs_hook=unique_pairs,
                      parse_constant=reject_constant)


def read_json(path: Path):
    """Recupera un valor JSON UTF-8."""
    return decode_json(path.read_text(encoding='utf-8'))


def write_json(path: Path, value, *, overwrite: bool = False) -> None:
    """Persiste un valor JSON sin sustituirlo por defecto."""
    content = json.dumps(value, indent=2, ensure_ascii=False,
                         allow_nan=False) + '\n'
    with path.open('w' if overwrite else 'x', encoding='utf-8',
                   newline='\n') as stream:
        stream.write(content)
