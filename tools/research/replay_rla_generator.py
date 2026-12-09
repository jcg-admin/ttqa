"""Reproduce solo la etapa léxica del generador regional RLA-ES."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import zipfile

from src.linguistics.hunspell import Hunspell


def source_groups(names):
    """Selecciona las seis poblaciones explícitas para es_MX."""
    if len(names) != len(set(names)):
        raise ValueError('Duplicate source member')
    base = 'rla-es-master/ortografia/palabras/'
    groups = []
    for folder in ('RAE', 'RAE/l10n/es_MX', 'noRAE', 'toponimos',
                   'noRAE/l10n/es_MX', 'toponimos/l10n/es_MX'):
        prefix = base + folder + '/'
        matches = sorted(n for n in names if n.startswith(prefix)
                         and PurePosixPath(n).parent.as_posix() + '/'
                         == prefix and n.endswith('.txt')
                         and ('toponimos' not in folder or
                              PurePosixPath(n).name.startswith('toponimos-')))
        if not matches:
            raise ValueError(f'Missing source group: {folder}')
        groups.append(matches)
    return groups


def process(command, data, env):
    """Ejecuta una fase revisada con límite temporal y código de salida."""
    return subprocess.run(command, input=data, capture_output=True,
                          timeout=30, check=True, env=env).stdout


def replay(archive_path, output, original):
    """Genera datos derivados sin ejecutar el publicador de RLA-ES."""
    # El entorno no ofrece es_MX.UTF-8; se declara el orden observado.
    env = dict(os.environ, LC_ALL='C.utf8', LANG='C.utf8')
    with zipfile.ZipFile(archive_path) as archive:
        groups = source_groups(archive.namelist())
        aff_name = ('rla-es-master/ortografia/afijos/l10n/es_MX/'
                    'afijos.txt')
        cleaner = original / 'herramientas/remover_comentarios.sh'
        cleaner_member = ('rla-es-master/herramientas/'
                          'remover_comentarios.sh')
        if cleaner.read_bytes() != archive.read(cleaner_member):
            raise ValueError('Cleaner source identity mismatch')
        output.mkdir(parents=True, exist_ok=False)
        command = ['bash', str(cleaner)]
        aff = process(command, archive.read(aff_name), env)
        wordlist = b''.join(process(command, b''.join(archive.read(n)
                                                   for n in group), env)
                            for group in groups)
        unique = process(['sort', '-u'], wordlist, env)
        count = unique.count(b'\n')
        dic = str(count).encode('ascii') + b'\n' + unique
    (output / 'es_MX.aff').write_bytes(aff)
    (output / 'es_MX.dic').write_bytes(dic)
    with Hunspell(output / 'es_MX.aff', output / 'es_MX.dic') as handle:
        checks = {word: handle.spell(word) for word in
                  ('México', 'niño', 'casa', 'interoperabilidad', 'zzqzxq')}
        encoding = handle.encoding
    report = {'locale': 'C.utf8', 'requested_locale': 'es_MX',
              'groups': groups, 'aff_source': aff_name,
              'source_count': sum(map(len, groups)),
              'wordlist_lines': wordlist.count(b'\n'), 'entries': count,
              'sha256': {'aff': hashlib.sha256(aff).hexdigest(),
                         'dic': hashlib.sha256(dic).hexdigest()},
              'encoding': encoding, 'spell': checks,
              'scope': 'lexical_stage_only_not_full_make_dict'}
    (output / 'report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return report


def main():
    """Ejecuta la reproducción con rutas declaradas por el operador."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('original', type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.archive, args.output, args.original),
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
