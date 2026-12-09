"""Caracteriza funciones recuperadas sin ejecutar constructores históricos."""

import ast
import re
import unicodedata
from pathlib import Path
from types import SimpleNamespace

from src.normalization.unicode import collapse_whitespace, normalize_text

ROOT = Path(__file__).resolve().parents[2]


def recovered_function(path, name):
    """Recupera una declaración aislada de su punto de entrada."""
    tree = ast.parse((ROOT / path).read_text())
    node = next(item for item in ast.walk(tree)
                if isinstance(item, ast.FunctionDef) and item.name == name)
    scope = {'re': re, 'unicodedata': unicodedata,
             'collapse_whitespace': collapse_whitespace,
             'normalize_text': normalize_text}
    exec(compile(ast.Module(body=[node], type_ignores=[]), path, 'exec'),
         scope)
    return scope[name]


def test_whitespace_regex():
    """Conserva el contrato histórico de espacios, no de composición."""
    function = recovered_function('tools/verify_structures.py', 'normalize')
    assert function('  Me\u0301xico\t\n\u00a0ﬁ  ') == 'Me\u0301xico ﬁ'


def test_whitespace_split():
    """Caracteriza la variante histórica basada en split."""
    path = 'recovered/ttqa_140_evidence/experiments/gp05_pilot.py'
    function = recovered_function(path, 'normalized')
    assert function('\n A\u2003B \t') == 'A B'


def test_hunspell_encoding():
    """Comprueba NFC de consulta sin cambiar la representación original."""
    function = recovered_function('src/linguistics/hunspell.py', '_encode')
    adapter = SimpleNamespace(handle=True, encoding='utf-8')
    assert function(adapter, 'Me\u0301xico') == 'México'.encode()
