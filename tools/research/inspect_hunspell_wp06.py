"""Recupera evidencia de Hunspell y compara el antecedente GI05."""

import argparse
import json
from pathlib import Path
import subprocess
import zipfile

from src.linguistics.hunspell import Hunspell
from src.persistence.integrity import file_digest
from src.persistence.json_io import write_json


def inspect(root, output):
    """Registra identidad del binario, símbolos y antecedentes."""
    output.mkdir(parents=True, exist_ok=False)
    library = Path('/lib/x86_64-linux-gnu/libhunspell-1.7.so.0')
    commands = {
        'symbols': ['nm', '-D', '--defined-only', str(library)],
        'elf': ['readelf', '-h', '-d', str(library)],
        'package': ['dpkg-query', '-s', 'libhunspell-1.7-0'],
        'development_package': ['dpkg-query', '-s', 'libhunspell-dev'],
    }
    records = {}
    for key, command in commands.items():
        result = subprocess.run(command, capture_output=True, text=True,
                                timeout=20, check=False)
        records[key] = {'command': command, 'code': result.returncode,
                        'stdout': result.stdout, 'stderr': result.stderr}
    symbols = [line.split()[-1] for line in
               records['symbols']['stdout'].splitlines()
               if line.split() and line.split()[-1].startswith('Hunspell_')]
    headers = []
    for directory in ('/usr/include', '/usr/local/include'):
        headers.extend(str(path) for path in Path(directory).rglob('*')
                       if path.name in ('hunspell.h', 'hunspell.hxx'))
    license_path = Path('/usr/share/doc/libhunspell-1.7-0/copyright')
    (output / 'copyright.txt').write_bytes(license_path.read_bytes())
    write_json(output / 'native.json', {
        'library': str(library.resolve()), 'sha256': file_digest(library),
        'symbols': sorted(symbols), 'headers': sorted(headers),
        'commands': records,
    })
    archive = root / 'sources/gi05-11-0.11.7-evidence.zip'
    with zipfile.ZipFile(archive) as source:
        for name in ('native_probe.py', 'iteration-0.11.6/analyze.py',
                     'iteration-0.11.7/native.py',
                     'iteration-0.11.7/hunspell.json'):
            target = output / ('gi05_' + name.replace('/', '_'))
            target.write_bytes(source.read(name))
        expected = json.loads(source.read('iteration-0.11.7/hunspell.json'))
    en = Path('/usr/share/hunspell')
    actual = {}
    with Hunspell(en / 'en_US.aff', en / 'en_US.dic') as handle:
        for key in expected:
            operation, words = key.split(':', 1)
            actual[key] = getattr(handle, operation)(*words.split(','))
    write_json(output / 'gi05_replay.json', {
        'archive_sha256': file_digest(archive), 'expected': expected,
        'actual': actual, 'equal': actual == expected,
        'aff_sha256': file_digest(en / 'en_US.aff'),
        'dic_sha256': file_digest(en / 'en_US.dic'),
    })


def main():
    """Ejecuta la inspección en una ruta nueva."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    inspect(Path(__file__).resolve().parents[2], args.output)


if __name__ == '__main__':
    main()
