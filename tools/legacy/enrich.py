"""Clasifica autoridades terminológicas e inventario y prepara recepción verificable."""
from pathlib import Path
import collections
import hashlib
import json
import re
import copy
import zipfile
import fitz
import jsonschema

ROOT = Path(__file__).parent
PDF = ROOT.parent/'files/BABOK_Guide_v3.pdf'
BASE = ROOT.parent/'ttqa-production-020'

def sha(data):
    """Obtiene SHA-256 de una secuencia de bytes."""
    return hashlib.sha256(data).hexdigest()


def load(path):
    """Lee un documento JSON."""
    return json.loads(Path(path).read_text())


def save(path, data):
    """Persiste evidencia JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str))

# El catálogo conserva autoridades observadas y no presupone desambiguación contextual.
doc = fitz.open(PDF)
bookmarks = load(ROOT/'inventory/bookmarks.json')
formal = []
for b in bookmarks:
    t=b['title']; match=re.match(r'^(\d+)\.(\d+)\s+(.+)$',t)
    kind=None
    if b['level']==1 and b['page'] in [31,63,85,109,143,173]: kind='knowledge_area'; term=t
    elif match and b['level']==2 and 3<=int(match.group(1))<=8: kind='task'; term=match.group(3)
    elif match and b['level']==2 and int(match.group(1))==10: kind='technique'; term=match.group(3)
    elif match and b['level']==2 and int(match.group(1))==11: kind='perspective'; term=match.group(3)
    if kind:
        formal.append({'id':b['id'],'source_title':t,'designation':term,'category':kind,'physical_page':b['page'],'treatment':'retain_formal_designation_in_English'})
assert len({x['id'] for x in formal})==len(formal)
blocks=load(ROOT/'inventory/blocks.json')
# Recupera candidatos del glosario a partir de encabezados de entrada; no se declaran definitivos.
glossary=[]
for b in blocks:
    if not 451<=b['page']<=466: continue
    text=b['text']; first=text.splitlines()[0].strip()
    if ':' not in first:continue
    key,definition=first.split(':',1)
    if not (1<=len(key.split())<=14 and key and not key.isdigit() and len(key)<=110):continue
    glossary.append({'source_block':b['id'],'designation':key.strip(),'source_page':b['page'],'source_text_sha256':b['sha256'],'state':'glossary_candidate_review_required'})
# Distingue explícitamente los rótulos técnicos de los usos generales.
core=[{'concept':en,'plural_label':pl,'ordinary_es_mx':es,'formal_treatment':'retain English label when designating BACCM concept','source_pages':[22,23,24,111]} for en,pl,es in [('Change','Changes','cambio'),('Need','Needs','necesidad'),('Solution','Solutions','solución'),('Stakeholder','Stakeholders','stakeholder'),('Value','Value','valor'),('Context','Contexts','contexto')]]
policy=load(ROOT/'production/terminology_policy_030.json')
policy.update({'authority_counts':dict(collections.Counter(x['category'] for x in formal)), 'core_concepts':core,'precedence':['Marca, sigla e identificador: preservar exactamente.','Nombre formal registrado de área, tarea, técnica o perspectiva: conservar en inglés, incluso en índices y referencias.','Rótulos de conceptos BACCM: conservar inglés.','Uso común de una palabra polisémica: traducir al español de México si no cambia su significado.','Las denominaciones de secciones genéricas (Propósito, Descripción, Entradas, etc.) se traducen de forma consistente.','Casos ambiguos: registrar decisión contextual antes de aceptar la unidad.'],'state':'operational_for_trial_not_final_approval','historical_pt05':'unchanged'})
save(ROOT/'production/terminology_policy_030.json',policy)
save(ROOT/'production/formal_terminology.json',formal)
save(ROOT/'production/glossary_candidates.json',glossary)
# Revisión dirigida: el índice refleja nombres de tareas oficiales, no fragmentos traducidos desalineados.
folder=ROOT/'production/batch-002/candidates'
p=folder/'P503-ANALYZE-r1.json';r1=load(p);r2=copy.deepcopy(r1);r2['revision']='r2'
for item in r2['content']['content']: item['target']=item['text']
r2['content']['integrated_target']='Analyze\nCurrent State 100, 103\nPerformance Measures 164, 170\nPotential Value and Recommend Solution 134, 157'
r2['reason']='Conservar el prefijo y los fragmentos de los tres nombres oficiales de tareas para que coincidan con los encabezados y destinos. Reordenación global del índice pendiente.'
save(folder/'P503-ANALYZE-r2.json',r2)
p=folder/'P111-TABLE-r1.json';r1=load(p);r2=copy.deepcopy(r1);r2['revision']='r2';r2['content']['cells'][10]['target']=r2['content']['cells'][10]['target'].replace('el mérito,','la valía,');r2['reason']='Valía expresa worth sin introducir el sentido de mérito moral.';save(folder/'P111-TABLE-r2.json',r2)
# Mantiene cada bloque, incluso los elementos auxiliares y las ubicaciones dudosas.
role_counts=collections.Counter()
page_map={p['page']:p for p in load(ROOT/'inventory/pages.json')}
for b in blocks:
    text=b['text'].strip(); x0,y0,x1,y1=b['bbox']; pg=doc[b['page']-1]
    if 'Not for Distribution or Resale' in text or 'Complimentary IIBA' in text:
        role='rights_notice_candidate'
    elif not pg.rotation and y0>pg.rect.height-40 and re.fullmatch(r'[0-9ivxlcdm]+',text,re.I):
        role='printed_folio_candidate'
    elif not pg.rotation and y1<42:
        role='running_header_candidate'
    elif 451<=b['page']<=466 and any(x['source_block']==b['id'] for x in glossary):
        role='glossary_entry_candidate'
    elif re.match(r'^(?:Figure|Table)\s+\d',text):
        role='caption_candidate'
    elif re.match(r'^\d+(?:\.\d+)+\s*\n',text):
        role='numbered_heading_candidate'
    else: role='content_or_structure_unclassified'
    b['role_hint']=role;role_counts[role]+=1
save(ROOT/'inventory/unit_candidates.json',blocks)
# Jerarquía y navegación observada; no equivale a un grafo semántico completo.
stack=[];edges=[]
for b in bookmarks:
    while stack and stack[-1]['level']>=b['level']:stack.pop()
    if stack:edges.append({'type':'bookmark_parent','source':stack[-1]['id'],'target':b['id']})
    stack.append(b)
for link in load(ROOT/'inventory/links.json'):
    dest=link.get('page')
    if isinstance(dest,int) and 0<=dest<len(doc):edges.append({'type':'source_internal_link','source_page':link['source_page'],'target_page':dest+1,'annotation_xref':link.get('xref'),'named_destination':link.get('nameddest'),'bounds':link.get('from')})
for a,b in [(11,12),(12,13),(13,14),(14,15),(15,16),(19,20),(479,480),(480,481),(481,482)]:edges.append({'type':'known_continuity','source_page':a,'target_page':b,'state':'chapter_draft_or_historical_pilot'})
save(ROOT/'inventory/dependencies.json',edges)
plan=load(ROOT/'production/book_plan.json')
assert [p for g in plan for p in range(g['start'],g['end']+1)]==list(range(1,515))
assert sum(x['block_count'] for x in plan)==len(blocks)
summary=load(ROOT/'evidence/summary.json');summary.update({'role_hints':dict(role_counts),'formal_terminology':dict(collections.Counter(x['category'] for x in formal)),'glossary_candidates':len(glossary),'dependency_edges':dict(collections.Counter(x['type'] for x in edges)), 'chapter_draft_pages':10,'chapter_source_pages':list(range(11,21))});save(ROOT/'evidence/summary.json',summary)
# Contrato de evaluación para los cuatro candidatos ya existentes.
exchange=ROOT/'exchange_030';exchange.mkdir(exist_ok=True)
records=[]
for candidate in sorted((ROOT/'exchange').glob('*-candidate.json')):
    uid=candidate.name.removesuffix('-candidate.json'); context=ROOT/'exchange'/f'{uid}-context.json'
    c=load(candidate);ctx=load(context); assert c['context_digest']==ctx['context_digest']
    original={x['block_number']:x for x in ctx['local_content']['content']}
    aligned=[]
    for b in c['blocks']:
        src=original[b['source_block']];assert src['text_sha256']==b['source_text_sha256'];assert sha(src['text'].encode())==src['text_sha256']
        aligned.append({'block_id':b['source_block'],'source':src['text'],'candidate':b['target'],'source_sha256':src['text_sha256']})
    records.append({'unit_id':uid,'revision':c['revision'],'candidate_sha256':sha(candidate.read_bytes()),'context_digest':ctx['context_digest'],'source_sha256':ctx['source_sha256'],'blocks':aligned})
    (exchange/candidate.name).write_bytes(candidate.read_bytes());(exchange/context.name).write_bytes(context.read_bytes())
exchange_input={'schema_version':'0.3.0','scope':'batch-001','units':records,'terminology_policy':policy}
save(exchange/'evaluation_input.json',exchange_input)
input_hash=sha((exchange/'evaluation_input.json').read_bytes())
# Las citas de alineación deben aparecer en ambos bloques; hallazgos sin contraparte admiten null.
verdict={'enum':['pass','fail','inconclusive']}
quote={'type':['string','null'],'minLength':1}
paired={'type':'object','additionalProperties':False,'required':['source_quote','candidate_quote','explanation'],'properties':{'source_quote':quote,'candidate_quote':quote,'explanation':{'type':'string','minLength':1}}}
block_schema={'type':'object','additionalProperties':False,'required':['block_id','source_to_candidate','candidate_to_source','terminology','naturalness','invariants','verdict','alignment_evidence','findings'],'properties':{'block_id':{'type':'integer'},'source_to_candidate':verdict,'candidate_to_source':verdict,'terminology':verdict,'naturalness':verdict,'invariants':verdict,'verdict':verdict,'alignment_evidence':{'type':'array','items':paired},'findings':{'type':'array','items':{'type':'object','additionalProperties':False,'required':['direction','severity','source_quote','candidate_quote','explanation'],'properties':{'direction':{'enum':['source_to_candidate','candidate_to_source','terminology','naturalness','invariants']},'severity':{'enum':['minor','major','critical','uncertain']},'source_quote':quote,'candidate_quote':quote,'explanation':{'type':'string','minLength':1}}}}}}
unit_schema={'type':'object','additionalProperties':False,'required':['unit_id','revision','candidate_sha256','context_digest','source_sha256','blocks','verdict'],'properties':{'unit_id':{'type':'string'},'revision':{'type':'string'},'candidate_sha256':{'type':'string','pattern':'^[a-f0-9]{64}$'},'context_digest':{'type':'string','pattern':'^[a-f0-9]{64}$'},'source_sha256':{'type':'string','pattern':'^[a-f0-9]{64}$'},'blocks':{'type':'array','minItems':1,'items':block_schema},'verdict':verdict}}
schema={'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','additionalProperties':False,'required':['schema_version','input_sha256','execution_type','mechanism','limitations','units'],'properties':{'schema_version':{'const':'0.3.0'},'input_sha256':{'const':input_hash},'execution_type':{'enum':['separate_ai_evaluation','synthetic_control','same_session_review']},'mechanism':{'type':'string','minLength':1},'limitations':{'type':'array','items':{'type':'string'}},'units':{'type':'array','minItems':4,'maxItems':4,'items':unit_schema}}}
jsonschema.Draft202012Validator.check_schema(schema);save(exchange/'result_schema.json',schema)
save(exchange/'input_identity.json',{'input_sha256':input_hash,'schema_version':'0.3.0','unit_ids':[x['unit_id'] for x in records],'source_sha256':records[0]['source_sha256']})
(exchange/'assignment.md').write_text('''# TTQA 0.3.0 — Evaluación separada batch-001\n\nEjecutar en un chat convencional nuevo, preferentemente temporal, sin acceso a diagnósticos del productor, claves anteriores o expediente acumulativo. No usar GitHub, Codex ni Work. Leer todos los archivos y verificar SHA-256 de evaluation_input.json y el manifiesto. Si no coincide, detenerse.\n\nEvaluar cada uno de los ocho bloques completos: original → candidato (omisiones, cambios de relaciones, modalidad, negación, alcance, actores); candidato → original (adiciones, inferencias sin respaldo); terminología por concepto, naturalidad es-MX e invariantes. Usar citas textuales EXACTAS dentro del bloque, null si no hay contraparte localizable. En cada bloque pass proporcionar al menos una pareja de citas no nulas y explicación; si hay dudas materiales usar inconclusive; no fabricar citas ni afirmar independencia no observada. El veredicto de bloque es fail si una dimensión fail, inconclusive si ninguna fail y alguna inconclusive; en otro caso pass. Un bloque no pass requiere hallazgo. El veredicto de unidad agrega del mismo modo los bloques. No confundir similitud de palabras con equivalencia semántica. Aplicar política contextual suministrada e informar decisiones dudosas.\n\nEmitir evaluation_result.json según result_schema.json. Copiar identidades exactas, cubrir cada unidad y bloque una vez. Declarar separate_ai_evaluation solo si la ejecución realmente está separada; si no, usar same_session_review. Registrar mecanismo y limitaciones, no certificar independencia absoluta. No emitir PC03 ni modificar candidatos. Verificar JSON Schema, cobertura, citas y huellas antes de entregar el archivo descargable.\n''')
exchange_manifest={'files':[{'path':p.name,'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(exchange.iterdir()) if p.is_file() and p.name!='manifest.json']}
save(exchange/'manifest.json',exchange_manifest)
with zipfile.ZipFile(ROOT.parent/'ttqa-batch-001-evaluation-input-0.3.0.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(exchange.iterdir()):z.write(p,p.name)
print(json.dumps(summary,ensure_ascii=False))
