"""Contratos de coordenadas UTF-16 sin pérdida de identidad."""

import pytest

from src.normalization.unicode import utf16_span


@pytest.mark.parametrize('text,start,end,expected', [
    ('a😀b', 1, 3, (1, 2)), ('a😀b', 3, 4, (2, 3)),
    ('e\u0301', 0, 2, (0, 2)), ('', 0, 0, (0, 0)),
    ('😀', 2, 2, (1, 1)), ('a\x00b', 1, 2, (1, 2)),
])
def test_offsets(text, start, end, expected):
    """Traduce únicamente límites válidos de puntos de código."""
    assert utf16_span(text, start, end) == expected


@pytest.mark.parametrize('text,start,end', [
    ('😀', 0, 1), ('😀', 1, 2), ('a', -1, 0), ('a', 0, 2),
    ('a', 1, 0), ('a', True, 1), ('\ud800', 0, 1),
])
def test_invalid_offsets(text, start, end):
    """Rechaza intervalos ambiguos o representaciones inválidas."""
    with pytest.raises(ValueError):
        utf16_span(text, start, end)
