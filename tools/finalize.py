"""Consolida la documentación y verifica el expediente 0.3.1."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT.parent / 'ttqa-production-0.3.1.zip'


def sha256(data):
    """Devuelve la huella SHA-256."""
    return hashlib.sha256(data).hexdigest()


def write_manifest():
    """Registra todos los archivos propios y fuentes preservadas."""
    files = []
    for path in sorted(ROOT.rglob('*')):
        if path.is_file() and '__pycache__' not in path.parts and path.name != 'manifest.json':
            data = path.read_bytes()
            files.append({'path': path.relative_to(ROOT).as_posix(),
                          'bytes': len(data), 'sha256': sha256(data)})
    (ROOT / 'manifest.json').write_text(json.dumps({'revision': '0.3.1', 'files': files}, indent=2)+'\n')
    return files


def verify(path):
    """Relee el ZIP y comprueba cobertura, CRC y huellas."""
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        entries = json.loads(archive.read('manifest.json'))['files']
        names = archive.namelist()
        assert len(names) == len(set(names))
        assert set(names) == {x['path'] for x in entries} | {'manifest.json'}
        for entry in entries:
            data = archive.read(entry['path'])
            assert len(data) == entry['bytes'] and sha256(data) == entry['sha256']
    return {'verified': len(entries), 'sha256': sha256(path.read_bytes()), 'bytes': path.stat().st_size}


def main():
    """Genera y verifica la entrega recuperable."""
    entries = write_manifest()
    with zipfile.ZipFile(OUTPUT, 'w', zipfile.ZIP_DEFLATED) as archive:
        for entry in entries:
            archive.write(ROOT / entry['path'], entry['path'])
        archive.write(ROOT / 'manifest.json', 'manifest.json')
    print(json.dumps(verify(OUTPUT), indent=2))


if __name__ == '__main__':
    main()
