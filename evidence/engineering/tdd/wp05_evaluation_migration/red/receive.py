"""Valida la recepción del lote 001 sin promover automáticamente sus segmentos."""
import argparse
import hashlib
import json
from pathlib import Path
import jsonschema

DIMENSIONS = ('source_to_candidate','candidate_to_source','terminology','naturalness','invariants')


def sha(data):
    """Calcula la huella de los bytes recibidos."""
    return hashlib.sha256(data).hexdigest()


def aggregate(values):
    """Agrega veredictos con prioridad a defectos e incertidumbre."""
    return 'fail' if 'fail' in values else 'inconclusive' if 'inconclusive' in values else 'pass'


def require(condition, reason):
    """Rechaza incumplimientos contractuales."""
    if not condition:
        raise ValueError(reason)


def verify_exchange(folder):
    """Verifica cobertura exacta y huellas de la entrada."""
    manifest = json.loads((folder/'manifest.json').read_text())
    expected = {item['path'] for item in manifest['files']}
    require(expected == {p.name for p in folder.iterdir() if p.is_file()}-{'manifest.json'}, 'cobertura de entrada')
    for item in manifest['files']:
        content=(folder/item['path']).read_bytes()
        require(sha(content)==item['sha256'] and len(content)==item['bytes'], 'huella de entrada '+item['path'])
    identity=json.loads((folder/'input_identity.json').read_text())
    require(sha((folder/'evaluation_input.json').read_bytes())==identity['input_sha256'],'identidad de entrada')
    return json.loads((folder/'evaluation_input.json').read_text())


def validate(folder, result, allow_synthetic=False):
    """Valida estructura, identidades, evidencia y consistencia del resultado."""
    data=verify_exchange(folder)
    jsonschema.validate(result,json.loads((folder/'result_schema.json').read_text()))
    require(result['execution_type']=='separate_ai_evaluation' or (allow_synthetic and result['execution_type']=='synthetic_control'), 'ejecución no separada o sintética')
    expected={u['unit_id']:u for u in data['units']}
    require(len({u['unit_id'] for u in result['units']})==len(result['units']) and set(expected)=={u['unit_id'] for u in result['units']},'cobertura de unidades')
    count=0
    for unit in result['units']:
        original=expected[unit['unit_id']]
        for field in ('revision','candidate_sha256','context_digest','source_sha256'):
            require(unit[field]==original[field], 'identidad de '+unit['unit_id']+' '+field)
        by_id={b['block_id']:b for b in original['blocks']}
        require(len({b['block_id'] for b in unit['blocks']})==len(unit['blocks']) and set(by_id)=={b['block_id'] for b in unit['blocks']},'cobertura de bloques '+unit['unit_id'])
        for b in unit['blocks']:
            source=by_id[b['block_id']]
            require(b['verdict']==aggregate([b[d] for d in DIMENSIONS]),'veredicto de bloque inconsistente')
            for citation in b['alignment_evidence']+b['findings']:
                for field, side in [('source_quote','source'),('candidate_quote','candidate')]:
                    quote=citation[field]
                    require(quote is None or (quote.strip() and quote in source[side]), 'cita no localizada '+field)
            if b['verdict']=='pass':
                require(any(c['source_quote'] and c['candidate_quote'] for c in b['alignment_evidence']),'alineación faltante')
                require(not any(f['severity'] in ['major','critical','uncertain'] for f in b['findings']),'defecto incompatible con pass')
            else:
                require(bool(b['findings']),'hallazgo faltante')
                require(all(any(f['direction']==d for f in b['findings']) for d in DIMENSIONS if b[d]!='pass'),'dirección sin hallazgo')
            count+=1
        require(unit['verdict']==aggregate([b['verdict'] for b in unit['blocks']]),'veredicto de unidad inconsistente')
    return {'status':'contract_valid','execution_type':result['execution_type'],'units':len(result['units']),'blocks':count,'independence':'declared_not_cryptographically_verified','pc03':'requires_semantic_adjudication','memory_promotion':False}


def main():
    """Registra un recibo inmutable después de la validación."""
    parser=argparse.ArgumentParser()
    parser.add_argument('exchange',type=Path)
    parser.add_argument('result',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    raw=args.result.read_bytes();receipt=validate(args.exchange,json.loads(raw));receipt['result_sha256']=sha(raw)
    args.output.mkdir(parents=True,exist_ok=True)
    require(not (args.output/'evaluation_result.json').exists() and not (args.output/'receipt.json').exists(),'no sobrescribir evidencia')
    with (args.output/'evaluation_result.json').open('xb') as out:out.write(raw)
    with (args.output/'receipt.json').open('x') as out:json.dump(receipt,out,indent=2,ensure_ascii=False)
    print(json.dumps(receipt,ensure_ascii=False))


if __name__=='__main__':
    main()
