"""Verifica el consumo lingüístico en flujos existentes, sin aceptación."""
from pathlib import Path

import pytest

from scripts.inventory_pdf import inventory_pdf
from scripts.recover_context import main as context_main
from scripts.linguistic_review import review_inputs
from src.context.recovery import recover_packages
from src.persistence.integrity import file_digest
from src.persistence.json_io import read_json, write_json
from tests.context.test_context_recovery import make_project

ROOT = Path(__file__).resolve().parents[2]
RESOURCES = ROOT / 'resources'


def prepare(root, term='casa'):
    """Prepara entradas de política y terminología explícitas."""
    write_json(root / 'policy.json', {'terms': ['Business Analyst']})
    (root / 'terms.csv').write_text(
        'concept_id,proposed_es_mx,treatment\nC1,' + term + ',translate\n')


def options(root, source, inputs=()):
    """Identifica únicamente entradas consumidas por el flujo."""
    names = [source.name, 'policy.json', 'terms.csv', *inputs]
    return {'root': str(root), 'project': root.name, 'source': source.name,
            'identities': {n: file_digest(root / n) for n in names},
            'inputs': list(inputs), 'policy': 'policy.json',
            'terms': 'terms.csv', 'resources': str(RESOURCES)}


def test_inventory_consumes_review(tmp_path):
    """El inventario genera evidencia vinculada a su salida física."""
    source = tmp_path / 'source.pdf'
    fixture = ROOT / 'tests/fixtures/documents/mixed.pdf'
    source.write_bytes(fixture.read_bytes())
    prepare(tmp_path)
    output = tmp_path / 'out'
    result = inventory_pdf(source, output, file_digest(source),
                           linguistic=options(tmp_path, source))
    review = read_json(output / 'linguistic_review.json')
    assert result['identity']['sha256'] == review['source_sha256']
    for row, original in zip(review['blocks'], result['blocks']):
        assert row['input_locator']['bbox'] == original['bbox']
        assert row['source_sha256'] == original['sha256']
    assert file_digest(source) == result['identity']['sha256']


def candidate_project(root):
    """Construye un candidato ligado a una unidad PT16 real de prueba."""
    source, anchor = make_project(root, 'Pump')
    prepare(root)
    terms = root / 'basis/terminology_pilot.csv'
    terms.write_bytes((root / 'terms.csv').read_bytes())
    cp = root / 'workspace/pt16_checkpoint.json'
    checkpoint = read_json(cp)
    checkpoint['inputs']['basis/terminology_pilot.csv'] = file_digest(terms)
    write_json(cp, checkpoint, overwrite=True)
    anchor = file_digest(cp)
    recovered = recover_packages(root, source, checkpoint_sha256=anchor)
    unit = recovered['units']['U1']
    write_json(root / 'candidate.json', {
        'source_sha256': unit['source_sha256'], 'unit_id': 'U1',
        'revision': 'r1', 'context_digest': unit['context_digest'],
        'content': {'content': [{'text': 'Pump',
                                'target_text': 'casas y Business\nAnalyst'}]}})
    return source, anchor, recovered


def test_context_cli_integrates_candidate(tmp_path, monkeypatch):
    """A19 conserva su contrato y entrega evaluación auxiliar localizada."""
    root = tmp_path / 'p'
    source, anchor, recovered = candidate_project(root)
    spec = root / 'spec.json'
    write_json(spec, options(root, source, ['candidate.json']))
    output = root / 'result.json'
    monkeypatch.setattr('sys.argv', ['recover_context', str(root), str(source),
        str(output), '--checkpoint-sha256', anchor, '--linguistic-spec',
        str(spec), '--linguistic-spec-sha256', file_digest(spec)])
    context_main()
    result = read_json(output)
    assert result['units'] == recovered['units']
    review = result['linguistic_review']
    assert review['blocks'][0]['input_locator']['physical_page'] == 1
    assert review['blocks'][0]['input_locator']['pointer'] == (
        '/content/content/0/target_text')
    assert review['blocks'][0]['input_locator']['source_locator'][
        'pt03_pointer'] == '/content/0'
    assert review['blocks'][0]['input_locator']['context_digest'] == (
        recovered['units']['U1']['context_digest'])
    assert review['terminology_candidates'][0]['concept_id'] == 'C1'
    assert review['context_baseline']['rankings'] == {
        'candidate.json#/content/content/0/target_text': []}
    assert result['units']['U1']['pc03'] == 'open_pending_gp05'


def test_context_review_locates_root_source(tmp_path):
    """Emite el puntero raíz canónico para contenido directo de PT03."""
    root = tmp_path / 'p'
    source, _, _ = candidate_project(root)
    representation_path = root / 'revision/work.json'
    representation = read_json(representation_path)
    representation['sections'][0]['text'] = 'Pump'
    write_json(representation_path, representation, overwrite=True)
    checkpoint_path = root / 'workspace/pt16_checkpoint.json'
    checkpoint = read_json(checkpoint_path)
    checkpoint['inputs']['revision/work.json'] = file_digest(
        representation_path)
    write_json(checkpoint_path, checkpoint, overwrite=True)
    recovered = recover_packages(
        root, source, checkpoint_sha256=file_digest(checkpoint_path))
    unit = recovered['units']['U1']
    candidate_path = root / 'candidate.json'
    candidate = read_json(candidate_path)
    candidate['context_digest'] = unit['context_digest']
    candidate['content'] = {'text': 'Pump', 'target': 'bomba'}
    write_json(candidate_path, candidate, overwrite=True)

    output = root / 'linguistic-review.json'
    review_inputs(**options(root, source, ['candidate.json']), output=output,
                  kind='candidate', language='en', contexts=recovered)
    locator = read_json(output)['blocks'][0]['input_locator']
    assert locator['pointer'] == '/content/target'
    assert locator['source_locator']['pt03_pointer'] == ''


@pytest.mark.parametrize('field,value', [('context_digest', '0' * 64),
                                        ('physical_page', 99),
                                        ('unit_id', 'U2')])
def test_context_rejects_wrong_anchor(tmp_path, field, value):
    """No acepta candidatos de otra unidad, contexto o página."""
    root = tmp_path / 'p'
    source, _, recovered = candidate_project(root)
    path = root / 'candidate.json'
    candidate = read_json(path)
    candidate[field] = value
    write_json(path, candidate, overwrite=True)
    with pytest.raises(ValueError):
        review_inputs(**options(root, source, ['candidate.json']), output=None,
                      kind='candidate', language='es-MX', contexts=recovered)


def test_cross_project_context(tmp_path):
    """Una identidad local igual no autoriza reutilizar contexto ajeno."""
    a, b = tmp_path / 'a', tmp_path / 'b'
    source, _, _ = candidate_project(a)
    other, anchor = make_project(b, 'Other')
    foreign = recover_packages(b, other, checkpoint_sha256=anchor)
    with pytest.raises(ValueError):
        review_inputs(**options(a, source, ['candidate.json']), output=None,
                      kind='candidate', language='es-MX', contexts=foreign)


def test_context_rejects_nested_page_mismatch(tmp_path):
    """La página declarada por un candidato estructural debe coincidir."""
    root = tmp_path / 'p'
    source, _, recovered = candidate_project(root)
    path = root / 'candidate.json'
    candidate = read_json(path)
    candidate['content']['physical_page'] = 2
    write_json(path, candidate, overwrite=True)
    with pytest.raises(ValueError, match='page'):
        review_inputs(**options(root, source, ['candidate.json']), output=None,
                      kind='candidate', language='es-MX', contexts=recovered)


def test_context_rejects_duplicate_unit_revision(tmp_path):
    """No recupera contexto entre dos revisiones de la misma unidad."""
    root = tmp_path / 'p'
    source, _, recovered = candidate_project(root)
    value = read_json(root / 'candidate.json')
    value['revision'] = 'r2'
    write_json(root / 'other.json', value)
    with pytest.raises(ValueError, match='Duplicate candidate unit'):
        inputs = ['candidate.json', 'other.json']
        review_inputs(**options(root, source, inputs),
                      output=None, kind='candidate', language='es-MX',
                      contexts=recovered)


def test_inventory_applies_explicit_cut(tmp_path):
    """Integra una decisión anclada a un bloque PDF recién extraído."""
    import fitz
    from src.extraction.pdf import extract_inventory

    source = tmp_path / 'source.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72, 72), 'recons-\ntruction')
        pdf.save(source)
    prepare(tmp_path)
    original = extract_inventory(source)['blocks'][0]
    text = original['text']
    spec = options(tmp_path, source)
    write_json(tmp_path / 'decisions.json', {
        'project_id': spec['project'], 'source_sha256': file_digest(source),
        'blocks': [{'block_id': 'out/inventory.json#' + original['id'],
                    'text_sha256': original['sha256'], 'decisions': [
                        {'start': 0, 'end': text.index('truction') + 8,
                         'choice': 'joined'}]}]})
    spec['decisions'] = 'decisions.json'
    spec['identities']['decisions.json'] = file_digest(
        tmp_path / 'decisions.json')
    inventory_pdf(source, tmp_path / 'out', file_digest(source),
                  linguistic=spec)
    review = read_json(tmp_path / 'out/linguistic_review.json')
    view = next(iter(review['reconstruction_previews'].values()))
    assert view['text'].strip() == 'reconstruction'
    assert ''.join(text[i] for i in view['source_offsets']) == view['text']
    assert sorted(view['source_offsets'] + view['removed_offsets']) == list(
        range(len(text)))


def test_context_rejects_changed_source_field(tmp_path):
    """El puntero de destino debe corresponder al elemento fuente A19."""
    root = tmp_path / 'p'
    source, _, recovered = candidate_project(root)
    path = root / 'candidate.json'
    candidate = read_json(path)
    candidate['content']['content'][0]['text'] = 'Other'
    write_json(path, candidate, overwrite=True)
    with pytest.raises(ValueError, match='Source locator'):
        review_inputs(**options(root, source, ['candidate.json']), output=None,
                      kind='candidate', language='es-MX', contexts=recovered)


def test_hunspell_rejects_unqualified_binary():
    """La identidad incorrecta impide cargar el binario solicitado."""
    from src.linguistics.functional_review import ReviewResources

    path = ROOT / 'evidence/engineering/wp06_03/native/native.json'
    identity = read_json(path)
    identity['sha256'] = '0' * 64
    with pytest.raises(ValueError, match='Hunspell library identity'):
        with ReviewResources(RESOURCES, hunspell_identity=identity):
            pytest.fail('Unexpected native handle')
