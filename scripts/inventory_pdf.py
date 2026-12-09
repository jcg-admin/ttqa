"""Ejecuta el inventario de un PDF en un directorio nuevo."""

import argparse
from pathlib import Path

from src.extraction.pdf import extract_inventory
from src.persistence.json_io import write_json


def inventory_pdf(source: Path, output: Path,
                  expected_sha256: str | None = None, *,
                  linguistic=None) -> dict:
    """Persiste la salida sin reemplazar el documento ni otras ejecuciones."""
    if output.exists() or output.is_symlink():
        raise FileExistsError(f'Output already exists: {output}')
    result = extract_inventory(source, expected_sha256)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'inventory.json', result)
    if linguistic is not None:
        from scripts.linguistic_review import review_inputs
        from src.persistence.integrity import file_digest

        spec = dict(linguistic)
        root = Path(spec['root']).resolve()
        if ((root / spec['source']).resolve() != source.resolve() or
                spec['identities'][spec['source']] !=
                result['identity']['sha256'] or spec.get('inputs')):
            raise ValueError('Review inventory source or input mismatch')
        name = (output / 'inventory.json').resolve().relative_to(root)
        spec['inputs'] = [name.as_posix()]
        spec['identities'] = {**spec['identities'], name.as_posix():
                              file_digest(output / 'inventory.json')}
        review_inputs(**spec, output=output / 'linguistic_review.json',
                      kind='inventory', language='en')
    return result


def main() -> None:
    """Recupera argumentos para la ejecución independiente del proyecto."""
    parser = argparse.ArgumentParser(description='Inventory a PDF')
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--expected-sha256')
    parser.add_argument('--linguistic-spec', type=Path)
    parser.add_argument('--linguistic-spec-sha256')
    args = parser.parse_args()
    try:
        from scripts.linguistic_review import load_review_spec

        spec = load_review_spec(args.linguistic_spec,
                                args.linguistic_spec_sha256)
        result = inventory_pdf(args.source, args.output,
                               args.expected_sha256, linguistic=spec)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
        parser.exit(1, f'PDF inventory failed: {error}\n')
    print(f"Pages: {len(result['pages'])}; blocks: {len(result['blocks'])}")


if __name__ == '__main__':
    main()
