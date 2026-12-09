"""Inventaría miembros regulares de la fuente RLA sin ejecutar su código."""

import argparse
from collections import Counter
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

from src.persistence.integrity import digest, file_digest
from src.persistence.manifest import valid_member


def inventory(source, expected_sha256):
    """Comprueba el archivo anclado y registra formato y huella por miembro."""
    if file_digest(source) != expected_sha256:
        raise ValueError('RLA source identity mismatch')
    rows = []
    with zipfile.ZipFile(source) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or archive.testzip() is not None:
            raise ValueError('Invalid RLA archive')
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            mode = stat.S_IFMT(entry.external_attr >> 16)
            if not valid_member(entry.filename) or mode not in (
                    0, stat.S_IFREG):
                raise ValueError('Invalid RLA archive member')
            data = archive.read(entry)
            path = PurePosixPath(entry.filename)
            try:
                data.decode('utf-8')
                encoding = 'utf-8'
            except UnicodeDecodeError:
                encoding = 'not_utf8'
            rows.append({'path': entry.filename, 'bytes': len(data),
                         'sha256': digest(data), 'extension':
                         path.suffix.lower() or '(none)',
                         'section': path.parts[1],
                         'encoding_probe': encoding})
    return {'files': rows,
            'extensions': dict(Counter(r['extension'] for r in rows)),
            'sections': dict(Counter(r['section'] for r in rows))}


def main():
    """Escribe una nueva reproducción del inventario."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('expected_sha256')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = inventory(args.source, args.expected_sha256)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
