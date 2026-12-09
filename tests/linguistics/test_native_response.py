"""Verifica respuestas nativas incompatibles con el contrato."""

import ctypes as ct
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.linguistics.hunspell import Hunspell

ROOT = Path(__file__).resolve().parents[2] / 'resources/expanded'


@pytest.fixture
def handle():
    """Proporciona un manejador simulado para respuestas anómalas."""
    library = MagicMock()
    library.Hunspell_create.return_value = 123
    library.Hunspell_get_dic_encoding.return_value = b'UTF-8'
    with patch('src.linguistics.hunspell.ct.CDLL', return_value=library):
        with Hunspell(ROOT / 'es_MX.aff', ROOT / 'es_MX.dic') as native:
            yield native, library


@pytest.mark.parametrize('count', [-1, 3])
def test_spell_invalid_code(handle, count):
    """No transforma códigos inesperados en reconocimiento válido."""
    native, library = handle
    library.Hunspell_spell.return_value = count
    with pytest.raises(RuntimeError):
        native.spell('casa')


def test_positive_count_null_list(handle):
    """Rechaza una lista nula cuando se declaran resultados."""
    native, library = handle
    library.Hunspell_analyze.return_value = 1
    with pytest.raises(RuntimeError):
        native.analyze('casa')
    library.Hunspell_free_list.assert_not_called()


def test_null_element_releases_list(handle):
    """Rechaza elementos nulos y libera la lista recibida."""
    native, library = handle
    values = (ct.c_char_p * 1)(None)

    def result(_handle, output, _word):
        """Entrega una lista con un elemento nulo."""
        pointer = ct.cast(output, ct.POINTER(ct.POINTER(ct.c_char_p)))
        pointer[0] = ct.cast(values, ct.POINTER(ct.c_char_p))
        return 1

    library.Hunspell_analyze.side_effect = result
    with pytest.raises(RuntimeError):
        native.analyze('casa')
    library.Hunspell_free_list.assert_called_once()


def test_spell_warning_is_recognized(handle):
    """Conserva el código de reconocimiento con advertencia."""
    native, library = handle
    library.Hunspell_spell.return_value = 2
    assert native.spell('casa') is True
