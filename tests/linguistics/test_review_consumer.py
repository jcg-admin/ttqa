"""Prueba el consumidor con entradas identificadas y dos proyectos."""
import json
from pathlib import Path

import pytest

from scripts.linguistic_review import review_inputs
from src.persistence.integrity import file_digest, digest

ROOT = Path(__file__).resolve().parents[2]


def fixture_project(root, concept):
    """Prepara un proyecto con identidades y un candidato provisional."""
    root.mkdir()
    (root / 'source.pdf').write_bytes(b'source-' + concept.encode())
    source = file_digest(root / 'source.pdf')
    candidate = {'source_sha256': source, 'unit_id': 'U1', 'revision': 'r1',
                 'physical_page': 1, 'blocks': [{'source_block': 2,
                     'target': '😀 casas y Business\nAnalyst'}]}
    (root / 'candidate.json').write_text(json.dumps(candidate))
    (root / 'terms.csv').write_text(
        'concept_id,proposed_es_mx,treatment\n' + concept
        + ',casa,translate\n')
    (root / 'policy.json').write_text(
        json.dumps({'terms': ['Business Analyst']}))
    names = ('source.pdf', 'candidate.json', 'terms.csv', 'policy.json')
    return {n: file_digest(root / n) for n in names}


def run(root, identities, project, output):
    """Ejecuta el consumidor sobre el proyecto explícito."""
    return review_inputs(root, project, 'source.pdf', identities,
                         ['candidate.json'], 'policy.json', 'terms.csv',
                         ROOT / 'resources', output, kind='candidate',
                         language='es-MX')


def test_consumer_two_projects(tmp_path):
    """Conserva revisiones, JSON pointer, hashes y decisiones originales."""
    a, b = tmp_path / 'a', tmp_path / 'b'
    ai, bi = fixture_project(a, 'C01'), fixture_project(b, 'C99')
    first = run(a, ai, 'A', a / 'review.json')
    second = run(b, bi, 'B', b / 'review.json')
    for result, concept, directory, identities in (
            (first, 'C01', a, ai), (second, 'C99', b, bi)):
        assert result['terminology_candidates'][0]['concept_id'] == concept
        loc = result['blocks'][0]['input_locator']
        assert loc['pointer'] == '/blocks/0/target'
        assert loc['source_block'] == 2 and loc['revision'] == 'r1'
        assert all(file_digest(directory / n) == sha
                   for n, sha in identities.items())
    with pytest.raises(FileExistsError):
        run(a, ai, 'A', a / 'review.json')
    with pytest.raises(ValueError):
        run(b, ai, 'B', b / 'wrong.json')
    assert not (b / 'wrong.json').exists()


def test_consumer_inventory_localizers(tmp_path):
    """El inventario derivado conserva bloque, página, caja e identidad."""
    root = tmp_path / 'a'
    identities = fixture_project(root, 'C01')
    text = 'Business\nAnalyst, recons-\ntruction'
    inventory = [{'id': 'P001-B002', 'page': 1, 'bbox': [1, 2, 3, 4],
                  'text': text, 'sha256': digest(text.encode())}]
    (root / 'inventory.json').write_text(json.dumps(inventory))
    identities['inventory.json'] = file_digest(root / 'inventory.json')
    with pytest.raises(ValueError, match='unexpected input identities'):
        review_inputs(root, 'A', 'source.pdf', identities,
                      ['inventory.json'], 'policy.json', 'terms.csv',
                      ROOT / 'resources', root / 'extra.json',
                      kind='inventory', language='en')
    del identities['candidate.json']
    result = review_inputs(root, 'A', 'source.pdf', identities,
                           ['inventory.json'], 'policy.json', 'terms.csv',
                           ROOT / 'resources', root / 'source-review.json',
                           kind='inventory', language='en')
    row = result['blocks'][0]
    assert row['input_locator']['bbox'] == [1, 2, 3, 4]
    assert row['input_locator']['block_id'] == 'P001-B002'
    assert row['term_matches'][0]['original'] == 'Business\nAnalyst'
    assert row['line_breaks'][0]['decision'] == 'unresolved'
    assert row['line_breaks'][0]['pattern_support'] is None
    assert result['resource_sha256'] == {}


def test_native_inventory_pipeline(tmp_path):
    """Integra el inventario real de un PDF y no un perfil inventado."""
    import fitz
    from src.extraction.pdf import extract_inventory

    root = tmp_path / 'native'
    identities = fixture_project(root, 'C01')
    source = root / 'source.pdf'
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((50, 80), 'Business\nAnalyst\nself-\ncontained')
        source.unlink()
        doc.save(source)
    identities['source.pdf'] = file_digest(source)
    del identities['candidate.json']
    inventory = extract_inventory(source, identities['source.pdf'])
    (root / 'inventory.json').write_text(json.dumps(inventory))
    identities['inventory.json'] = file_digest(root / 'inventory.json')
    report = review_inputs(root, 'native', 'source.pdf', identities,
                           ['inventory.json'], 'policy.json', 'terms.csv',
                           ROOT / 'resources', root / 'review.json',
                           kind='inventory', language='en')
    assert any(b['term_matches'] for b in report['blocks'])
    assert any(b['line_breaks'] for b in report['blocks'])


def test_preview_consumer_explicit_decision(tmp_path):
    """Persiste la vista sin editar el inventario ni el PDF."""
    root = tmp_path / 'a'
    identities = fixture_project(root, 'C01')
    del identities['candidate.json']
    text = 'self-\ncontained'
    sha = digest(text.encode())
    inventory = [{'id': 'P001-B002', 'page': 1, 'bbox': [1, 2, 3, 4],
                  'text': text, 'sha256': sha}]
    (root / 'inventory.json').write_text(json.dumps(inventory))
    identities['inventory.json'] = file_digest(root / 'inventory.json')
    block = 'inventory.json#P001-B002'
    decision = {'project_id': 'A', 'source_sha256': identities['source.pdf'],
                'blocks': [{'block_id': block, 'text_sha256': sha,
                            'decisions': [{'start': 0, 'end': len(text),
                                           'choice': 'retained'}]}]}
    (root / 'decisions.json').write_text(json.dumps(decision))
    identities['decisions.json'] = file_digest(root / 'decisions.json')
    result = review_inputs(root, 'A', 'source.pdf', identities,
                           ['inventory.json'], 'policy.json', 'terms.csv',
                           ROOT / 'resources', root / 'review.json',
                           kind='inventory', language='en',
                           decisions='decisions.json')
    assert result['reconstruction_previews'][block]['text'] == 'self-contained'
    assert all(file_digest(root / n) == sha
               for n, sha in identities.items())
