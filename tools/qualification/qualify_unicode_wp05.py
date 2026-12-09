"""Contrasta la representación derivada con ICU y el inventario original."""

import argparse
import itertools
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path

from src.normalization.unicode import normalize_with_spans, normalize_text
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json, write_json

FORMS = ('NFC', 'NFD', 'NFKC', 'NFKD')


def native_results(values: list[str], form: str) -> list[str]:
    """Invoca ICU con separadores comprobables y sin interpretar comandos."""
    if any('\0' in text for text in values):
        raise ValueError('NUL delimiter occurs in source text')
    command = ['uconv', '-f', 'UTF-8', '-t', 'UTF-8', '-x', f'Any-{form}']
    process = subprocess.run(command, input='\0'.join(values).encode(),
                             capture_output=True, check=True, timeout=90)
    result = process.stdout.decode('utf-8').split('\0')
    if len(result) != len(values):
        raise ValueError('ICU block boundary mismatch')
    return result


def check_mapping(result) -> list[dict]:
    """Verifica partición y contenido de cada intervalo conservador."""
    if len(result.spans) != len(result.text):
        raise ValueError('Mapping length mismatch')
    start_source = start_target = 0
    changes = []
    for span, occurrences in itertools.groupby(result.spans):
        count = sum(1 for _ in occurrences)
        a, b = span
        end_target = start_target + count
        if a != start_source or not a < b <= len(result.original):
            raise ValueError('Mapping source coverage mismatch')
        original = result.original[a:b]
        normalized = result.text[start_target:end_target]
        if normalize_text(original, result.form) != normalized:
            raise ValueError('Mapped fragment content mismatch')
        if original != normalized:
            changes.append({'source_span': [a, b],
                            'normalized_span': [start_target, end_target]})
        start_source, start_target = b, end_target
    if (start_source != len(result.original)
            or start_target != len(result.text)):
        raise ValueError('Mapping coverage mismatch')
    return changes


def fixture_population() -> list[str]:
    """Recupera casos canónicos, compatibles y un carácter posterior."""
    alphabet = ['a', 'é', '\u0301', '\u0323', '\u1100', '\u1161',
                '\u11a8', 'ﬁ', '\u0344', '\u0f73', '😀']
    values = [''.join(pair) for pair in itertools.product(alphabet, repeat=2)]
    values += ['', 'Me\u0301xico', 'q\u0307\u0323x', 'x각y',
               'ﬁ ① ² ㎏ ™', 'a\u00a0b', 'paypal', 'pаypal',
               '\U0001ccf0', 'á ñ ü', '😀é', 'ＡＢＣ']
    return list(dict.fromkeys(values))


def qualify(inventory: Path, output: Path) -> dict:
    """Comprueba la población original sin reescribirla ni normalizarla."""
    blocks = read_json(inventory)
    original = [row['text'] for row in blocks]
    rows = [{'id': row['id'], 'page': row['page'],
             'source_sha256': row['sha256'], 'characters': len(row['text']),
             'forms': {}} for row in blocks]
    if len({row['id'] for row in rows}) != len(rows):
        raise ValueError('Duplicate block identity')
    for row, value in zip(rows, original):
        if digest(value.encode()) != row['source_sha256']:
            raise ValueError(f'Source hash mismatch: {row["id"]}')
    fixtures = fixture_population()
    fixture_rows = [{'source': text, 'forms': {}} for text in fixtures]
    summaries = {}
    for form in FORMS:
        native = native_results(original + fixtures, form)
        counts = Counter()
        for row, source, independent in zip(rows, original, native):
            result = normalize_with_spans(source, form)
            changed_groups = check_mapping(result)
            if result.text != normalize_text(source, form):
                raise ValueError(f'Normalization mismatch: {row["id"]}')
            changed = result.text != source
            equal = result.text == independent
            counts.update({'blocks': 1, 'changed': int(changed),
                           'unchanged': int(not changed),
                           'icu_matches': int(equal),
                           'icu_mismatches': int(not equal),
                           'coarse_mappings': int(result.coarse_mapping),
                           'source_characters': len(source),
                           'normalized_characters': len(result.text),
                           'changed_groups': len(changed_groups)})
            row['forms'][form] = {
                'sha256': digest(result.text.encode()),
                'characters': len(result.text), 'changed': changed,
                'changed_groups': changed_groups,
                'coarse_mapping': result.coarse_mapping,
                'icu_match': equal,
            }
            if not equal:
                row['forms'][form]['icu_sha256'] = digest(independent.encode())
        for row, source, independent in zip(fixture_rows, fixtures,
                                            native[len(original):]):
            result = normalize_with_spans(source, form)
            check_mapping(result)
            equal = result.text == independent
            row['forms'][form] = {'normalized': result.text,
                                  'icu': independent, 'icu_match': equal,
                                  'spans': result.spans,
                                  'coarse_mapping': result.coarse_mapping}
            counts['fixture_matches'] += int(equal)
            counts['fixture_mismatches'] += int(not equal)
        summaries[form] = dict(counts)
    version = subprocess.run(['uconv', '--version'], capture_output=True,
                             check=True, text=True, timeout=10)
    icuinfo = subprocess.run(['icuinfo'], capture_output=True,
                             check=True, text=True, timeout=10)
    report = {
        'inventory_sha256': file_digest(inventory),
        'blocks': len(rows), 'fixtures': len(fixture_rows),
        'python_unicode_version': unicodedata.unidata_version,
        'icu_version': (version.stdout + version.stderr).strip(),
        'icuinfo': icuinfo.stdout,
        'scope': 'Original physical block text and controlled fixtures',
        'forms': summaries, 'records': rows, 'fixture_records': fixture_rows,
        'offset_unit': 'Python Unicode code points, half-open intervals',
        'semantic_acceptance': False,
    }
    write_json(output, report)
    return {key: value for key, value in report.items()
            if key not in ('records', 'fixture_records', 'icuinfo')}


def main() -> None:
    """Ejecuta los controles en una salida nueva y explícita."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(qualify(args.inventory, args.output))


if __name__ == '__main__':
    main()
