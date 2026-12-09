"""Recupera paquetes contextuales con entradas y revisiones explícitas."""

import argparse
from pathlib import Path

from src.context.recovery import recover_packages
from src.persistence.json_io import write_json


def main() -> None:
    """Ejecuta el contrato sin sustituir una evidencia previa."""
    parser = argparse.ArgumentParser(description='Recover context packages')
    parser.add_argument('root', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--checkpoint-sha256', required=True)
    parser.add_argument('--variant-path', type=Path)
    parser.add_argument('--variant-sha256')
    parser.add_argument('--linguistic-spec', type=Path)
    parser.add_argument('--linguistic-spec-sha256')
    args = parser.parse_args()
    try:
        result = recover_packages(
            args.root, args.source,
            checkpoint_sha256=args.checkpoint_sha256,
            variant_path=args.variant_path,
            variant_sha256=args.variant_sha256)
        from scripts.linguistic_review import load_review_spec, review_inputs

        spec = load_review_spec(args.linguistic_spec,
                                args.linguistic_spec_sha256)
        if spec is not None:
            result['linguistic_review'] = review_inputs(
                **spec, output=None, kind='candidate', language='es-MX',
                contexts=result)
        write_json(args.output, result)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
        parser.exit(1, f'Context recovery failed: {error}\n')


if __name__ == '__main__':
    main()
