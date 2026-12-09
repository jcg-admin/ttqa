"""Comprueba comparación de extractores con documentos controlados."""

import unittest
from pathlib import Path

from src.documents.identity import read_document
from tools.qualification.compare_pdf_engines import (
    compare_pages, extract_alternative,
)

FIXTURES = Path(__file__).resolve().parents[2] / 'tests/fixtures/documents'


class EngineTests(unittest.TestCase):
    """Comprueba la separación entre secuencia y población textual."""

    def test_engines(self):
        """Recupera cuatro páginas mediante cada interfaz alternativa."""
        snapshot = read_document(FIXTURES / 'mixed.pdf')
        for engine in ('pdfplumber', 'pypdf', 'poppler'):
            with self.subTest(engine=engine):
                pages = extract_alternative(snapshot, engine)
                self.assertEqual(len(pages), 4)
                self.assertIn('FIRST', pages[0])
                self.assertEqual(pages[1].strip(), '')
                self.assertEqual(pages[2].strip(), '')
                self.assertIn('DESTINATION', pages[3])

    def test_unknown_engine(self):
        """Rechaza una interfaz que no está definida en el contrato."""
        snapshot = read_document(FIXTURES / 'other.pdf')
        with self.assertRaisesRegex(ValueError, 'Unknown PDF engine'):
            extract_alternative(snapshot, 'unknown')

    def test_order_and_characters(self):
        """Una población idéntica no implica la misma secuencia."""
        first, second, third = compare_pages(
            ['A B', 'Me\u0301xico', 'm²'], ['B A', 'México', 'm2'])
        self.assertFalse(first['normalized_sequence_equal'])
        self.assertTrue(first['nonspace_multiset_equal'])
        self.assertTrue(second['normalized_sequence_equal'])
        self.assertFalse(third['nonspace_multiset_equal'])

    def test_page_count_mismatch(self):
        """No compara páginas desalineadas ni trunca resultados."""
        with self.assertRaisesRegex(ValueError, 'Page count mismatch'):
            compare_pages(['one', 'two'], ['one'])
