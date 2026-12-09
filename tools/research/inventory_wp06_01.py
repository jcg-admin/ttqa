"""Recupera recursos e interfaces lingüísticas sin ejecutarlos."""

import argparse
import importlib.metadata as metadata
import platform
import shutil
import stat
import tarfile
from pathlib import Path
from zipfile import ZipFile

from src.context.recovery import verify_inputs
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import decode_json, read_json, write_json
from tools.inspection.code_inventory import analyze_python
from tools.qualification import qualify_wp04 as prior
from tools.qualification.tool_probe import identify_file, run_command
from tools.research.gi05_archive import verify_gi05_archive

ROOT = Path(__file__).resolve().parents[2]
GI05 = 'sources/gi05-11-0.11.7-evidence.zip'
WP04 = 'evidence/engineering/wp04'
ARCHIVES = ('resources/rla-es-master.zip', 'resources/es_MX-es_MX.tar.gz',
            'resources/dictionary-es-mx-2.0.0.tgz')
PACKAGES = (
    'espeak', 'espeak-data', 'libespeak1', 'libespeak-dev',
    'libhunspell-1.7-0', 'libhunspell-dev', 'hunspell-en-us',
    'icu-devtools', 'libicu76', 'libicu-dev', 'libpocketsphinx3',
    'libpocketsphinx-dev', 'libsphinxbase3t64', 'libsphinxbase-dev',
    'pocketsphinx-en-us', 'gcc', 'clang', 'binutils', 'libc6', 'pkg-config',
)
GI05_INTERFACES = (
    'native_probe.py', 'iteration-0.11.6/analyze.py',
    'iteration-0.11.6/native_icu.c', 'iteration-0.11.7/native.py',
    'iteration-0.11.7/icu.c', 'iteration-0.11.7/pocketsphinx_probe.py',
)


def project_paths(value):
    """Expresa las rutas internas sin depender del directorio extraído."""
    if isinstance(value, str):
        return value.replace(str(ROOT) + '/', 'project:/')
    if isinstance(value, list):
        return [project_paths(item) for item in value]
    if isinstance(value, dict):
        return {key: project_paths(item) for key, item in value.items()}
    return value


def member_record(name, data):
    """Registra la identidad de un miembro sin extraerlo al disco."""
    return {'path': name, 'bytes': len(data), 'sha256': digest(data)}


def archive_inventory(name):
    """Censa miembros directos regulares y declaraciones de licencia."""
    path = ROOT / name
    members, other, declarations = [], [], {}
    if path.suffix == '.zip':
        with ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise ValueError(f'ZIP CRC mismatch: {name}')
            for info in archive.infolist():
                mode = stat.S_IFMT(info.external_attr >> 16)
                if info.is_dir() or mode not in (0, stat.S_IFREG):
                    other.append({'path': info.filename, 'mode': mode,
                                  'directory': info.is_dir()})
                    continue
                data = archive.read(info)
                members.append(member_record(info.filename, data))
                if info.filename == 'rla-es-master/LICENSE.md':
                    declarations[info.filename] = data.decode('utf-8')
    else:
        with tarfile.open(path, 'r:*') as archive:
            for info in archive:
                if not info.isfile():
                    other.append({'path': info.name,
                                  'directory': info.isdir(),
                                  'type': info.type.decode('ascii')})
                    continue
                with archive.extractfile(info) as stream:
                    data = stream.read()
                members.append(member_record(info.name, data))
                if info.name == 'es_MX-es_MX/LICENSE.md':
                    declarations[info.name] = data.decode('utf-8')
                if info.name == 'package/package.json':
                    record = decode_json(data)
                    declarations[info.name] = {
                        key: record[key] for key in ('name', 'version',
                                                     'license', 'repository')}
    license_members = [row['path'] for row in members if any(
        term in row['path'].lower() for term in
        ('license', 'copying', 'copyright', 'licencia'))]
    return {'archive': identify_file(path), 'regular_members': members,
            'other_members': other, 'license_members': license_members,
            'declarations': declarations}


def historical_resources(archive):
    """Contrasta las identidades de archivos registradas por GI05."""
    rows = []
    for name in ('resource_hashes.json',
                 'iteration-0.11.6/resource_hashes.json'):
        for path, expected in decode_json(archive.read(name)).items():
            identity = identify_file(Path(path))
            rows.append({'record': name, 'path': path,
                         'expected_sha256': expected, 'observed': identity,
                         'matches': bool(identity and
                                         identity['sha256'] == expected)})
    return rows


def source_inventory(archive, anchors):
    """Recupera fuentes GI05 y TTQA; analiza Python sin importarlo."""
    gi05 = []
    for name in archive.namelist():
        if Path(name).suffix not in ('.py', '.c', '.h', '.sh'):
            continue
        data = archive.read(name)
        record = member_record(name, data)
        record['role'] = ('native_interface' if name in GI05_INTERFACES
                          else 'historical_workflow')
        if name in GI05_INTERFACES and name.endswith('.py'):
            record['analysis'] = analyze_python(data, name)
        gi05.append(record)
    ttqa = []
    for name in sorted(anchors):
        if not name.startswith(('tools/', 'src/')):
            continue
        data = (ROOT / name).read_bytes()
        record = member_record(name, data)
        if name.endswith('.py'):
            record['analysis'] = analyze_python(data, name)
        ttqa.append(record)
    historical_evidence = [member_record(name, archive.read(name))
                           for name in archive.namelist()
                           if name in ('native_symbols.csv',
                                       'native_packages.tsv',
                                       'native_functional_controls.json')
                           or (name.startswith(('iteration-0.11.6/',
                                                'iteration-0.11.7/'))
                               and Path(name).name in (
                                   'icu.log', 'icu_controls.log',
                                   'native_dependencies.txt', 'hunspell.json',
                                   'espeak.json', 'pocketsphinx.json',
                                   'morphology.csv', 'native-espeak.wav',
                                   'control-en-us.wav', 'control-es-la.wav'))]
    return {'gi05_sources': gi05, 'ttqa_sources': ttqa,
            'gi05_evidence': historical_evidence}


def package_inventory(output):
    """Registra versiones, paquetes fuente y licencias instaladas."""
    licenses = output / 'licenses'
    licenses.mkdir()
    packages = {}
    for name in PACKAGES:
        fields = ('${db:Status-Abbrev}\t${binary:Package}\t${Version}'
                  '\t${source:Package}\t${source:Version}\n')
        info = run_command(['dpkg-query', '-W', '-f=' + fields, name])
        listing = run_command(['dpkg-query', '-L', name])
        entry = {'metadata': info, 'files': listing,
                 'headers': [identify_file(Path(path))
                             for path in listing['stdout'].splitlines()
                             if path.endswith(('.h', '.hpp'))
                             and Path(path).is_file()]}
        copyright_path = Path('/usr/share/doc') / name / 'copyright'
        if copyright_path.is_file():
            data = copyright_path.read_bytes()
            target = licenses / (name + '.copyright.txt')
            with target.open('xb') as stream:
                stream.write(data)
            entry['copyright'] = {
                'original': identify_file(copyright_path),
                'preserved': member_record('licenses/' + target.name, data),
                'declared_lines': sorted({line for line in data.decode(
                    'utf-8', errors='replace').splitlines()
                    if line.startswith('License:')})}
        packages[name] = entry
    includes = [Path('/usr/include'), Path('/usr/local/include'),
                Path('/opt/pyvenv/include')]
    searched = ('hunspell.h', 'hunspell.hxx', 'speak_lib.h',
                'pocketsphinx.h', 'cmd_ln.h', 'unorm2.h', 'uspoof.h',
                'ubrk.h', 'uloc.h')
    headers = {name: [identify_file(path) for base in includes
                      if base.is_dir() for path in sorted(base.rglob(name))
                      if path.is_file()] for name in searched}
    python = {}
    for name in ('pyphen', 'cmudict', 'textblob', 'faker', 'cffi'):
        located = prior.locate_python(name)
        try:
            dist = metadata.distribution(name)
        except metadata.PackageNotFoundError:
            python[name] = located
            continue
        license_files = [identify_file(Path(dist.locate_file(path)))
                         for path in dist.files or []
                         if 'license' in str(path).lower()
                         and Path(dist.locate_file(path)).is_file()]
        python[name] = dict(located, license=dist.metadata.get('License'),
                            license_expression=dist.metadata.get(
                                'License-Expression'),
                            license_files=license_files)
    commands = {}
    for name in ('gcc', 'clang', 'pkg-config', 'pkgconf', 'readelf',
                 'nm', 'file', 'uconv', 'espeak'):
        location = shutil.which(name)
        flag = '-V' if name == 'uconv' else '--version'
        commands[name] = {
            'identity': identify_file(Path(location)) if location else None,
            'version': run_command([name, flag]),
        }
    return {'platform': platform.platform(), 'python': python,
            'commands': commands,
            'packages': packages, 'headers': headers,
            'header_roots': [str(path) for path in includes],
            'local_source_directory': sorted(str(path) for path in
                                             Path('/usr/src').glob('*')),
            'source_code_status': 'No upstream source acquisition performed'}


def compare_wp04(native, resources):
    """Contrasta identidades del entorno sin atribuir nueva cualificación."""
    old_native = read_json(ROOT / WP04 / 'native_inventory.json')
    old_resources = read_json(ROOT / WP04 / 'linguistic_resources.json')
    libraries = []
    for key, observed in native.items():
        old = old_native[key]
        libraries.append({'id': key, 'identity_matches': bool(
            observed['identity'] and old['identity'] and
            observed['identity']['sha256'] == old['identity']['sha256']),
            'version_matches': observed['package']['stdout'] ==
            old['package']['stdout'], 'symbols_match': bool(
                observed.get('symbols') and old.get('symbols') and
                observed['symbols']['stdout'] == old['symbols']['stdout'])})
    files = {}
    for key in ('espeak_data', 'pocketsphinx'):
        before = {row['path']: row['sha256'] for row in old_resources[key]}
        after = {row['path']: row['sha256'] for row in resources[key]}
        files[key] = {'historical_count': len(before),
                      'current_count': len(after),
                      'matching': sum(after.get(path) == sha
                                      for path, sha in before.items()),
                      'missing': sorted(before.keys() - after.keys()),
                      'added': sorted(after.keys() - before.keys()),
                      'changed': sorted(path for path in
                                        before.keys() & after.keys()
                                        if before[path] != after[path])}
    dictionaries = {name: {kind: row[kind]['sha256'] ==
                           old_resources['dictionaries'][name][kind]['sha256']
                           for kind in ('aff', 'dic')}
                    for name, row in resources['dictionaries'].items()}
    return {'libraries': libraries, 'system_data': files,
            'dictionaries': dictionaries}


def main():
    """Ejecuta el inventario en un directorio nuevo y guarda evidencia."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--anchors', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    anchors = read_json(args.anchors)['inputs']
    verify_inputs(ROOT, anchors)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    gi05 = verify_gi05_archive(ROOT / GI05, anchors[GI05])
    with ZipFile(ROOT / GI05) as archive:
        historical = historical_resources(archive)
        sources = source_inventory(archive, anchors)
    archives = {name: archive_inventory(name) for name in ARCHIVES}
    prior.OUT = output
    native = prior.native_inventory()
    resources = prior.linguistic_preparation()
    comparisons = compare_wp04(native, resources)
    packages = package_inventory(output)
    optional = {name: [{'path': path, 'exists': Path(path).exists(),
                       'identity': identify_file(Path(path))}
                      for path in paths]
                for name, paths in prior.resource_paths().items()}
    matches = {}
    for variant, row in resources['dictionaries'].items():
        matches[variant] = {kind: [archive + '!/' + member['path']
                                  for archive, info in archives.items()
                                  for member in info['regular_members']
                                  if member['sha256'] == row[kind]['sha256']]
                            for kind in ('aff', 'dic')}
    reports = {'gi05_verification': gi05, 'historical_resources': historical,
               'source_inventory': sources, 'archive_inventory': archives,
               'native_inventory': native, 'linguistic_resources': resources,
               'package_inventory': packages, 'wp04_comparison': comparisons,
               'optional_resources': optional,
               'dictionary_provenance': matches}
    for name, report in reports.items():
        write_json(output / (name + '.json'), project_paths(report))
    summary = {
        'activity': 'WP06-L01', 'gi05': gi05,
        'anchored_inputs': len(anchors),
        'historical_resource_references': len(historical),
        'historical_resource_matches': sum(row['matches'] for row in
                                           historical),
        'gi05_sources': len(sources['gi05_sources']),
        'gi05_native_sources': sum(row['role'] == 'native_interface'
                                   for row in sources['gi05_sources']),
        'ttqa_sources': len(sources['ttqa_sources']),
        'libraries_located': sum(row['located'] for row in native.values()),
        'library_count': len(native),
        'native_identity_matches': sum(row['identity_matches'] for row in
                                       comparisons['libraries']),
        'archive_regular_members': {name: len(info['regular_members'])
                                    for name, info in archives.items()},
        'dictionary_counts': {name: row['actual_entries'] for name, row in
                              resources['dictionaries'].items()},
        'system_data': comparisons['system_data'],
        'license_documents_preserved': len(
            list((output / 'licenses').glob('*'))),
        'headers_located': {name: len(rows) for name, rows in
                            packages['headers'].items()},
        'new_native_code': False, 'new_linguistic_qualification': False,
        'scope': 'Identity and inventory; no historical native execution',
    }
    write_json(output / 'summary.json', summary)
    print(summary)


if __name__ == '__main__':
    main()
