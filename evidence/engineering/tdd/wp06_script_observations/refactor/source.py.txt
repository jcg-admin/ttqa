"""Auditoría ortográfica sin modificación del texto."""

import re
import unicodedata
from collections.abc import Iterable, Mapping
from contextlib import ExitStack
from pathlib import Path

from src.linguistics.tokenization import Token, tokenize


def audit_text(text, terms, checker, *, confusable=None, script=None):
    """Aplica exclusiones literales completas y consulta palabras NFC."""
    if (isinstance(terms, (str, bytes, bytearray, Mapping))
            or not isinstance(terms, Iterable)):
        raise ValueError('Invalid policy terms collection')
    terms = tuple(terms)
    if any(not isinstance(term, str) or not term.strip()
           for term in terms):
        raise ValueError('Invalid policy term')
    terms = sorted(set(terms), key=lambda term: (-len(term), term))
    spans = []
    if terms:
        pattern = re.compile(r'(?<!\w)(?:' + '|'.join(map(re.escape, terms))
                             + r')(?!\w)')
        for match in pattern.finditer(text):
            if any(unicodedata.category(text[i]).startswith('M')
                   for i in (match.start() - 1, match.end())
                   if 0 <= i < len(text)):
                continue
            spans.append(match)
    exclusions = [{'text': m.group(), 'start': m.start(), 'end': m.end(),
                   'status': 'experimental_policy_exclusion'} for m in spans]
    tokens = tokenize(text)
    records = []
    for token in tokens:
        excluded = any(m.start() <= token.start and token.end <= m.end()
                       for m in spans)
        status = ('policy_excluded' if excluded else
                  'recognized' if checker.spell(token.normalized) else
                  'review')
        records.append({'word': token.word, 'start': token.start,
                        'end': token.end, 'status': status})
    result = {'tokens': records, 'exclusions': exclusions}
    if confusable is not None:
        result['unicode_alerts'] = _visual_alerts(
            text, tokens, terms, confusable)
    if script is not None:
        result['script_alerts'] = _script_alerts(tokens, script)
    return result


def _visual_alerts(
    text: str, tokens: tuple[Token, ...], terms: list[str], compare,
) -> list[dict]:
    """Contrasta palabras y expresiones completas con sus intervalos."""
    alerts = []
    references = [(term, unicodedata.normalize('NFC', term), tokenize(term))
                  for term in terms]
    for index, token in enumerate(tokens):
        for term, normalized_term, parts in references:
            end = _comparison_end(text, tokens, index, term, parts)
            if end is None:
                continue
            original = text[token.start:end]
            normalized = unicodedata.normalize('NFC', original)
            if normalized == normalized_term:
                continue
            flags = compare(normalized, term)
            if flags:
                alerts.append({'word': original, 'start': token.start,
                               'end': end, 'reference': term,
                               'flags': flags})
    return alerts


def _comparison_end(
    text: str, tokens: tuple[Token, ...], index: int, term: str,
    parts: tuple[Token, ...],
) -> int | None:
    """Conserva separadores originales y evita construir frases ficticias."""
    if len(parts) <= 1:
        return tokens[index].end
    window = tokens[index:index + len(parts)]
    if (len(window) != len(parts) or parts[0].start != 0
            or parts[-1].end != len(term)):
        return None
    if any(text[a.end:b.start] != term[c.end:d.start]
           for a, b, c, d in zip(window, window[1:], parts, parts[1:])):
        return None
    return window[-1].end


def _script_alerts(tokens: tuple[Token, ...], script) -> list[dict]:
    """Observa mezclas de escrituras sin cambiar la clasificación léxica."""
    alerts = []
    for token in tokens:
        scripts = script(token.word)
        if len(scripts) > 1:
            alerts.append({'word': token.word, 'start': token.start,
                           'end': token.end, 'scripts': list(scripts),
                           'kind': 'mixed_primary_scripts'})
    return alerts


def target_fields(value, path=''):
    """Recupera campos de destino con localizadores JSON históricos."""
    if isinstance(value, dict):
        for key, item in value.items():
            escaped = key.replace('~', '~0').replace('/', '~1')
            child = f'{path}/{escaped}'
            if key in ('target', 'target_text') and isinstance(item, str):
                yield child, item
            else:
                yield from target_fields(item, child)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from target_fields(item, f'{path}/{index}')


def audit_files(root, policy, checker, *, icu_identity=None,
                dictionary_identity=None, output=None):
    """Audita y persiste opcionalmente sin compartir manejadores."""
    from src.persistence.json_io import write_json

    script_checks = policy.get('unicode_script_checks', False)
    if type(script_checks) is not bool:
        raise ValueError('Invalid script check setting')
    if script_checks and icu_identity is None:
        raise ValueError('Script checks require ICU')

    with ExitStack() as stack:
        if dictionary_identity is not None:
            from src.linguistics.hunspell import Hunspell

            if checker is not None:
                raise ValueError('Ambiguous dictionary configuration')
            dictionary_identity = _verify_dictionary(dictionary_identity)
            checker = stack.enter_context(Hunspell(
                Path(dictionary_identity['aff']['path']),
                Path(dictionary_identity['dic']['path'])))
        if checker is None:
            raise ValueError('Missing orthographic checker')
        compare = None
        if icu_identity is not None:
            from src.linguistics.icu_spoof import SpoofChecker

            compare = stack.enter_context(SpoofChecker(icu_identity))
        script = None
        if script_checks:
            from src.linguistics.icu_script import ScriptInspector

            script = ScriptInspector(compare.common)
        result = _audit_files(root, policy, checker, confusable=compare,
                              script=script)
        if compare is not None:
            result['unicode_engine'] = {'version': compare.version,
                                        'libraries': compare.identity}
            if script_checks:
                result['unicode_engine']['script_checks'] = True
        if dictionary_identity is not None:
            result['dictionary_identity'] = dictionary_identity
    if output is not None:
        write_json(output, result)
    return result


def _verify_dictionary(identity: dict) -> dict:
    """Comprueba la pareja léxica antes de crear un manejador propio."""
    from src.persistence.integrity import file_digest

    verified = {}
    for extension in ('aff', 'dic'):
        row = identity[extension]
        path = Path(row['path']).resolve(strict=True)
        if not path.is_file() or file_digest(path) != row['sha256']:
            raise ValueError(f'Dictionary identity mismatch: {extension}')
        verified[extension] = {**row, 'path': str(path)}
    return verified


def _audit_files(root, policy, checker, *, confusable=None, script=None):
    """Audita un conjunto explícito de archivos con identidad comprobada."""
    from collections import Counter

    from src.persistence.integrity import digest
    from src.persistence.json_io import decode_json
    from src.persistence.manifest import valid_member

    results = []
    seen = set()
    for item in policy['files']:
        name = item['path']
        if not valid_member(name) or name in seen:
            raise ValueError(f'Invalid audit member: {name}')
        seen.add(name)
        path = root / name
        if not path.resolve().is_relative_to(root.resolve()):
            raise ValueError(f'Audit member outside root: {name}')
        raw = path.read_bytes()
        if digest(raw) != item['sha256']:
            raise ValueError(f'Audit member hash mismatch: {name}')
        fields = []
        for locator, text in target_fields(decode_json(raw)):
            record = audit_text(text, policy['terms'], checker,
                                confusable=confusable, script=script)
            fields.append({'locator': locator,
                           'target_sha256': digest(text.encode('utf-8')),
                           **record})
        counts = Counter(token['status'] for field in fields
                         for token in field['tokens'])
        results.append({'file': name, 'sha256': digest(raw),
                        'fields': fields, 'counts': dict(counts)})
    review = Counter(token['word'] for item in results
                     for field in item['fields'] for token in field['tokens']
                     if token['status'] == 'review')
    suggestions = [{'word': word, 'occurrences': count,
                    'suggestions': checker.suggest(word)[:5]}
                   for word, count in review.most_common()]
    return {'policy': policy['policy'], 'files': results,
            'review_queue': suggestions}
