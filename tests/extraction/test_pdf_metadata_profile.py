"""Contratos de trazabilidad recuperados del piloto GP01 y GP02."""

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.documents.identity import DocumentIdentity, DocumentSnapshot
from src.documents.identity import read_document
from src.extraction.pdf import extract_inventory
from tools.qualification.compare_pdf_engines import (
    compare_pages, extract_alternative,
)
from tools.qualification.pdf_fixtures import named_pdf

FIXTURES = Path(__file__).resolve().parents[2] / 'tests/fixtures/documents'
PROFILE = 'gp01_gp02_nfkc'


class HistoricalMetadataTests(unittest.TestCase):
    """Preserva campos observados sin sustituir el inventario de 0.3.0."""

    def test_whitespace_block(self):
        """Retiene los bloques excluidos por estar vacíos o en blanco."""
        actual = extract_inventory(FIXTURES / 'named.pdf')
        empty, = actual['empty_text_blocks']
        self.assertEqual(empty['id'], 'P001-B000')
        self.assertEqual(empty['text'], ' \n')
        self.assertEqual(empty['sha256'],
                         hashlib.sha256(b' \n').hexdigest())
        self.assertEqual(actual['pages'][0]['text_blocks'], 1)
        self.assertEqual(actual['census'][0]['blocks'], 2)

    def test_pdf_labels(self):
        """No confunde la etiqueta interna con la página física."""
        actual = extract_inventory(FIXTURES / 'named.pdf')
        self.assertEqual(actual['page_geometry'][0]['page'], 1)
        self.assertEqual(actual['page_geometry'][0]['pdf_label'], 'A-1')
        self.assertEqual(actual['page_geometry'][1]['pdf_label'], 'A-2')
        self.assertNotIn('printed_folio', actual['page_geometry'][0])

    def test_named_destination(self):
        """Contrasta el destino resuelto con el registro de nombres."""
        actual = extract_inventory(FIXTURES / 'named.pdf')
        self.assertEqual(actual['named_destinations']['test-target']
                         ['page'], 1)
        for row in (actual['bookmark_details'][0],
                    actual['link_details'][0]):
            self.assertEqual(row['target_physical_page'], 2)
            self.assertEqual(row['named_destination_page'], 2)
            self.assertTrue(row['named_destination_matches'])
        self.assertTrue(actual['bookmark_details'][0]['page_matches'])

    def test_no_named_destination(self):
        """No presenta un destino externo como un nombre resuelto."""
        actual = extract_inventory(FIXTURES / 'mixed.pdf')
        for row in actual['link_details']:
            self.assertIsNone(row['named_destination_matches'])
            self.assertIsNone(row['named_destination_page'])

    def test_named_fixture_replay(self):
        """Recupera byte por byte la tercera entrada controlada."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'named.pdf'
            named_pdf(path)
            self.assertEqual(path.read_bytes(),
                             (FIXTURES / 'named.pdf').read_bytes())


class HistoricalProfileTests(unittest.TestCase):
    """Distingue el perfil NFKC histórico de la política NFC vigente."""

    def test_explicit_profile(self):
        """El perfil histórico ignora blancos y guiones blandos."""
        row, = compare_pages(['m² soft\u00adhyphen'],
                             ['m2 softhyphen'], profile=PROFILE)
        self.assertTrue(row['normalized_sequence_equal'])
        self.assertTrue(row['nonspace_multiset_equal'])
        self.assertEqual(row['reference_only_characters'], 0)
        self.assertEqual(row['candidate_only_characters'], 0)
        self.assertEqual(row['profile'], PROFILE)
        canonical, = compare_pages(['m²'], ['m2'])
        self.assertFalse(canonical['nonspace_multiset_equal'])

    def test_profile_order(self):
        """Conserva multiplicidad y diferencias direccionales por página."""
        a, b = compare_pages(['A B B', 'A A'], ['B B A', 'A B'],
                             profile=PROFILE)
        self.assertFalse(a['normalized_sequence_equal'])
        self.assertTrue(a['nonspace_multiset_equal'])
        self.assertEqual(b['reference_only_characters'], 1)
        self.assertEqual(b['candidate_only_characters'], 1)

    def test_unknown_profile(self):
        """Rechaza perfiles que no están autorizados por el contrato."""
        with self.assertRaisesRegex(ValueError, 'Unknown text profile'):
            compare_pages(['one'], ['one'], profile='unknown')

    def test_poppler_layout_diagnostics(self):
        """Conserva advertencias y opciones del motor de comparación."""
        snapshot = read_document(FIXTURES / 'other.pdf')
        diagnostics = {}
        completed = subprocess.CompletedProcess(
            [], 0, b'one\f', b'Syntax Warning: fixture\n')
        with patch('tools.qualification.compare_pdf_engines.subprocess.run',
                   return_value=completed) as run:
            pages = extract_alternative(snapshot, 'poppler_layout',
                                        diagnostics=diagnostics)
        self.assertEqual(pages, ['one'])
        self.assertIn('-layout', run.call_args.args[0])
        self.assertIn('Syntax Warning', diagnostics['stderr'])
        self.assertEqual(diagnostics['exit_code'], 0)

    def test_corrupt_snapshot(self):
        """Rechaza una instantánea construida con una identidad incorrecta."""
        source = DocumentSnapshot(DocumentIdentity('0' * 64, 3), b'abc')
        with self.assertRaisesRegex(ValueError, 'Snapshot identity mismatch'):
            extract_alternative(source, 'pypdf')
