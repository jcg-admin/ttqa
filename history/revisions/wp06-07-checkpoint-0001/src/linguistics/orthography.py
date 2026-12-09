"""Auditoría ortográfica sin modificación del texto."""

import re
import unicodedata
from collections.abc import Iterable, Mapping

from src.linguistics.tokenization import tokenize


def audit_text(text, terms, checker, *, confusable=None):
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
        alerts = []
        for token in tokens:
            for term in terms:
                if token.normalized == unicodedata.normalize('NFC', term):
                    continue
                flags = confusable(token.normalized, term)
                if flags:
                    alerts.append({'word': token.word, 'start': token.start,
                                   'end': token.end, 'reference': term,
                                   'flags': flags})
        result['unicode_alerts'] = alerts
    return result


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


def audit_files(root, policy, checker):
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
            record = audit_text(text, policy['terms'], checker)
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
