"""Compara recursos adjuntos y audita candidatos TTQA sin modificar entradas."""
import hashlib
import io
import json
import re
import tarfile
import zipfile
from collections import Counter
from pathlib import Path

from hunspell_native import Hunspell

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / 'resources'
EVIDENCE = ROOT / 'evidence'
PARENT = ROOT / 'history/ttqa-production-0.3.0.zip'


def digest(data):
    """Calcula SHA-256 sobre bytes originales."""
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    """Persiste los resultados con codificación explícita."""
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def verify_parent():
    """Verifica la cobertura y las huellas del manifiesto padre."""
    with zipfile.ZipFile(PARENT) as archive:
        assert archive.testzip() is None
        manifest = json.loads(archive.read('manifest.json'))
        entries = manifest['files']
        assert len(archive.namelist()) == len(set(archive.namelist()))
        assert set(archive.namelist()) == {x['path'] for x in entries} | {'manifest.json'}
        for entry in entries:
            data = archive.read(entry['path'])
            assert digest(data) == entry['sha256'] and len(data) == entry['bytes']
    return {'sha256': digest(PARENT.read_bytes()), 'verified': len(entries)}


def recover_resources():
    """Extrae únicamente miembros conocidos; no ejecuta scripts externos."""
    variants = {
        'expanded': ('es_MX-es_MX.tar.gz', 'es_MX-es_MX/es_MX'),
        'rla_base': ('es_MX-es_MX.tar.gz', 'es_MX-es_MX/fuente/es_MX'),
        'npm_2_0_0': ('dictionary-es-mx-2.0.0.tgz', 'package/index'),
    }
    inventory = {}
    for name, (filename, prefix) in variants.items():
        folder = RES / name
        folder.mkdir(exist_ok=True)
        with tarfile.open(RES / filename) as archive:
            for ext in ('aff', 'dic'):
                member = archive.getmember(f'{prefix}.{ext}')
                assert member.isfile()
                data = archive.extractfile(member).read()
                (folder / f'es_MX.{ext}').write_bytes(data)
        aff = (folder / 'es_MX.aff').read_bytes()
        dic = (folder / 'es_MX.dic').read_bytes()
        lines = dic.decode('utf-8').splitlines()
        assert int(lines[0]) == len(lines) - 1
        assert 'SET UTF-8' in aff.decode('utf-8').splitlines()
        inventory[name] = {'archive': filename, 'member_prefix': prefix,
                           'declared_entries': int(lines[0]), 'actual_entries': len(lines)-1,
                           'aff_sha256': digest(aff), 'dic_sha256': digest(dic)}
    with zipfile.ZipFile(RES / 'rla-es-master.zip') as archive:
        assert archive.testzip() is None
        inventory['rla_source'] = {'files': len([x for x in archive.infolist() if not x.is_dir()]),
                                   'ready_mx_pairs': [n for n in archive.namelist() if n.lower().endswith(('es_mx.aff','es_mx.dic'))],
                                   'status': 'source_not_built'}
    for name in ('es_MX-es_MX.tar.gz', 'rla-es-master.zip', 'dictionary-es-mx-2.0.0.tgz'):
        inventory[name] = {'sha256': digest((RES / name).read_bytes()), 'bytes': (RES / name).stat().st_size}
    return inventory


def qualify():
    """Ejecuta casos positivos, negativos y pruebas de interfaz por variante."""
    good = ['México', 'análisis', 'solución', 'documentación', 'recomendación',
            'necesidades', 'organizaciones', 'computadora', 'platicar', 'banqueta',
            'camión', 'trámites', 'requerimientos', 'priorización', 'trazabilidad',
            'interoperabilidad', 'mexicano', 'mexicanas', 'analistas', 'evaluaciones']
    bad = ['requeriminto', 'análizis', 'solusción', 'documentasión', 'mexicco',
           'necezidades', 'trazavilidad', 'qzxvttqa']
    result = {}
    for name in ('expanded', 'rla_base', 'npm_2_0_0'):
        folder = RES / name
        with Hunspell(folder / 'es_MX.aff', folder / 'es_MX.dic') as spell:
            cases = [{'word': w, 'expected': expected, 'observed': spell.spell(w)}
                     for words, expected in ((good, True), (bad, False)) for w in words]
            result[name] = {'encoding': spell.encoding, 'cases': cases,
                            'matched': sum(c['expected'] == c['observed'] for c in cases),
                            'suggestions': {w: spell.suggest(w)[:8] for w in bad[:4]},
                            'analysis': {w: spell.analyze(w) for w in ['soluciones', 'mexicanas', 'evaluaciones']},
                            'stems': {w: spell.stem(w) for w in ['soluciones', 'mexicanas']},
                            'generation': [{'word': a, 'example': b, 'forms': spell.generate(a,b)} for a,b in [('solución','evaluaciones'),('mexicano','mexicanas'),('analista','analistas')]],
                            'nfc_equivalence': spell.spell('México') == spell.spell('Me\u0301xico')}
    return result


def target_fields(value, path=''):
    """Recupera campos de destino sin inspeccionar como texto los metadatos."""
    if isinstance(value, dict):
        for key, item in value.items():
            child = f'{path}/{key}'
            if key in ('target', 'target_text') and isinstance(item, str):
                yield child, item
            else:
                yield from target_fields(item, child)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from target_fields(item, f'{path}/{index}')


def audit():
    """Audita las revisiones vigentes; las exclusiones conservan sus localizadores."""
    with zipfile.ZipFile(PARENT) as archive:
        terms = [x['designation'] for x in json.loads(archive.read('production/formal_terminology.json'))]
        terms += ['Business Analysis Core Concept Model', 'Core Concept Model', 'Business Analysis',
                  'Business Analysts', 'Business Analyst', 'stakeholders', 'stakeholder',
                  'Changes', 'Needs', 'Solutions', 'Contexts', 'Change', 'Need', 'Solution',
                  'Stakeholder', 'Value', 'Context', 'BABOK', 'BACCM', 'RADD',
                  'A Guide to the Business Analysis Body of Knowledge']
        terms = sorted(set(terms), key=lambda x: (-len(x), x))
        # Solo coincidencias completas de expresiones declaradas; no eximir palabras sueltas de frases.
        pattern = re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(x) for x in terms) + r')(?!\w)')
        # Stakeholder en minúscula está autorizado expresamente en la política de 0.3.0.
        files = {}
        for name in archive.namelist():
            if re.fullmatch(r'production/batch-00[12]/candidates/.+-r\d+\.json', name):
                key = name.rsplit('-r', 1)[0]
                if key not in files or int(name.rsplit('-r',1)[1].split('.')[0]) > int(files[key].rsplit('-r',1)[1].split('.')[0]):
                    files[key] = name
        names = sorted(files.values()) + ['production/chapter-01/page_candidates.json']
        result = []
        folder = RES / 'expanded'
        with Hunspell(folder / 'es_MX.aff', folder / 'es_MX.dic') as spell:
            for name in names:
                raw = archive.read(name)
                fields = list(target_fields(json.loads(raw)))
                records = []
                for path, text in fields:
                    spans = list(pattern.finditer(text))
                    exclusions = [{'text': m.group(), 'start': m.start(), 'end': m.end(),
                                   'status': 'experimental_policy_exclusion'} for m in spans]
                    tokens = []
                    for match in re.finditer(r'[^\W\d_]+(?:[\u0300-\u036f]+)?', text, re.UNICODE):
                        word = match.group()
                        excluded = any(m.start() <= match.start() and match.end() <= m.end() for m in spans)
                        status = 'policy_excluded' if excluded else ('recognized' if spell.spell(word) else 'review')
                        tokens.append({'word': word, 'start': match.start(), 'end': match.end(), 'status': status})
                    records.append({'locator': path, 'target_sha256': digest(text.encode()), 'tokens': tokens, 'exclusions': exclusions})
                counts = Counter(t['status'] for f in records for t in f['tokens'])
                result.append({'file': name, 'sha256': digest(raw), 'fields': records, 'counts': dict(counts)})
            review = Counter(t['word'] for f in result for field in f['fields'] for t in field['tokens'] if t['status']=='review')
            suggestions = [{'word': w, 'occurrences': n, 'suggestions': spell.suggest(w)[:5]} for w,n in review.most_common()]
        return {'policy': '0.3.0 experimental; exclusions are not semantic approval', 'files': result, 'review_queue': suggestions}


def main():
    """Ejecuta las comprobaciones y conserva resultados separados."""
    write_json(EVIDENCE / 'parent_verification.json', verify_parent())
    write_json(EVIDENCE / 'resource_inventory.json', recover_resources())
    write_json(EVIDENCE / 'qualification.json', qualify())
    write_json(EVIDENCE / 'orthographic_audit.json', audit())


if __name__ == '__main__':
    main()
