"""Reconcilia PT16 histórico sin modificar intentos ni decisiones."""

import argparse
from pathlib import Path

from src.context.recovery import verify_inputs
from src.continuity.legacy import recover_pt16
from src.persistence.json_io import read_json, write_json
from src.terminology.retrieval import read_rows

EVIDENCE = Path('evidence/engineering/wp05_07')
HISTORICAL = Path('recovered/ttqa_140_evidence')
PT16 = HISTORICAL / 'workspace/pt16_checkpoint.json'
DERIVED = Path('evidence/p24_receipt/pt16_derived.json')
CONTEXTS = Path('evidence/engineering/wp05_05/replay_final'
                '/context_packages.json')
CANDIDATES = HISTORICAL / 'workspace/translated_candidates.json'
PC02 = HISTORICAL / 'revision/pc02_decisions.csv'
SOURCE = Path('sources/BABOK_Guide_v3.pdf')
ANCHORED = (PT16, DERIVED, CONTEXTS, CANDIDATES, PC02, SOURCE,
            Path('evidence/p24_receipt/evaluation_result.json'))


def replay(root):
    """Contrasta estados, contextos, productos y recibo histórico."""
    root = Path(root)
    registry = read_json(root / EVIDENCE / 'anchor_registry.json')
    anchors = registry['files']
    verify_inputs(root, anchors)
    checkpoint = read_json(root / 'checkpoint.json')
    derived = read_json(root / DERIVED)
    contexts = read_json(root / CONTEXTS)['units']
    report = recover_pt16(
        root / HISTORICAL, PT16.relative_to(HISTORICAL).as_posix(),
        anchors[PT16.as_posix()], root / SOURCE,
        anchors[SOURCE.as_posix()], registry['pt03_revision'], contexts,
    )
    if not report['pc03'] == checkpoint['pc03'] == derived['pc03']:
        raise ValueError('Methodological state mismatch')
    decisions = read_rows(root / PC02, 'span_id')
    pc02 = {key: row['decision'] for key, row in decisions.items()}
    if len(pc02) != len(decisions) or set(pc02) != set(report['pc03']):
        raise ValueError('PC02 coverage mismatch')
    exchange = derived['evaluation_exchange']
    verify_inputs(root / DERIVED.parent, {'evaluation_result.json':
                                         exchange['result_sha256']})
    if exchange['state'] != 'received_pending_adjudication':
        raise ValueError('Historical receipt state mismatch')
    candidates = read_json(root / CANDIDATES)
    for attempt in report['attempts']:
        candidate = candidates.get(attempt['unit_id'], {})
        attempt['available_candidate_attempt'] = candidate.get('attempt')
    return dict(**report, pc02=pc02,
                accepted_memory_count=checkpoint['accepted_memory_count'],
                evaluation_exchange=exchange)


def main():
    """Reproduce el informe en una salida nueva."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    write_json(args.output, replay(args.root))


if __name__ == '__main__':
    main()
