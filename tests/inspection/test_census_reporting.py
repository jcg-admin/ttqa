"""Comprueba la disposición y la trazabilidad del informe del censo."""

import json
import tempfile
import unittest
from pathlib import Path

from tools.inspection.code_inventory import Entry, digest
from tools.inspection import census_reporting as reporting


class ReportingTests(unittest.TestCase):
    """Comprueba que el censo no confunda evidencia con aceptación."""

    def test_archival_copy_is_not_a_second_active_implementation(self):
        """Vincula una copia idéntica a su ruta directa sin retirar la fuente."""
        content = b'def verify(): return True\n'
        direct = Entry('tools/verify.py', content, 'python', 0)
        copied = Entry('sources/example.zip!/verify.py', content, 'python', 1)
        by_path = {entry.path: entry for entry in (direct, copied)}
        row = reporting.disposition(copied, by_path)
        self.assertEqual(row['action'], 'retain_archive_member')
        self.assertEqual(row['canonical_candidates'], ['tools/verify.py'])
        self.assertNotEqual(row['maturity'], 'reusable')

    def test_evidence_must_exist_and_be_identified(self):
        """No inventa referencias a resultados ausentes del expediente."""
        code = Entry('tools/hunspell_native.py', b'class Hunspell: pass\n',
                     'python', 0)
        evidence = Entry('evidence/qualification.json', b'{}', None, 0)
        row = reporting.disposition(code, {code.path: code,
                                            evidence.path: evidence})
        refs = row['evidence_refs']
        self.assertTrue(any(x['path'] == evidence.path and
                            x['sha256'] == digest(evidence.data) for x in refs))
        self.assertTrue(all(x['status'] == 'historical_not_reexecuted'
                            for x in refs))
        self.assertIn('evidence/regressions.log', row['missing_evidence'])

    def test_no_promotion_from_static_inventory(self):
        """Solo propone promoción, nunca declara código ya reutilizable."""
        code = Entry('tools/hunspell_native.py', b'class Hunspell: pass\n',
                     'python', 0)
        row = reporting.disposition(code, {code.path: code})
        self.assertEqual(row['classification'], 'reusable_candidate')
        self.assertEqual(row['action'], 'characterize_before_promotion')
        self.assertNotEqual(row['maturity'], 'reusable')

    def test_dependency_classifications(self):
        """Distingue biblioteca estándar, módulos locales y dependencias externas."""
        reports = [
            {'path': 'tools/a.py', 'imports': [
                {'module': 'hashlib', 'name': None, 'alias': 'hashlib',
                 'level': 0, 'line': 1, 'scope': '<module>'},
                {'module': 'b', 'name': 'f', 'alias': 'f',
                 'level': 0, 'line': 2, 'scope': '<module>'},
                {'module': 'fitz', 'name': None, 'alias': 'fitz',
                 'level': 0, 'line': 3, 'scope': '<module>'}]},
            {'path': 'tools/b.py', 'imports': []},
        ]
        rows = reporting.dependency_rows(reports)
        kinds = {row['module']: row['category'] for row in rows}
        self.assertEqual(kinds, {'hashlib': 'standard_library',
                                 'b': 'internal_candidate',
                                 'fitz': 'external_or_unresolved'})

    def test_disposition_verifies_parent_identity(self):
        """Comprueba estados conservados, sustituidos y pérdidas de archivos."""
        original = [{'path': 'a.py', 'bytes': 3, 'sha256': digest(b'x=1')},
                    {'path': 'checkpoint.json', 'bytes': 2,
                     'sha256': digest(b'{}')}]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'a.py').write_bytes(b'x=1')
            (root / 'checkpoint.json').write_bytes(b'{ }')
            history = root / 'history'
            history.mkdir()
            (history / 'checkpoint.json').write_bytes(b'{}')
            replacements = {'checkpoint.json': 'history/checkpoint.json'}
            rows = reporting.verify_disposition(root, original, replacements)
            self.assertEqual([r['action'] for r in rows],
                             ['retained', 'superseded_preserved'])
            (root / 'a.py').unlink()
            with self.assertRaises(ValueError):
                reporting.verify_disposition(root, original, replacements)

    def test_write_json_refuses_overwrite(self):
        """Una ejecución nueva no modifica evidencia preexistente."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'result.json'
            reporting.write_json(path, {'status': 'complete'})
            self.assertEqual(json.loads(path.read_text()),
                             {'status': 'complete'})
            with self.assertRaises(FileExistsError):
                reporting.write_json(path, {})


if __name__ == '__main__':
    unittest.main()
