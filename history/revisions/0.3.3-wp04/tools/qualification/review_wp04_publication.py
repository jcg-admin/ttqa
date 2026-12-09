"""Revisa y republica WP04 después de un ajuste exclusivamente formal."""

import argparse
import ast
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

from tools.inspection.code_inventory import digest, verify_manifest
from tools.inspection.engineering_policy import inspect_source
from tools.inspection.publication import publish_tree
from tools.qualification.tool_probe import run_command


def read_json(path: Path):
    """Lee evidencia JSON."""
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path: Path, value) -> None:
    """Persiste la evidencia de revisión."""
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n',
                    encoding='utf-8')


def plan_text(source: str) -> str:
    """Recupera el literal del plan para comprobar su equivalencia."""
    for node in ast.walk(ast.parse(source)):
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == 'plan'
                and node.func.attr == 'write_text'):
            return ast.literal_eval(node.args[0])
    raise ValueError('Plan literal not found')


def main() -> None:
    """Preserva la revisión anterior y comprueba el nuevo ZIP."""
    parser = argparse.ArgumentParser(description='Review WP04 publication')
    parser.add_argument('previous', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root = Path.cwd()
    evidence = root / 'evidence/engineering/wp04'
    review = evidence / 'publication_review'
    old = (review / 'finalize_before.py.txt').read_text()
    new = (root / 'tools/qualification/finalize_wp04.py').read_text()
    plan = root / 'docs/engineering/wp06_preparation.md'
    if plan_text(old) != plan_text(new) or plan_text(new) != plan.read_text():
        raise ValueError('Formatting changed the linguistic plan')
    previous = args.previous.read_bytes()
    count = verify_manifest(previous)
    audit = {}
    for folder in ('tools/qualification', 'tests/qualification'):
        for path in sorted((root / folder).glob('*.py')):
            audit[path.relative_to(root).as_posix()] = inspect_source(
                path.read_text(encoding='utf-8'))
    stats = dict(Counter(item['rule'] for rows in audit.values()
                         for item in rows))
    if stats.get('line_over_99', 0) or stats.get('syntax_error', 0):
        raise ValueError('New code style verification failed')
    write_json(evidence / 'style_audit.json', audit)
    test = run_command([sys.executable, '-B', '-m', 'pytest', '-q',
                        '-p', 'no:cacheprovider', 'tests/inspection',
                        'tests/qualification'], timeout=180)
    if test['exit_code'] != 0:
        raise ValueError('Publication review regression failed')
    write_json(review / 'regression.json', test)
    write_json(review / 'review.json', {
        'previous_candidate_sha256': digest(previous),
        'previous_candidate_manifest_entries': count,
        'previous_finalizer_sha256': digest(old.encode('utf-8')),
        'finalizer_sha256': digest(new.encode('utf-8')),
        'plan_literal_exact_match': True, 'style_findings': stats,
        'reason': 'Formatting only; no new functional contract',
        'previous_candidate_embedded': False,
    })
    result = publish_tree(root, args.output, '0.3.3-wp04')
    # Verifica la preservación de todos los miembros originales de WP03.
    dispositions = read_json(evidence / 'parent_disposition.json')
    with zipfile.ZipFile(args.output) as archive:
        for row in dispositions:
            if digest(archive.read(row['target'])) != row['sha256']:
                raise ValueError(f'Parent mismatch: {row["path"]}')
    result.update({'parent_files_verified': len(dispositions),
                   'retained': sum(x['disposition'] == 'retained'
                                   for x in dispositions),
                   'historical': sum(x['disposition'] == 'historical'
                                     for x in dispositions),
                   'style_findings': stats, 'regression': test['stdout']})
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
