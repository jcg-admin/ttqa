"""Contratos de normalización Unicode y localización de origen."""

import unicodedata
from dataclasses import dataclass

FORMS = frozenset(('NFC', 'NFD', 'NFKC', 'NFKD'))


@dataclass(frozen=True)
class NormalizedText:
    """Representación derivada con intervalos conservadores de origen."""

    original: str
    text: str
    spans: tuple[tuple[int, int], ...]
    form: str
    coarse_mapping: bool = False

    def source_span(self, start: int, end: int) -> tuple[int, int]:
        """Recupera el intervalo conservador de un fragmento no vacío."""
        if (type(start) is not int or type(end) is not int
                or not 0 <= start < end <= len(self.text)):
            raise ValueError('Invalid normalized text interval')
        selected = self.spans[start:end]
        return min(a for a, _ in selected), max(b for _, b in selected)


def normalize_text(text: str, form: str = 'NFC') -> str:
    """Devuelve una representación Unicode derivada sin alterar la fuente."""
    if not isinstance(text, str):
        raise TypeError('Expected Unicode text')
    if not isinstance(form, str) or form not in FORMS:
        raise ValueError('Invalid Unicode normalization form')
    return unicodedata.normalize(form, text)


def _normalized_chunks(text: str, form: str):
    """Genera fragmentos con límites conservadores de normalización."""
    decomposition = 'NFKD' if form.startswith('NFK') else 'NFD'
    start = 0
    for index in range(1, len(text)):
        char = text[index]
        first = unicodedata.normalize(decomposition, char)[0]
        if unicodedata.combining(first):
            continue
        left = normalize_text(text[start:index], form)
        right = normalize_text(char, form)
        if normalize_text(left + right, form) != left + right:
            continue
        yield start, index, left
        start = index
    if text:
        yield start, len(text), normalize_text(text[start:], form)


def normalize_with_spans(text: str, form: str = 'NFC') -> NormalizedText:
    """Normaliza conservando intervalos conservadores de puntos de código."""
    target = normalize_text(text, form)
    chunks = []
    spans = []
    for start, end, chunk in _normalized_chunks(text, form):
        chunks.append(chunk)
        spans.extend([(start, end)] * len(chunk))
    # La igualdad global evita presentar límites inferidos como exactos.
    if ''.join(chunks) != target:
        return NormalizedText(text, target, ((0, len(text)),) * len(target),
                              form, True)
    return NormalizedText(text, target, tuple(spans), form)

def collapse_whitespace(text: str) -> str:
    """Conserva la semántica histórica de comparación de espacios."""
    return ' '.join(text.split())
