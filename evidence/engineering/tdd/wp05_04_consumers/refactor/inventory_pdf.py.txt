"""Ejecuta el inventario de un PDF en un directorio nuevo."""

import argparse
from pathlib import Path

from src.extraction.pdf import extract_inventory
from src.persistence.json_io import write_json


def inventory_pdf(source: Path, output: Path,
                  expected_sha256: str | None = None) -> dict:
    """Persiste la salida sin reemplazar el documento ni otras ejecuciones."""
    if output.exists() or output.is_symlink():
        raise FileExistsError(f'Output already exists: {output}')
    result = extract_inventory(source, expected_sha256)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'inventory.json', result)
    return result


def main() -> None:
    """Recupera argumentos para la ejecución independiente del proyecto."""
    parser = argparse.ArgumentParser(description='Inventory a PDF')
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--expected-sha256')
    args = parser.parse_args()
    try:
        result = inventory_pdf(args.source, args.output,
                               args.expected_sha256)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f'PDF inventory failed: {error}\n')
    print(f"Pages: {len(result['pages'])}; blocks: {len(result['blocks'])}")


if __name__ == '__main__':
    main()
