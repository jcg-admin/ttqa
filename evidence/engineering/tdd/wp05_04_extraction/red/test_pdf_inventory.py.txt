"""Comprueba contratos PDF independientes de un libro particular."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import fitz

from src.documents.identity import read_document
from src.extraction.pdf import (
    block_locator, block_representation, extract_inventory,
)
from tools.qualification.characterize_pdf import legacy_inventory
from tools.qualification.pdf_fixtures import mixed_pdf, other_pdf

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / 'tests/fixtures/documents'


class DocumentIdentityTests(unittest.TestCase):
    """Comprueba la identidad sobre los mismos bytes procesados."""

    def test_snapshot(self):
        """Conserva bytes y huella exactos del archivo."""
        path = FIXTURES / 'mixed.pdf'
        data = path.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        result = read_document(path, sha)
        self.assertEqual(result.content, data)
        self.assertEqual(result.identity.sha256, sha)
        self.assertEqual(result.identity.size_bytes, len(data))

    def test_wrong_identity(self):
        """Rechaza una identidad distinta de la fuente observada."""
        with self.assertRaisesRegex(ValueError, 'identity mismatch'):
            read_document(FIXTURES / 'mixed.pdf', '0' * 64)

    def test_invalid_identity(self):
        """Rechaza una huella que no tiene el formato contratado."""
        with self.assertRaisesRegex(ValueError, 'Invalid expected SHA-256'):
            read_document(FIXTURES / 'mixed.pdf', 'invalid')

    def test_non_file(self):
        """Rechaza un directorio como entrada documental."""
        with self.assertRaisesRegex(ValueError, 'regular file'):
            read_document(FIXTURES)


class PdfInventoryTests(unittest.TestCase):
    """Comprueba poblaciones, navegación y representaciones físicas."""

    def test_legacy_parity(self):
        """Conserva todos los campos de las poblaciones históricas."""
        path = FIXTURES / 'mixed.pdf'
        expected = legacy_inventory(path)
        actual = extract_inventory(path)
        self.assertEqual({key: actual[key] for key in expected}, expected)

    def test_counts(self):
        """Distingue recursos, apariciones y trazados gráficos."""
        actual = extract_inventory(FIXTURES / 'mixed.pdf')
        self.assertEqual(len(actual['pages']), 4)
        self.assertEqual(len(actual['bookmarks']), 3)
        self.assertEqual(len(actual['links']), 2)
        self.assertEqual(len(actual['image_resources']), 2)
        self.assertEqual(len(actual['image_placements']), 2)
        self.assertEqual(len({r['resource'][0]
                              for r in actual['image_resources']}), 1)
        self.assertEqual(len(actual['drawings']), 4)
        json.dumps(actual, allow_nan=False)

    def test_extraction_order(self):
        """Distingue el orden del motor del orden espacial heurístico."""
        page = extract_inventory(FIXTURES / 'mixed.pdf')['page_text'][0]
        self.assertEqual(page['raw_text'], 'SECOND\nFIRST\n')
        self.assertLess(page['spatial_text'].index('FIRST'),
                        page['spatial_text'].index('SECOND'))
        self.assertEqual(page['reading_order_status'], 'not_validated')

    def test_rotation_and_geometry(self):
        """Conserva cajas y rotación sin convertir las coordenadas."""
        actual = extract_inventory(FIXTURES / 'mixed.pdf')
        page = actual['page_geometry'][1]
        self.assertEqual(page['rotation'], 90)
        self.assertEqual(page['rect'], [0, 0, 420, 320])
        self.assertEqual(page['cropbox'], [0, 0, 320, 420])
        path, = [r for r in actual['drawings'] if r['page'] == 2]
        self.assertEqual(path['path']['items'][0],
                         ['l', [30, 40], [160, 100]])

    def test_no_text_is_not_blank(self):
        """No identifica como blancas todas las páginas sin texto."""
        actual = extract_inventory(FIXTURES / 'mixed.pdf')
        self.assertEqual(actual['pages'][1]['text_blocks'], 0)
        self.assertEqual(actual['pages'][2]['text_blocks'], 0)
        self.assertEqual(actual['pages'][1]['drawing_paths'], 1)
        self.assertEqual(actual['pages'][2]['drawing_paths'], 0)
        self.assertNotIn('is_blank', actual['pages'][1])

    def test_links_and_destinations(self):
        """Distingue destino interno de URL y preserva rectángulos."""
        actual = extract_inventory(FIXTURES / 'mixed.pdf')
        internal, external = actual['link_details']
        self.assertEqual(internal['target_physical_page'], 4)
        self.assertIsNone(external['target_physical_page'])
        self.assertEqual(external['link']['uri'], 'https://example.org/')
        self.assertEqual(len(internal['link']['from']), 4)
        self.assertEqual(actual['bookmark_details'][2]
                         ['target_physical_page'], 4)

    def test_document_local_block_ids(self):
        """Un identificador de bloque debe incluir la identidad del PDF."""
        first = extract_inventory(FIXTURES / 'mixed.pdf')
        second = extract_inventory(FIXTURES / 'other.pdf')
        left = block_locator(first, 'P001-B000')
        right = block_locator(second, 'P001-B000')
        self.assertNotEqual(left['document_sha256'],
                            right['document_sha256'])
        self.assertEqual(left['block_id'], right['block_id'])
        self.assertEqual(right['text_sha256'], second['blocks'][0]['sha256'])
        with self.assertRaisesRegex(KeyError, 'Unknown block'):
            block_locator(first, 'missing')

    def test_normalized_block_localizer(self):
        """Comprueba la composición sin reemplazar el bloque original."""
        text = 'Me\u0301xico'
        block = {'text': text,
                 'sha256': hashlib.sha256(text.encode()).hexdigest()}
        result = block_representation(block)
        self.assertEqual(result.text, 'México')
        self.assertEqual(result.source_span(1, 2), (1, 3))
        self.assertEqual(block['text'], text)
        block['text'] = 'altered'
        with self.assertRaisesRegex(ValueError, 'Block hash mismatch'):
            block_representation(block)

    def test_invalid_pdf(self):
        """Rechaza archivos que no pueden interpretarse como PDF."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'broken.pdf'
            path.write_bytes(b'not a PDF')
            with self.assertRaisesRegex(ValueError, 'Invalid PDF'):
                extract_inventory(path)

    def test_password_protected_pdf(self):
        """Rechaza un documento que requiere autenticación no prevista."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'protected.pdf'
            with fitz.open(FIXTURES / 'other.pdf') as document:
                document.save(path, encryption=fitz.PDF_ENCRYPT_AES_256,
                              owner_pw='owner', user_pw='user')
            with self.assertRaisesRegex(ValueError, 'requires a password'):
                extract_inventory(path)

    def test_fixture_reproduction(self):
        """Reproduce los dos documentos de prueba con su identidad."""
        with tempfile.TemporaryDirectory() as folder:
            for name, build in (('mixed.pdf', mixed_pdf),
                                ('other.pdf', other_pdf)):
                path = Path(folder) / name
                build(path)
                self.assertEqual(path.read_bytes(),
                                 (FIXTURES / name).read_bytes())
