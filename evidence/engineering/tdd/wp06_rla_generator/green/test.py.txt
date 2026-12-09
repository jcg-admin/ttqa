"""Prueba los límites de selección y procedencia del reproductor RLA."""

from pathlib import Path
import tempfile
import unittest
import zipfile

from tools.research.replay_rla_generator import replay, source_groups

BASE = 'rla-es-master/ortografia/palabras/'
GROUPS = ('RAE/a.txt', 'RAE/l10n/es_MX/b.txt', 'noRAE/c.txt',
          'toponimos/toponimos-d.txt', 'noRAE/l10n/es_MX/e.txt',
          'toponimos/l10n/es_MX/toponimos-f.txt')


class GeneratorTests(unittest.TestCase):
    """Caracteriza el alcance regional y protege la fuente ejecutada."""

    def test_region(self):
        """Excluye otras regiones y archivos de notas de topónimos."""
        names = [BASE + item for item in GROUPS]
        names += [BASE + 'RAE/l10n/es_ES/b.txt',
                  BASE + 'toponimos/notes.txt']
        self.assertEqual(source_groups(names),
                         [[BASE + item] for item in GROUPS])

    def test_missing_group(self):
        """No reemplaza un conjunto regional ausente por todos los países."""
        with self.assertRaises(ValueError):
            source_groups([BASE + item for item in GROUPS[:-1]])

    def test_duplicate_group_member(self):
        """Rechaza una identidad de fuente repetida."""
        names = [BASE + item for item in GROUPS]
        with self.assertRaises(ValueError):
            source_groups(names + names[:1])

    def test_modified_cleaner(self):
        """Rechaza un limpiador alterado antes de crear la salida."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive_path = root / 'rla.zip'
            original = root / 'original'
            cleaner = original / 'herramientas/remover_comentarios.sh'
            cleaner.parent.mkdir(parents=True)
            cleaner.write_bytes(b'cat\n')
            with zipfile.ZipFile(archive_path, 'w') as archive:
                for item in GROUPS:
                    archive.writestr(BASE + item, 'casa\n')
                archive.writestr('rla-es-master/ortografia/afijos/l10n/'
                                 'es_MX/afijos.txt', 'SET UTF-8\n')
                archive.writestr('rla-es-master/herramientas/'
                                 'remover_comentarios.sh', 'sed /^#/d\n')
            with self.assertRaises(ValueError):
                replay(archive_path, root / 'output', original)
            self.assertFalse((root / 'output').exists())
