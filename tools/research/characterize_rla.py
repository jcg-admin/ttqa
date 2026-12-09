"""Caracteriza fuentes originales sin modificar ni promover su código."""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile


def run_command(command, data=None, timeout=10):
    """Registra salida, diagnóstico y código de terminación."""
    try:
        result = subprocess.run(command, input=data, capture_output=True,
                                timeout=timeout, check=False)
        return {'returncode': result.returncode,
                'stdout_hex': result.stdout.hex(),
                'stderr': result.stderr.decode('utf-8', errors='replace')}
    except subprocess.TimeoutExpired:
        return {'returncode': None, 'timeout': True}


def characterize(root):
    """Compara compiladores y ejecuta entradas controladas en aislamiento."""
    sources = root / 'sources/rla-es-master/herramientas'
    rows = []
    fixtures = []
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        for compiler in ('gcc', 'clang'):
            for source in sorted(sources.glob('*.c')):
                for standard in ('c17', 'gnu89'):
                    for strict in (False, True):
                        flags = ['-Wall', '-Wextra', '-Wpedantic']
                        if strict:
                            flags += ['-Werror=implicit-function-declaration',
                                      '-Werror=incompatible-pointer-types']
                        binary = work / source.stem
                        command = [compiler, '-std=' + standard, *flags,
                                   str(source), '-o', str(binary)]
                        result = run_command(command)
                        rows.append({'compiler': compiler, 'file': source.name,
                                     'standard': standard, 'strict': strict,
                                     'command': command, **result})
        binaries = {}
        for source in sorted(sources.glob('*.c')):
            binary = work / source.stem
            result = run_command(['gcc', '-std=gnu89', '-Wall', '-Wextra',
                                  str(source), '-o', str(binary)])
            if result['returncode'] == 0:
                binaries[source.stem] = binary
        inputs = {'normal': b'casa\nperro\n', 'no_final_lf': b'casa',
                  'long_line': b'a' * 120 + b'\n', 'empty': b'',
                  'utf8': 'México\nniño\n'.encode(), 'crlf': b'casa\r\n',
                  'utf8_a_acute': 'ámbito más\n'.encode(),
                  'blank_line': b'\n'}
        for name in ('convertir', 'convertir2', 'separar'):
            for label, data in inputs.items():
                result = run_command([str(binaries[name])], data)
                fixtures.append({'tool': name, 'case': label,
                                 'input_hex': data.hex(), **result})
                if name.startswith('convertir') and result['returncode'] == 0:
                    encoded = bytes.fromhex(result['stdout_hex'])
                    # Solo entradas producidas por los conversores originales.
                    decoded = run_command([str(binaries['extraer'])], encoded)
                    fixtures.append({'tool': 'extraer',
                                     'case': name + ':' + label,
                                     'input_hex': encoded.hex(), **decoded})
        for label, data in {'short_header': b'x',
                            'invalid_header': b'x'*11+b'\x01\x00a',
                            'truncated_record': b'x'*11+b'\x03\x00a'}.items():
            fixtures.append({'tool': 'extraer', 'case': label,
                             'input_hex': data.hex(),
                             **run_command([str(binaries['extraer'])], data)})
    return {'compilation': rows, 'fixtures': fixtures,
            'versions': {c: run_command([c, '--version'])
                         for c in ('gcc', 'clang')}}


def main():
    """Publica una caracterización nueva sin sobrescribir evidencia."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = characterize(args.root)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
