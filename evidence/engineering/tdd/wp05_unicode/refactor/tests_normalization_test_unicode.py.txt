"""Comprueba normalización, pérdida potencial y localizadores."""

import itertools
import unicodedata

import pytest

from src.normalization.unicode import (
    collapse_whitespace, normalize_text, normalize_with_spans,
)


def test_nfc():
    """Compone acentos sin eliminar distinciones ni ligaduras."""
    assert normalize_text('Me\u0301xico ﬁ') == 'México ﬁ'


def test_nfd():
    """Descompone formas canónicas."""
    assert normalize_text('é', 'NFD') == 'e\u0301'


def test_nfkc():
    """La compatibilidad es una elección explícita y puede perder forma."""
    assert normalize_text('ﬁ ① ²', 'NFKC') == 'fi 1 2'


def test_nfkd():
    """Descompone compatibilidad y equivalencia canónica."""
    assert normalize_text('ﬁ é', 'NFKD') == 'fi e\u0301'


def test_invalid_form():
    """Rechaza formas desconocidas incluso con texto vacío."""
    with pytest.raises(ValueError, match='form'):
        normalize_text('', 'invalid')


def test_invalid_text():
    """Rechaza tipos que no representan texto."""
    with pytest.raises(TypeError):
        normalize_text(b'abc')


def test_composition_span():
    """Localiza una composición y los caracteres posteriores."""
    result = normalize_with_spans('Me\u0301xico')
    assert result.original == 'Me\u0301xico'
    assert result.text == 'México'
    assert result.source_span(1, 2) == (1, 3)
    assert result.source_span(2, 3) == (3, 4)


def test_expansion_span():
    """Dos caracteres derivados pueden tener un mismo origen."""
    result = normalize_with_spans('aﬁb', 'NFKC')
    assert result.text == 'afib'
    assert result.spans == ((0, 1), (1, 2), (1, 2), (2, 3))


def test_reordered_marks():
    """El intervalo conservador incluye las marcas reordenadas."""
    result = normalize_with_spans('q\u0307\u0323x', 'NFD')
    assert result.text == 'q\u0323\u0307x'
    assert result.source_span(1, 2) == (0, 3)
    assert result.source_span(3, 4) == (3, 4)


def test_hangul():
    """No separa una composición Hangul entre localizadores."""
    result = normalize_with_spans('x\u1100\u1161\u11a8y')
    assert result.text == 'x각y'
    assert result.spans == ((0, 1), (1, 4), (4, 5))


def test_invalid_span():
    """Rechaza intervalos vacíos, negativos o fuera del resultado."""
    result = normalize_with_spans('a')
    for start, end in [(0, 0), (-1, 1), (0, 2), (True, 1)]:
        with pytest.raises(ValueError):
            result.source_span(start, end)


def test_whitespace():
    """Preserva el contrato histórico separado de Unicode."""
    assert collapse_whitespace(' \n A\u00a0B\t ') == 'A B'


def test_empty():
    """El texto vacío no genera localizadores ficticios."""
    result = normalize_with_spans('')
    assert (result.original, result.text, result.spans) == ('', '', ())


def test_combinations():
    """Contrasta combinaciones con la implementación estándar completa."""
    alphabet = ['a', 'é', '\u0301', '\u0323', '\u1100', '\u1161',
                '\u11a8', 'ﬁ', '\u0344', '\u0f73', '😀']
    for form in ('NFC', 'NFD', 'NFKC', 'NFKD'):
        for parts in itertools.product(alphabet, repeat=2):
            source = ''.join(parts)
            result = normalize_with_spans(source, form)
            assert result.text == unicodedata.normalize(form, source)
            assert len(result.spans) == len(result.text)
            assert all(0 <= a < b <= len(source) for a, b in result.spans)
