"""Reorganización conservadora de TTQA 0.3.2, sin cambios de traducción."""
import collections
import hashlib
import json
import shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

BASE = Path('/mnt/data')
PARENT = BASE / 'ttqa-production-0.3.2.zip'
ROOT = BASE / 'ttqa033'


def digest(data):
    """Identifica contenido exacto."""
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    """Persiste datos o texto en la estructura activa."""
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(value, (str, bytes)):
        value = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    dest.write_bytes(value.encode() if isinstance(value, str) else value)


def verify_archive(archive):
    """Comprueba manifiesto y cobertura completa."""
    manifest = json.loads(archive.read('manifest.json'))
    names = archive.namelist()
    assert len(names) == len(set(names)) and archive.testzip() is None
    assert {x['path'] for x in manifest['files']} == set(names)-{'manifest.json'}
    for item in manifest['files']:
        data = archive.read(item['path'])
        assert digest(data) == item['sha256'] and len(data) == item['bytes']
    return len(manifest['files'])


def migrate():
    """Clasifica cada ruta original y conserva todos los contenidos únicos."""
    ROOT.mkdir(exist_ok=False)
    with ZipFile(PARENT) as z:
        assert verify_archive(z) == 402
        old = {n:z.read(n) for n in z.namelist()}
    hashes = collections.defaultdict(list)
    for path, data in old.items():
        hashes[digest(data)].append(path)
    releases = []
    dispositions = []
    mapping = {}
    external = {}
    historical = {}
    for path, data in old.items():
        if path.startswith('history/') and path.endswith('.zip') and path.count('/') == 1:
            external[path] = Path(path).name
        elif path == 'exchange_030.zip':
            external[path] = 'ttqa-batch-001-evaluation-input-0.3.0.zip'
    for path, name in external.items():
        file = BASE / name
        assert digest(file.read_bytes()) == digest(old[path]), path
        releases.append({'original_path':path,'filename':name,'sha256':digest(old[path]),'bytes':len(old[path]),'availability':'verified_external_at_migration','embedded':False})
    releases.append({'filename':PARENT.name,'sha256':digest(PARENT.read_bytes()),'bytes':PARENT.stat().st_size,'availability':'verified_external_at_migration','embedded':False})
    for path,data in old.items():
        if path in external:
            dest = None; action = 'external_verified'
        elif path.startswith(('exchange/','exchange_030/')):
            prefix, name = path.split('/',1)
            version = '0.2.0' if prefix=='exchange' else '0.3.0'
            if name.endswith('-candidate.json') or name.endswith('-context.json') or name=='terminology_overlay.json':
                matches = [x for x in hashes[digest(data)] if x.startswith('production/')]
                assert len(matches)==1, (path,matches)
                dest=matches[0]; action='canonical_reference'
            else:
                dest=f'exchange/batch-001/contracts/{version}/{name}'; action='relocated'
        elif path.startswith('workspace/'):
            dest='.agents/workspace/es-mx-orthography/'+path.split('/',1)[1]; action='relocated'
        elif path in ('README.md','checkpoint.json','manifest.json','docs/packaging_policy.md'):
            dest='history/revisions/0.3.2/'+path; action='superseded_preserved'
        elif path in ('build.py','build020.py','enrich.py'):
            dest='tools/legacy/'+path; action='relocated_legacy'
        elif path.startswith('history/revisions/') and digest(data) in historical:
            dest=historical[digest(data)]; action='canonical_reference'
        else:
            dest=path; action='retained'
        if dest:
            if dest.startswith('history/revisions/'):
                historical.setdefault(digest(data),dest)
            mapping[path]=dest
            if not (ROOT/dest).exists():write(dest,data)
            else:assert (ROOT/dest).read_bytes()==data
        dispositions.append({'path':path,'sha256':digest(data),'bytes':len(data),'action':action,'destination':dest,'external_file':external.get(path)})
    for prefix,version in [('exchange','0.2.0'),('exchange_030','0.3.0')]:
        original=json.loads(old[prefix+'/manifest.json'])
        write(f'exchange/batch-001/contracts/{version}/input_manifest.json',{x['path']:mapping[prefix+'/'+x['path']] for x in original['files']})
    write('history/releases.json',releases)
    write('history/changes.json',dispositions)
    write('history/provenance.json',{'parent':PARENT.name,'parent_sha256':digest(PARENT.read_bytes()),'mapping':mapping,'historical_provenance':'evidence/consolidation_provenance.json','note':'Resolver rutas históricas mediante mapping; los ZIP externos no se requieren para producir candidatos nuevos.'})
    write('evidence/reorganization/original_inventory.json',[{'path':p,'bytes':len(d),'sha256':digest(d)} for p,d in old.items()])
    write('evidence/reorganization/duplicates.json',[{'sha256':h,'paths':p,'copies':len(p)} for h,p in hashes.items() if len(p)>1])
    write('evidence/reorganization/retained_duplicates.json',[{'sha256':h,'paths':sorted(set(mapping[p] for p in paths if p in mapping)),'reason':'Se conservan ubicaciones operativas o históricas para no romper contratos y pruebas.'} for h,paths in hashes.items() if len(set(mapping[p] for p in paths if p in mapping))>1])
    for entry in dispositions:
        if entry['destination']:
            assert digest((ROOT/entry['destination']).read_bytes())==entry['sha256']
    checkpoint=json.loads(old['checkpoint.json']);checkpoint.update({'revision':'0.3.3','parent':'0.3.2','parent_sha256':digest(PARENT.read_bytes()),'change_scope':'organization_only','previous_checkpoint':'history/revisions/0.3.2/checkpoint.json','workspace':'.agents/workspace/README.md','exchange_contract':'exchange/batch-001/contracts/0.3.0','disposition':'history/changes.json'})
    write('checkpoint.json',checkpoint)
    return dispositions


if __name__=='__main__':
    migrate()
