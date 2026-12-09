"""Contratos de continuidad sobre proyectos sintéticos."""

import copy
import json
import tempfile
import unittest
from pathlib import Path

from src.continuity.checkpoint import recover, transition
from src.persistence.integrity import digest


class TestCheckpointContracts(unittest.TestCase):
    """Comprueba identidad, dependencias y estados separados."""

    def setUp(self):
        """Prepara archivos e identidades independientes por prueba."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'source.txt').write_bytes(b'original')
        (self.root / 'product.txt').write_bytes(b'candidate')
        self.sha = digest(b'original')
        self.state = {
            'project_id': 'alpha', 'source_sha256': self.sha,
            'revision': 'r1', 'source_path': 'source.txt',
            'sequence': 0, 'pc03': {'U1': 'open'},
            'accepted_memory_count': 0,
            'products': {
                'A': {'status': 'recovered', 'path': 'source.txt',
                      'sha256': self.sha, 'revision': 'r1',
                      'dependencies': {}},
                'B': {'status': 'pending', 'path': 'product.txt',
                      'sha256': digest(b'candidate'), 'revision': 'r1',
                      'dependencies': {'A': self.sha}},
            },
        }

    def load(self, state=None, **overrides):
        """Persiste una entrada y recupera con ancla explícita."""
        data = json.dumps(self.state if state is None else state).encode()
        (self.root / 'checkpoint.json').write_bytes(data)
        args = dict(root=self.root, name='checkpoint.json',
                    anchor=digest(data), project_id='alpha',
                    source_sha256=self.sha, revision='r1')
        args.update(overrides)
        return recover(**args)

    def test_recover(self):
        """Recupera una revisión íntegra."""
        self.assertEqual(self.load(), self.state)

    def test_anchor(self):
        """Rechaza una huella no autorizada."""
        with self.assertRaises(ValueError):
            self.load(anchor='0' * 64)

    def test_project_isolation(self):
        """Rechaza una identidad de proyecto distinta."""
        with self.assertRaises(ValueError):
            self.load(project_id='beta')

    def test_revision(self):
        """Rechaza otra revisión."""
        with self.assertRaises(ValueError):
            self.load(revision='r2')

    def test_source(self):
        """Detecta cambios en la fuente."""
        (self.root / 'source.txt').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            self.load()

    def test_dependency_revision(self):
        """Detecta una dependencia de otra revisión."""
        self.state['products']['A']['revision'] = 'r2'
        with self.assertRaises(ValueError):
            self.load()

    def test_dependency_digest(self):
        """Detecta una huella incompatible de dependencia."""
        self.state['products']['B']['dependencies']['A'] = '0' * 64
        with self.assertRaises(ValueError):
            self.load()

    def test_dependency_cycle(self):
        """Rechaza dependencias cíclicas."""
        self.state['products']['A']['dependencies']['B'] = digest(
            b'candidate')
        with self.assertRaises(ValueError):
            self.load()

    def test_transition_preserves_method(self):
        """Preserva las decisiones durante una transición."""
        original = copy.deepcopy(self.state)
        new = transition(self.state, 'A', 'verified', self.root)
        self.assertEqual(new['products']['A']['status'], 'verified')
        self.assertEqual(new['sequence'], 1)
        self.assertEqual(new['pc03'], original['pc03'])
        self.assertEqual(new['accepted_memory_count'], 0)
        self.assertEqual(self.state, original)

    def test_unverified_dependency(self):
        """Retiene el producto con dependencia sin verificar."""
        with self.assertRaises(ValueError):
            transition(self.state, 'B', 'produced', self.root)

    def test_skip_transition(self):
        """Impide omitir la transición de producción."""
        with self.assertRaises(ValueError):
            transition(self.state, 'B', 'verified', self.root)

    def test_product_changed(self):
        """Detecta un producto alterado."""
        (self.root / 'product.txt').write_bytes(b'changed')
        new = transition(self.state, 'A', 'verified', self.root)
        with self.assertRaises(ValueError):
            transition(new, 'B', 'produced', self.root)

    def test_resume(self):
        """Continúa desde una revisión recuperada."""
        new = transition(self.state, 'A', 'verified', self.root)
        new = transition(new, 'B', 'produced', self.root)
        restored = self.load(new)
        final = transition(restored, 'B', 'verified', self.root)
        self.assertEqual(final['sequence'], 3)
        self.assertEqual(final['pc03'], {'U1': 'open'})

    def test_path_escape(self):
        """Rechaza referencias fuera de la raíz."""
        self.state['products']['A']['path'] = '../source.txt'
        with self.assertRaises(ValueError):
            self.load()
