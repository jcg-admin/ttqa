"""Contratos de inspección local de herramientas."""

import hashlib
import subprocess
from pathlib import Path


def identify_file(path: Path) -> dict | None:
    """Identifica los bytes de un archivo regular sin modificarlo."""
    if not path.is_file():
        return None
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'path': str(path), 'bytes': path.stat().st_size,
            'sha256': digest}


def run_command(args: list[str], timeout: float = 20) -> dict:
    """Ejecuta argumentos explícitos y conserva salida y diagnóstico."""
    result = {'argv': list(args), 'exit_code': None, 'stdout': '',
              'stderr': ''}
    try:
        process = subprocess.run(args, capture_output=True, text=True,
                                 errors='replace', timeout=timeout,
                                 check=False)
    except FileNotFoundError as error:
        return dict(result, status='not_located', stderr=str(error))
    except subprocess.TimeoutExpired as error:
        return dict(result, status='timeout', stderr=str(error))
    except OSError as error:
        return dict(result, status='execution_error', stderr=str(error))
    return dict(result, status='executed', exit_code=process.returncode,
                stdout=process.stdout, stderr=process.stderr)


def classify_probe(located: bool, checks: list[bool]) -> str:
    """Distingue localización, controles completos y controles parciales."""
    if not located:
        return 'not_located'
    if not checks:
        return 'located_not_retested'
    if all(checks):
        return 'qualified_limited'
    if any(checks):
        return 'functional_partial'
    return 'failed_control'


def dictionary_inventory(base: Path) -> dict:
    """Registra una pareja Hunspell y su número de entradas declarado."""
    aff = base / 'es_MX.aff'
    dic = base / 'es_MX.dic'
    lines = dic.read_bytes().splitlines()
    declared = int(lines[0])
    actual = len(lines) - 1
    encoding = next((line.split()[1].decode('ascii')
                     for line in aff.read_bytes().splitlines()
                     if line.startswith(b'SET ')), None)
    return {'aff': identify_file(aff), 'dic': identify_file(dic),
            'declared_entries': declared, 'actual_entries': actual,
            'count_matches': declared == actual, 'encoding': encoding}
