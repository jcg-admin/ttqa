"""Contrasta los consumidores migrados con sus revisiones preservadas."""

import ast
import re
import unicodedata
from pathlib import Path
from types import SimpleNamespace

from src.normalization.unicode import collapse_whitespace, normalize_text
from tools.hunspell_native import Hunspell

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / 'history/revisions/0.3.3-wp05-01'


def isolated_function(path: Path, name: str):
    """Recupera la declaración sin ejecutar el punto de entrada."""
    tree = ast.parse(path.read_text(encoding='utf-8'))
    node = next(item for item in ast.walk(tree)
                if isinstance(item, ast.FunctionDef) and item.name == name)
    scope = {'re': re, 'unicodedata': unicodedata,
             'collapse_whitespace': collapse_whitespace}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'),
         scope)
    return scope[name]


def test_structural_consumer_parity():
    """Compara la normalización de espacios antes y después de migrar."""
    relative = 'tools/verify_structures.py'
    old = isolated_function(HISTORY / relative, 'normalize')
    new = isolated_function(ROOT / relative, 'normalize')
    values = ['', '  A  B ', '\tMe\u0301xico\r\n ﬁ ', '\u00a0\u2003',
              'x\x1cy', 'á\nñ', 'a\u200bb']
    for value in values:
        assert old(value) == new(value) == collapse_whitespace(value)


def test_native_encoding_consumer_parity():
    """Comprueba paridad de consultas NFC sin cargar el manejador nativo."""
    old = isolated_function(HISTORY / 'tools/hunspell_native.py', '_encode')
    adapter = SimpleNamespace(handle=True, encoding='utf-8')
    for value in ['Me\u0301xico', 'solución', 'ﬁ', '²', '😀', '']:
        actual = Hunspell._encode(adapter, value)
        assert actual == old(adapter, value)
        assert actual == normalize_text(value).encode('utf-8')
