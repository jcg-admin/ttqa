"""Validación de resultados sin adjudicación semántica."""

from collections import Counter

from jsonschema import Draft202012Validator

from src.context.recovery import verify_context
from src.evaluation.exchange import confined_file, exchange_identity
from src.persistence.integrity import digest
from src.persistence.json_io import decode_json, write_json

DIMENSIONS = ('source_to_candidate', 'candidate_to_source', 'terminology',
              'naturalness', 'invariants')


def require(condition, reason):
    """Rechaza un incumplimiento sin depender de assert."""
    if not condition:
        raise ValueError(reason)


def aggregate(values):
    """Prioriza defectos e incertidumbre sobre resultados positivos."""
    if 'fail' in values:
        return 'fail'
    return 'inconclusive' if 'inconclusive' in values else 'pass'


def unique_index(rows, key):
    """Rechaza identificadores duplicados en entradas y salidas."""
    result = {}
    for row in rows:
        identity = row[key]
        require(identity not in result, f'Duplicate identifier: {identity}')
        result[identity] = row
    return result


def validate_schema(result, schema):
    """Valida el esquema explícito y el resultado sin resolución remota."""
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(result)


def batch_inputs(folder):
    """Recupera identidades y bloques del perfil histórico Batch-001."""
    raw = confined_file(folder, 'evaluation_input.json').read_bytes()
    identity = decode_json(confined_file(
        folder, 'input_identity.json').read_bytes())
    data = decode_json(raw)
    require(digest(raw) == identity['input_sha256'], 'Input checksum mismatch')
    units = unique_index(data['units'], 'unit_id')
    require(set(units) == set(identity['unit_ids'])
            and len(units) == len(identity['unit_ids']), 'Input unit coverage')
    require(data['schema_version'] == identity['schema_version'],
            'Input schema version mismatch')
    for unit in units.values():
        require(unit['source_sha256'] == identity['source_sha256'],
                'Input source identity mismatch')
        verify_batch_members(folder, unit)
        for block in unique_index(unit['blocks'], 'block_id').values():
            require(digest(block['source'].encode()) == block['source_sha256'],
                    'Input block checksum mismatch')
    return identity, units


def verify_batch_members(folder, unit):
    """Contrasta el resumen de evaluación con candidato y contexto exactos."""
    key = unit['unit_id']
    candidate_raw = confined_file(folder, f'{key}-candidate.json').read_bytes()
    context_raw = confined_file(folder, f'{key}-context.json').read_bytes()
    candidate = decode_json(candidate_raw)
    context = decode_json(context_raw)
    require(digest(candidate_raw) == unit['candidate_sha256'],
            'Candidate checksum mismatch')
    require(digest(context_raw) == candidate['context_file_sha256'],
            'Context file checksum mismatch')
    for field in ('unit_id', 'revision', 'source_sha256', 'context_digest'):
        require(candidate[field] == unit[field], f'Candidate {field} mismatch')
    verify_context(context, unit['source_sha256'], context['pt03_revision'],
                   expected_digest=unit['context_digest'], unit_id=key)
    blocks = unique_index(unit['blocks'], 'block_id')
    candidate_blocks = unique_index(candidate['blocks'], 'source_block')
    require(set(blocks) == set(candidate_blocks), 'Candidate block coverage')
    for block_id, block in blocks.items():
        entry = candidate_blocks[block_id]
        require(entry['target'] == block['candidate']
                and entry['source_text_sha256'] == block['source_sha256'],
                'Candidate block content mismatch')


def batch_quote(quote, text):
    """Comprueba una cita literal no vacía y permite ausencia explícita."""
    require(quote is None or (quote.strip() and quote in text),
            'Unverifiable evidence quote')
    return int(quote is not None)


def validate_block(block, source):
    """Comprueba dimensiones, citas y coherencia de un bloque."""
    require(block['verdict'] == aggregate([block[d] for d in DIMENSIONS]),
            'Inconsistent block verdict')
    count = 0
    for citation in block['alignment_evidence'] + block['findings']:
        require(citation['source_quote'] is not None
                or citation['candidate_quote'] is not None,
                'Evidence must identify at least one side')
        count += batch_quote(citation['source_quote'], source['source'])
        count += batch_quote(citation['candidate_quote'], source['candidate'])
    if block['verdict'] == 'pass':
        require(any(c['source_quote'] and c['candidate_quote']
                    for c in block['alignment_evidence']),
                'Missing bilingual alignment')
        require(not any(f['severity'] in ('major', 'critical', 'uncertain')
                        for f in block['findings']),
                'Defect conflicts with pass')
    else:
        require(bool(block['findings']), 'Missing finding')
        require(all(any(f['direction'] == d for f in block['findings'])
                    for d in DIMENSIONS if block[d] != 'pass'),
                'Missing directional finding')
    return count


def validate_batch(folder, result_bytes, expected_sha256, *, synthetic=False):
    """Valida el contrato Batch-001 con identidad externa."""
    exchange_identity(folder, expected_sha256)
    identity, expected = batch_inputs(folder)
    result = decode_json(result_bytes)
    schema = decode_json(confined_file(
        folder, 'result_schema.json').read_bytes())
    validate_schema(result, schema)
    require(result['input_sha256'] == identity['input_sha256'],
            'Result input identity mismatch')
    require(result['execution_type'] == 'separate_ai_evaluation'
            or (synthetic and result['execution_type'] == 'synthetic_control'),
            'Invalid execution type')
    units = unique_index(result['units'], 'unit_id')
    require(set(units) == set(expected), 'Unit coverage mismatch')
    count = quotes = 0
    for key, unit in units.items():
        original = expected[key]
        for field in ('revision', 'candidate_sha256', 'context_digest',
                      'source_sha256'):
            require(unit[field] == original[field],
                    f'Identity mismatch: {field}')
        blocks = unique_index(unit['blocks'], 'block_id')
        source = unique_index(original['blocks'], 'block_id')
        require(set(blocks) == set(source), 'Block coverage mismatch')
        for block_id, block in blocks.items():
            quotes += validate_block(block, source[block_id])
            count += 1
        require(unit['verdict'] == aggregate(
            [b['verdict'] for b in blocks.values()]),
                'Inconsistent unit verdict')
    return {'status': 'contract_valid',
            'execution_type': result['execution_type'],
            'units': len(units), 'blocks': count, 'quotes_verified': quotes,
            'independence': 'declared_not_cryptographically_verified',
            'pc03': 'requires_semantic_adjudication',
            'memory_promotion': False,
            'result_sha256': digest(result_bytes)}


def verify_quote(locator, segments, case_id):
    """Comprueba cita exacta en el segmento declarado."""
    if locator is None:
        return 0
    require(locator['segment'] in segments,
            f'Unknown evidence segment in {case_id}')
    require(locator['quote'].strip()
            and locator['quote'] in segments[locator['segment']],
            f'Unverifiable evidence quote in {case_id}')
    return 1


def verify_case(case, candidate, source):
    """Comprueba direcciones, citas y coherencia del perfil P24."""
    case_id = case['case_id']
    directions = [case['source_to_candidate'], case['candidate_to_source']]
    count = 0
    for direction in directions:
        require((direction['status'] == 'findings')
                == bool(direction['findings']),
                f'Inconsistent directional evidence in {case_id}')
        for finding in direction['findings']:
            count += verify_quote(finding['source'], source, case_id)
            count += verify_quote(finding['candidate'], candidate, case_id)
    for match in case['alignment_evidence']:
        count += verify_quote(match['source'], source, case_id)
        count += verify_quote(match['candidate'], candidate, case_id)
    criteria = [item['verdict'] for item in case['criteria'].values()]
    statuses = [item['status'] for item in directions]
    if 'findings' in statuses:
        criteria.append('fail')
    if 'inconclusive' in statuses:
        criteria.append('inconclusive')
    require(case['verdict'] == aggregate(criteria),
            f'Inconsistent verdict in {case_id}')
    if case['verdict'] == 'pass':
        require(bool(case['alignment_evidence']),
                f'Missing bilingual alignment in {case_id}')
    return count


def validate_p24(root, result_bytes, expected_registry_sha256, *, mode,
                 expected_schema_sha256=None):
    """Valida el perfil P24 sin convertir un recibo en aceptación."""
    registry_bytes = confined_file(root, 'intake/registry.json').read_bytes()
    require(digest(registry_bytes) == expected_registry_sha256,
            'Registry identity mismatch')
    registry = decode_json(registry_bytes)
    identity = registry['identity']
    input_bytes = confined_file(
        root, 'intake/evaluation_input.json').read_bytes()
    checkpoint_bytes = confined_file(
        root, 'history/pt16_140.json').read_bytes()
    require(digest(input_bytes) == identity['input_sha256'],
            'Evaluation input checksum mismatch')
    require(digest(checkpoint_bytes) == registry['historical_pt16_sha256'],
            'Historical PT16 checksum mismatch')
    payload = decode_json(input_bytes)
    require(all(identity.get(k) == v for k, v in payload['identity'].items()),
            'Input identity mismatch')
    checkpoint = decode_json(checkpoint_bytes)
    require(all(checkpoint[k] == identity[k] for k in
                ('source_sha256', 'pt03_revision')), 'Checkpoint mismatch')
    result = decode_json(result_bytes)
    schema_bytes = confined_file(
        root, 'intake/result_schema.json').read_bytes()
    require(digest(schema_bytes) == expected_schema_sha256,
            'Result schema identity mismatch')
    schema = decode_json(schema_bytes)
    validate_schema(result, schema)
    require(result['identity'] == identity, 'Result identity mismatch')
    require(mode in ('separate_ai_evaluation', 'synthetic_exchange_test')
            and result['execution']['kind'] == mode, 'Execution mode mismatch')
    expected = unique_index(payload['cases'], 'case_id')
    cases = unique_index(result['cases'], 'case_id')
    require(set(expected) == set(cases), 'Case coverage mismatch')
    count = sum(verify_case(case, expected[key]['segments'],
                           payload['source']['segments'])
                for key, case in cases.items())
    synthetic = mode == 'synthetic_exchange_test'
    state = ('exchange_test_only' if synthetic
             else 'received_pending_adjudication')
    return {'identity': identity, 'state': state,
            'result_sha256': digest(result_bytes), 'case_count': len(cases),
            'quotes_verified': count, 'verdict_counts': dict(Counter(
                case['verdict'] for case in cases.values())),
            'independence': 'declared_not_cryptographically_verified',
            'pc03': 'open', 'memory_promotion': False}


def receive_result(folder, result_path, output, *, profile, anchor,
                   schema_anchor=None, mode='separate_ai_evaluation'):
    """Persiste un recibo validado sin modificar decisiones metodológicas."""
    raw = result_path.read_bytes()
    if profile == 'p24':
        receipt = validate_p24(folder, raw, anchor, mode=mode,
                               expected_schema_sha256=schema_anchor)
    elif profile == 'batch':
        require(mode in ('separate_ai_evaluation', 'synthetic_control'),
                'Invalid receipt mode')
        receipt = validate_batch(folder, raw, anchor,
                                 synthetic=mode == 'synthetic_control')
        require(receipt['execution_type'] == mode, 'Execution mode mismatch')
        receipt['state'] = ('exchange_test_only' if mode == 'synthetic_control'
                            else 'received_pending_adjudication')
    else:
        raise ValueError(f'Unknown evaluation profile: {profile}')
    receipt['profile'] = profile
    receipt['contract_anchor_sha256'] = anchor
    if schema_anchor is not None:
        receipt['schema_sha256'] = schema_anchor
    output.mkdir()
    with (output / 'evaluation_result.json').open('xb') as stream:
        stream.write(raw)
    write_json(output / 'receipt.json', receipt)
    return receipt
