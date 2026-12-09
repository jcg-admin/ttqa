"""Reproduce la auditoría y la cualificación sin ZIP históricos externos."""

import argparse
from collections import Counter
from pathlib import Path

from src.linguistics.hunspell import Hunspell
from src.linguistics.orthography import audit_files
from src.persistence.json_io import read_json, write_json
from tools.qualify_es_mx import qualify


def replay(root: Path, output: Path) -> dict:
    """Verifica resultados completos y persiste una ejecución nueva."""
    root = root.resolve()
    output.mkdir(parents=True, exist_ok=False)
    policy = read_json(root / 'production/orthography_policy.json')
    dictionary = root / 'resources/expanded'
    with Hunspell(dictionary / 'es_MX.aff',
                  dictionary / 'es_MX.dic') as handle:
        actual = audit_files(root, policy, handle)
    expected = read_json(root / 'evidence/orthographic_audit.json')
    # qualify conserva sus rutas de recursos relativas al propio expediente.
    if root != Path(__file__).resolve().parents[2]:
        raise ValueError('Run qualification from the requested project tree')
    qualification = qualify()
    reference = read_json(root / 'evidence/qualification.json')
    write_json(output / 'audit.json', actual)
    write_json(output / 'qualification.json', qualification)
    counts = sum((Counter(row['counts']) for row in actual['files']),
                 Counter())
    result = {'audit_equal': actual == expected,
              'qualification_equal': qualification == reference,
              'counts': dict(counts), 'files': len(actual['files']),
              'review_unique': len(actual['review_queue']),
              'checks': {name: {'matched': value['matched'],
                                'total': len(value['cases'])}
                         for name, value in qualification.items()}}
    write_json(output / 'summary.json', result)
    if not result['audit_equal'] or not result['qualification_equal']:
        raise ValueError('Historical linguistic regression mismatch')
    return result


def main() -> None:
    """Ejecuta controles con un directorio de resultados nuevo."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(replay(Path(__file__).resolve().parents[2], args.output))


if __name__ == '__main__':
    main()
