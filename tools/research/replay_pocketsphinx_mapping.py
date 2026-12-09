"""Contrasta las representaciones históricas con el modelo instalado verificado."""
import csv
import json
import re
from collections import Counter
from pathlib import Path

from tools.research.ipa_arpabet import convert, eligible
from tools.research.pocketsphinx_model import resolve_model


def replay(root, model=None):
    """Conserva las variantes y las correspondencias no resueltas."""
    e = root / 'evidence/engineering/wp06_06'
    dictionary = resolve_model(root, model) / 'cmudict-en-us.dict'
    entries = {}
    for line in dictionary.read_text().splitlines():
        word, *phones = line.split()
        entries[word] = phones
    variants = Counter(re.sub(r'\(\d+\)$', '', word) for word in entries)
    symbols = sorted({p for phones in entries.values() for p in phones})
    with (e / 'historical/priority_phonetics.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    comparisons = []
    for row in rows:
        phones, unknown = convert(row['ipa_en'])
        comparisons.append(dict(id=row['id'], ipa=row['ipa_en'],
                                phones=phones, unknown=unknown,
                                match=' '.join(phones)==row['arpabet'] and
                                ''.join(unknown)==row['unmapped']))
    prior = json.loads((root / 'evidence/engineering/wp06_05/controls_final'
                       / 'phonetics.json').read_text())
    native = json.loads((e / 'controls/native_results.json').read_text())
    contrast = []
    for voice in prior['records']:
        for word in voice.get('words', []):
            ipa = ' '.join(word['ipa'])
            phones, unknown = convert(ipa)
            contrast.append(dict(voice=voice['requested'], text=word['text'],
                                 ipa=ipa, phones=phones, unknown=unknown,
                                 eligible=eligible(ipa, 'en-US' if
                                     voice['requested']=='en-us' else 'es'),
                                 dictionary=entries.get(word['text'].lower())))
    history = json.loads((e/'historical/pocketsphinx.json').read_text())
    return dict(entries=len(entries), base_words=len(variants),
                alternative_words=sum(n>1 for n in variants.values()),
                symbols=symbols, mapping=comparisons, contrast=contrast,
                lookup_match=all(native['lookup'][k]==v
                                 for k,v in history.items()))


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--model', type=Path)
    args = parser.parse_args()
    result = replay(args.root.resolve(), args.model)
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
