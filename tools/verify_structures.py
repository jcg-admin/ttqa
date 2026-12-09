"""Contrasta los candidatos estructurales particulares del BABOK."""

import argparse
import itertools
import re
import sys
from pathlib import Path

import fitz

# Conserva también la ejecución directa del punto de entrada.
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.context.recovery import verify_context
from src.documents.identity import read_document
from src.normalization.unicode import collapse_whitespace
from src.persistence.json_io import read_json, write_json
from src.validation.structures import same_cells, valid_relations

ROOT = Path(__file__).resolve().parents[1]
REVISIONS = {'P24-FIGURE': 'r1', 'P111-TABLE': 'r2',
             'P503-ANALYZE': 'r2', 'P480-APPENDIX-B': 'r1',
             'P481-APPENDIX-B': 'r1'}


def normalize(text):
    """Normaliza espacios para cotejo de extracción, no para semántica."""
    return collapse_whitespace(text)


def _figure(content, local, page):
    """Comprueba rótulos, relaciones y geometría de la figura piloto."""
    labels = {row['label'] for row in content['labels']}
    edges = {frozenset(edge) for edge in content['relations']}
    return {
        'six_labels': (len(content['labels']) == len(labels) == 6
                       and all(row['target'] == row['label']
                               for row in content['labels'])),
        'fifteen_relations': (
            len(content['relations']) == len(edges) == 15
            and valid_relations(list(labels), content['relations'])
            and edges == {frozenset(pair)
                          for pair in itertools.combinations(labels, 2)}),
        'geometry_preserved': (content['nodes'] == local['nodes']
                               and content['connectors']
                               == local['connectors']),
        'caption_number': '2.1.1' in content['caption']['target'],
        'labels_in_source': all(label in page.get_text('text')
                                for label in labels),
    }


def _table(name, content, local, page):
    """Comprueba las tablas particulares y la cobertura de sus anclas."""
    cells = content['cells']
    checks = {
        'cell_identity': same_cells(local['cells'], cells),
        'empty_state': all(bool(row['text'].strip())
                           == bool(row['target'].strip()) for row in cells),
    }
    if name == 'P111-TABLE':
        checks.update({
            'source_cells_match': all(
                normalize(page.get_textbox(fitz.Rect(row['bounds'])))
                == normalize(row['text']) for row in cells),
            'formal_core_labels': all(
                row['target'].split(':', 1)[0] == row['text'].split(':', 1)[0]
                for row in cells if row['column'] == 0 and row['row'] > 0),
            'table_caption': '6.0.1' in content['caption']['target'],
            'brands_preserved': all(brand in content['body']['target']
                                    for brand in ('Model™', 'BACCM™')),
        })
        return checks
    source_links = {link['xref']: link for link in page.get_links()}
    annotations = [annotation for row in cells
                   for annotation in row['verified_annotations']]
    checks.update({
        'annotation_coverage': (
            len(annotations) == len(source_links)
            and {a['annotation_xref'] for a in annotations}
            == set(source_links)),
        'annotation_anchor_target': all(
            a['annotation_xref'] in source_links
            and source_links[a['annotation_xref']]['page'] + 1
            == a['target_page']
            and source_links[a['annotation_xref']].get('nameddest')
            == a['anchor'] for a in annotations),
        'cell_annotations_preserved': (
            all(a['verified_annotations'] == b['verified_annotations']
                for a, b in zip(cells, local['cells']))
            and len(cells) == len(local['cells'])),
        'formal_designations': all(
            row['target'] == ('10. Técnicas' if row['text'] == '10. Techniques'
                              else row['text']) for row in cells),
    })
    return checks


def _index(content, page):
    """Comprueba fragmentos del índice y sus destinos físicos."""
    links = page.get_links()
    return {
        'seven_annotations': len(content['links']) == 7 and all(
            any(link['page'] + 1 == annotation['target_physical_page']
                and all(abs(x - y) < 0.02 for x, y in
                        zip(link['from'], annotation['bounds']))
                for link in links) for annotation in content['links']),
        'six_destinations': len({row['target_physical_page']
                                 for row in content['links']}) == 6,
        'reference_numbers': re.findall(r'\d+', content['integrated_target'])
                             == ['100', '103', '164', '170', '134', '157'],
        'formal_fragments_preserved': all(row['target'] == row['text']
                                          for row in content['content']),
    }


def verify(name: str, candidate: dict, source: Path,
           document: fitz.Document, *,
           expected_source_sha256: str | None = None) -> dict:
    """Comprueba un candidato con sus fuentes, sin aceptar su semántica."""
    packet = read_json(source / f'{name}.json')
    local = packet['local_content']
    content = candidate['content']
    page = document[local['physical_page'] - 1]
    source_sha = (expected_source_sha256 if expected_source_sha256
                  is not None else candidate['source_sha256'])
    try:
        verify_context(packet, source_sha,
                       packet['pt03_revision'], unit_id=name,
                       expected_digest=candidate['context_digest'])
        identity = candidate['source_sha256'] == source_sha
    except ValueError:
        identity = False
    checks = {'identity': identity}
    if name == 'P24-FIGURE':
        checks.update(_figure(content, local, page))
    elif name in ('P111-TABLE', 'P480-APPENDIX-B', 'P481-APPENDIX-B'):
        checks.update(_table(name, content, local, page))
    else:
        checks.update(_index(content, page))
    return checks


def _negative_candidate(name: str, candidate: dict) -> None:
    """Introduce exclusivamente los defectos de los controles históricos."""
    content = candidate['content']
    if name == 'P24-FIGURE':
        content['relations'].pop()
    elif name == 'P111-TABLE':
        content['cells'].pop()
    elif name == 'P503-ANALYZE':
        content['links'][0]['target_physical_page'] = 1
    else:
        content['cells'][1]['target'] = ''


def run_verification(root: Path, output: Path) -> dict:
    """Repite el contrato histórico en una ubicación de salida nueva."""
    if output.exists() or output.is_symlink():
        raise FileExistsError(f'Output already exists: {output}')
    checkpoint = read_json(root / 'checkpoint.json')
    snapshot = read_document(root / 'sources/BABOK_Guide_v3.pdf',
                             checkpoint['source_sha256'])
    source = root / 'production/batch-002'
    candidates = source / 'candidates'
    results, regressions = [], []
    with fitz.open(stream=snapshot.content, filetype='pdf') as document:
        for name, revision in REVISIONS.items():
            path = candidates / f'{name}-{revision}.json'
            candidate = read_json(path)
            checks = verify(
                name, candidate, source, document,
                expected_source_sha256=snapshot.identity.sha256)
            results.append({'unit_id': name, 'revision': revision,
                            'checks': checks, 'passed': all(checks.values())})
            _negative_candidate(name, candidate)
            negative = verify(
                name, candidate, source, document,
                expected_source_sha256=snapshot.identity.sha256)
            failed = [key for key, value in negative.items() if not value]
            regressions.append({'unit': name, 'detected': bool(failed),
                                'failed_checks': failed})
    report = {'source_checks': results,
              'passed_checks': sum(sum(row['checks'].values())
                                   for row in results),
              'regressions': regressions, 'semantic_acceptance': False}
    write_json(output, report)
    if (not all(row['passed'] for row in results)
            or not all(row['detected'] for row in regressions)):
        raise ValueError('Structural regression failed')
    return report


def main() -> None:
    """Ejecuta el verificador particular sin sobrescribir evidencia previa."""
    parser = argparse.ArgumentParser(description='Verify BABOK structures')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = run_verification(ROOT, args.output)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f'Structural verification failed: {error}\n')
    print(result['passed_checks'], 'source checks;',
          len(result['regressions']), 'negative controls')


if __name__ == '__main__':
    main()
