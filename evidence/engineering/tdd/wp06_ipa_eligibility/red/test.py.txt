"""Comprueba el límite de aplicación de la aproximación histórica."""
import pytest

from tools.research.ipa_arpabet import convert, eligible


@pytest.mark.parametrize('ipa,language,expected', [
    ('kæt', 'en-US', True), ('kæt', 'en', True),
    ('kæt', 'es-MX', False), ('kæt', 'es-la', False),
    ('kætɲ', 'en-US', False), ('', 'en-US', False),
    ('ˈ', 'en-US', False), ('kæt', 'unknown', False),
])
def test_eligibility(ipa, language, expected):
    """Impide usar representaciones incompletas o de otro idioma."""
    assert eligible(ipa, language) == expected


def test_historical_mapping():
    """Mantiene la aproximación original y los símbolos no convertidos."""
    assert convert('kəmpjˈuːɾɚ') == (
        ['K', 'AH', 'M', 'P', 'Y', 'UW', 'T', 'ER'], [])
    assert convert('ɲa') == ([], ['ɲ', 'a'])
