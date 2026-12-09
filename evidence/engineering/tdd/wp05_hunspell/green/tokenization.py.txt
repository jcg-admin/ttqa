"""Representación de palabras Unicode con localizadores de origen."""

import unicodedata
from dataclasses import dataclass

from src.normalization.unicode import NormalizedText, normalize_with_spans


@dataclass(frozen=True)
class Token:
    """Palabra original y representación derivada con intervalos."""

    word: str
    start: int
    end: int
    representation: NormalizedText

    @property
    def normalized(self) -> str:
        """Devuelve la representación NFC de la palabra."""
        return self.representation.text

    def source_span(self, start: int, end: int) -> tuple[int, int]:
        """Recupera el intervalo absoluto de la palabra en el texto."""
        left, right = self.representation.source_span(start, end)
        return self.start + left, self.start + right


def tokenize(text: str) -> tuple[Token, ...]:
    """Separa letras y conserva marcas combinantes dentro de palabras."""
    if not isinstance(text, str):
        raise TypeError('Expected Unicode text')
    tokens = []
    start = None
    for index, char in enumerate(text + ' '):
        category = unicodedata.category(char)[0]
        if category == 'L' or (category == 'M' and start is not None):
            if start is None:
                start = index
        elif start is not None:
            word = text[start:index]
            tokens.append(Token(word, start, index,
                                normalize_with_spans(word)))
            start = None
    return tuple(tokens)
