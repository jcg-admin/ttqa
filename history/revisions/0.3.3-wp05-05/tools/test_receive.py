"""Controles sintéticos del receptor; no constituyen evaluación semántica."""
from pathlib import Path
import copy
import json
import jsonschema
from receive import validate, sha, DIMENSIONS

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'exchange_030'
data=json.loads((FOLDER/'evaluation_input.json').read_text())
base={'schema_version':'0.3.0','input_sha256':sha((FOLDER/'evaluation_input.json').read_bytes()),'execution_type':'synthetic_control','mechanism':'fixture sintético; NO evaluación IA','limitations':['Solo control contractual'],'units':[]}
for u in data['units']:
    result={k:u[k] for k in ['unit_id','revision','candidate_sha256','context_digest','source_sha256']}
    result.update({'verdict':'pass','blocks':[]})
    for b in u['blocks']:
        result['blocks'].append({'block_id':b['block_id'],**{d:'pass' for d in DIMENSIONS},'verdict':'pass','alignment_evidence':[{'source_quote':b['source'],'candidate_quote':b['candidate'],'explanation':'control sintético de citas; no afirma equivalencia'}],'findings':[]})
    base['units'].append(result)

cases=[]
def test(name, transform, expected, allow=True):
    """Comprueba la aceptación o el rechazo esperados del control."""
    item=copy.deepcopy(base);transform(item)
    try:validate(FOLDER,item,allow_synthetic=allow);observed='accept';detail='contrato válido'
    except (ValueError,jsonschema.ValidationError) as error:observed='reject';detail=str(error).splitlines()[0]
    cases.append({'name':name,'expected':expected,'observed':observed,'status':'pass' if expected==observed else 'fail','detail':detail})

test('fixture válido',lambda x:None,'accept')
test('sintético no admisible en recepción real',lambda x:None,'reject',False)
test('unidad omitida',lambda x:x['units'].pop(),'reject')
test('unidad duplicada',lambda x:x['units'].__setitem__(1,copy.deepcopy(x['units'][0])),'reject')
test('revisión incorrecta',lambda x:x['units'][0].__setitem__('revision','other'),'reject')
test('huella de candidato incorrecta',lambda x:x['units'][0].__setitem__('candidate_sha256','0'*64),'reject')
test('huella de entrada incorrecta',lambda x:x.__setitem__('input_sha256','0'*64),'reject')
test('bloque omitido',lambda x:x['units'][0]['blocks'].pop(),'reject')
test('bloque duplicado',lambda x:x['units'][0]['blocks'].append(copy.deepcopy(x['units'][0]['blocks'][0])),'reject')
test('dirección faltante',lambda x:x['units'][0]['blocks'][0].pop('candidate_to_source'),'reject')
test('cita inexistente',lambda x:x['units'][0]['blocks'][0]['alignment_evidence'][0].__setitem__('source_quote','fabricated quote 123XYZ'),'reject')
test('alineación omitida',lambda x:x['units'][0]['blocks'][0].__setitem__('alignment_evidence',[]),'reject')
test('veredicto inconsistente',lambda x:x['units'][0]['blocks'][0].__setitem__('source_to_candidate','fail'),'reject')
test('misma sesión',lambda x:x.__setitem__('execution_type','same_session_review'),'reject')
(ROOT/'evidence/receiver_tests.json').write_text(json.dumps({'synthetic_only':True,'cases':cases,'passed':sum(c['status']=='pass' for c in cases),'total':len(cases)},ensure_ascii=False,indent=2))
assert all(c['status']=='pass' for c in cases)
print('receiver tests',len(cases),'pass')
