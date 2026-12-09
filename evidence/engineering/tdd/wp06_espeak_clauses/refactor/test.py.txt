"""Contratos de recuperación completa de cláusulas fonéticas."""

import ctypes as c

import pytest

from tools.research.espeak_phonetics import collect_phonemes


def translator(steps):
    """Simula el avance del puntero y la devolución de cada cláusula."""
    responses = iter(steps)

    def translate(pointer, textmode, mode):
        """Aplica un desplazamiento relativo o finaliza el texto."""
        assert textmode == 1 and mode == 2
        state = c.cast(pointer, c.POINTER(c.c_void_p))
        advance, result = next(responses)
        state[0] = None if advance is None else state[0] + advance
        return result

    return translate


def test_all_clauses():
    """No pierde cláusulas posteriores ni agrega el final vacío."""
    fn = translator([(2, b' a'), (1, b' b'), (None, b'')])
    assert collect_phonemes('a,b', fn, 2) == ['a', 'b']


@pytest.mark.parametrize('advance', [0, -1, 99])
def test_invalid_progress(advance):
    """Rechaza punteros que no avanzan dentro del búfer."""
    with pytest.raises(ValueError):
        collect_phonemes('abc', translator([(advance, b'a')]), 2)


def test_null_result():
    """Rechaza una respuesta nula."""
    with pytest.raises(ValueError):
        collect_phonemes('a', translator([(None, None)]), 2)


def test_nul_input():
    """No permite truncar silenciosamente la entrada."""
    with pytest.raises(ValueError):
        collect_phonemes('a\x00b', translator([(None, b'a')]), 2)


def test_empty():
    """No llama al motor para un texto vacío."""
    assert collect_phonemes('', translator([]), 2) == []


def test_single_clause():
    """Preserva la respuesta de una sola cláusula."""
    assert collect_phonemes('a', translator([(None, b' a')]), 2) == ['a']
