"""Contratos de localización de distribuciones y recursos lingüísticos."""

import unittest
from unittest.mock import patch

from tools.qualification.qualify_wp04 import locate_python, resource_paths


class CensusTests(unittest.TestCase):
    """Comprueba alias y ausencia controlada de paquetes."""

    def test_fonttools_alias(self):
        """El nombre de distribución no se confunde con el módulo."""
        with patch('importlib.util.find_spec') as locate:
            locate.return_value.origin = '/test/fontTools/__init__.py'
            result = locate_python('fonttools')
            locate.assert_called_once_with('fontTools')
            self.assertEqual(result['module'], 'fontTools')

    def test_missing_optional_resource(self):
        """Un recurso opcional ausente no interrumpe el censo completo."""
        with patch('tools.qualification.qualify_wp04.locate_python',
                   return_value={'location': None, 'located': False}):
            result = resource_paths()
        self.assertEqual(result['cmudict-data'], [])
        self.assertEqual(result['textblob-en-spelling'], [])
        self.assertTrue(result['hunspell-es-mx'])

    def test_catalog_ids_unique_on_replay(self):
        """Repetir el censo no duplica los candidatos ya registrados."""
        from tools.qualification.qualify_wp04 import locate_all

        catalog = {'entries': [{'id': 'python/inspect'}]}
        with patch('tools.qualification.qualify_wp04.resource_paths',
                   return_value={}), patch(
                   'tools.qualification.qualify_wp04.locate_python',
                   return_value={'located': False}), patch(
                   'tools.qualification.qualify_wp04.run_command',
                   return_value={'exit_code': None}), patch(
                   'tools.qualification.qualify_wp04.shutil.which',
                   return_value=None):
            result = locate_all(catalog, {})
        ids = [record['id'] for record in result]
        self.assertEqual(ids.count('python/inspect'), 1)
        self.assertEqual(len(ids), len(set(ids)))
