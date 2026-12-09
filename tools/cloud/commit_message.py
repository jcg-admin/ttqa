"""Comprueba las convenciones mecánicas de mensajes Git de TTQA."""

import argparse
from pathlib import Path
import re


def violations(message: str) -> list[str]:
    """Devuelve los identificadores de las reglas incumplidas."""
    lines = message.splitlines()
    subject = lines[0] if lines else ''
    body = lines[2:]
    failures = []
    if not subject.strip():
        failures.append('subject')
    elif not subject[0].isupper():
        failures.append('capitalization')
    if len(subject) > 50:
        failures.append('subject_length')
    if subject.endswith('.'):
        failures.append('period')
    if re.match(r'^[A-Za-z]+(?:\([^)]*\))?!?:\s', subject):
        failures.append('conventional')
    if len(lines) < 2 or lines[1]:
        failures.append('separator')
    if not any(line.strip() for line in body):
        failures.append('body')
    if any(len(line) > 72 for line in body):
        failures.append('body_length')
    assistant_credit = re.compile(
        r'^\s*co-authored-by:.*\b'
        r'(claude|codex|chatgpt|copilot|gemini|openai)\b',
        re.IGNORECASE,
    )
    if any(assistant_credit.match(line) for line in body):
        failures.append('assistant_credit')
    return failures


def main() -> int:
    """Comprueba el archivo de mensaje y devuelve un código de salida Git."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('message', type=Path)
    args = parser.parse_args()
    failures = violations(args.message.read_text(encoding='utf-8'))
    for failure in failures:
        print(f'Commit message rule failed: {failure}')
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())
