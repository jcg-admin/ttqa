"""Comprueba los contratos de inspección y evidencia TDD."""

import hashlib
import tempfile
import unittest
from pathlib import Path

from tools.inspection.engineering_policy import inspect_source, validate_cycle


class EngineeringPolicyTests(unittest.TestCase):
    """Verifica comportamientos positivos y negativos."""

    def test_valid_source(self):
        """Acepta una declaración documentada y sintácticamente válida."""
        source = '"""Módulo."""\n\ndef sample():\n    """Prueba."""\n'
        self.assertEqual(inspect_source(source), [])

    def test_syntax(self):
        """Distingue un error sintáctico de un hallazgo de estilo."""
        rules = {x['rule'] for x in inspect_source('def')}
        self.assertIn('syntax_error', rules)

    def test_length_and_docstrings(self):
        """Detecta líneas y documentación ausente."""
        source = 'def sample():\n    value = ' + repr('x' * 100) + '\n'
        rules = {x['rule'] for x in inspect_source(source)}
        self.assertTrue({'line_over_99', 'missing_docstring'} <= rules)

    def test_soft_limit(self):
        """Registra el objetivo de 79 sin equipararlo a un error duro."""
        source = '"""Módulo."""\n#' + 'x' * 85 + '\n'
        rules = {x['rule'] for x in inspect_source(source)}
        self.assertIn('line_over_79', rules)

    def test_tabs_and_trailing_space(self):
        """Identifica tabulaciones de sangría y espacio final."""
        source = '"""Módulo."""\nif True:\n\tpass  \n'
        rules = {x['rule'] for x in inspect_source(source)}
        self.assertTrue({'indent_tab', 'trailing_space'} <= rules)

    def test_cycle(self):
        """Valida los tres registros y rechaza evidencia alterada."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            stages = []
            stages_to_test = [('red', 1), ('green', 0), ('refactor', 0)]
            for name, code in stages_to_test:
                refs = {}
                for kind in ('source', 'test', 'log'):
                    path = root / f'{name}_{kind}.txt'
                    path.write_text(f'{name} {kind}', encoding='utf-8')
                    refs[kind] = {
                        'path': path.name,
                        'sha256': hashlib.sha256(
                            path.read_bytes()).hexdigest(),
                    }
                stages.append({'stage': name, 'exit_code': code, **refs})
            cycle = {'requirement_id': 'TEST-01', 'stages': stages,
                     'red_reason': 'Expected assertion failure',
                     'environment': 'test fixture', 'review': 'pending'}
            self.assertEqual(validate_cycle(root, cycle), [])
            stages[0]['exit_code'] = 0
            self.assertIn('invalid_exit_code', validate_cycle(root, cycle))
            stages[0]['exit_code'] = 1
            (root / 'green_source.txt').write_text('altered')
            self.assertIn('hash_mismatch', validate_cycle(root, cycle))
            stages[0]['log']['path'] = '../outside.txt'
            self.assertIn('unsafe_path', validate_cycle(root, cycle))

    def test_missing_stage(self):
        """No acepta un ciclo sin todas las etapas requeridas."""
        self.assertIn('invalid_stage_order', validate_cycle(Path('.'), {}))
