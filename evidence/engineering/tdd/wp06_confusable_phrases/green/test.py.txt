"""Comprueba alertas visuales sobre términos técnicos de varias palabras."""

from pathlib import Path
from unittest.mock import Mock

from src.linguistics.icu_spoof import SpoofChecker
from src.linguistics.orthography import audit_text
from src.persistence.json_io import read_json

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / 'evidence/engineering/wp06_04/native_final/native.json'


def test_multiword_reference_with_real_icu():
    """Localiza la expresión completa sin alterar el contrato ortográfico."""
    text = '😀 Business Anаlyst; Business Analyst; Business, Anаlyst'
    terms = ['Business Analyst']
    checker = Mock()
    checker.spell.return_value = True
    with SpoofChecker(read_json(NATIVE)['libraries']) as compare:
        assert compare('Business Anаlyst', terms[0]) == 2
        actual = audit_text(text, terms, checker, confusable=compare)
    assert actual.pop('unicode_alerts') == [{
        'word': 'Business Anаlyst', 'start': 2, 'end': 18,
        'reference': 'Business Analyst', 'flags': 2}]
    assert text[2:18] == 'Business Anаlyst'
    assert actual == audit_text(text, terms, checker)


def test_phrase_references_are_project_local():
    """Una política sin la expresión no genera su alerta visual."""
    text = 'Business Anаlyst'
    with SpoofChecker(read_json(NATIVE)['libraries']) as compare:
        result = audit_text(text, ['Business Analyst'], Mock(),
                            confusable=compare)
        assert len(result['unicode_alerts']) == 1
        result = audit_text(text, [], Mock(), confusable=compare)
        assert not result['unicode_alerts']
