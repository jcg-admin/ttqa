"""Exporta y recibe expedientes de evaluación con anclajes explícitos."""

import argparse
import json
from pathlib import Path

from jsonschema.exceptions import ValidationError, SchemaError

from src.evaluation.exchange import export_contract
from src.evaluation.intake import receive_result
from src.persistence.json_io import read_json


def main():
    """Ejecuta los contratos computacionales de evaluación."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    export = commands.add_parser('export')
    for name in ('root', 'manifest', 'mapping', 'output'):
        export.add_argument(name, type=Path)
    export.add_argument('--anchor', required=True)
    receive = commands.add_parser('receive')
    receive.add_argument('profile', choices=('p24', 'batch'))
    for name in ('folder', 'result', 'output'):
        receive.add_argument(name, type=Path)
    receive.add_argument('--anchor', required=True)
    receive.add_argument('--schema-anchor')
    receive.add_argument('--mode', default='separate_ai_evaluation')
    receive.add_argument('--linguistic-review', type=Path)
    receive.add_argument('--review-anchor')
    args = parser.parse_args()
    try:
        if args.command == 'export':
            result = export_contract(args.root, args.manifest,
                                     read_json(args.mapping), args.output,
                                     args.anchor)
        else:
            result = receive_result(
                args.folder, args.result, args.output, profile=args.profile,
                anchor=args.anchor, schema_anchor=args.schema_anchor,
                mode=args.mode, linguistic_review=args.linguistic_review,
                review_anchor=args.review_anchor)
    except (ValidationError, SchemaError) as error:
        path = '/'.join(map(str, error.absolute_path))
        parser.exit(1, f'Schema validation failed at {path}: '
                    f'{error.validator}\n')
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Evaluation exchange failed: {error}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
