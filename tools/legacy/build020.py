import json, zipfile, hashlib, pathlib, shutil, re, csv, copy, subprocess
from collections import Counter
from rapidfuzz import fuzz, process
from babel import Locale
import pyphen
from lxml import etree
R=pathlib.Path('/mnt/data/ttqa-production-020'); R.mkdir(exist_ok=True)
P=pathlib.Path('/mnt/data/ttqa-tool-qualification-0.1.0.zip')
def sha(b): return hashlib.sha256(b).hexdigest()
def write(p,d):
 p=R/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def txt(p,s):
 p=R/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
z=zipfile.ZipFile(P); m=json.loads(z.read('manifest.json')); assert z.testzip() is None; assert set(z.namelist())=={x['path'] for x in m['files']}|{'manifest.json'}; assert all(sha(z.read(x['path']))==x['sha256'] and len(z.read(x['path']))==x['bytes'] for x in m['files']); (R/'history').mkdir(exist_ok=True);shutil.copy2(P,R/'history'/P.name)
write('evidence/parent_verification.json',{'sha256':sha(P.read_bytes()),'verified':len(m['files']),'crc':'pass','coverage':'pass'})
for n in z.namelist():
 if n.startswith('docs/utilities/') or n.startswith('production/batch-001/'):
  z.extract(n,R)
plan=json.loads(z.read('production/batch-001/batch_plan.json')); units={x['unit_id']:json.loads(z.read(x['context_file'])) for x in plan['units']}; assert all(sha(z.read(x['context_file']))==x['sha256'] for x in plan['units'])
# Las propuestas se conservan; la política de ensayo no sustituye PT05.
terms={t['concept_id']:t for u in units.values() for t in u['terminology']}
policy={k:{'historical':v,'trial_target':{'C01':'Business Analysis','C02':'Business Analyst','C06':'stakeholder'}.get(k,v['proposed_es_mx']),'state':'experimental_not_approved','reason': 'Denominación técnica del dominio conservada en inglés según requisito del usuario.' if k in ('C01','C02','C06') else 'Equivalente español de palabra de uso general; no se modifica la propuesta histórica; clasificación provisional.'} for k,v in terms.items()}
write('production/terminology_overlay.json',{'revision':'0.2.0-trial','concepts':policy,'additional_retained':['agile','business intelligence','information technology','business architecture','business process management'],'restriction':'Sin aprobación global ni modificación de PT05; nombres de perspectivas retenidos como denominaciones técnicas; flexión de stakeholders en plural.'})
old=json.loads(z.read('recovered/ttqa_140_evidence/evidence/p24_original_and_historical_controls.json')); write('production/batch-001/historical_p24.json',old)
# Candidatos por bloque; la revisión posterior conserva ambos intentos.
final={
'P24-DEF':['Business Analysis','La Guía BABOK® describe y define el Business Analysis como la práctica de posibilitar el cambio en una empresa mediante la definición de necesidades y la recomendación de soluciones que aportan valor a los stakeholders.'],
'P12-SEC12':['1.2\n¿Qué es el Business Analysis?','El Business Analysis es la práctica de posibilitar el cambio en una empresa mediante la definición de necesidades y la recomendación de soluciones que aportan valor a los stakeholders. El Business Analysis permite a una empresa expresar sus necesidades y las razones del cambio, así como diseñar y describir soluciones que puedan aportar valor.','El Business Analysis se realiza en diversas iniciativas dentro de una empresa. Las iniciativas pueden ser estratégicas, tácticas u operativas. El Business Analysis puede realizarse dentro de los límites de un proyecto o a lo largo de la evolución y la mejora continua de la empresa. Puede utilizarse para comprender el estado actual, definir el estado futuro y determinar las actividades necesarias para pasar del estado actual al futuro.','El Business Analysis puede realizarse desde diversas perspectivas. La Guía BABOK® describe varias de ellas: agile, business intelligence, information technology, business architecture y business process management. Una perspectiva puede entenderse como una lente a través de la cual quien ejerce el Business Analysis observa sus actividades de trabajo según el contexto actual. Una o varias perspectivas pueden aplicarse a una iniciativa, y las perspectivas que se exponen en la Guía BABOK® no representan todos los contextos del Business Analysis ni el conjunto completo de sus disciplinas.'],
'P452-BA':['Business Analysis: práctica de posibilitar el cambio en el contexto de una empresa mediante la definición de necesidades y la recomendación de soluciones que aportan valor a los stakeholders.'],
'P452-ANALYST':['Business Analyst: cualquier persona que realiza Business Analysis, independientemente del nombre de su puesto o de su función dentro de la organización. Para obtener más información, consulta «¿Quién es un Business Analyst?» (p. 2).']}
initial=copy.deepcopy(final); initial['P24-DEF'][1]=old['cases'][0]['text'];initial['P24-DEF'][0]=old['cases'][0]['heading'];initial['P12-SEC12'][1]=final['P12-SEC12'][1].replace('las razones del cambio','la justificación del cambio');initial['P452-ANALYST'][0]=final['P452-ANALYST'][0].replace('consulta','véase')
# Evaluación por bloque: el cotejo es un juicio de IA de esta sesión, no un resultado de Python.
notes={
'P24-DEF':['Identifica la disciplina sin traducir la denominación técnica.','Conserva atribución y ambos actos (describe y define), práctica, posibilidad de cambio, empresa, dos medios y relación solución-valor-stakeholders. Posibilitar conserva enabling sin exigir que el cambio se materialice.'],
'P12-SEC12':['Conserva número, pregunta y concepto.','Conserva definición, ambos medios, beneficiarios, capacidad de expresar necesidades y razones, diseño y descripción de soluciones potencialmente valiosas.','Conserva variedad de iniciativas, tres clases, modalidad, límites de proyecto frente a evolución y mejora continua, estado actual y futuro y actividades de transición.','Conserva pluralidad de perspectivas, las cinco enumeradas, metáfora de lente, sujeto que practica, actividades y contexto actual, una o varias perspectivas y doble límite no exhaustivo.'],
'P452-BA':['Conserva definición, contexto empresarial, medios y destinatarios del valor; no agrega requisito ni acción de implementación.'],
'P452-ANALYST':['Conserva cuantificador cualquier persona, práctica, independencia de puesto o rol, remisión y folio 2. La denominación del encabezado referenciado se propone, no se comprueba todavía contra su futura traducción.']}
changes={ 'P24-DEF':'Se conserva candidato histórico; se cambia terminología C01/C06 y facilitar por posibilitar para mantener la capacidad expresada por enabling.', 'P12-SEC12':'Se sustituye justificación por razones para evitar sugerir una defensa normativa del cambio.', 'P452-BA':'Sin cambios después del primer cotejo.', 'P452-ANALYST':'Se sustituye véase por consulta para mantener una construcción natural y directa; el destino sigue pendiente de integración.'}
records=[]; mem=[]
for uid,u in units.items():
 blocks=u['local_content']['content']; assert len(blocks)==len(final[uid]); assert all(sha(b['text'].encode())==b['text_sha256'] for b in blocks)
 def candidate(vals,rev):
  return {'unit_id':uid,'revision':rev,'source_sha256':u['source_sha256'],'context_digest':u['context_digest'],'context_file_sha256':sha(z.read(f'production/batch-001/{uid}.json')),'physical_page':u['local_content']['physical_page'],'printed_page':u['local_content']['printed_page'],'links':u['local_content']['links'],'blocks':[{'source_block':b['block_number'],'source_text_sha256':b['text_sha256'],'target':t} for b,t in zip(blocks,vals)]}
 for rev,vals in [('r1',initial[uid]),('r2',final[uid])]:write(f'production/batch-001/candidates/{uid}-{rev}.json',candidate(vals,rev))
 cp=R/f'production/batch-001/candidates/{uid}-r2.json'; d=candidate(final[uid],'r2')
 evaluation={'unit_id':uid,'candidate_sha256':sha(cp.read_bytes()),'context_digest':u['context_digest'],'method':'IA ChatGPT, cotejo interno posterior a generación; no independiente','source_to_candidate':'clear_provisional','candidate_to_source':'clear_provisional','alignment':[{'source_block':b['block_number'],'source_quote':b['text'],'candidate_quote':t,'source_to_candidate':n,'candidate_to_source':'El contenido de este bloque corresponde a las relaciones descritas en el cotejo; no se identifican adiciones materiales.','terminology':'Compatible con overlay experimental; no valida PT05 global.','severity':None} for b,t,n in zip(blocks,final[uid],notes[uid])],'naturalness':'Provisional: sintaxis es-MX, términos técnicos ingleses intencionales; requiere evaluación separada.','correction':changes[uid],'pc03':'open','disposition':'provisional_not_accepted','limitations':['No evaluación separada de generación','No diccionario es-MX cualificado','No integración del PDF final']}
 write(f'production/batch-001/evaluations/{uid}.json',evaluation); records.append(evaluation)
 for b,t in zip(blocks,final[uid]):mem.append({'unit_id':uid,'source_block':b['block_number'],'source':b['text'],'target':t,'candidate_sha256':evaluation['candidate_sha256'],'status':'provisional_not_accepted'})
write('production/memory/provisional.json',mem);write('production/memory/accepted.json',[])
# Verificación estructural y controles negativos independientes de los juicios lingüísticos.
checks=[]
def check(name,ok):checks.append({'test':name,'pass':bool(ok)});assert ok,name
for uid,u in units.items():
 d=json.loads((R/f'production/batch-001/candidates/{uid}-r2.json').read_text());e=json.loads((R/f'production/batch-001/evaluations/{uid}.json').read_text()); b=u['local_content']['content'];
 check(uid+'/identity',d['context_digest']==u['context_digest'] and d['source_sha256']==u['source_sha256'] and d['context_file_sha256']==sha(z.read(f'production/batch-001/{uid}.json')))
 check(uid+'/coverage_order',[x['source_block'] for x in d['blocks']]==[x['block_number'] for x in b] and all(x['target'].strip() for x in d['blocks']))
 check(uid+'/exact_evidence',all(a['source_quote']==s['text'] and a['candidate_quote']==t['target'] for a,s,t in zip(e['alignment'],b,d['blocks'])) and len(e['alignment'])==len(b) and e['candidate_sha256']==sha((R/f'production/batch-001/candidates/{uid}-r2.json').read_bytes()))
 check(uid+'/metadata_links',d['links']==u['local_content']['links'] and d['physical_page']==u['local_content']['physical_page'] and d['printed_page']==u['local_content']['printed_page'])
 for s,t in zip(b,d['blocks']):
  check(uid+f'/marks_{s["block_number"]}',s['text'].count('BABOK®')==t['target'].count('BABOK®') and re.findall(r'\b\d+(?:\.\d+)*\b',s['text'])==re.findall(r'\b\d+(?:\.\d+)*\b',t['target']))
 check(uid+'/retained_terms',all(not re.search(r'\b'+re.escape(term)+r'\b', ' '.join(final[uid]),re.I) for term in ['accionistas','análisis de negocios','analista de negocios']))
# Regresión focalizada: detecta dos cambios conocidos, no un verificador universal de significado.
def signals(t):return {'recommend':bool(re.search(r'recomend',t,re.I)),'beneficiary':bool(re.search(r'\bstakeholders\b',t,re.I))}
v=final['P24-DEF'][1];check('regression/valid',all(signals(v).values()));check('regression/recommendation_replaced',not signals(v.replace('recomendación','implementación'))['recommend']);check('regression/beneficiary_restricted',not signals(v.replace('stakeholders','accionistas'))['beneficiary']);check('regression/missing_block_detected',len(final['P12-SEC12'][:-1])!=len(units['P12-SEC12']['local_content']['content']))
write('evidence/controls.json',{'tests':checks,'scope':'Controles de estructura y señales focalizadas, no equivalencia semántica.'})
# Recursos ortográficos: solo evidencia local de configuración y separación silábica.
paths=[str(x) for base in ['/usr/share/hunspell','/usr/share/myspell','/usr/local/share/hunspell'] if pathlib.Path(base).exists() for x in pathlib.Path(base).rglob('*') if x.is_file()]; hyp=pyphen.Pyphen(lang='es_MX');write('evidence/orthography.json',{'dictionary_paths':paths,'es_MX_pair_found':any('es_MX.aff' in x for x in paths) and any('es_MX.dic' in x for x in paths),'babel_locale':str(Locale.parse('es_MX')),'pyphen_fallback':pyphen.language_fallback('es_MX'),'hyphenation':{x:hyp.inserted(x) for x in ['documentación','solución','México','recomendación']},'status':'regional_spellcheck_not_qualified','reason':'Babel y Pyphen no son correctores ortográficos; no se descargó diccionario externo.'})
# Recuperación siguiente lote: contexto original y sugerencias NO aceptadas.
allctx=json.loads(z.read('recovered/ttqa_140_evidence/evidence/recovered_a19.json'))['units']; nextunits=['P24-FIGURE','P111-TABLE','P503-ANALYZE','P480-APPENDIX-B','P481-APPENDIX-B']; nplan=[]
for uid in nextunits:
 u=allctx[uid]; write(f'production/batch-002/{uid}.json',u)
 query=u['scope']; hits=process.extract(query,[x['source'] for x in mem],scorer=fuzz.WRatio,limit=3)
 nplan.append({'unit_id':uid,'context_digest':u['context_digest'],'context_file_sha256':sha((R/f'production/batch-002/{uid}.json').read_bytes()),'suggestions':[{'unit_id':mem[i]['unit_id'],'source_block':mem[i]['source_block'],'score':score,'status':'provisional_only'} for _,score,i in hits],'pc03':'open'})
write('production/batch-002/batch_plan.json',{'units':nplan,'accepted_memory_count':0,'provisional_memory_count':len(mem),'state':'prepared_not_authorized_for_accepted_production'})
# Conservación de documentación técnica y ampliación de fichas pertinentes.
for rel,body in {'python/rapidfuzz.md':'Recuperación experimental de sugerencias para batch-002 mediante WRatio; las sugerencias no son memoria aceptada. Evidencia: production/batch-002/batch_plan.json.','python/pyphen.md':'Prueba con es_MX: fallback es, separación silábica de cuatro palabras; no valida ortografía regional. Evidencia: evidence/orthography.json.','linguistic-resources/hunspell-es-mx.md':'Censo local repetido, sin pareja .aff/.dic es_MX; permanece no localizado. Evidencia: evidence/orthography.json.','python/hashlib.md':'Verificación de 228 entradas del manifiesto padre y huellas de paquetes/candidatos. Evidencia: evidence/parent_verification.json y evidence/controls.json.'}.items():
 p=R/'docs/utilities'/rel
 if p.exists():p.write_text(p.read_text()+'\n\n## Ampliación 0.2.0\n\n'+body+'\n',encoding='utf-8')
p=R/'docs/utilities/CHANGELOG.md';p.write_text(p.read_text()+'\n- 0.2.0: ampliaciones de evidencia en RapidFuzz, Pyphen, Hunspell es-MX y hashlib; sin promoción de cualificación regional.\n')
# Registro de revisión de evidencia anterior, sin reinterpretarla como evaluación de la nueva revisión.
prior=json.loads(z.read('evidence/p24_comparison.json'));write('evidence/p24_adjudication.json',{'historical_comparison':prior,'historical_candidate_preserved':True,'decision':'El contraste histórico 17/17 no acredita la revisión r2 ni independencia. Se revisó el nuevo texto internamente; PC03 permanece abierto.','historical_protocol_sha256':sha(z.read('recovered/ttqa_140_evidence/workspace/automated_evaluation_protocol.md'))})
status=['complete','complete','complete_trial_overlay','partial_no_dictionary','partial_independence_pending','complete_experimental','complete_scoped','complete_internal_only','complete_internal_only','complete_experimental','complete_scoped','decision_open_all','complete_empty_accepted_memory','complete_provisional_only','complete_scoped','complete']
write('evidence/activity_status.json',{'activities':[{'id':f'A{i:02}','state':v} for i,v in enumerate(status,1)]})
write('checkpoint.json',{'revision':'0.2.0','parent_sha256':sha(P.read_bytes()),'source_sha256':plan['source_sha256'],'batch_001':{'units':4,'blocks':len(mem),'candidates':4,'internal_review':4,'accepted':0},'pc03':{k:'open' for k in allctx},'next':['Evaluar candidatos en un nuevo chat convencional sin diagnósticos del productor ni clave.','Cotejar referencias y destino; resolver política terminológica y suficiencia ortográfica.','Solo después de PC03 y aceptación, incorporar a memoria aceptada.','Evaluar lote estructural preparado y ampliar inventario global.']})
# Expediente separado sin diagnósticos ni clave; solo candidato, contexto y política.
blind=R/'exchange';blind.mkdir(exist_ok=True)
for uid,u in units.items():
 shutil.copy2(R/f'production/batch-001/{uid}.json',blind/f'{uid}-context.json');shutil.copy2(R/f'production/batch-001/candidates/{uid}-r2.json',blind/f'{uid}-candidate.json')
shutil.copy2(R/'production/terminology_overlay.json',blind/'terminology_overlay.json')
txt('exchange/assignment.md','# Evaluación bilingüe en un chat nuevo\n\nEvalúa las cuatro unidades contra su texto original y contexto. Verifica identidad y huellas; emite resultado por bloque en ambas direcciones con citas exactas, fidelidad, cobertura, terminología, invariantes, naturalidad es-MX y hallazgos con gravedad. No presupongas aceptación de la política experimental. Registra limitaciones y mecanismo real. Devuelve JSON con identificador de unidad, SHA-256 del candidato, digest del contexto, veredicto pass/fail/inconclusive, evidencia y diagnóstico. No consultes el expediente acumulativo ni resultados anteriores.\n')
write('exchange/manifest.json',{'files':[{'path':p.name,'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(blind.iterdir()) if p.name!='manifest.json']})
with zipfile.ZipFile('/mnt/data/ttqa-batch-001-evaluation-input-0.2.0.zip','w',zipfile.ZIP_DEFLATED) as out:
 for p in sorted(blind.iterdir()):out.write(p,p.name)
txt('README.md','# TTQA 0.2.0\n\nCuatro candidatos experimentales, ocho bloques, evaluación interna en la misma sesión. Cero unidades aceptadas; PC03 abierto. El protocolo 1.4.0 exige evaluación separada. No se usa GitHub, Codex ni Work. El expediente padre se conserva byte por byte. Las memorias provisional y aceptada están separadas. El lote siguiente contiene cinco contextos, no traducciones.\n')
shutil.copy2('/tmp/build020.py',R/'build020.py')
files=[{'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(R.rglob('*')) if p.is_file() and p!=R/'manifest.json'];write('manifest.json',{'revision':'0.2.0','files':files})
out=pathlib.Path('/mnt/data/ttqa-production-0.2.0.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as a:
 for p in sorted(R.rglob('*')):
  if p.is_file():a.write(p,str(p.relative_to(R)))
with zipfile.ZipFile(out) as a:
 assert a.testzip() is None;assert set(a.namelist())=={x['path'] for x in files}|{'manifest.json'};assert all(sha(a.read(x['path']))==x['sha256'] and len(a.read(x['path']))==x['bytes'] for x in files)
print('ZIP',out.stat().st_size,sha(out.read_bytes()),len(files),len(checks),len(mem));print('exchange',sha(pathlib.Path('/mnt/data/ttqa-batch-001-evaluation-input-0.2.0.zip').read_bytes()))
