"""Comprueba la actualización del catálogo sin perder evidencia histórica."""

import unittest

from tools.qualification.catalog_update import merge_catalog


class CatalogUpdateTests(unittest.TestCase):
    """Verifica clasificación, unicidad y conservación de campos."""

    def test_retains_history_and_uses_supplement(self):
        """El control nuevo no sustituye la evidencia previa."""
        previous = {'entries': [{'id': 'python/pytest',
                                 'ttqa_status': 'historical'}]}
        records = [{'id': 'python/pytest', 'located': True,
                    'status': 'located_not_retested'}]
        controls = [{'id': 'test', 'tools': ['python/pytest'],
                     'passed': True}]
        result = merge_catalog(previous, records, controls)
        self.assertEqual(result['entries'][0]['ttqa_status'], 'historical')
        self.assertEqual(result['entries'][0]['wp04']['status'],
                         'qualified_limited')
        self.assertEqual(previous['entries'][0], {
            'id': 'python/pytest', 'ttqa_status': 'historical'})

    def test_absence_not_qualification(self):
        """Una herramienta no localizada conserva ese estado."""
        result = merge_catalog({'entries': []}, [
            {'id': 'python/mypy', 'located': False}], [])
        self.assertEqual(result['entries'][0]['wp04']['status'],
                         'not_located')

    def test_duplicate_rejected(self):
        """Rechaza identidades repetidas en la población observada."""
        records = [{'id': 'python/ast', 'located': True}]*2
        with self.assertRaises(ValueError):
            merge_catalog({'entries': []}, records, [])

    def test_missing_historical_record_rejected(self):
        """Ninguna ficha anterior puede desaparecer silenciosamente."""
        with self.assertRaises(ValueError):
            merge_catalog({'entries': [{'id': 'python/ast'}]}, [], [])
