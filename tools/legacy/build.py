"""Construye inventario y candidatos estructurales; no autoriza PC03."""
import collections
import copy
import hashlib
import json
import pathlib
import re
import shutil
import zipfile
import fitz

ROOT = pathlib.Path(__file__).parent
BASE = ROOT.parent / 'ttqa-production-020'
PDF = ROOT.parent / 'files/BABOK_Guide_v3.pdf'

def save(path, data):
    """Persiste JSON sin alterar los datos fuente."""
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def digest(data):
    """Calcula la identidad de los bytes."""
    return hashlib.sha256(data).hexdigest()

parent = ROOT.parent / 'ttqa-production-0.2.0.zip'
with zipfile.ZipFile(parent) as z:
    manifest = json.loads(z.read('manifest.json'))
    assert z.testzip() is None
    assert set(z.namelist()) == {r['path'] for r in manifest['files']} | {'manifest.json'}
    assert all(digest(z.read(r['path'])) == r['sha256'] for r in manifest['files'])
save('evidence/parent.json', {'sha256': digest(parent.read_bytes()), 'verified': len(manifest['files'])})
shutil.copytree(BASE / 'docs', ROOT / 'docs', dirs_exist_ok=True)
shutil.copytree(BASE / 'production', ROOT / 'production', dirs_exist_ok=True)
shutil.copytree(BASE / 'exchange', ROOT / 'exchange', dirs_exist_ok=True)
# El inventario físico es una población inicial, no una segmentación semántica aprobada.
doc = fitz.open(PDF)
toc = doc.get_toc(simple=False)
sections = []
for n, (level, title, page, dest) in enumerate(toc):
    sections.append({'id': f'S{n+1:04}', 'level': level, 'title': title, 'page': page, 'destination': dest})
units = []
links = []
pages = []
for page in doc:
    pn = page.number + 1
    blocks = page.get_text('blocks')
    count = 0
    for b in blocks:
        if b[6] != 0 or not b[4].strip():
            continue
        count += 1
        units.append({'id': f'P{pn:03}-B{b[5]:03}', 'page': pn, 'bbox': list(b[:4]), 'text': b[4], 'sha256': digest(b[4].encode()), 'state': 'physical_block_pending_semantic_review'})
    for link in page.get_links():
        links.append({'source_page': pn, **link})
    pages.append({'page': pn, 'text_blocks': count, 'images': len(page.get_images()), 'drawing_paths': len(page.get_drawings()), 'rotation': page.rotation})
assert len({u['id'] for u in units}) == len(units)
save('inventory/blocks.json', units)
save('inventory/pages.json', pages)
save('inventory/bookmarks.json', sections)
save('inventory/links.json', links)
# Agrupación inicial por inicio de capítulo; los límites físicos compartidos requieren revisión.
starts = [s for s in sections if s['level'] == 1 and s['page'] > 0]
plan = []
for i, s in enumerate(starts):
    end = starts[i+1]['page'] - 1 if i+1 < len(starts) else len(doc)
    plan.append({'section': s['id'], 'title': s['title'], 'start': s['page'], 'end': end, 'block_count': sum(s['page'] <= u['page'] <= end for u in units), 'state': 'pending_semantic_segmentation'})
if starts[0]['page'] > 1:
    plan.insert(0, {'title':'Preliminares', 'start':1,'end':starts[0]['page']-1,'block_count':sum(u['page']<starts[0]['page'] for u in units),'state':'pending_semantic_segmentation'})
save('production/book_plan.json', plan)
# Conserva nombres técnicos formales; traduce palabras de uso general según función contextual.
policy = {'revision':'0.3.0', 'state':'operational_proposed_not_global_approved', 'formal_names':'retain English', 'ordinary_usage':'translate es-MX', 'core_concept_labels':['Change','Need','Solution','Stakeholder','Value','Context'], 'plural_labels':['Changes','Needs','Solutions','Stakeholders','Contexts','Value'], 'rule':'Los rótulos y nombres formales se conservan; en prosa se distingue el concepto formal del uso común. No se modifica PT05 histórico.', 'examples':{'change strategy':'estrategia de cambio','Business Analysis':'Business Analysis','stakeholder':'stakeholder','Strategy Analysis':'Strategy Analysis'}}
save('production/terminology_policy_030.json', policy)
# Candidatos estructurales: cada objeto conserva su identidad, geometría y referencias.
source_dir = BASE / 'production/batch-002'
output_dir = 'production/batch-002/candidates'
results = []
for name in ['P24-FIGURE','P111-TABLE','P503-ANALYZE','P480-APPENDIX-B','P481-APPENDIX-B']:
    packet = json.loads((source_dir / (name+'.json')).read_text())
    local = packet['local_content']
    candidate = copy.deepcopy(local)
    if name == 'P24-FIGURE':
        candidate['caption']['target'] = 'Figura 2.1.1: el BACCM'
        for label in candidate['labels']:
            label['target'] = label['label']
        assert len(candidate['labels']) == 6 and candidate['relations'] == local['relations']
    elif name == 'P111-TABLE':
        candidate['title']['target'] = 'El Core Concept Model en Strategy Analysis'
        candidate['body']['target'] = 'El Business Analysis Core Concept Model™ (BACCM™) describe las relaciones entre los seis conceptos centrales. La siguiente tabla describe el uso y la aplicación de cada concepto central en el contexto de Strategy Analysis.'
        candidate['caption']['target'] = 'Tabla 6.0.1: el Core Concept Model en Strategy Analysis'
        targets = ['Concepto central','Durante Strategy Analysis, los Business Analysts…','Change: el acto de transformación en respuesta a una necesidad.','definen el estado futuro y desarrollan una estrategia de cambio para alcanzarlo.','Need: un problema u oportunidad que debe atenderse.','identifican las necesidades en el estado actual y las priorizan para determinar el estado futuro deseado.','Solution: una forma específica de satisfacer una o más necesidades en un contexto.','definen el alcance de una solución como parte del desarrollo de una estrategia de cambio.','Stakeholder: un grupo o una persona con una relación con el cambio, la necesidad o la solución.','colaboran con los stakeholders para comprender la necesidad del negocio y desarrollar una estrategia de cambio y un estado futuro que satisfagan esas necesidades.','Value: el mérito, la importancia o la utilidad de algo para un stakeholder dentro de un contexto.','examinan el valor potencial de la solución para determinar si se justifica un cambio.','Context: las circunstancias que influyen en el cambio, reciben su influencia y permiten comprenderlo.','consideran el contexto de la empresa al desarrollar una estrategia de cambio.']
        assert len(candidate['cells']) == len(targets)
        for cell, target in zip(candidate['cells'], targets):
            cell['target'] = target
    elif name == 'P503-ANALYZE':
        targets = ['Analizar','Estado actual 100, 103\nMedidas de desempeño 164, 170\nValor potencial y recomendar','solución 134, 157']
        for block, target in zip(candidate['content'], targets):
            block['target'] = target
        candidate['integrated_target'] = 'Analizar\nEstado actual 100, 103\nMedidas de desempeño 164, 170\nValor potencial y recomendar una solución 134, 157'
        assert len(candidate['links']) == 7
    else:
        # Los nombres oficiales de áreas, tareas y técnicas se conservan en inglés.
        # Solo el encabezado genérico se traduce; las celdas vacías permanecen vacías.
        for cell in candidate['cells']:
            cell['target'] = '10. Técnicas' if cell['text'] == '10. Techniques' else cell['text']
        assert all(a['verified_annotations']==b['verified_annotations'] for a,b in zip(local['cells'],candidate['cells']))
        assert all(bool(a['text'])==bool(b['target']) for a,b in zip(local['cells'],candidate['cells']))
    save(f'{output_dir}/{name}-r1.json', {'unit_id':name,'context_digest':packet['context_digest'],'source_sha256':packet['source_sha256'],'revision':'r1','state':'provisional','content':candidate})
    results.append({'id':name,'cells':len(candidate.get('cells',[])),'labels':len(candidate.get('labels',[])),'relations':len(candidate.get('relations',[])),'annotations':sum(len(c.get('verified_annotations',[])) for c in candidate.get('cells',[])),'state':'structural_checks_limited_pass','semantic_review':'same_session_not_independent','pc03':'open'})
save('evidence/structural_controls.json', results)
summary = {'pages':len(pages),'blocks':len(units),'no_text_pages':[p['page'] for p in pages if not p['text_blocks']],'bookmarks':len(sections),'links':len(links),'images_occurrences':sum(p['images'] for p in pages),'drawing_paths':sum(p['drawing_paths'] for p in pages),'production_groups':len(plan),'structural_candidates':len(results),'cells':sum(r['cells'] for r in results),'annotations':sum(r['annotations'] for r in results),'source_sha256':digest(PDF.read_bytes())}
save('evidence/summary.json',summary)
save('evidence/orthography.json',{'state':'blocked_download','resource':'dictionary-es-mx','url':'https://www.skypack.dev/view/dictionary-es-mx','attempt':'curl https://registry.npmjs.org/dictionary-es-mx/latest','error':'Could not resolve host: registry.npmjs.org','local':'en_US only in /usr/share/hunspell','qualification':'not performed'})
save('checkpoint.json',{'revision':'0.3.0','parent_sha256':digest(parent.read_bytes()),'pc03':{r:'open' for r in ['P24-DEF','P12-SEC12','P452-BA','P452-ANALYST']+[r['id'] for r in results]},'accepted_memory_count':0,'next':['evaluación separada real batch-001 y recepción','cotejo semántico independiente batch-002','segmentación semántica y revisión visual de bloques','reconstrucción de capítulo completo']})
print(json.dumps(summary,ensure_ascii=False))
