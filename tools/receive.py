"""Recibe resultados Batch-001 mediante la implementación canónica."""

import argparse
import json
import sys
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from jsonschema import ValidationError

from src.evaluation.intake import DIMENSIONS, receive_result, validate_batch
from src.persistence.integrity import digest as sha


def validate(folder, result, allow_synthetic=False, *, expected_sha256):
    """Valida un objeto histórico con un ancla externa obligatoria."""
    return validate_batch(Path(folder), json.dumps(result).encode('utf-8'),
                          expected_sha256, synthetic=allow_synthetic)


def main():
    """Recibe bytes exactos y registra un recibo sin adjudicación."""
    parser = argparse.ArgumentParser()
    for name in ('exchange', 'result', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--anchor', required=True)
    args = parser.parse_args()
    try:
        receipt = receive_result(args.exchange, args.result, args.output,
                                 profile='batch', anchor=args.anchor)
        print(json.dumps(receipt, ensure_ascii=False))
    except (OSError, ValueError, KeyError, ValidationError) as error:
        parser.exit(1, f'Evaluation intake failed: {error}\n')


if __name__ == '__main__':
    main()
