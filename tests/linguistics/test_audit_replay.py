"""Regresiones del corpus activo sin dependencia de expedientes anteriores."""

import unittest
from pathlib import Path

from src.linguistics.hunspell import Hunspell
from src.linguistics.orthography import audit_files
from src.persistence.json_io import read_json

ROOT = Path(__file__).resolve().parents[2]


class AuditReplayTests(unittest.TestCase):
    """Comprueba la igualdad íntegra con el resultado histórico."""

    def test_historical_audit(self):
        """Recupera los diez candidatos activos y compara todos los campos."""
        policy = read_json(ROOT / 'production/orthography_policy.json')
        folder = ROOT / 'resources/expanded'
        with Hunspell(folder / 'es_MX.aff', folder / 'es_MX.dic') as handle:
            actual = audit_files(ROOT, policy, handle)
        expected = read_json(ROOT / 'evidence/orthographic_audit.json')
        self.assertEqual(actual, expected)
