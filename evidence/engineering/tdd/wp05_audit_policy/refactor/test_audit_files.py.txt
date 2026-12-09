"""Verifica el contrato de entradas de una auditoría independiente."""

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from src.linguistics.orthography import audit_files, audit_text


class AuditFileTests(unittest.TestCase):
    """Comprueba identidad, confinamiento y política de exclusiones."""

    def test_identity_and_isolation(self):
        """Rechaza un archivo alterado y acepta la identidad correcta."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            raw = json.dumps({'target': 'Me\u0301xico'}).encode()
            (root / 'candidate.json').write_bytes(raw)
            policy = {'policy': 'test', 'terms': [], 'files': [
                {'path': 'candidate.json',
                 'sha256': hashlib.sha256(raw).hexdigest()}]}
            checker = MagicMock()
            checker.spell.return_value = True
            result = audit_files(root, policy, checker)
            self.assertEqual(result['files'][0]['counts'],
                             {'recognized': 1})
            (root / 'candidate.json').write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                audit_files(root, policy, checker)

    def test_unsafe_and_duplicate_paths(self):
        """Rechaza rutas externas y entradas repetidas."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            raw = b'{}'
            (root / 'candidate.json').write_bytes(raw)
            row = {'path': 'candidate.json',
                   'sha256': hashlib.sha256(raw).hexdigest()}
            for rows in ([row, row], [{**row, 'path': '../candidate'}]):
                policy = {'policy': 'test', 'terms': [], 'files': rows}
                with self.assertRaisesRegex(ValueError, 'Invalid audit'):
                    audit_files(root, policy, MagicMock())

    def test_invalid_policy_term(self):
        """Rechaza términos vacíos o no textuales antes de consultar."""
        for terms in ([''], [42], ['   ']):
            checker = MagicMock()
            with self.assertRaisesRegex(ValueError, 'Invalid policy term'):
                audit_text('México', terms, checker)
            checker.spell.assert_not_called()

    def test_json_pointer(self):
        """Escapa claves JSON que contienen diagonales o virgulillas."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            raw = b'{"a/b~c":{"target":"Mexico"}}'
            (root / 'candidate.json').write_bytes(raw)
            policy = {'policy': 'test', 'terms': [], 'files': [
                {'path': 'candidate.json',
                 'sha256': hashlib.sha256(raw).hexdigest()}]}
            result = audit_files(root, policy, MagicMock())
            self.assertEqual(result['files'][0]['fields'][0]['locator'],
                             '/a~1b~0c/target')
