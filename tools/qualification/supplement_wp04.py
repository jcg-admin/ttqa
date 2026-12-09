"""Ejecuta controles adicionales y prepara referencias para WP06."""

import argparse
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

from tools.qualification.qualify_wp04 import ROOT, write_json, add_control
from tools.qualification.tool_probe import identify_file, run_command


def main() -> None:
    """Persiste resultados adicionales en un directorio nuevo."""
    parser = argparse.ArgumentParser(description='WP04 supplemental probes')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    controls = []
    with tempfile.TemporaryDirectory(prefix='wp04_supplement_') as folder:
        temp = Path(folder)
        fixture = temp / 'bytes.bin'
        fixture.write_bytes(b'abc\x00TTQA-WP04\x00\x01\x02')
        for name, command, expected in [
            ('strings', ['strings', str(fixture)], 'TTQA-WP04'),
            ('od', ['od', '-An', '-tx1', str(fixture)], '61 62 63 00'),
        ]:
            result = run_command(command)
            add_control(controls, name, result['exit_code'] == 0 and
                        expected in result['stdout'], result,
                        [f'commands/{name}'], expected)
        valid = temp / 'valid.py'
        invalid = temp / 'invalid.py'
        valid.write_text('answer = 42\n')
        invalid.write_text('def broken(:\n')
        good = run_command([sys.executable, '-m', 'compileall', '-q',
                            str(valid)])
        bad = run_command([sys.executable, '-m', 'compileall', '-q',
                           str(invalid)])
        add_control(controls, 'compileall_positive_negative',
                    good['exit_code'] == 0 and bad['exit_code'] == 1,
                    {'positive': good, 'negative': bad,
                     'valid_source': valid.read_text(),
                     'invalid_source': invalid.read_text()},
                    ['python/compileall'], 'Compila fuente válida; rechaza inválida')
        flags = run_command(['pkg-config','--cflags','icu-i18n'])
        result = run_command(['clang','-std=c17','-Wall','-Wextra',
                              '-fsyntax-only','tools/icu.c'] +
                             flags['stdout'].split())
        add_control(controls,'clang_icu',result['exit_code'] == 0,
                    result,['commands/clang'],'Analiza C17 histórico')
        # Las pruebas se ejecutan con el mismo código, en procesos nuevos.
        run = run_command([sys.executable, '-B','-m','pytest',
                           '-p','no:cacheprovider','-q','tests/inspection',
                           'tests/qualification'],timeout=150)
        add_control(controls,'pytest_regression',run['exit_code'] == 0,
                    run,['python/pytest'],'Regresiones de inspección y WP04')
        run = run_command([sys.executable,'-B','-m','coverage','run',
                           '--data-file='+str(temp/'coverage'), '--branch',
                           '--source=tools.qualification.tool_probe',
                           '-m','unittest','discover','-s',
                           'tests/qualification','-p','test_tool_probe.py'],
                          timeout=60)
        report = run_command([sys.executable,'-m','coverage','json',
                              '--data-file='+str(temp/'coverage'),
                              '-o',str(temp/'coverage.json')])
        coverage_path = temp/'coverage.json'
        coverage = (json.loads(coverage_path.read_text())
                    if coverage_path.is_file() else None)
        add_control(controls,'coverage_probe',run['exit_code'] == 0 and
                    report['exit_code'] == 0 and bool(coverage),
                    {'run':run,'report':report,'coverage':coverage},
                    ['python/coverage'],'Mide exclusivamente tool_probe.py')
    # Las voces y los datos binarios se inventarían, no se reconstruyen.
    voices = run_command(['espeak','--voices=es'])
    write_json(output/'espeak_voices.json',voices)
    dictionary = Path('/usr/share/pocketsphinx/model/en-us/cmudict-en-us.dict')
    matches = []
    if dictionary.is_file():
        with dictionary.open(encoding='utf-8',errors='replace') as stream:
            matches = [line.strip() for line in stream
                       if line.split(maxsplit=1)[0:1] == ['computer']]
    write_json(output/'pocketsphinx_dictionary_sample.json',{
        'identity':identify_file(dictionary),'matches':matches,
        'scope':'English dictionary text lookup; native API not executed'})
    # Se recupera el texto de C existente, sin ejecutarlo ni modificarlo.
    archive = ROOT/'resources/rla-es-master.zip'
    with zipfile.ZipFile(archive) as source:
        details = []
        for name in source.namelist():
            if name.endswith('/extraer.c'):
                lines = source.read(name).decode('utf-8',errors='replace')
                details.append({'member':name,'lines':[
                    {'line':i,'text':line} for i,line in
                    enumerate(lines.splitlines(),1)
                    if '#include' in line or 'strncmp' in line]})
    write_json(output/'rla_source_observations.json',details)
    write_json(output/'functional_controls.json',controls)
    print(json.dumps({'controls':len(controls),
                      'passed':sum(x['passed'] for x in controls)}))


if __name__ == '__main__':
    main()
