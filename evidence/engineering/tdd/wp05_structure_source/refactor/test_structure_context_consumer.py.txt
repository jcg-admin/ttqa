"""Verifica que el consumidor estructural compruebe la identidad A19."""

from pathlib import Path

import fitz

from src.context.recovery import signature
from src.persistence.integrity import file_digest
from src.persistence.json_io import read_json, write_json
from tools.verify_structures import _table, verify

ROOT = Path(__file__).resolve().parents[2]


def test_modified_packet(tmp_path):
    """Detecta un paquete alterado aunque coincida su digest declarado."""
    batch = ROOT / 'production/batch-002'
    packet = read_json(batch / 'P24-FIGURE.json')
    candidate = read_json(batch / 'candidates/P24-FIGURE-r1.json')
    packet['scope'] += ' altered'
    write_json(tmp_path / 'P24-FIGURE.json', packet)
    with fitz.open(ROOT / 'sources/BABOK_Guide_v3.pdf') as document:
        result = verify('P24-FIGURE', candidate, tmp_path, document)
    assert not result['identity']


def test_duplicate_table_positions():
    """Rechaza asociaciones duplicadas incluso si aparecen en ambas capas."""
    row = {'row': 0, 'column': 0, 'bounds': [0, 0, 1, 1],
           'text': 'Core Concept', 'target': 'Concepto central'}
    content = {'cells': [row, row], 'caption': {'target': '6.0.1'},
               'body': {'target': 'Model™ BACCM™'}}
    local = {'cells': [row, row]}

    class Page:
        """Representación de una región de texto controlada."""

        def get_textbox(self, bounds):
            """Devuelve la celda controlada."""
            return 'Core Concept'

    result = _table('P111-TABLE', content, local, Page())
    assert not result['cell_identity']


def test_wrong_document_identity(tmp_path):
    """Rechaza dos objetos coherentes entre sí pero de otra fuente."""
    source = ROOT / 'sources/BABOK_Guide_v3.pdf'
    batch = ROOT / 'production/batch-002'
    packet = read_json(batch / 'P24-FIGURE.json')
    candidate = read_json(batch / 'candidates/P24-FIGURE-r1.json')
    packet['source_sha256'] = 'a' * 64
    packet.pop('context_digest')
    packet['context_digest'] = signature(packet)
    candidate['source_sha256'] = packet['source_sha256']
    candidate['context_digest'] = packet['context_digest']
    write_json(tmp_path / 'P24-FIGURE.json', packet)
    with fitz.open(source) as document:
        result = verify('P24-FIGURE', candidate, tmp_path, document,
                        expected_source_sha256=file_digest(source))
    assert not result['identity']
