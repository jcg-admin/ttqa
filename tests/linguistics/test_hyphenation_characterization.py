"""Caracteriza división tipográfica sin autorizar cambios al original."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

import pyphen
import pytest

from src.normalization.unicode import normalize_with_spans


@pytest.fixture
def dictionary(tmp_path):
    """Carga los patrones originales con mínimos explícitos."""
    archive = Path(__file__).resolve().parents[2] / 'resources/rla-es-master.zip'
    with ZipFile(archive) as source:
        data = source.read('rla-es-master/separacion/hyph_es.dic')
    assert hashlib.sha256(data).hexdigest() == (
        'a95be7365a482b930ade0ff54d413cd24357ade97cefd434b704286eda828d71'
    )
    assert {'LEFTHYPHENMIN 2', 'RIGHTHYPHENMIN 2'} <= set(
        data.decode('utf-8').splitlines())
    path = tmp_path / 'hyph_es.dic'
    path.write_bytes(data)
    return pyphen.Pyphen(filename=path, left=2, right=2)


@pytest.mark.parametrize('word,expected', [
    ('casa', [2]), ('reconstrucción', [2, 6, 10]), ('canción', [3]),
    ('cancio\u0301n', [3]), ('teórico-práctico', [3, 5, 8, 12, 14]),
    ('socioeconómico', [2, 5, 8, 10, 12]), ('Business', [2, 4]),
    ('Analyst', []), ('software', [4, 6]), ('examen', []),
    ('re-construcción', [3, 7, 11]), ('😀canción', [4]),
])
def test_typographic_positions(dictionary, word, expected):
    """Verifica posiciones observadas y reconstrucción reversible."""
    positions = dictionary.positions(word)
    assert positions == expected
    assert all(2 <= p <= len(word) - 2 for p in positions)
    bounds = [0, *positions, len(word)]
    assert ''.join(word[a:b] for a, b in zip(bounds, bounds[1:])) == word
    assert dictionary.inserted(word, hyphen='|').replace('|', '') == word
    print(repr(word), positions)


def test_minima_and_ambiguity(dictionary):
    """Distingue una división posible de una decisión de reconstrucción."""
    assert (dictionary.left, dictionary.right) == (2, 2)
    assert dictionary.positions('sol') == []
    assert 2 in dictionary.positions('reconstrucción')
    assert 3 in dictionary.positions('re-construcción')
    # Ambas grafías existen como entradas posibles; el patrón no decide.
    assert dictionary.inserted('re-construcción').count('-') > 1
    original = '😀 cancio\u0301n'
    normalized = normalize_with_spans(original)
    start, end = normalized.source_span(2, len(normalized.text))
    assert original[start:end] == 'cancio\u0301n'
    assert normalized.text[2:] == 'canción'


@pytest.mark.parametrize('source,joined,kept', [
    ('recons-\ntrucción', 'reconstrucción', 'recons-trucción'),
    ('teórico-\npráctico', 'teóricopráctico', 'teórico-práctico'),
    ('Business-\nAnalyst', 'BusinessAnalyst', 'Business-Analyst'),
])
def test_line_break_candidates(dictionary, source, joined, kept):
    """Conserva las alternativas sin seleccionar una reconstrucción."""
    left, right = source.split('-\n')
    assert joined == left + right
    assert kept == left + '-' + right
    assert source[:len(left)] == left
    assert source[len(left) + 2:] == right
    positions = dictionary.positions(joined)
    print(repr(source), positions, len(left) in positions)
    if source.startswith('recons'):
        assert len(left) in positions
    assert left + '-\n' + right == source
