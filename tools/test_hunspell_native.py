"""Regresiones del adaptador ortográfico y sus contratos."""
import unittest
from pathlib import Path

from hunspell_native import Hunspell
from qualify_es_mx import audit, qualify, verify_parent

ROOT = Path(__file__).resolve().parents[1]
RESOURCE = ROOT / 'resources/expanded'


class NativeTests(unittest.TestCase):
    """Comprueba el alcance funcional y los controles de seguridad de memoria."""

    def open_dictionary(self):
        """Abre el diccionario conservado en el expediente."""
        return Hunspell(RESOURCE / 'es_MX.aff', RESOURCE / 'es_MX.dic')

    def test_spelling(self):
        """Distingue formas válidas y errores introducidos."""
        with self.open_dictionary() as handle:
            self.assertTrue(handle.spell('interoperabilidad'))
            self.assertFalse(handle.spell('requeriminto'))

    def test_nfc(self):
        """Comprueba la normalización de consultas Unicode."""
        with self.open_dictionary() as handle:
            self.assertTrue(handle.spell('Me\u0301xico'))

    def test_suggestions(self):
        """Recupera sugerencias sin sustituir el texto."""
        with self.open_dictionary() as handle:
            self.assertIn('requerimiento', handle.suggest('requeriminto'))

    def test_analysis(self):
        """Recupera al menos una interpretación morfológica."""
        with self.open_dictionary() as handle:
            self.assertTrue(any('st:solución' in x for x in handle.analyze('soluciones')))

    def test_stem(self):
        """Comprueba la recuperación de raíz en el caso controlado."""
        with self.open_dictionary() as handle:
            self.assertIn('solución', handle.stem('soluciones'))

    def test_close(self):
        """Rechaza operaciones tras el cierre y tolera cierre repetido."""
        with self.open_dictionary() as handle:
            pass
        handle.close()
        with self.assertRaises(RuntimeError):
            handle.spell('México')

    def test_null(self):
        """Rechaza NUL antes de cruzar la interfaz C."""
        with self.open_dictionary() as handle:
            with self.assertRaises(ValueError):
                handle.spell('México\0x')

    def test_missing_dictionary(self):
        """Rechaza una pareja incompleta."""
        with self.assertRaises(FileNotFoundError):
            Hunspell(RESOURCE / 'es_MX.aff', RESOURCE / 'absent.dic')

    def test_parent(self):
        """Verifica el expediente histórico sin alterarlo."""
        self.assertEqual(verify_parent()['verified'], 170)

    def test_audit(self):
        """Comprueba cobertura y partición de tokens del piloto."""
        result = audit()
        self.assertEqual(len(result['files']), 10)
        for file in result['files']:
            for field in file['fields']:
                for token in field['tokens']:
                    self.assertLess(token['start'], token['end'])
                    self.assertIn(token['status'], ('recognized', 'review', 'policy_excluded'))
        self.assertTrue(result['review_queue'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
