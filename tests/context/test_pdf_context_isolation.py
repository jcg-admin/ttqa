"""Comprueba la identidad de contextos de dos PDF de prueba."""

from pathlib import Path

import pytest

from src.context.recovery import build_packages, verify_context
from src.extraction.pdf import block_locator, extract_inventory
from src.validation.structures import verify_locator

ROOT = Path(__file__).resolve().parents[2]


def project_context(document_name, term):
    """Construye un contexto sintético explícito de un bloque real."""
    path = ROOT / 'tests/fixtures/documents' / document_name
    inventory = extract_inventory(path)
    block = inventory['blocks'][0]
    locator = block_locator(inventory, block['id'])
    verify_locator(inventory, locator)
    sha = inventory['identity']['sha256']
    checkpoint = {'source_sha256': sha, 'pt03_revision': 'synthetic-r1',
                  'global_context': {'domain': term}, 'invariants': [],
                  'evaluation': []}
    plan = {'activity_id': 'A19', 'revision': 'synthetic-r1', 'units': [
        {'id': 'U1', 'terms': ['C1'], 'dependencies': []}]}
    elements = {'U1': {'id': 'U1', 'physical_page': block['page'],
                       'content': [{'text': block['text'],
                                    'locator': locator}]}}
    decisions = {'U1': {'representation_version': 'synthetic-r1',
                        'scope': 'synthetic_contract',
                        'decision': 'satisfied', 'control_evidence': 'fixture',
                        'pending_dependency': ''}}
    terms = {'C1': {'concept_id': 'C1', 'source_designation': term,
                    'decision_state': 'proposed'}}
    result = build_packages(checkpoint, plan, elements, decisions, terms)
    return result['U1'], inventory, locator


def test_pdf_context_isolation():
    """Los mismos IDs locales no autorizan compartir políticas o fuentes."""
    first, first_inventory, first_locator = project_context('mixed.pdf',
                                                             'Valve')
    other, other_inventory, other_locator = project_context('other.pdf',
                                                             'Locale')
    assert first['unit_id'] == other['unit_id'] == 'U1'
    assert first_locator['block_id'] == other_locator['block_id']
    assert first['source_sha256'] != other['source_sha256']
    assert first['context_digest'] != other['context_digest']
    assert first['terminology'][0]['source_designation'] == 'Valve'
    assert other['terminology'][0]['source_designation'] == 'Locale'
    verify_context(first, first['source_sha256'], 'synthetic-r1',
                   expected_digest=first['context_digest'])
    verify_context(other, other['source_sha256'], 'synthetic-r1',
                   expected_digest=other['context_digest'])
    with pytest.raises(ValueError):
        verify_context(first, other['source_sha256'], 'synthetic-r1')
    with pytest.raises(ValueError):
        verify_locator(other_inventory, first_locator)
    with pytest.raises(ValueError):
        verify_locator(first_inventory, other_locator)
