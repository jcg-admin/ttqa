"""Localiza candidatos históricos de normalización sin ejecutar sus fuentes."""

import argparse
import re
from pathlib import Path

from src.persistence.integrity import file_digest
from src.persistence.json_io import write_json
from tools.inspection.code_inventory import inventory, source_text

LANGUAGES = ('python', 'python_stub', 'c', 'c_header', 'shell')
PATTERN = re.compile(
    r'\b(?:unicodedata|uconv|unorm2_\w+|def normaliz\w*|'
    r'ud\.normalize|\.normalize\s*\()'
)


def recover(parent: Path, output: Path) -> dict:
    """Registra los candidatos léxicos y sus localizadores recuperables."""
    entries, issues = inventory(parent.read_bytes(), parent.name)
    rows = []
    inspected = 0
    for entry in entries:
        if entry.language not in LANGUAGES:
            continue
        inspected += 1
        text = (source_text(entry.data)
                if entry.language.startswith('python')
                else entry.data.decode('utf-8', errors='replace'))
        matches = [{'line': i, 'text': line}
                   for i, line in enumerate(text.splitlines(), 1)
                   if PATTERN.search(line)]
        if matches:
            rows.append({'path': entry.path, 'sha256': entry.sha256,
                         'matches': matches})
    result = {
        'parent_sha256': file_digest(parent),
        'inspected_source_occurrences': inspected,
        'matches': rows, 'issues': issues,
        'scope': ('Lexical candidates, not proof of functional equivalence; '
                  'archived originals preserved.'),
    }
    write_json(output, result)
    return result


def main() -> None:
    """Recibe un expediente identificado y una salida nueva."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = recover(args.parent, args.output)
    print(result['inspected_source_occurrences'], len(result['matches']))


if __name__ == '__main__':
    main()
