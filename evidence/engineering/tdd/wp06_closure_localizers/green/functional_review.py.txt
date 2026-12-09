"""Evidencia léxica y tipográfica derivada con localizadores originales."""
import re
import unicodedata
from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from src.linguistics.hunspell import Hunspell
from src.linguistics.icu_script import ScriptInspector
from src.linguistics.tokenization import tokenize
from src.persistence.integrity import digest, file_digest

PATTERNS = 'rla-es-master/separacion/hyph_es.dic'
PATTERN_SHA = (
    'a95be7365a482b930ade0ff54d413cd24357ade97cefd434b704286eda828d71')
AFF_SHA = 'd966cb748e4a688ed75ec84b50c0835ac438e5325ee4fce703a093794f9cba7e'
DIC_SHA = 'ad8b55c780666986eee038cc6f290e88779058429d77cb73f312d6daad584d08'
TH_DATA = 'ee0b7ad7dfede636aa5d5509cbbcbab59bef4cb8cbdff01f9528b15bd139b889'
TH_INDEX = '44623135f167e1a53a4b5295128032648d8aca14e7d49584f745b2550e3b4d87'
# Solo espacios horizontales y un salto físico dentro de un bloque.
SEPARATOR = re.compile(r'[^\S\r\n\v\f\x85\u2028\u2029]*'
                       r'(?:\r?\n[^\S\r\n\v\f\x85\u2028\u2029]*)?')
LINE_BREAK = re.compile(r'-[^\S\r\n\v\f\x85\u2028\u2029]*'
                        r'\r?\n[^\S\r\n\v\f\x85\u2028\u2029]*')


class ReviewResources:
    """Abre recursos cualificados sin compartir estado de proyecto."""

    def __init__(self, root, *, hunspell_identity=None):
        """Recibe la ubicación explícita de los recursos compartidos."""
        self.root = Path(root)
        self.hunspell_identity = hunspell_identity
        self.stack = None

    def __enter__(self):
        """Comprueba identidades antes de consumir los recursos."""
        import pyphen

        if self.stack is not None:
            raise RuntimeError('Resources already open')
        with ExitStack() as stack:
            aff = self.root / 'expanded/es_MX.aff'
            dic = self.root / 'expanded/es_MX.dic'
            if file_digest(aff) != AFF_SHA or file_digest(dic) != DIC_SHA:
                raise ValueError('Dictionary identity mismatch')
            with ZipFile(self.root / 'rla-es-master.zip') as archive:
                patterns = archive.read(PATTERNS)
                data = self._member(archive, 'th_es_v2.dat', TH_DATA)
                index = self._member(archive, 'th_es_v2.idx', TH_INDEX)
            if digest(patterns) != PATTERN_SHA:
                raise ValueError('Pattern identity mismatch')
            temporary = Path(stack.enter_context(TemporaryDirectory()))
            path = temporary / 'hyph_es.dic'
            path.write_bytes(patterns)
            self.patterns = pyphen.Pyphen(filename=path, left=2, right=2,
                                          cache=False)
            self.thesaurus = self._parse_thesaurus(data, index)
            self.hunspell = stack.enter_context(Hunspell(
                aff, dic, library_identity=self.hunspell_identity))
            self.stack = stack.pop_all()
        return self

    def __exit__(self, *exc):
        """Libera los manejadores y archivos temporales."""
        self.stack.close()
        self.stack = None

    @staticmethod
    def _member(archive, name, expected):
        """Lee exclusivamente el miembro de identidad cualificada."""
        paths = [p for p in archive.namelist() if p.endswith('/' + name)]
        if len(paths) != 1:
            raise ValueError('Missing or ambiguous thesaurus member')
        content = archive.read(paths[0])
        if digest(content) != expected:
            raise ValueError('Thesaurus identity mismatch')
        return content

    @staticmethod
    def _parse_thesaurus(data, index):
        """Indexa agrupaciones originales por desplazamiento de bytes."""
        encoding, count, *rows = index.decode('latin-1').splitlines()
        if encoding != 'ISO8859-1' or int(count) != len(rows):
            raise ValueError('Invalid thesaurus index')
        result = {}
        for row in rows:
            word, offset = row.rsplit('|', 1)
            offset = int(offset)
            if (word in result or not 0 < offset < len(data)
                    or data[offset-1:offset] != b'\n'):
                raise ValueError('Invalid thesaurus entry offset')
            end = data.index(b'\n', offset)
            header, group_count = data[offset:end].decode('latin-1').rsplit(
                '|', 1)
            if header != word:
                raise ValueError('Invalid thesaurus entry identity')
            groups = []
            for _ in range(int(group_count)):
                start = end + 1
                end = data.find(b'\n', start)
                if end == -1:
                    end = len(data)
                group = data[start:end].decode('latin-1').split('|')
                if len(group) < 2:
                    raise ValueError('Truncated thesaurus entry')
                groups.append(tuple(group))
            result[word] = tuple(groups)
        return result


def _windows(text, tokens, length):
    """Recupera ventanas contiguas sin cruzar puntuación o párrafos."""
    for index in range(len(tokens) - length + 1):
        window = tokens[index:index + length]
        if all(SEPARATOR.fullmatch(text[a.end:b.start])
               for a, b in zip(window, window[1:])):
            yield window


def _location(text, start, end):
    """Representa un intervalo original de puntos de código."""
    return {'start': start, 'end': end, 'original': text[start:end]}


def _word_boundary(text, start, end):
    """Rechaza subcadenas dentro de palabras o identificadores."""
    return all(not (text[i].isalnum() or text[i] == '_'
                    or unicodedata.category(text[i]).startswith('M'))
               for i in (start - 1, end) if 0 <= i < len(text))


def _matches(text, tokens, terms, *, confusable=None):
    """Busca designaciones completas conservando separadores originales."""
    result = []
    for term in sorted(set(terms)):
        parts = tokenize(term)
        if not parts or parts[0].start or parts[-1].end != len(term):
            # No se transforma una designación con puntuación de borde.
            continue
        for index in range(len(tokens) - len(parts) + 1):
            window = tokens[index:index + len(parts)]
            gaps = zip(window, window[1:], parts, parts[1:])
            if not all(
                text[a.end:b.start] == term[c.end:d.start]
                or (SEPARATOR.fullmatch(term[c.end:d.start])
                    and SEPARATOR.fullmatch(text[a.end:b.start]))
                for a, b, c, d in gaps
            ):
                continue
            start, end = window[0].start, window[-1].end
            if not _word_boundary(text, start, end):
                continue
            same = all(a.normalized == b.normalized
                       for a, b in zip(window, parts))
            record = {**_location(text, start, end), 'term': term}
            if same and confusable is None:
                result.append({**record, 'status': 'lexical_match_only'})
            elif not same and confusable is not None:
                # Se usan los separadores de la referencia solo para comparar.
                candidate = window[0].normalized
                for a, b, token in zip(parts, parts[1:], window[1:]):
                    candidate += term[a.end:b.start] + token.normalized
                flags = confusable(candidate, term)
                if flags:
                    result.append({**record, 'flags': flags,
                                   'status': 'visual_alert_only'})
    return sorted(result, key=lambda row: (row['start'], row['end'],
                                           row['term']))


def _protected(start, end, matches):
    """Identifica cualquier intersección con designaciones protegidas."""
    return any(start < m['end'] and end > m['start'] for m in matches)


def _roots(word, resources):
    """Recupera raíces observadas; no presupone un lema semántico."""
    return sorted(set(resources.hunspell.stem(word)))


def _typography(token, resources):
    """Transforma límites de patrón a límites conservadores de origen."""
    spans = token.representation.spans
    positions = []
    if not token.representation.coarse_mapping:
        for position in resources.patterns.positions(token.normalized):
            if (0 < position < len(spans)
                    and spans[position-1][1] == spans[position][0]):
                positions.append(token.start + spans[position][0])
    return positions


def review_block(block, language, protected_terms, resources, *,
                 confusable=None):
    """Produce observaciones sin reconstruir ni modificar el bloque."""
    text = block['text']
    if digest(text.encode()) != block['sha256']:
        raise ValueError('Block identity mismatch')
    if language not in ('en', 'es-MX'):
        raise ValueError('Explicit supported language required')
    if language == 'es-MX' and resources is None:
        raise ValueError('Spanish review requires qualified resources')
    tokens = tokenize(text)
    matches = _matches(text, tokens, protected_terms)
    result = {'block_id': block['id'], 'page': block['page'],
              'source_sha256': block['sha256'], 'term_matches': matches,
              'line_breaks': [], 'typography': [], 'morphology': []}
    if confusable is not None:
        result['visual_alerts'] = _matches(
            text, tokens, protected_terms, confusable=confusable)
        scripts = ScriptInspector(confusable.common)
        result['script_alerts'] = []
        for token in tokens:
            names = scripts(token.word)
            if len(names) > 1:
                result['script_alerts'].append({
                    **_location(text, token.start, token.end),
                    'scripts': list(names)})
    for left, right in zip(tokens, tokens[1:]):
        if not LINE_BREAK.fullmatch(text[left.end:right.start]):
            continue
        joined = left.normalized + right.normalized
        spanish = (language == 'es-MX' and not
                   _protected(left.start, right.end, matches))
        result['line_breaks'].append({
            **_location(text, left.start, right.end),
            'separator': _location(text, left.end, right.start),
            'joined': joined, 'retained': left.normalized + '-' +
            right.normalized, 'decision': 'unresolved',
            'pattern_support': (len(left.normalized) in
                                resources.patterns.positions(joined)
                                if spanish else None),
            'joined_recognized': (resources.hunspell.spell(joined)
                                  if spanish else None)})
    if language == 'es-MX':
        for token in tokens:
            if _protected(token.start, token.end, matches):
                continue
            location = _location(text, token.start, token.end)
            positions = _typography(token, resources)
            if positions:
                result['typography'].append({**location,
                                             'positions': positions})
            result['morphology'].append({
                **location, 'roots': _roots(token.normalized, resources),
                'analysis': resources.hunspell.analyze(token.normalized),
                'status': 'lexical_evidence_only'})
    return result


def _term_candidates(blocks, reports, terms, resources):
    """Recupera designaciones por ventanas de raíces, nunca por sinónimos."""
    result = []
    for block, report in zip(blocks, reports):
        text = block['text']
        tokens = tokenize(text)
        observed = {r['start']: set(r['roots'])
                    for r in report['morphology']}
        for concept, designation in sorted(terms.items()):
            parts = tokenize(designation)
            if (not parts or parts[0].start or parts[-1].end !=
                    len(designation) or not all(SEPARATOR.fullmatch(
                        designation[a.end:b.start])
                        for a, b in zip(parts, parts[1:]))):
                continue
            roots = [set(_roots(t.normalized, resources)) for t in parts]
            for window in _windows(text, tokens, len(parts)):
                if (_word_boundary(text, window[0].start, window[-1].end)
                        and all(observed.get(t.start, set()) & r
                                for t, r in zip(window, roots))):
                    result.append({
                        'block_id': block['id'], 'concept_id': concept,
                        'designation': designation,
                        **_location(text, window[0].start, window[-1].end),
                        'status': 'lexical_candidate_only'})
    return result


def _context_candidates(reports):
    """Recupera hasta tres bloques por raíces compartidas observadas."""
    roots_by_block = {}
    inverted = defaultdict(set)
    for report in reports:
        name = report['block_id']
        roots = {root for r in report['morphology'] for root in r['roots']
                 if len(root) > 2}
        roots_by_block[name] = roots
        for root in roots:
            inverted[root].add(name)
    result = []
    for name, roots in roots_by_block.items():
        related = defaultdict(set)
        for root in roots:
            for target in inverted[root] - {name}:
                related[target].add(root)
        order = sorted(related, key=lambda k: (-len(related[k]), k))
        for target in order[:3]:
            result.append({'source_block': name, 'target_block': target,
                           'shared_roots': sorted(related[target]),
                           'status': 'lexical_candidate_only'})
    return result


def review_project(project_id, source_sha256, blocks, language,
                   protected_terms, terms, resources, *, thesaurus_queries=(),
                   confusable=None):
    """Construye evidencia derivada exclusivamente del proyecto recibido."""
    if not project_id or not re.fullmatch('[0-9a-f]{64}', source_sha256):
        raise ValueError('Invalid project or source identity')
    blocks = list(blocks)
    if len({row['id'] for row in blocks}) != len(blocks):
        raise ValueError('Duplicate block identity')
    if thesaurus_queries and resources is None:
        raise ValueError('Thesaurus queries require qualified resources')
    reports = [review_block(row, language, protected_terms, resources,
                            confusable=confusable) for row in blocks]
    return {'project_id': project_id, 'source_sha256': source_sha256,
            'language': language, 'blocks': reports,
            'resource_sha256': {'aff': AFF_SHA, 'dic': DIC_SHA,
                                'patterns': PATTERN_SHA,
                                'thesaurus_data': TH_DATA,
                                'thesaurus_index': TH_INDEX}
            if resources is not None else {},
            'terminology_candidates': _term_candidates(
                blocks, reports, terms, resources) if language == 'es-MX'
            else [],
            'context_candidates': _context_candidates(reports),
            'thesaurus': {q: [list(g) for g in resources.thesaurus.get(q, ())]
                          for q in thesaurus_queries},
            'status': 'auxiliary_evidence_not_acceptance'}


def reconstruct_preview(block, report, decisions):
    """Aplica decisiones explícitas a una vista derivada, nunca a la fuente."""
    text = block['text']
    if (digest(text.encode()) != block['sha256']
            or report['source_sha256'] != block['sha256']
            or report['block_id'] != block['id']):
        raise ValueError('Reconstruction identity mismatch')
    # Se recuperan los límites desde la fuente, no desde texto propuesto.
    tokens = tokenize(text)
    observed = {(a.start, b.end): (a.end, b.start)
                for a, b in zip(tokens, tokens[1:])
                if LINE_BREAK.fullmatch(text[a.end:b.start])}
    candidates = {(r['start'], r['end']) for r in report['line_breaks']}
    if candidates != observed.keys():
        raise ValueError('Reconstruction candidate mismatch')
    selected = {}
    removed = set()
    for row in decisions:
        span = row['start'], row['end']
        choice = row['choice']
        if (span not in observed or span in selected
                or choice not in ('joined', 'retained')):
            raise ValueError('Invalid or duplicate reconstruction decision')
        start, end = observed[span]
        removed.update(range(start + (choice == 'retained'), end))
        selected[span] = choice
    offsets = [i for i in range(len(text)) if i not in removed]
    derived = ''.join(text[i] for i in offsets)
    return {'text': derived, 'source_sha256': block['sha256'],
            'derived_sha256': digest(derived.encode()),
            'source_offsets': offsets, 'removed_offsets': sorted(removed),
            'decisions': [{'start': a, 'end': b, 'choice': choice}
                          for (a, b), choice in sorted(selected.items())],
            'unresolved': len(candidates) - len(selected),
            'status': 'derived_preview_not_acceptance'}
