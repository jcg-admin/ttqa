"""Contratos de tokenización, auditoría y administración nativa."""

import ctypes as ct
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.linguistics.hunspell import Hunspell
from src.linguistics.orthography import audit_text
from src.linguistics.tokenization import tokenize

ROOT = Path(__file__).resolve().parents[2]
RESOURCE = ROOT / 'resources/expanded'


class TokenTests(unittest.TestCase):
    """Comprueba palabras originales y representación NFC."""

    def test_decomposed_word(self):
        """Conserva la palabra completa y los puntos de código."""
        token, = tokenize('Me\u0301xico')
        self.assertEqual((token.word, token.start, token.end),
                         ('Me\u0301xico', 0, 7))
        self.assertEqual(token.normalized, 'México')
        self.assertEqual(token.source_span(1, 2), (1, 3))

    def test_marks_outside_basic_block(self):
        """Incluye marcas combinantes de otros bloques Unicode."""
        token, = tokenize('a\u1ab0b')
        self.assertEqual(token.word, 'a\u1ab0b')

    def test_leading_mark_and_numbers(self):
        """No convierte números o marcas aisladas en palabras."""
        self.assertEqual([x.word for x in tokenize('\u0301a ² 12 _b')],
                         ['a', 'b'])

    def test_spacing_mark(self):
        """Conserva marcas de categoría Mc dentro de palabras."""
        self.assertEqual([x.word for x in tokenize('का')], ['का'])

    def test_audit(self):
        """Aplica exclusiones completas sin aprobar el significado."""
        checker = MagicMock()
        checker.spell.side_effect = lambda word: word == 'México'
        result = audit_text('Business Analysis Me\u0301xico err',
                            ['Business Analysis'], checker)
        self.assertEqual([x['status'] for x in result['tokens']],
                         ['policy_excluded', 'policy_excluded',
                          'recognized', 'review'])
        self.assertEqual(result['tokens'][2]['start'], 18)
        self.assertEqual(result['tokens'][2]['end'], 25)
        self.assertEqual(result['exclusions'][0]['text'],
                         'Business Analysis')
        self.assertEqual([x.args[0] for x in checker.spell.call_args_list],
                         ['México', 'err'])

    def test_no_partial_exclusion(self):
        """No excluye prefijos ni fragmentos con marcas adyacentes."""
        checker = MagicMock()
        checker.spell.return_value = False
        result = audit_text('Terminals Term\u0301 Term', ['Term'], checker)
        self.assertEqual([x['status'] for x in result['tokens']],
                         ['review', 'review', 'policy_excluded'])
        self.assertEqual(len(result['exclusions']), 1)

    def test_empty_policy(self):
        """Una política vacía no excluye ninguna palabra."""
        checker = MagicMock()
        checker.spell.return_value = True
        result = audit_text('México', [], checker)
        self.assertEqual(result['exclusions'], [])
        self.assertEqual(result['tokens'][0]['status'], 'recognized')


class NativeContractTests(unittest.TestCase):
    """Comprueba el ciclo de vida del adaptador y errores de frontera."""

    def test_constructor_cleanup(self):
        """Libera el manejador si la codificación no es válida."""
        library = MagicMock()
        library.Hunspell_create.return_value = 123
        library.Hunspell_get_dic_encoding.return_value = b'bad-codec'
        with patch('src.linguistics.hunspell.ct.CDLL',
                   return_value=library):
            with self.assertRaises(LookupError):
                Hunspell(RESOURCE / 'es_MX.aff', RESOURCE / 'es_MX.dic')
        library.Hunspell_destroy.assert_called_once_with(123)

    def test_invalid_type(self):
        """Rechaza tipos no textuales con diagnóstico explícito."""
        with Hunspell(RESOURCE / 'es_MX.aff',
                      RESOURCE / 'es_MX.dic') as handle:
            with self.assertRaisesRegex(TypeError, 'Expected Unicode text'):
                handle.spell(42)

    def test_closed_context(self):
        """No permite reingresar a un contexto cerrado."""
        handle = Hunspell(RESOURCE / 'es_MX.aff', RESOURCE / 'es_MX.dic')
        handle.close()
        with self.assertRaisesRegex(RuntimeError, 'closed'):
            with handle:
                self.fail('Closed context entered')

    def test_exception_closes(self):
        """Libera el manejador al abandonar un contexto con excepción."""
        handle = Hunspell(RESOURCE / 'es_MX.aff', RESOURCE / 'es_MX.dic')
        with self.assertRaisesRegex(ValueError, 'test'):
            with handle:
                raise ValueError('test')
        self.assertIsNone(handle.handle)

    def test_list_cleanup(self):
        """Libera la lista nativa incluso si falla la decodificación."""
        library = MagicMock()
        library.Hunspell_create.return_value = 123
        library.Hunspell_get_dic_encoding.return_value = b'UTF-8'
        values = (ct.c_char_p * 1)(b'\xff')

        def result(handle, output, word):
            """Simula una lista nativa con texto no decodificable."""
            pointer = ct.cast(output, ct.POINTER(ct.POINTER(ct.c_char_p)))
            pointer[0] = ct.cast(values, ct.POINTER(ct.c_char_p))
            return 1

        library.Hunspell_suggest.side_effect = result
        with patch('src.linguistics.hunspell.ct.CDLL',
                   return_value=library):
            with Hunspell(RESOURCE / 'es_MX.aff',
                          RESOURCE / 'es_MX.dic') as handle:
                with self.assertRaises(UnicodeDecodeError):
                    handle.suggest('word')
        library.Hunspell_free_list.assert_called_once()
        library.Hunspell_destroy.assert_called_once_with(123)
