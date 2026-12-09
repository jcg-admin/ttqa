"""Caracterización del índice y las agrupaciones originales de RLA-ES."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope='module')
def resources():
    """Leer los recursos originales sin modificar el archivo."""
    with ZipFile(ROOT / 'resources/rla-es-master.zip') as archive:
        return tuple(archive.read(next(n for n in archive.namelist()
                                      if n.endswith('/' + name)))
                     for name in ('th_es_v2.dat', 'th_es_v2.idx'))


def test_identity(resources):
    """Comprobar la identidad previamente registrada."""
    data, index = resources
    assert sha256(data).hexdigest() == (
        'ee0b7ad7dfede636aa5d5509cbbcbab59bef4cb8cbdff01f9528b15bd139b889')
    assert sha256(index).hexdigest() == (
        '44623135f167e1a53a4b5295128032648d8aca14e7d49584f745b2550e3b4d87')


def test_index_offsets(resources):
    """Verificar que cada desplazamiento apunta a su entrada exacta."""
    data, index = resources
    encoding, count, *rows = index.decode('latin-1').splitlines()
    assert encoding.upper() == 'ISO8859-1' or encoding.upper() == 'ISO-8859-1'
    assert int(count) == len(rows) == 21846
    for row in rows:
        word, offset = row.rsplit('|', 1)
        header = data[int(offset):].split(b'\n', 1)[0].decode('latin-1')
        assert header.rsplit('|', 1)[0] == word


def lookup(data_path, index_path, query):
    """Consultar sin inferir sentidos ni alterar las formas originales."""
    data = data_path.read_bytes()
    encoding, count, *rows = index_path.read_bytes().decode('latin-1').splitlines()
    if encoding != 'ISO8859-1' or int(count) != len(rows):
        raise ValueError('Invalid index header')
    entries = dict(row.rsplit('|', 1) for row in rows)
    if len(entries) != len(rows):
        raise ValueError('Duplicate index entry')
    if query not in entries:
        return []
    offset = int(entries[query])
    if not 0 <= offset < len(data) or data[offset-1:offset] != b'\n':
        raise ValueError('Invalid byte offset')
    lines = data[offset:].decode('latin-1').splitlines()
    word, count = lines[0].rsplit('|', 1)
    groups = [line.split('|') for line in lines[1:int(count)+1]]
    if word != query or len(groups) != int(count) or any(len(g) < 2 for g in groups):
        raise ValueError('Invalid entry')
    return groups


@pytest.fixture
def paths(resources, tmp_path):
    """Crear copias temporales para los controles."""
    data, index = tmp_path / 'data', tmp_path / 'index'
    data.write_bytes(resources[0])
    index.write_bytes(resources[1])
    return data, index


@pytest.mark.parametrize('word,count', [('banco', 5), ('canción', 3),
    ('análisis', 4), ('analizar', 2), ('negocio', 4), ('casa', 4),
    ('empresa', 3), ('organización', 4), ('a distancia', 1),
    ('canciones', 0), ('casas', 0), ('analizado', 0),
    ('business analyst', 0), ('cancio\u0301n', 0)])
def test_queries(paths, word, count):
    """Conservar agrupaciones y distinguir consulta exacta de NFC."""
    assert len(lookup(*paths, word)) == count


@pytest.mark.parametrize('damage', ['missing_data', 'missing_index',
    'count', 'duplicate', 'offset', 'wrong_entry', 'truncated'])
def test_invalid_resources(paths, damage):
    """Rechazar recursos inconsistentes sin tocar el original."""
    data, index = paths
    if damage == 'missing_data':
        data.unlink()
    elif damage == 'missing_index':
        index.unlink()
    elif damage == 'truncated':
        data.write_bytes(b'ISO8859-1\nbanco|5\n-|a\n')
        index.write_bytes(b'ISO8859-1\n1\nbanco|10\n')
    else:
        index.write_bytes({'count': b'ISO8859-1\n2\nbanco|10\n',
            'duplicate': b'ISO8859-1\n2\nbanco|10\nbanco|10\n',
            'offset': b'ISO8859-1\n1\nbanco|999999999\n',
            'wrong_entry': b'ISO8859-1\n1\nbanco|10\n'}[damage])
    with pytest.raises((ValueError, FileNotFoundError)):
        lookup(*paths, 'banco')


def test_morphology(paths):
    """Registrar las propuestas reales sin equipararlas con lemas."""
    import json
    from src.linguistics.hunspell import Hunspell
    base = ROOT / 'resources/expanded/es_MX'
    with Hunspell(base.with_suffix('.aff'), base.with_suffix('.dic')) as h:
        for word in ('canciones', 'casas', 'analizado', 'luces', 'fui'):
            roots = h.stem(word)
            result = {'word': word, 'analysis': h.analyze(word),
                      'roots': roots, 'groups': {root: lookup(*paths, root)
                                               for root in roots}}
            print(json.dumps(result, ensure_ascii=False))
            assert all(isinstance(root, str) for root in roots)
            assert all(isinstance(g, list) for g in result['groups'].values())
