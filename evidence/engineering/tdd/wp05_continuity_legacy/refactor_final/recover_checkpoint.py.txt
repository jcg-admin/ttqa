"""Punto de entrada para recuperar y continuar un checkpoint autorizado."""

import argparse
import json
import sys
from pathlib import Path

from src.continuity.checkpoint import persist_transition
from src.persistence.integrity import file_digest


def main():
    """Ejecuta una transición de continuidad con una identidad externa."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('checkpoint')
    parser.add_argument('output')
    for name in ('anchor', 'project', 'source-sha256', 'revision',
                 'product', 'status'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    try:
        result = persist_transition(
            args.root, args.checkpoint, args.anchor, args.project,
            args.source_sha256, args.revision, args.product,
            args.status, args.output,
        )
        print(json.dumps({'sha256': file_digest(args.root / args.output),
                          'sequence': result['sequence'],
                          'path': args.output}))
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f'Checkpoint recovery failed: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
