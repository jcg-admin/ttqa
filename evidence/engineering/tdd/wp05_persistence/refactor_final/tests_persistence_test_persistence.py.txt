"""Comprueba los contratos reutilizables de persistencia."""

import hashlib
import json
import stat
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from src.persistence.manifest import (
    manifest_records, valid_member, verify_manifest,
)


class PersistenceTests(unittest.TestCase):
    """Verifica identidad, persistencia y rechazo de entradas inseguras."""

    def setUp(self):
        """Prepara un proyecto independiente por prueba."""
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.base = Path(self.directory.name)
        self.root = self.base / 'project'
        self.root.mkdir()
        (self.root / 'text').write_bytes(b'original')

    def make_manifest(self):
        """Genera una entrada de referencia independiente del código nuevo."""
        row = {'path': 'text', 'bytes': 8,
               'sha256': hashlib.sha256(b'original').hexdigest()}
        manifest = {'algorithm': 'SHA-256', 'files': [row]}
        (self.root / 'manifest.json').write_text(json.dumps(manifest))
        return manifest

    def archive(self, manifest, *, extra=None, duplicate=False, link=False):
        """Construye un ZIP controlado para pruebas positivas y negativas."""
        path = self.base / 'test.zip'
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('manifest.json', json.dumps(manifest))
            entry = zipfile.ZipInfo('text')
            if link:
                entry.create_system = 3
                entry.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(entry, b'original')
            if extra:
                archive.writestr(extra, b'extra')
            if duplicate:
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore', UserWarning)
                    archive.writestr('text', b'original')
        return path

    def test_digest(self):
        """Conserva huellas de bytes y archivos en bloques pequeños."""
        expected = hashlib.sha256(b'original').hexdigest()
        self.assertEqual(digest(b'original'), expected)
        self.assertEqual(file_digest(self.root / 'text', 2), expected)
        self.assertEqual(digest(b''), hashlib.sha256(b'').hexdigest())

    def test_invalid_chunk(self):
        """Rechaza tamaños de lectura inválidos."""
        for size in (0, -1, True):
            with self.assertRaises(ValueError):
                file_digest(self.root / 'text', size)

    def test_json_format(self):
        """Conserva UTF-8, sangría y salto de línea histórico."""
        path = self.root / 'data.json'
        value = {'word': 'México', 'count': 2}
        write_json(path, value)
        expected = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
        self.assertEqual(path.read_bytes(), expected.encode())
        self.assertEqual(read_json(path), value)

    def test_no_overwrite(self):
        """Exige autorización explícita antes de reemplazar un resultado."""
        path = self.root / 'data.json'
        path.write_bytes(b'{}')
        with self.assertRaises(FileExistsError):
            write_json(path, {'new': 1})
        self.assertEqual(path.read_bytes(), b'{}')
        write_json(path, {'new': 1}, overwrite=True)
        self.assertEqual(read_json(path), {'new': 1})

    def test_invalid_json(self):
        """No escribe valores no serializables ni números no finitos."""
        path = self.root / 'data.json'
        for value in (object(), float('nan')):
            with self.assertRaises((TypeError, ValueError)):
                write_json(path, value)
            self.assertFalse(path.exists())
        path.write_text('{"x": 1, "x": 2}')
        with self.assertRaises(ValueError):
            read_json(path)

    def test_paths(self):
        """Rechaza rutas ambiguas, absolutas o de salida del proyecto."""
        self.assertTrue(valid_member('.agents/context.md'))
        for name in ('', '.', '../x', '/x', 'a//b', 'a/./b', 'a/',
                     'C:x', 'a\\b', 'a\x00b', 'a!/b'):
            self.assertFalse(valid_member(name), name)

    def test_manifest_records(self):
        """Recupera el inventario con exclusión del manifiesto raíz."""
        expected = self.make_manifest()['files']
        self.assertEqual(manifest_records(self.root), expected)

    def test_tree_and_zip(self):
        """Verifica el mismo contrato mediante árbol, ZIP y bytes."""
        manifest = self.make_manifest()
        expected = {'verified': 1, 'members': 2, 'status': 'pass'}
        path = self.archive(manifest)
        for source in (self.root, path, path.read_bytes()):
            self.assertEqual(verify_manifest(source), expected)

    def test_tree_tampered(self):
        """Rechaza contenido alterado aun con tamaño idéntico."""
        self.make_manifest()
        (self.root / 'text').write_bytes(b'changed!')
        with self.assertRaises(ValueError):
            verify_manifest(self.root)

    def test_tree_extra_and_missing(self):
        """Rechaza tanto archivos adicionales como ausentes."""
        self.make_manifest()
        extra = self.root / 'extra'
        extra.touch()
        with self.assertRaises(ValueError):
            verify_manifest(self.root)
        extra.unlink()
        (self.root / 'text').unlink()
        with self.assertRaises(ValueError):
            verify_manifest(self.root)

    def test_symlink(self):
        """Rechaza enlaces simbólicos incluso si apuntan dentro del árbol."""
        self.make_manifest()
        (self.root / 'link').symlink_to(self.root / 'text')
        for operation in (manifest_records, verify_manifest):
            with self.assertRaises(ValueError):
                operation(self.root)

    def test_zip_invalid_members(self):
        """Rechaza duplicados, rutas inseguras y enlaces en ZIP."""
        manifest = self.make_manifest()
        for options in ({'duplicate': True}, {'extra': '../escape'},
                        {'link': True}, {'extra': 'unexpected'}):
            with self.assertRaises(ValueError):
                verify_manifest(self.archive(manifest, **options))

    def test_invalid_manifest(self):
        """Rechaza registros repetidos, tipos y algoritmos incompatibles."""
        manifest = self.make_manifest()
        row = manifest['files'][0]
        invalid = [dict(manifest, files=[row, row]),
                   dict(manifest, files=[dict(row, bytes=True)]),
                   dict(manifest, files=[dict(row, sha256='0' * 64)]),
                   dict(manifest, algorithm='MD5'),
                   dict(manifest, files=[dict(row, path='../text')])]
        for value in invalid:
            with self.assertRaises(ValueError):
                verify_manifest(self.archive(value))
