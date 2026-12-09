"""Aproximación histórica IPA–ARPABET, no equivalencia universal."""

import re

IPA_MAP = {'ɐ': 'AH',
 'ᵻ': 'IH',
 'tʃ': 'CH',
 'dʒ': 'JH',
 'eɪ': 'EY',
 'aɪ': 'AY',
 'ɔɪ': 'OY',
 'aʊ': 'AW',
 'oʊ': 'OW',
 'əʊ': 'OW',
 'iː': 'IY',
 'uː': 'UW',
 'ɑː': 'AA',
 'ɔː': 'AO',
 'ɜː': 'ER',
 'ɚ': 'ER',
 'ɝ': 'ER',
 'ɹ': 'R',
 'r': 'R',
 'ɾ': 'T',
 'ɡ': 'G',
 'g': 'G',
 'ʃ': 'SH',
 'ʒ': 'ZH',
 'θ': 'TH',
 'ð': 'DH',
 'ŋ': 'NG',
 'ɪ': 'IH',
 'ɛ': 'EH',
 'æ': 'AE',
 'ʌ': 'AH',
 'ə': 'AH',
 'ɑ': 'AA',
 'ɒ': 'AA',
 'ɔ': 'AO',
 'ʊ': 'UH',
 'i': 'IY',
 'u': 'UW',
 'e': 'EH',
 'o': 'OW',
 'j': 'Y',
 'w': 'W',
 'b': 'B',
 'd': 'D',
 'f': 'F',
 'h': 'HH',
 'k': 'K',
 'l': 'L',
 'm': 'M',
 'n': 'N',
 'p': 'P',
 's': 'S',
 't': 'T',
 'v': 'V',
 'z': 'Z'}

KEYS = sorted(IPA_MAP, key=len, reverse=True)

def convert(ipa):
    """Recupera la transformación histórica y sus símbolos desconocidos."""
    ipa = re.sub(r"[ˈˌˑ\s͜͡]", "", ipa)
    phones, unknown = [], []
    while ipa:
        key = next((k for k in KEYS if ipa.startswith(k)), None)
        if key:
            phones.append(IPA_MAP[key])
            ipa = ipa[len(key):]
        else:
            if ipa[0] != "ː":
                unknown.append(ipa[0])
            ipa = ipa[1:]
    return phones, unknown

def eligible(ipa, language):
    """Indica si una representación es candidata a comparación inglesa."""
    phones, unknown = convert(ipa)
    english = language in ("en", "en-US")
    return english and bool(phones) and not unknown
