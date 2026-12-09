"""Materializa contratos históricos sin duplicar candidatos en el expediente."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def digest(data):
    """Calcula SHA-256 sobre bytes exactos."""
    return hashlib.sha256(data).hexdigest()


def export_exchange(root, revision, output):
    """Exporta solo las entradas declaradas y verificadas del contrato."""
    root = Path(root)
    contract = root / 'exchange/batch-001/contracts' / revision
    mapping = json.loads((contract / 'input_manifest.json').read_text())
    manifest = (contract / 'manifest.json').read_bytes()
    entries = json.loads(manifest)['files']
    if set(mapping) != {entry['path'] for entry in entries}:
        raise ValueError('Cobertura del contrato incorrecta')
    payload = {}
    for entry in entries:
        name = entry['path']
        source = (root / mapping[name]).resolve()
        if not source.is_relative_to(root.resolve()):
            raise ValueError('Ruta fuera del expediente')
        data = source.read_bytes()
        if digest(data) != entry['sha256'] or len(data) != entry['bytes']:
            raise ValueError(f'Identidad incorrecta: {name}')
        payload[name] = data
    payload['manifest.json'] = manifest
    with ZipFile(output, 'x', ZIP_DEFLATED) as archive:
        for name, data in sorted(payload.items()):
            archive.writestr(name, data)
    with ZipFile(output) as archive:
        if archive.testzip() or set(archive.namelist()) != set(payload):
            raise ValueError('Exportación incorrecta')
        for name, data in payload.items():
            if archive.read(name) != data:
                raise ValueError(f'Contenido alterado: {name}')
    return len(payload)


def main():
    """Interfaz local de exportación."""
    parser = argparse.ArgumentParser()
    parser.add_argument('revision', choices=['0.2.0', '0.3.0'])
    parser.add_argument('output', type=Path)
    parser.add_argument('--root', type=Path,
                        default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(export_exchange(args.root, args.revision, args.output))


if __name__ == '__main__':
    main()
