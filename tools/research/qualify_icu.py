"""Cualifica controles ICU aislados y conserva coordenadas de origen."""

import argparse
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from src.normalization.unicode import utf16_span
from src.linguistics.tokenization import tokenize
from src.persistence.integrity import file_digest
from src.persistence.json_io import read_json, write_json

EVIDENCE = Path('evidence/engineering/wp06_04')
NORMALIZATION_TEXT = 'a😀e\u0301 ﬁ ①'
BREAK_TEXT = 'a😀e\u0301. Otra frase.'
SEARCH_TEXT = '😀 Una canción mexicana'


def run(command):
    """Ejecuta una herramienta sin intérprete y registra sus salidas."""
    result = subprocess.run(command, capture_output=True, text=True,
                            timeout=60, check=True)
    return {'stdout': result.stdout, 'stderr': result.stderr,
            'exit_code': result.returncode}


def units_to_text(value):
    """Decodifica las unidades hexadecimales UTF-16 de los controles."""
    return bytes.fromhex(value).decode('utf-16-be')


def interpret(output):
    """Contrasta las salidas nativas y sus localizadores con Python."""
    report = {'normalizations': {}, 'breaks': {}, 'observations': []}
    for line in output.splitlines():
        kind, *fields = line.split('\t')
        if kind == 'normalization':
            form, units = fields
            text = units_to_text(units)
            expected = unicodedata.normalize(form, NORMALIZATION_TEXT)
            if text != expected:
                raise ValueError('Normalization fixture mismatch')
            report['normalizations'][form] = text
        elif kind == 'break':
            mode, start, end, status = fields
            left, right = utf16_span(BREAK_TEXT, int(start), int(end))
            row = {'utf16': [int(start), int(end)],
                   'python': [left, right], 'text': BREAK_TEXT[left:right],
                   'status': int(status)}
            report['breaks'].setdefault(mode, []).append(row)
        elif kind == 'search':
            start, length = map(int, fields)
            left, right = utf16_span(SEARCH_TEXT, start, start + length)
            if SEARCH_TEXT[left:right] != 'canción':
                raise ValueError('Search locator mismatch')
            report['search'] = {'utf16': [start, start + length],
                                'python': [left, right],
                                'text': SEARCH_TEXT[left:right]}
        elif kind == 'transliteration':
            report['transliteration'] = units_to_text(fields[0])
        else:
            report['observations'].append([kind, *fields])
    for mode, rows in report['breaks'].items():
        if ''.join(row['text'] for row in rows) != BREAK_TEXT:
            raise ValueError(f'Boundary coverage mismatch: {mode}')
    report['python_tokens'] = [
        {'text': token.word, 'span': [token.start, token.end]}
        for token in tokenize(BREAK_TEXT)]
    report['python_unicode'] = unicodedata.unidata_version
    report['inputs'] = {'normalization': NORMALIZATION_TEXT,
                        'break': BREAK_TEXT, 'search': SEARCH_TEXT}
    return report


def qualify(root, output):
    """Recompila fuentes ancladas y verifica resultados históricos."""
    root = root.resolve()
    output.mkdir(parents=True, exist_ok=False)
    evidence = root / EVIDENCE
    old = read_json(root / 'evidence/engineering/wp06_01/inventory'
                    / 'native_inventory.json')
    libraries = {}
    for name in ('libicuuc', 'libicui18n', 'libicudata'):
        identity = old[name]['identity']
        path = Path(identity['path'])
        if file_digest(path) != identity['sha256']:
            raise ValueError(f'Native identity mismatch: {name}')
        libraries[name] = identity
        for command in ('readelf', 'nm'):
            args = ['-h', '-d'] if command == 'readelf' else ['-D']
            data = run([command, *args, str(path)])
            write_json(output / f'{name}_{command}.json', data)
    headers = []
    for path in sorted(Path('/usr/include/unicode').glob('*.h')):
        headers.append({'name': path.name, 'sha256': file_digest(path)})
    for path in (evidence / 'headers').glob('*.h'):
        if file_digest(path) != file_digest(Path('/usr/include/unicode')
                                            / path.name):
            raise ValueError(f'Header mismatch: {path.name}')
    flags = run(['pkg-config', '--cflags', '--libs', 'icu-i18n'])
    flags = flags['stdout'].split()
    records = []
    with tempfile.TemporaryDirectory() as directory:
        sources = [(evidence / 'historical' / name, 'gcc', 'c17')
                   for name in ('native_icu.c', 'icu.c')]
        sources.extend([(root / 'tools/research/icu_controls.c',
                         'gcc', 'c17'),
                        (root / 'tools/research/icu_unicode_string.cpp',
                         'g++', 'c++17')])
        for source, compiler, standard in sources:
            binary = str(Path(directory) / 'probe')
            args = [compiler, f'-std={standard}', '-Wall', '-Wextra',
                    '-Werror', str(source), *flags, '-o', binary]
            compiled = run(args)
            result = run([binary])
            name = source.stem
            if source.parent.name == 'historical':
                expected = source.with_suffix('.expected.txt').read_text()
                if result['stdout'] != expected:
                    raise ValueError(f'Historical replay mismatch: {name}')
            records.append({'source': source.relative_to(root).as_posix(),
                            'sha256': file_digest(source),
                            'compiler': compiler, 'standard': standard,
                            'arguments': [*args[:4],
                                          source.relative_to(root).as_posix(),
                                          *flags, '-o', 'probe'],
                            'compilation': compiled, 'execution': result})
            if name == 'icu_controls':
                write_json(output / 'controls.json',
                           interpret(result['stdout']))
    probe = evidence / 'historical/native_probe_icu_only.py.txt'
    result = run([sys.executable, '-B', str(probe)])
    expected = evidence / 'historical/native_probe_icu_expected.json'
    if result['stdout'] != expected.read_text():
        raise ValueError('Historical native Python probe mismatch')
    write_json(output / 'historical_python.json', result)
    write_json(output / 'native.json', {
        'libraries': libraries, 'headers': headers, 'records': records,
        'icu_version': run(['pkg-config', '--modversion', 'icu-i18n']),
        'gcc_version': run(['gcc', '--version']),
        'gxx_version': run(['g++', '--version']),
        'flags': flags})


def main():
    """Ejecuta la cualificación en una ubicación nueva."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    qualify(args.root, args.output)


if __name__ == '__main__':
    main()
