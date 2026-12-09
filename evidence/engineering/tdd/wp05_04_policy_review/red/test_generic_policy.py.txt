"""Verifica políticas genéricas independientes de un documento concreto."""

import unittest
from unittest.mock import MagicMock

from src.linguistics.orthography import audit_text


class GenericPolicyTests(unittest.TestCase):
    """Comprueba el contrato de exclusiones en otros dominios."""

    def test_reject_bare_string(self):
        """Una cadena no es una colección de términos de política."""
        checker = MagicMock()
        with self.assertRaisesRegex(ValueError, 'Invalid policy terms'):
            audit_text('A B C', 'ABC', checker)
        checker.spell.assert_not_called()

    def test_reject_non_collection(self):
        """Rechaza tipos ambiguos o incompatibles con una política."""
        for terms in (None, b'ABC', {'ABC': True}):
            with self.subTest(terms=terms):
                checker = MagicMock()
                with self.assertRaisesRegex(ValueError,
                                            'Invalid policy terms'):
                    audit_text('A B C', terms, checker)
                checker.spell.assert_not_called()

    def test_independent_policies(self):
        """No transfiere exclusiones de un proyecto a otro."""
        checker = MagicMock()
        checker.spell.return_value = False
        text = 'Quantum Field Me\u0301xico'
        first = audit_text(text, ['Quantum Field'], checker)
        second = audit_text(text, ['México'], checker)
        self.assertEqual([r['status'] for r in first['tokens']],
                         ['policy_excluded', 'policy_excluded', 'review'])
        # El contrato de exclusiones es literal, no equivalencia NFC.
        self.assertEqual([r['status'] for r in second['tokens']],
                         ['review', 'review', 'review'])
        self.assertEqual(second['tokens'][-1]['word'], 'Me\u0301xico')
        self.assertEqual(second['tokens'][-1]['start'], 14)
