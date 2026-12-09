"""Controles estáticos acotados y contratos de evidencia de ingeniería."""

import ast
import hashlib
from pathlib import Path, PurePosixPath


def inspect_source(source: str) -> list[dict]:
    """Identifica hallazgos verificables sin ejecutar el código Python."""
    findings = []
    for number, line in enumerate(source.splitlines(), 1):
        rules = []
        if len(line) > 99:
            rules.append('line_over_99')
        elif len(line) > 79:
            rules.append('line_over_79')
        if '\t' in line[:len(line) - len(line.lstrip())]:
            rules.append('indent_tab')
        if line.rstrip() != line:
            rules.append('trailing_space')
        findings.extend({'rule': rule, 'line': number} for rule in rules)
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        findings.append({'rule': 'syntax_error', 'line': error.lineno})
        return findings
    for node in ast.walk(tree):
        declarations = (ast.Module, ast.ClassDef, ast.FunctionDef,
                        ast.AsyncFunctionDef)
        if isinstance(node, declarations) and not ast.get_docstring(node):
            findings.append({'rule': 'missing_docstring',
                             'line': getattr(node, 'lineno', 1),
                             'symbol': getattr(node, 'name', '<module>')})
    return findings


def check_reference(root: Path, reference: dict) -> str | None:
    """Comprueba una referencia confinada y su identidad SHA-256."""
    if not isinstance(reference, dict):
        return 'invalid_reference'
    path = reference.get('path')
    if not isinstance(path, str) or not path or '\\' in path:
        return 'unsafe_path'
    relative = PurePosixPath(path)
    if relative.is_absolute() or '..' in relative.parts:
        return 'unsafe_path'
    target = root / relative
    if not target.resolve().is_relative_to(root.resolve()):
        return 'unsafe_path'
    if not target.is_file():
        return 'missing_reference'
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if actual != reference.get('sha256'):
        return 'hash_mismatch'
    return None


def validate_cycle(root: Path, cycle: dict) -> list[str]:
    """Valida etapas, códigos de salida y huellas, no el juicio funcional."""
    errors = []
    stages = cycle.get('stages', [])
    if not isinstance(stages, list) or any(
        not isinstance(stage, dict) for stage in stages
    ):
        return ['invalid_stage_order']
    stage_names = [stage.get('stage') for stage in stages]
    if stage_names != ['red', 'green', 'refactor']:
        return ['invalid_stage_order']
    for key in ('requirement_id', 'red_reason', 'environment', 'review'):
        if not isinstance(cycle.get(key), str) or not cycle[key].strip():
            errors.append('missing_metadata')
    for stage in stages:
        code = stage.get('exit_code')
        if type(code) is not int or (code == 0) == (stage['stage'] == 'red'):
            errors.append('invalid_exit_code')
        for kind in ('source', 'test', 'log'):
            error = check_reference(root, stage.get(kind))
            if error:
                errors.append(error)
    return errors
