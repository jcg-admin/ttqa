"""Controles del manifiesto histórico basado en un mapa de huellas."""

import io
import json
import warnings
from zipfile import ZipFile

import pytest

from src.persistence.integrity import digest
from tools.research.gi05_archive import verify_gi05_archive


def archive_bytes(members, manifest):
    """Construye una entrada controlada sin alterar los archivos reales."""
    stream = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        with ZipFile(stream, 'w') as archive:
            for name, data in members:
                archive.writestr(name, data)
            archive.writestr('manifest.json', manifest)
    return stream.getvalue()


def manifest_for(members):
    """Representa las identidades con el formato recuperado de GI05."""
    return json.dumps({'revision': 'historical', 'files': {
        name: digest(data) for name, data in members
    }})


def verify_fixture(tmp_path, members, manifest, anchor=None):
    """Persiste y verifica la entrada de prueba bajo una identidad."""
    data = archive_bytes(members, manifest)
    source = tmp_path / 'historical.zip'
    source.write_bytes(data)
    return verify_gi05_archive(source, anchor or digest(data))


def test_map_manifest(tmp_path):
    """Acepta el formato de mapa sin cambiar la revisión original."""
    members = [('source.py', b'print(1)'), ('data/value.txt', b'abc')]
    result = verify_fixture(tmp_path, members, manifest_for(members))
    assert result == {'verified': 2, 'members': 3, 'status': 'pass'}


def test_wrong_anchor(tmp_path):
    """Rechaza una identidad externa que no corresponde al ZIP."""
    members = [('a', b'x')]
    with pytest.raises(ValueError, match='identity mismatch'):
        verify_fixture(tmp_path, members, manifest_for(members), '0' * 64)


def test_altered_member(tmp_path):
    """Rechaza bytes distintos bajo un manifiesto histórico inalterado."""
    with pytest.raises(ValueError, match='checksum mismatch'):
        verify_fixture(tmp_path, [('a', b'y')], manifest_for([('a', b'x')]))


def test_unlisted_member(tmp_path):
    """Rechaza miembros que no estén declarados en el mapa."""
    with pytest.raises(ValueError, match='coverage mismatch'):
        verify_fixture(tmp_path, [('a', b'x'), ('b', b'y')],
                       manifest_for([('a', b'x')]))


def test_unsafe_path(tmp_path):
    """Rechaza rutas que escapan de una raíz de recuperación."""
    members = [('../unsafe', b'x')]
    with pytest.raises(ValueError, match='Invalid.*member'):
        verify_fixture(tmp_path, members, manifest_for(members))


def test_duplicate_member(tmp_path):
    """Rechaza nombres duplicados aunque los datos coincidan."""
    members = [('a', b'x'), ('a', b'x')]
    with pytest.raises(ValueError, match='Duplicate.*member'):
        verify_fixture(tmp_path, members, manifest_for(members))


def test_duplicate_manifest_key(tmp_path):
    """Rechaza interpretaciones ambiguas del mapa histórico."""
    sha = digest(b'x')
    manifest = '{"files":{"a":"' + sha + '","a":"' + sha + '"}}'
    with pytest.raises(ValueError, match='Duplicate JSON key'):
        verify_fixture(tmp_path, [('a', b'x')], manifest)
