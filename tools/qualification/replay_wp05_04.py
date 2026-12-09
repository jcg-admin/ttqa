"""Reproduce el inventario y el contraste de motores del hito."""

import csv
import json
import sys
from pathlib import Path

from src.documents.identity import read_document
from src.extraction.pdf import extract_inventory
from src.persistence.json_io import write_json
from tools.qualification.compare_pdf_engines import (
    compare_pages, extract_alternative,
)
from tools.qualification.reconcile_pdf_inventory import (
    reconcile_blocks, reconcile_profile,
)


def run(root: Path, output: Path) -> dict:
    """Conserva resultados independientes y verifica las líneas base."""
    output.mkdir(parents=True, exist_ok=False)
    source = root / 'sources/BABOK_Guide_v3.pdf'
    checkpoint = json.loads((root / 'checkpoint.json').read_text())
    sha = checkpoint['source_sha256']
    snapshot = read_document(source, sha)
    inventory = extract_inventory(source, sha)
    parity = {}
    for key in ('pages', 'blocks', 'bookmarks', 'links'):
        baseline = json.loads((root / f'inventory/{key}.json').read_text())
        parity[key] = inventory[key] == baseline
    baseline = json.loads((root / 'evidence/pdf_census.json').read_text())
    parity['census'] = inventory['census'] == baseline['pages']
    if not all(parity.values()):
        raise ValueError(f'Historical inventory mismatch: {parity}')
    history = root / 'evidence/engineering/wp05_04/historical_gp01_gp02'
    with (history / 'replay/blocks.csv').open(newline='') as stream:
        blocks = reconcile_blocks(inventory, list(csv.DictReader(stream)))
    summary = {'parity': parity, 'historical_blocks': blocks,
               'counts': {key: len(value) for key, value in inventory.items()
                          if isinstance(value, list)}, 'engines': {}}
    raw = [row['raw_text'] for row in inventory['page_text']]
    write_json(output / 'derived_inventory.json', {
        key: value for key, value in inventory.items() if key not in parity})
    for engine in ('pdfplumber', 'pypdf', 'poppler', 'poppler_layout'):
        diagnostics = {}
        alternative = extract_alternative(snapshot, engine,
                                          diagnostics=diagnostics)
        rows = compare_pages(raw, alternative)
        write_json(output / f'{engine}.json', {
            'text': alternative, 'comparison': rows,
            'diagnostics': diagnostics})
        summary['engines'][engine] = {
            'pages': len(rows),
            'same_sequence': sum(r['normalized_sequence_equal'] for r in rows),
            'same_multiset': sum(r['nonspace_multiset_equal'] for r in rows)}
        if engine == 'poppler_layout':
            profile = compare_pages(raw, alternative,
                                    profile='gp01_gp02_nfkc')
            with (history / 'replay/pages.csv').open(newline='') as stream:
                result = reconcile_profile(
                    profile, list(csv.DictReader(stream)))
            summary['historical_profile'] = result
            write_json(output / 'historical_profile.json', profile)
    summary['source_sha256'] = read_document(source, sha).identity.sha256
    summary['fixtures'] = {}
    for path in sorted((root / 'tests/fixtures/documents').glob('*.pdf')):
        fixture = extract_inventory(path)
        summary['fixtures'][path.name] = {
            key: len(value) for key, value in fixture.items()
            if isinstance(value, list)}
        write_json(output / f'fixture_{path.stem}.json', fixture)
    write_json(output / 'summary.json', summary)
    return summary


if __name__ == '__main__':
    print(json.dumps(run(Path.cwd(), Path(sys.argv[1])), indent=2))
