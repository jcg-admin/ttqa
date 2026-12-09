"""Contratos de alertas complementarias sin alterar la ortografía."""
from unittest.mock import Mock

from src.linguistics.orthography import audit_text


def test_confusable_alert_preserves_original():
    """Localiza un término visualmente confusable en el original."""
    checker = Mock()
    checker.spell.return_value = True
    compare = Mock(side_effect=lambda a, b: 2 if a == 'pаypal' else 0)
    text = '😀 paypal pаypal café'
    original = audit_text(text, ['paypal'], checker)
    result = audit_text(text, ['paypal'], checker, confusable=compare)
    assert result.pop('unicode_alerts') == [
        {'word': 'pаypal', 'start': 9, 'end': 15,
         'reference': 'paypal', 'flags': 2}]
    assert result == original


def test_confusable_policy_isolation():
    """No comparte referencias entre proyectos."""
    checker = Mock()
    compare = Mock(return_value=2)
    first = audit_text('pаypal', ['paypal'], checker, confusable=compare)
    second = audit_text('pаypal', [], checker, confusable=compare)
    assert len(first['unicode_alerts']) == 1
    assert second['unicode_alerts'] == []
