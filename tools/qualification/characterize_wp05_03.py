import sys,json,hashlib,tarfile,zipfile,subprocess,os
from pathlib import Path
root=Path.cwd(); sys.path[:0]=[str(root),str(root/'tools')]
from qualify_es_mx import qualify,audit
import qualify_es_mx as q
from src.persistence.manifest import verify_manifest
from src.persistence.json_io import write_json
p=Path('/mnt/data/ttqa-production-0.3.0.zip'); q.PARENT=p
assert hashlib.sha256(p.read_bytes()).hexdigest()=='8dac3eec749f300cfa77758b9be9e2722337ffa00c07d59e070070a493be42d7'
e=root/'evidence/engineering/wp05_03'
resources={}
for name,archive,prefix in [('expanded','es_MX-es_MX.tar.gz','es_MX-es_MX/es_MX'),('rla_base','es_MX-es_MX.tar.gz','es_MX-es_MX/fuente/es_MX'),('npm_2_0_0','dictionary-es-mx-2.0.0.tgz','package/index')]:
 with tarfile.open(root/'resources'/archive) as t:
  rows={}
  for ext in ('aff','dic'):
   f=root/'resources'/name/f'es_MX.{ext}'; data=f.read_bytes(); assert t.extractfile(prefix+'.'+ext).read()==data
   rows[ext]={'path':str(f.relative_to(root)), 'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
  lines=(root/'resources'/name/'es_MX.dic').read_text().splitlines(); assert int(lines[0])==len(lines)-1; rows['entries']=len(lines)-1; resources[name]=rows
write_json(e/'resources.json',resources)
a=audit(); assert a==json.load(open('evidence/orthographic_audit.json')); write_json(e/'characterization_audit.json',a)
r=qualify(); write_json(e/'characterization_qualification.json',r)
assert r==json.load(open('evidence/qualification.json'))
print('exact historical audit and qualification parity; dictionaries',[(k,v['entries']) for k,v in resources.items()]);print(verify_manifest(p))
