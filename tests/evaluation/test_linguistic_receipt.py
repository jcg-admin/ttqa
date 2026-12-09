"""Comprueba la incorporación local de evidencia lingüística en Batch-001."""
from pathlib import Path
from zipfile import ZipFile

import pytest

from src.evaluation.intake import receive_result
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json
from tools.export_exchange import ANCHORS, export_exchange
from tools.test_receive import synthetic_result

ROOT = Path(__file__).resolve().parents[2]


def prepare(tmp_path):
    """Recupera el contrato real y genera un control sintético declarado."""
    archive = tmp_path / 'batch.zip'
    export_exchange(ROOT, '0.3.0', archive)
    folder = tmp_path / 'batch'
    with ZipFile(archive) as zipped:
        zipped.extractall(folder)
    path = tmp_path / 'result.json'
    write_json(path, synthetic_result(folder))
    data = read_json(folder / 'evaluation_input.json')
    review = {'source_sha256': data['units'][0]['source_sha256'],
              'status': 'auxiliary_evidence_not_acceptance',
              'input_kind': 'candidate', 'input_identities': {},
              'blocks': [], 'terminology_candidates': [],
              'context_candidates': []}
    for unit in data['units']:
        name = unit['unit_id'] + '-candidate.json'
        review['input_identities'][name] = unit['candidate_sha256']
        candidate = read_json(folder / name)
        for i, block in enumerate(candidate['blocks']):
            pointer = f'/blocks/{i}/target'
            review['blocks'].append({
                'block_id': name + '#' + pointer,
                'source_sha256': digest(block['target'].encode()),
                'input_locator': {'path': name, 'pointer': pointer,
                    'unit_id': unit['unit_id'], 'revision': unit['revision'],
                    'context_digest': unit['context_digest'],
                    'source_block': block['source_block'],
                    'physical_page': candidate['physical_page'],
                    'source_locator': {
                        'text_sha256': block['source_text_sha256']}}})
    review_path = tmp_path / 'review.json'
    write_json(review_path, {'linguistic_review': review})
    return folder, path, review_path


def receive(tmp_path, folder, result, review, anchor):
    """Ejecuta la recepción local, nunca una aceptación semántica."""
    return receive_result(folder, result, tmp_path / 'out', profile='batch',
                          anchor=ANCHORS['0.3.0'], mode='synthetic_control',
                          linguistic_review=review, review_anchor=anchor)


def test_local_receipt_preserves_independence(tmp_path):
    """Vincula el informe exacto con los bloques y conserva el resultado."""
    folder, result, review = prepare(tmp_path)
    receipt = receive(tmp_path, folder, result, review, file_digest(review))
    assert receipt['pc03'] == 'requires_semantic_adjudication'
    assert receipt['memory_promotion'] is False
    assert receipt['state'] == 'exchange_test_only'
    assert receipt['linguistic_review']['sha256'] == file_digest(review)
    sidecar = read_json(tmp_path / 'out/linguistic_review.json')
    assert len(sidecar['blocks']) == receipt['blocks']
    assert (tmp_path / 'out/evaluation_result.json').read_bytes() == (
        result.read_bytes())


@pytest.mark.parametrize('failure', ['anchor', 'candidate', 'pointer'])
def test_local_receipt_rejects_wrong_evidence(tmp_path, failure):
    """Rechaza evidencia de otra identidad antes de persistir el recibo."""
    folder, result, review = prepare(tmp_path)
    value = read_json(review)
    report = value['linguistic_review']
    if failure == 'candidate':
        name = report['blocks'][0]['input_locator']['path']
        report['input_identities'][name] = '0' * 64
    elif failure == 'pointer':
        report['blocks'][0]['input_locator']['pointer'] = '/invalid'
    write_json(review, value, overwrite=True)
    anchor = '0' * 64 if failure == 'anchor' else file_digest(review)
    with pytest.raises(ValueError, match='Linguistic review'):
        receive(tmp_path, folder, result, review, anchor)
    assert not (tmp_path / 'out').exists()


@pytest.mark.parametrize('field', ['page', 'block_number', 'pt03_pointer'])
def test_local_receipt_rejects_contradictory_locator(tmp_path, field):
    """Contrasta metadatos redundantes con candidato y contexto anclados."""
    folder, result, review = prepare(tmp_path)
    value = read_json(review)
    block = value['linguistic_review']['blocks'][0]
    loc = block['input_locator']
    if field == 'page':
        block[field] = loc['physical_page'] + 1
    else:
        loc['source_locator'][field] = (
            loc['source_block'] + 1 if field == 'block_number'
            else '/content/99999')
    write_json(review, value, overwrite=True)
    with pytest.raises(ValueError, match='Linguistic review'):
        receive(tmp_path, folder, result, review, file_digest(review))
    assert not (tmp_path / 'out').exists()


def nested_locator_fixture(tmp_path):
    """Añade localizadores acotados a un informe anclado de control."""
    folder, result, review = prepare(tmp_path)
    value = read_json(review)
    block = value['linguistic_review']['blocks'][0]
    locator = block['input_locator']
    index = int(locator['pointer'].split('/')[2])
    text = read_json(folder / locator['path'])['blocks'][index]['target']
    cut = text.index('\n')
    block['line_breaks'] = [{
        'start': cut - 1, 'end': cut + 2, 'original': text[cut - 1:cut + 2],
        'separator': {'start': cut, 'end': cut + 1, 'original': '\n'},
    }]
    block['typography'] = [{
        'start': 0, 'end': 3, 'original': text[:3], 'positions': [1, 2],
    }]
    return folder, result, review, value, block, text


def test_local_receipt_preserves_nested_locator(tmp_path):
    """Conserva los intervalos internos comprobados en la evidencia local."""
    folder, result, review, value, block, _ = nested_locator_fixture(tmp_path)
    write_json(review, value, overwrite=True)
    receive(tmp_path, folder, result, review, file_digest(review))
    output = read_json(tmp_path / 'out/linguistic_review.json')['blocks'][0]
    assert output['line_breaks'] == block['line_breaks']
    assert output['typography'] == block['typography']


@pytest.mark.parametrize('failure', [
    'separator_text', 'separator_outside_parent', 'separator_missing',
    'position_outside_parent', 'position_boolean', 'positions_missing',
])
def test_local_receipt_rejects_bad_nested_locator(tmp_path, failure):
    """Rechaza localizadores internos falsos aun con el informe anclado."""
    folder, result, review, value, block, text = nested_locator_fixture(
        tmp_path)
    line_break = block['line_breaks'][0]
    typography = block['typography'][0]
    if failure == 'separator_text':
        line_break['separator']['original'] = 'forged'
    elif failure == 'separator_outside_parent':
        line_break['separator'] = {
            'start': 0, 'end': 1, 'original': text[:1],
        }
    elif failure == 'separator_missing':
        del line_break['separator']
    elif failure == 'position_outside_parent':
        typography['positions'] = [4]
    elif failure == 'position_boolean':
        typography['positions'] = [True]
    else:
        del typography['positions']
    write_json(review, value, overwrite=True)
    with pytest.raises(ValueError, match='Linguistic review.*interval'):
        receive(tmp_path, folder, result, review, file_digest(review))
    assert not (tmp_path / 'out').exists()
