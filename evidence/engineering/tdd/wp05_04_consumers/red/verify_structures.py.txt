"""Contrasta estructuras candidatas con el PDF original y prueba regresiones."""
from pathlib import Path
import copy
import itertools
import json
import re
import sys
import fitz

# Conserva la ejecución directa del verificador histórico.
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.normalization.unicode import collapse_whitespace

ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT.parent/'files/BABOK_Guide_v3.pdf'
CANDIDATES=ROOT/'production/batch-002/candidates'
SOURCE=ROOT/'production/batch-002'
doc=fitz.open(PDF)


def load(path):
    """Lee JSON."""
    return json.loads(path.read_text())


def normalize(text):
    """Normaliza espacios para cotejo de extracción, no para semántica."""
    return collapse_whitespace(text)


def verify(name, candidate):
    """Verifica la identidad estructural y los invariantes del candidato."""
    packet=load(SOURCE/f'{name}.json');local=packet['local_content'];c=candidate['content'];page=doc[local['physical_page']-1];checks={}
    checks['identity']=candidate['context_digest']==packet['context_digest'] and candidate['source_sha256']==packet['source_sha256']
    if name=='P24-FIGURE':
        labels={l['label'] for l in c['labels']}
        edges={frozenset(x) for x in c['relations']}
        checks['six_labels']=len(c['labels'])==len(labels)==6 and all(l['target']==l['label'] for l in c['labels'])
        checks['fifteen_relations']=len(c['relations'])==len(edges)==15 and edges=={frozenset(x) for x in itertools.combinations(labels,2)}
        checks['geometry_preserved']=c['nodes']==local['nodes'] and c['connectors']==local['connectors']
        checks['caption_number']='2.1.1' in c['caption']['target']
        checks['labels_in_source']=all(l in page.get_text('text') for l in labels)
    elif name in ('P111-TABLE','P480-APPENDIX-B','P481-APPENDIX-B'):
        checks['cell_identity']=[(x['row'],x['column'],x['bounds'],x['text']) for x in c['cells']]==[(x['row'],x['column'],x['bounds'],x['text']) for x in local['cells']]
        checks['empty_state']=all(bool(x['text'].strip())==bool(x['target'].strip()) for x in c['cells'])
        if name=='P111-TABLE':
            checks['source_cells_match']=all(normalize(page.get_textbox(fitz.Rect(x['bounds'])))==normalize(x['text']) for x in c['cells'])
            checks['formal_core_labels']=all(x['target'].split(':',1)[0]==x['text'].split(':',1)[0] for x in c['cells'] if x['column']==0 and x['row']>0)
            checks['table_caption']='6.0.1' in c['caption']['target']
            checks['brands_preserved']=all(x in c['body']['target'] for x in ['Model™','BACCM™'])
        else:
            source_links={l['xref']:l for l in page.get_links()}
            anns=[a for x in c['cells'] for a in x['verified_annotations']]
            checks['annotation_coverage']=len(anns)==len(source_links) and {a['annotation_xref'] for a in anns}==set(source_links)
            checks['annotation_anchor_target']=all(a['annotation_xref'] in source_links and source_links[a['annotation_xref']]['page']+1==a['target_page'] and source_links[a['annotation_xref']].get('nameddest')==a['anchor'] for a in anns)
            checks['cell_annotations_preserved']=all(a['verified_annotations']==b['verified_annotations'] for a,b in zip(c['cells'],local['cells'])) and len(c['cells'])==len(local['cells'])
            checks['formal_designations']=all(x['target']==('10. Técnicas' if x['text']=='10. Techniques' else x['text']) for x in c['cells'])
    else:
        links=page.get_links()
        checks['seven_annotations']=len(c['links'])==7 and all(any(l['page']+1==a['target_physical_page'] and all(abs(x-y)<0.02 for x,y in zip(l['from'],a['bounds'])) for l in links) for a in c['links'])
        checks['six_destinations']=len({a['target_physical_page'] for a in c['links']})==6
        checks['reference_numbers']=re.findall(r'\d+',c['integrated_target'])==['100','103','164','170','134','157']
        checks['formal_fragments_preserved']=all(x['target']==x['text'] for x in c['content'])
    return checks


revisions={'P24-FIGURE':'r1','P111-TABLE':'r2','P503-ANALYZE':'r2','P480-APPENDIX-B':'r1','P481-APPENDIX-B':'r1'}
results=[]
for name,rev in revisions.items():
    candidate=load(CANDIDATES/f'{name}-{rev}.json');checks=verify(name,candidate)
    results.append({'unit_id':name,'revision':rev,'checks':checks,'passed':all(checks.values())})
assert all(x['passed'] for x in results),results
regressions=[]
for name,rev in revisions.items():
    candidate=load(CANDIDATES/f'{name}-{rev}.json')
    if name=='P24-FIGURE':candidate['content']['relations'].pop()
    elif name=='P111-TABLE':candidate['content']['cells'].pop()
    elif name=='P503-ANALYZE':candidate['content']['links'][0]['target_physical_page']=1
    else:candidate['content']['cells'][1]['target']=''
    failed=[k for k,v in verify(name,candidate).items() if not v];regressions.append({'unit':name,'detected':bool(failed),'failed_checks':failed})
assert all(x['detected'] for x in regressions)
report={'source_checks':results,'passed_checks':sum(sum(x['checks'].values()) for x in results),'regressions':regressions,'semantic_acceptance':False}
(ROOT/'evidence/structural_source_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report['passed_checks'],'source checks;',len(regressions),'negative controls')
