"""Censa el entorno y ejecuta controles focalizados de WP04."""

import argparse
import ctypes.util
import importlib.metadata as metadata
import importlib.util
import json
import platform
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from tools.qualification.tool_probe import (
    classify_probe, dictionary_inventory, identify_file, run_command,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'evidence/engineering/wp04'
MODULE_NAMES = {
    'importlib-metadata': 'importlib_metadata',
    'scikit-learn': 'sklearn', 'pillow': 'PIL', 'fonttools': 'fontTools',
    'language-tool-python': 'language_tool_python',
}
EXTRA = {
    'python/inspect': 'Firmas y contratos de funciones.',
    'python/importlib': 'Localización de módulos sin importarlos.',
    'python/struct': 'Representaciones binarias con endian explícito.',
    'python/mmap': 'Acceso de solo lectura a archivos mediante memoria.',
    'python/compileall': 'Comprobación sintáctica sin ejecución de módulos.',
    'python/coverage': 'Cobertura de ramas y líneas de pruebas.',
    'python/cffi': 'Integración alternativa con interfaces C.',
    'python/ruff': 'Análisis estático de estilo (paquete candidato).',
    'python/pycodestyle': 'Comprobaciones PEP 8.',
    'python/pydocstyle': 'Comprobaciones de docstrings.',
    'python/mypy': 'Comprobación estática de tipos.',
    'commands/file': 'Identificación de formatos.',
    'commands/readelf': 'Inspección estática ELF.',
    'commands/nm': 'Símbolos exportados y definidos.',
    'commands/objdump': 'Secciones y dependencias de objetos.',
    'commands/strings': 'Cadenas observables en binarios.',
    'commands/xxd': 'Vista hexadecimal.',
    'commands/od': 'Representación de bytes.',
    'commands/gdb': 'Depuración nativa.',
    'commands/valgrind': 'Análisis dinámico de memoria.',
    'linguistic-resources/rla-es': 'Fuentes y herramientas de diccionario.',
}
LIBS = {
    'libespeak': 'espeak', 'libhunspell': 'hunspell-1.7',
    'libicuuc': 'icuuc', 'libicui18n': 'icui18n',
    'libicudata': 'icudata', 'libpocketsphinx': 'pocketsphinx',
    'libsphinxbase': 'sphinxbase',
}
DEBIAN = {
    'libespeak': 'libespeak1', 'libhunspell': 'libhunspell-1.7-0',
    'libicuuc': 'libicu76', 'libicui18n': 'libicu76',
    'libicudata': 'libicu76', 'libpocketsphinx': 'libpocketsphinx3',
    'libsphinxbase': 'libsphinxbase3t64',
}


def write_json(path: Path, value) -> None:
    """Persiste datos de evidencia legibles."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n',
                    encoding='utf-8')


def locate_python(name: str) -> dict:
    """Distingue módulos estándar, distribuciones y módulos ausentes."""
    module = MODULE_NAMES.get(name, name.replace('-', '_'))
    try:
        spec = importlib.util.find_spec(module)
    except (ImportError, ValueError):
        spec = None
    try:
        version = metadata.version(name)
    except metadata.PackageNotFoundError:
        version = platform.python_version() if module in sys.stdlib_module_names else None
    return {'located': spec is not None, 'module': module,
            'version': version, 'location': spec.origin if spec else None}


def package_resource(packages: dict, name: str, relative: str) -> list[str]:
    """Resuelve un recurso solo cuando se localizó el paquete."""
    location = packages.get(name)
    return [str(Path(location).parent / relative)] if location else []


def resource_paths() -> dict:
    """Localiza recursos compartidos y datos de paquetes conocidos."""
    pkg = {name: locate_python(name)['location']
           for name in ('textblob', 'pyphen', 'cmudict', 'faker')}
    return {
        'hunspell-en-us': ['/usr/share/hunspell/en_US.aff',
                           '/usr/share/hunspell/en_US.dic'],
        'hunspell-es-mx': [str(ROOT / 'resources' / variant / filename)
                          for variant in ('expanded', 'rla_base', 'npm_2_0_0')
                          for filename in ('es_MX.aff', 'es_MX.dic')],
        'pocketsphinx': ['/usr/share/pocketsphinx/model/en-us'],
        'espeak-data': ['/usr/lib/x86_64-linux-gnu/espeak-data'],
        'textblob-en-spelling': package_resource(pkg, 'textblob',
                                              'en/en-spelling.txt'),
        'textblob-en-lexicon': package_resource(pkg, 'textblob',
                                              'en/en-lexicon.txt'),
        'pyphen-dictionaries': package_resource(pkg, 'pyphen',
                                              'dictionaries'),
        'cmudict-data': package_resource(pkg, 'cmudict',
                                              'data'),
        'faker-providers': package_resource(pkg, 'faker',
                                              'providers'),
        'rla-es': [str(ROOT / 'resources/rla-es-master.zip')],
    }


def locate_all(catalog: dict, native: dict) -> list[dict]:
    """Revisa cada ficha previa y cada candidato nuevo sin inferir éxito."""
    resources = resource_paths()
    candidates = [entry['id'] for entry in catalog['entries']]
    ids = list(dict.fromkeys(candidates + list(EXTRA)))
    records = []
    for identifier in ids:
        category, name = identifier.split('/', 1)
        if category == 'python':
            record = locate_python(name)
        elif category == 'commands':
            args = [name, '--version']
            if name in ('pdftotext', 'pdftoppm', 'fc-list'):
                args = [name, '-v' if name != 'fc-list' else '-V']
            if name == 'venv':
                args = [sys.executable, '-m', 'venv', '--help']
            if name == 'ldconfig':
                args = [name, '--version']
            result = run_command(args)
            loc = shutil.which(name) or (sys.executable if name == 'venv' else None)
            record = {'located': bool(loc), 'location': loc,
                      'version_probe': result}
        elif category == 'native':
            record = native[name]
        else:
            paths = resources.get(name, [])
            record = {'located': bool(paths) and all(Path(p).exists() for p in paths),
                      'locations': paths}
        records.append(dict(record, id=identifier))
    return records


def native_inventory() -> dict:
    """Inspecciona ELF y bibliotecas de confianza instaladas, sin ejecutarlas."""
    ld = run_command(['ldconfig', '-p'])
    write_json(OUT / 'ldconfig.json', ld)
    result = {}
    for name, query in LIBS.items():
        soname = ctypes.util.find_library(query)
        matches = [line.split('=>', 1)[1].strip()
                   for line in ld['stdout'].splitlines()
                   if '=>' in line and line.strip().split()[0] == soname]
        path = Path(matches[0]).resolve() if matches else None
        record = {'located': bool(path and path.is_file()), 'soname': soname,
                  'location': str(path) if path else None,
                  'identity': identify_file(path) if path else None,
                  'package': run_command(['dpkg-query', '-W', '-f=${Version}',
                                          DEBIAN[name]])}
        if record['located']:
            record['elf_header'] = run_command(['readelf', '-h', str(path)])
            record['dynamic'] = run_command(['readelf', '-d', str(path)])
            record['symbols'] = run_command(['nm', '-D', '--defined-only',
                                             str(path)])
            record['file'] = run_command(['file', str(path)])
        result[name] = record
    return result


def add_control(controls, identifier, passed, observed, tools, expected):
    """Registra un control localizado y su resultado observable."""
    controls.append({'id': identifier, 'passed': bool(passed),
                     'observed': observed, 'tools': tools,
                     'expected': expected})


def python_control(controls, identifier, code, tools, expected):
    """Ejecuta una prueba aislada con aserciones en un proceso Python."""
    result = run_command([sys.executable, '-B', '-c', code], timeout=90)
    add_control(controls, identifier, result['exit_code'] == 0,
                result, tools, expected)


def functional_controls() -> list[dict]:
    """Ejecuta controles mínimos pertinentes a WP05 y WP06."""
    controls = []
    specs = [
        ('unicode_nfc', 'import unicodedata as u; '
         'assert u.normalize("NFC", "Me\\u0301xico") == "México"; '
         'assert u.normalize("NFC", "a") != "á"; print(u.unidata_version)',
         ['python/unicodedata'], 'NFC preserva diferencias de acento'),
        ('struct_binary', 'import struct; '
         'assert struct.unpack("<H", b"\\x01\\x02")== (513,); '
         'assert struct.unpack(">H", b"\\x01\\x02")== (258,); '
         'print("little=513 big=258")', ['python/struct'],
         'Lectura con endian explícito'),
        ('mmap_read', 'import mmap,tempfile; '
         'f=tempfile.TemporaryFile(); f.write(b"abc"); f.flush(); '
         'm=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); '
         'assert m[:]==b"abc"; m.close(); f.close(); print("read-only")',
         ['python/mmap'], 'Lectura mapeada y cierre'),
        ('inspect_signature', 'import inspect; '
         'def_text="def f(x: int, *, y=2): pass"; ns={}; '
         'exec(def_text, ns); s=inspect.signature(ns["f"]); '
         'assert list(s.parameters)==["x","y"]; print(s)',
         ['python/inspect'], 'Firma y parámetro keyword-only'),
        ('jsonschema_negative', 'from jsonschema import Draft202012Validator; '
         'v=Draft202012Validator({"type":"object","required":["id"]}); '
         'assert v.is_valid({"id":1}); assert not v.is_valid({}); '
         'print("positive and negative")', ['python/jsonschema'],
         'Acepta entrada válida y rechaza incompleta'),
        ('rapidfuzz_rank', 'from rapidfuzz import process,fuzz; '
         'r=process.extractOne("solutoin", ["solution","context","value"], '
         'scorer=fuzz.WRatio); assert r[0]=="solution"; print(r)',
         ['python/rapidfuzz'], 'Primer candidato léxico esperado'),
        ('tfidf_rank', 'from sklearn.feature_extraction.text import '
         'TfidfVectorizer; from sklearn.metrics.pairwise import cosine_similarity; '
         'x=TfidfVectorizer().fit_transform(["business analysis",'
         '"business analysis needs","unrelated physics"]); '
         'r=cosine_similarity(x[0],x[1:])[0]; assert r[0]>r[1]; print(r.tolist())',
         ['python/scikit-learn', 'python/scipy', 'python/numpy'],
         'Recuperación léxica, no equivalencia semántica'),
        ('pyphen_locale', 'import pyphen; p=pyphen.Pyphen(lang="es"); '
         'r=p.inserted("documentación"); assert r.replace("-","")=="documentación"; '
         'assert "-" in r; print(r, "es_MX:", "es_MX" in pyphen.LANGUAGES)',
         ['python/pyphen', 'linguistic-resources/pyphen-dictionaries'],
         'Separación silábica genérica es'),
        ('cmudict_lookup', 'import cmudict; d=cmudict.dict(); '
         'assert d.get("computer") and not d.get("ttqanonwordzz"); '
         'print(d["computer"])', ['python/cmudict', 'linguistic-resources/cmudict-data'],
         'Diccionario fonético en inglés'),
        ('cffi_strlen', 'from cffi import FFI; f=FFI(); '
         'f.cdef("size_t strlen(const char *s);"); c=f.dlopen(None); '
         'assert c.strlen(b"abc")==3; print("strlen=3")',
         ['python/cffi'], 'Llamada C mínima sin compilación propia'),
        ('pdf_counts', 'from pathlib import Path; import pymupdf,pdfplumber; '
         'from pypdf import PdfReader; '
         'p=Path("sources/BABOK_Guide_v3.pdf"); '
         'd=pymupdf.open(p); a=len(d); d.close(); '
         'r=PdfReader(p); b=len(r.pages); '
         'q=pdfplumber.open(p); c=len(q.pages); q.close(); '
         'assert (a,b,c)==(514,514,514); print(a,b,c)',
         ['python/pymupdf','python/pdfplumber','python/pypdf'],
         'Censo físico, sin inferencia sobre orden o calidad'),
        ('hunspell_controls', 'from pathlib import Path; '
         'from tools.hunspell_native import Hunspell; '
         'p=Path("resources/expanded"); '
         'h=Hunspell(p/"es_MX.aff",p/"es_MX.dic"); '
         'assert h.spell("México") and h.spell("interoperabilidad"); '
         'assert not h.spell("requeriminto"); '
         'assert h.analyze("soluciones") and h.stem("soluciones"); '
         'assert h.suggest("requeriminto"); '
         'print(h.encoding,h.analyze("soluciones"),h.stem("soluciones")); '
         'print("generation:",h.generate("solución","evaluaciones")); h.close()',
         ['native/libhunspell','linguistic-resources/hunspell-es-mx','python/ctypes'],
         'Reconocimiento, sugerencias, análisis y raíces; generación solo observada'),
    ]
    for identifier, code, tools, expected in specs:
        python_control(controls, identifier, code, tools, expected)
    with tempfile.TemporaryDirectory(prefix='ttqa_wp04_') as directory:
        target = str(Path(directory) / 'icu_control')
        flags = run_command(['pkg-config', '--cflags', '--libs', 'icu-i18n'])
        command = ['gcc','-std=c17','-Wall','-Wextra', 'tools/icu.c',
                   '-o',target] + flags['stdout'].split()
        build = run_command(command)
        run = run_command([target]) if build['exit_code'] == 0 else None
        passed = (flags['exit_code'] == 0 and run is not None and
                  run['exit_code'] == 0 and 'locale=es_MX' in run['stdout'] and
                  'skeleton=paypal' in run['stdout'])
        add_control(controls,'icu_historical',passed,
                    {'flags':flags,'build':build,'run':run},
                    ['native/libicuuc','native/libicui18n','native/libicudata',
                     'commands/gcc','commands/pkg-config'],
                    'Control C histórico, sin modificar fuentes')
        sanitized = run_command(command[:4] + ['-fsanitize=address,undefined']
                                + command[4:])
        san_run = run_command([target]) if sanitized['exit_code'] == 0 else None
        add_control(controls,'icu_sanitizer',san_run is not None and
                    san_run['exit_code'] == 0 and 'locale=es_MX' in san_run['stdout'],
                    {'build':sanitized,'run':san_run}, ['commands/gcc'],
                    'ASan/UBSan sobre el control histórico únicamente')
    for identifier, args, tools, expected in [
        ('espeak_phonemes',['espeak','-q','-x','-v','es-la','México'],
         ['commands/espeak','native/libespeak','linguistic-resources/espeak-data'],
         'Salida fonética no vacía; no valida pronunciación es-MX'),
        ('elf_header',['readelf','-h','/usr/lib/x86_64-linux-gnu/libespeak.so.1'],
         ['commands/readelf'],'Encabezado ELF legible'),
        ('elf_symbols',['nm','-D','--defined-only',
                        '/usr/lib/x86_64-linux-gnu/libespeak.so.1'],
         ['commands/nm'],'Símbolos exportados'),
        ('elf_dependencies',['objdump','-p',
                             '/usr/lib/x86_64-linux-gnu/libespeak.so.1'],
         ['commands/objdump'],'Encabezados y dependencias legibles'),
        ('file_elf',['file','-L','/usr/lib/x86_64-linux-gnu/libespeak.so.1'],
         ['commands/file'],'Identificación ELF'),
    ]:
        observed = run_command(args)
        add_control(controls,identifier,observed['exit_code']==0 and
                    bool(observed['stdout'].strip()),observed,tools,expected)
    return controls


def linguistic_preparation() -> dict:
    """Persiste identidades de recursos y material de partida de WP06."""
    result = {'dictionaries': {name:dictionary_inventory(ROOT/'resources'/name)
                               for name in ('expanded','rla_base','npm_2_0_0')}}
    for name, base in [('espeak_data',Path('/usr/lib/x86_64-linux-gnu/espeak-data')),
                       ('pocketsphinx',Path('/usr/share/pocketsphinx/model/en-us'))]:
        result[name] = [identify_file(path) for path in sorted(base.rglob('*'))
                        if path.is_file()]
    archive = ROOT/'resources/rla-es-master.zip'
    with zipfile.ZipFile(archive) as source:
        result['rla_es'] = {'identity':identify_file(archive), 'members':[
            {'path':info.filename,'bytes':info.file_size,'crc32':info.CRC}
            for info in source.infolist() if not info.is_dir()]}
    result['headers'] = {name:identify_file(Path(path)) for name,path in {
        'icu_uspoof':'/usr/include/unicode/uspoof.h',
        'icu_uloc':'/usr/include/unicode/uloc.h',
        'espeak':'/usr/include/espeak/speak_lib.h',
        'hunspell':'/usr/include/hunspell/hunspell.h',
        'pocketsphinx':'/usr/include/pocketsphinx/pocketsphinx.h'}.items()}
    result['license_metadata'] = [identify_file(path) for path in
        (Path('/usr/share/doc') / package / 'copyright' for package in
         ('espeak-data','libespeak1','libicu76','libhunspell-1.7-0',
          'libpocketsphinx3','libsphinxbase3t64','pocketsphinx-en-us'))]
    return result


def main() -> None:
    """Ejecuta WP04 una vez, sin modificar los recursos de entrada."""
    global OUT
    parser = argparse.ArgumentParser(description='WP04 tool qualification')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    OUT = args.output.resolve()
    OUT.mkdir(parents=True, exist_ok=False)
    catalog = json.loads((ROOT / 'docs/utilities/catalog.json').read_text())
    packages = sorted(({'name':d.metadata.get('Name'), 'version':d.version,
                        'license':d.metadata.get('License-Expression') or
                        d.metadata.get('License'),
                        'location':str(d.locate_file(''))}
                       for d in metadata.distributions()),
                      key=lambda item: (item['name'] or '').lower())
    write_json(OUT/'python_environment.json', {
        'python':sys.version,'executable':sys.executable,
        'platform':platform.platform(),'distributions':packages})
    native = native_inventory()
    write_json(OUT/'native_inventory.json',native)
    records = locate_all(catalog,native)
    write_json(OUT/'linguistic_resources.json',linguistic_preparation())
    controls = functional_controls()
    write_json(OUT/'functional_controls.json',controls)
    for record in records:
        related = [c for c in controls if record['id'] in c['tools']]
        record['controls'] = [c['id'] for c in related]
        record['status'] = classify_probe(record['located'],
                                          [c['passed'] for c in related])
        # El inventario ELF detallado vive en un archivo canónico separado.
        if record['id'].startswith('native/'):
            for key in ('symbols','dynamic','elf_header','file'):
                record.pop(key,None)
    write_json(OUT/'tool_status.json',records)
    print(json.dumps({'catalog':len(catalog['entries']), 'records':len(records),
                      'packages':len(packages),'controls':len(controls),
                      'passed':sum(c['passed'] for c in controls)}))


if __name__ == '__main__':
    main()
