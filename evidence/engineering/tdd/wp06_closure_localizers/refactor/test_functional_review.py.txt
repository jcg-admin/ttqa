"""Contratos de evidencia auxiliar localizada y aislada por proyecto."""
from pathlib import Path

import pytest

from src.linguistics.functional_review import (
    ReviewResources, review_block, review_project,
)
from src.persistence.integrity import digest

ROOT = Path(__file__).resolve().parents[2]


def block(text, name='P001-B000'):
    """Identifica un bloque físico sin perder el texto."""
    return {'id': name, 'page': 1, 'text': text,
            'sha256': digest(text.encode())}


@pytest.fixture(scope='module')
def resources():
    """Carga los recursos cualificados sin estado de proyecto compartido."""
    with ReviewResources(ROOT / 'resources') as value:
        yield value


def test_separators_and_original_spans(resources):
    """Acepta separadores de línea, no párrafos ni puntuación."""
    text = ('😀 Business\u00a0Analyst / Business\nAnalyst / '
            'Business\n\nAnalyst / Business-Analyst / XBusiness Analyst')
    result = review_block(block(text), 'en', ['Business Analyst'], resources)
    matches = result['term_matches']
    assert [m['original'] for m in matches] == [
        'Business\u00a0Analyst', 'Business\nAnalyst']
    assert all(text[m['start']:m['end']] == m['original'] for m in matches)
    assert not result['morphology']


def test_reconstruction_without_automatic_choice(resources):
    """Devuelve ambas alternativas de corte y posiciones del original."""
    text = '😀 recons-\ntrucción y teórico-\npráctico'
    result = review_block(block(text), 'es-MX', [], resources)
    first, second = result['line_breaks']
    assert first['joined'] == 'reconstrucción'
    assert first['retained'] == 'recons-trucción'
    assert first['pattern_support'] is True
    assert second['retained'] == 'teórico-práctico'
    assert all(x['decision'] == 'unresolved' for x in (first, second))
    assert text[first['start']:first['end']] == 'recons-\ntrucción'
    assert result['source_sha256'] == block(text)['sha256']


def test_typographic_nfc_offsets(resources):
    """Los cortes no caen dentro de una marca combinante."""
    text = '😀 cancio\u0301n'
    result = review_block(block(text), 'es-MX', [], resources)
    entry = result['typography'][0]
    assert entry['original'] == 'cancio\u0301n'
    assert entry['positions'] == [5]


def test_protected_english_and_ambiguous_roots(resources):
    """No analiza nombres ingleses protegidos ni decide significado."""
    text = 'Business\u00a0Analyst canciones casas fui'
    result = review_block(block(text), 'es-MX', ['Business Analyst'],
                          resources)
    assert not {'Business', 'Analyst'} & {
        row['original'] for row in result['morphology']}
    row = next(r for r in result['morphology'] if r['original'] == 'casas')
    assert 'casa' in row['roots']
    assert row['status'] == 'lexical_evidence_only'


def test_project_isolation_and_context(resources):
    """Las raíces recuperan candidatos de un solo proyecto explícito."""
    blocks = [block('casas', 'a'), block('casa', 'b')]
    a = review_project('a', '1' * 64, blocks, 'es-MX', [],
                       {'C01': 'casa'}, resources)
    b = review_project('b', '2' * 64, blocks, 'es-MX', [],
                       {'C99': 'casa'}, resources)
    assert a['project_id'] == 'a' and b['project_id'] == 'b'
    assert a['terminology_candidates'][0]['concept_id'] == 'C01'
    assert b['terminology_candidates'][0]['concept_id'] == 'C99'
    assert a['context_candidates'][0]['target_block'] == 'b'
    assert a == review_project('a', '1' * 64, blocks, 'es-MX', [],
                               {'C01': 'casa'}, resources)
    assert a['blocks'][0]['morphology'][0]['original'] == 'casas'


def test_bad_identity_and_duplicate_block(resources):
    """Rechaza identidades alteradas y colisiones de localizadores."""
    row = block('casa')
    with pytest.raises(ValueError):
        review_block({**row, 'text': 'casas'}, 'es-MX', [], resources)
    with pytest.raises(ValueError):
        review_project('a', '1' * 64, [row, row], 'es-MX', [], {}, resources)


def test_thesaurus_does_not_expand_semantic_context(resources):
    """Consulta agrupaciones, sin convertir sinónimos en equivalencia."""
    result = review_project('a', '1' * 64,
                            [block('banco', 'a'), block('asiento', 'b')],
                            'es-MX', [], {}, resources,
                            thesaurus_queries=['banco'])
    assert len(result['thesaurus']['banco']) == 5
    assert result['context_candidates'] == []


def test_nfc_matches_and_paragraph_boundaries(resources):
    """Conserva acentos y evita coincidencias por subcadena."""
    text = 'cancio\u0301n canción cancion cancio\u0301nes'
    result = review_block(block(text), 'es-MX', ['canción'], resources)
    assert [m['original'] for m in result['term_matches']] == [
        'cancio\u0301n', 'canción']


def test_visual_separators(resources):
    """ICU detecta alertas visuales sin excluir ni cruzar párrafos."""
    from src.linguistics.icu_spoof import SpoofChecker
    from src.persistence.json_io import read_json

    identity = read_json(ROOT / 'evidence/engineering/wp06_04/native_final'
                         / 'native.json')['libraries']
    text = '😀 Business\u00a0Anаlyst / Business\n\nAnаlyst'
    with SpoofChecker(identity) as compare:
        result = review_block(block(text), 'en', ['Business Analyst'],
                              resources, confusable=compare)
    assert [x['original'] for x in result['visual_alerts']] == [
        'Business\u00a0Anаlyst']
    assert result['term_matches'] == []


def test_identifier_boundaries(resources):
    """Evita coincidencias dentro de identificadores alfanuméricos."""
    result = review_block(block('X_Business Analyst Business Analyst2'),
                          'en', ['Business Analyst'], resources)
    assert result['term_matches'] == []


def test_reconstruction_preview_reversible(resources):
    """Reconstruye solo decisiones explícitas y conserva el mapa de origen."""
    from src.linguistics.functional_review import reconstruct_preview

    source = block('😀 recons-\ntrucción y teórico-\npráctico')
    report = review_block(source, 'es-MX', [], resources)
    a, b = report['line_breaks']
    decisions = [{'start': a['start'], 'end': a['end'], 'choice': 'joined'},
                 {'start': b['start'], 'end': b['end'], 'choice': 'retained'}]
    result = reconstruct_preview(source, report, decisions)
    assert result['text'] == '😀 reconstrucción y teórico-práctico'
    assert result['source_sha256'] == source['sha256']
    assert all(result['text'][i] == source['text'][p]
               for i, p in enumerate(result['source_offsets']))
    assert len(result['source_offsets']) == len(result['text'])
    with pytest.raises(ValueError):
        reconstruct_preview(source, report, decisions + decisions[:1])
    with pytest.raises(ValueError):
        reconstruct_preview(source, report, [{'start': 0, 'end': 1,
                                              'choice': 'joined'}])
    partial = reconstruct_preview(source, report, decisions[:1])
    assert 'teórico-\npráctico' in partial['text']
    assert partial['unresolved'] == 1


@pytest.mark.parametrize('separator', ['\f', '\u2028', '\u2029', '\v'])
def test_cut_does_not_cross_structural_boundary(separator):
    """No transforma separadores estructurales en un corte tipográfico."""
    from src.linguistics.functional_review import reconstruct_preview

    source = block('self-' + separator + '\ncontained')
    report = review_block(source, 'en', [], None)
    assert report['line_breaks'] == []
    with pytest.raises(ValueError, match='reconstruction decision'):
        reconstruct_preview(source, report, [
            {'start': 0, 'end': len(source['text']), 'choice': 'joined'}])
