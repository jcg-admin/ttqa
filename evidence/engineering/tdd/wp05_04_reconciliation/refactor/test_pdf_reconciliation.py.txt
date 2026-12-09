"""Comprueba la reconciliación histórica sin mezclar métricas diferentes."""

import unittest
from pathlib import Path

from src.extraction.pdf import extract_inventory
from tools.qualification.compare_pdf_engines import compare_pages
from tools.qualification.reconcile_pdf_inventory import (
    reconcile_blocks, reconcile_profile,
)

FIXTURE = (Path(__file__).resolve().parents[2]
           / 'tests/fixtures/documents/named.pdf')


class ReconciliationTests(unittest.TestCase):
    """Comprueba identidad, cobertura y diferencias direccionales."""

    def test_preserve_empty_block(self):
        """Reconciliar una población incluye el bloque blanco preservado."""
        inventory = extract_inventory(FIXTURE)
        historical = []
        for block in inventory['blocks'] + inventory['empty_text_blocks']:
            page = block['page']
            ordinal = int(block['id'].split('-B')[1])
            historical.append({
                'id': f'P{page:04}-B{ordinal:03}',
                'physical_page': str(page), 'extraction_order': str(ordinal),
                **{key: str(round(value, 2)) for key, value in
                   zip(('x0', 'y0', 'x1', 'y1'), block['bbox'])},
                'characters': str(len(block['text'].strip())),
                'raw_text_sha256': block['sha256']})
        result = reconcile_blocks(inventory, historical)
        self.assertTrue(result['equal'])
        self.assertEqual(result['historical_count'], 2)
        self.assertEqual(result['nonempty_count'], 1)
        self.assertEqual(result['empty_count'], 1)
        self.assertFalse(reconcile_blocks(inventory, historical[:1])['equal'])
        with self.assertRaisesRegex(ValueError, 'Duplicate historical block'):
            reconcile_blocks(inventory, historical + historical[:1])

    def test_profile_reconciliation(self):
        """Conserva las diferencias por página y detecta filas alteradas."""
        rows = compare_pages(['A A', 'A B'], ['A B', 'B A'],
                             profile='gp01_gp02_nfkc')
        historical = [{'physical_page': '1',
                       'pymupdf_only_characters': '1',
                       'poppler_only_characters': '1',
                       'same_normalized_sequence': 'False'},
                      {'physical_page': '2',
                       'pymupdf_only_characters': '0',
                       'poppler_only_characters': '0',
                       'same_normalized_sequence': 'False'}]
        self.assertTrue(reconcile_profile(rows, historical)['equal'])
        historical[1]['same_normalized_sequence'] = 'True'
        self.assertEqual(reconcile_profile(rows, historical)['mismatches'],
                         [2])
        with self.assertRaisesRegex(ValueError, 'Page count mismatch'):
            reconcile_profile(rows, historical[:1])
