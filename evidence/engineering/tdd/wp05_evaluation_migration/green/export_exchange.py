"""Materializa contratos históricos mediante el exportador canónico."""

import argparse
import sys
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.evaluation.exchange import export_contract
from src.persistence.json_io import read_json

# Anclas recuperadas del expediente padre WP05-05 verificado.
ANCHORS = {
    '0.2.0': ('a538d8bfb9aa28d400e1b6d361c5e5425'
              '5201c7bb947b062b7b1dd852c0c38c8'),
    '0.3.0': ('72f85c3f8efbfc9e284b159c3ab2f6bb'
              'cf875a5b43fe4be1071ea78bbe0aaa5a'),
}


def export_exchange(root, revision, output):
    """Exporta una revisión histórica previamente autorizada."""
    root = Path(root)
    contract = root / 'exchange/batch-001/contracts' / revision
    return export_contract(root, contract / 'manifest.json',
                           read_json(contract / 'input_manifest.json'),
                           output, ANCHORS[revision])


def main():
    """Interfaz local de exportación compatible."""
    parser = argparse.ArgumentParser()
    parser.add_argument('revision', choices=sorted(ANCHORS))
    parser.add_argument('output', type=Path)
    parser.add_argument('--root', type=Path,
                        default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print(export_exchange(args.root, args.revision, args.output))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'Exchange export failed: {error}\n')


if __name__ == '__main__':
    main()
