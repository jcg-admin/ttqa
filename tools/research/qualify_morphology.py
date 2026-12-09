"""Caracteriza diccionarios y generación morfológica sin modificarlos."""

import argparse
from collections import Counter
from pathlib import Path

from src.linguistics.hunspell import Hunspell
from src.persistence.integrity import file_digest
from src.persistence.json_io import write_json

VARIANTS = {
    'expanded': 'resources/expanded',
    'rla_base': 'resources/rla_base',
    'npm_2_0_0': 'resources/npm_2_0_0',
    'rla_generated': 'evidence/engineering/wp06_02/generator',
}
WORDS = ('México', 'Me\u0301xico', 'mexicano', 'mexicanas', 'casa',
         'casas', 'perro', 'perros', 'niño', 'niñas', 'luz', 'luces',
         'ir', 'fui', 'fue', 'ser', 'dijo', 'hacer', 'hizo', 'hecho',
         'banco', 'bancos', 'interoperabilidad', 'computadora',
         'ordenador', 'platicar', 'chamaco', 'jitomate', 'tomate',
         'aguacate', 'palta', 'camioneta', 'camión', 'autobús',
         'desarollo', 'mexcio', 'zzqzxq')
PAIRS = (('casa', 'perros'), ('perro', 'casas'), ('niño', 'niñas'),
         ('luz', 'luces'), ('hacer', 'dijo'), ('ir', 'fui'))


def characterize(root, output):
    """Persiste primero entradas y después observaciones nativas."""
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'inputs.json', {'words': WORDS, 'pairs': PAIRS,
                                      'variants': VARIANTS})
    populations = {}
    reports = {}
    for name, relative in VARIANTS.items():
        aff = root / relative / 'es_MX.aff'
        dic = root / relative / 'es_MX.dic'
        lines = dic.read_text(encoding='utf-8').splitlines()
        population = lines[1:]
        if int(lines[0]) != len(population):
            raise ValueError('Dictionary count mismatch')
        populations[name] = set(population)
        rules = Counter()
        headers = Counter()
        for line in aff.read_text(encoding='utf-8').splitlines():
            fields = line.split()
            if fields and fields[0] in ('PFX', 'SFX'):
                kind = fields[0]
                if len(fields) == 4 and fields[2] in ('Y', 'N'):
                    headers[kind] += 1
                else:
                    rules[kind] += 1
        with Hunspell(aff, dic) as handle:
            rows = [{'word': word, 'spell': handle.spell(word),
                     'suggest': handle.suggest(word),
                     'analyze': handle.analyze(word),
                     'stem': handle.stem(word)} for word in WORDS]
            generation = [{'word': word, 'example': example,
                           'forms': handle.generate(word, example)}
                          for word, example in PAIRS]
            reports[name] = {
                'entries': len(population),
                'distinct_lines': len(populations[name]),
                'aff_sha256': file_digest(aff),
                'dic_sha256': file_digest(dic),
                'encoding': handle.encoding,
                'affix_headers': dict(headers), 'affix_rules': dict(rules),
                'morphology_tagged_lines': sum(
                    any(':' in field for field in row.split()[1:])
                    for row in population),
                'queries': rows, 'generation': generation,
            }
        write_json(output / (name + '.json'), reports[name])
    comparison = []
    for i, (left, a) in enumerate(populations.items()):
        for right, b in list(populations.items())[i + 1:]:
            comparison.append({'left': left, 'right': right,
                               'shared': len(a & b),
                               'left_only': len(a - b),
                               'right_only': len(b - a)})
    write_json(output / 'comparison.json', comparison)
    factorial = []
    for entries in (False, True):
        for rule in (False, True):
            folder = output / f'fixture_{int(entries)}_{int(rule)}'
            folder.mkdir()
            aff, dic = folder / 'test.aff', folder / 'test.dic'
            aff.write_text('SET UTF-8\nSFX S Y 1\nSFX S 0 s .'
                           + (' is:plural' if rule else '') + '\n')
            tag = ' po:noun' if entries else ''
            dic.write_text(f'2\ncasa/S{tag}\nperro/S{tag}\n')
            with Hunspell(aff, dic) as handle:
                factorial.append({'entry_tags': entries,
                                  'rule_tags': rule,
                                  'analyze': handle.analyze('perros'),
                                  'stem': handle.stem('perros'),
                                  'generation': handle.generate(
                                      'casa', 'perros')})
    write_json(output / 'factorial.json', factorial)
    return reports, factorial


def main():
    """Ejecuta la caracterización en un destino nuevo."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    characterize(Path(__file__).resolve().parents[2], args.output)


if __name__ == '__main__':
    main()
