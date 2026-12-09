"""Verifica el manifiesto acumulativo desde el ZIP o árbol recuperado."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def digest(data):
    """Calcula SHA-256 sobre bytes exactos."""
    return hashlib.sha256(data).hexdigest()


def verify(path):
    """Rechaza omisiones, duplicados, entradas adicionales y huellas erróneas."""
    archive = zipfile.ZipFile(path) if path.is_file() else None
    try:
        if archive:
            names = [item.filename for item in archive.infolist() if not item.is_dir()]
            assert archive.testzip() is None, 'CRC incorrecto'
            read = archive.read
        else:
            names = [p.relative_to(path).as_posix() for p in path.rglob('*') if p.is_file()]
            read = lambda name: (path / name).read_bytes()
        manifest = json.loads(read('manifest.json'))
        records = manifest['files']
        assert len(names) == len(set(names)), 'Rutas duplicadas'
        assert len(records) == len({x['path'] for x in records}), 'Manifiesto duplicado'
        assert set(names) == {x['path'] for x in records} | {'manifest.json'}, 'Cobertura incorrecta'
        for record in records:
            data = read(record['path'])
            assert len(data) == record['bytes'], record['path']
            assert digest(data) == record['sha256'], record['path']
        return {'verified': len(records), 'members': len(names), 'status': 'pass'}
    finally:
        if archive:
            archive.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    print(json.dumps(verify(parser.parse_args().path), indent=2))
