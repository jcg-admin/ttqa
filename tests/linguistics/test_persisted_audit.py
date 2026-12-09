"""Verifica el consumidor persistente con Hunspell e ICU reales."""
import json
from pathlib import Path

import pytest

from src.linguistics import orthography
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / 'evidence/engineering/wp06_04/native_final/native.json'
DICT = ROOT / 'resources/expanded'


def configuration(root, name, text, terms):
    """Construye un proyecto controlado con fuentes y recursos anclados."""
    root.mkdir()
    raw = json.dumps({'target': text}, ensure_ascii=False).encode()
    (root / 'candidate.json').write_bytes(raw)
    policy = {'policy': name, 'terms': terms, 'files': [
        {'path': 'candidate.json', 'sha256': digest(raw)}]}
    dictionary = {ext: {'path': str(DICT / f'es_MX.{ext}'),
                        'sha256': file_digest(DICT / f'es_MX.{ext}')}
                  for ext in ('aff', 'dic')}
    return policy, dictionary


def test_two_projects_persist(tmp_path):
    """Persiste resultados aislados y no sobrescribe ejecuciones."""
    first, second = tmp_path / 'first', tmp_path / 'second'
    text = '😀 paypal pаypal Me\u0301xico'
    a, dictionary = configuration(first, 'a', text, ['paypal'])
    b, _ = configuration(second, 'b', text + ' casa', [])
    identity = read_json(NATIVE)['libraries']
    for root, policy in [(first, a), (second, b)]:
        orthography.audit_files(root, policy, None,
                                icu_identity=identity,
                                dictionary_identity=dictionary,
                                output=root / 'audit.json')
    one = read_json(first / 'audit.json')
    two = read_json(second / 'audit.json')
    assert one['policy'] == 'a' and two['policy'] == 'b'
    assert one['dictionary_identity'] == dictionary
    f1, f2 = [x['files'][0]['fields'][0] for x in (one, two)]
    assert f1['unicode_alerts'][0]['start'] == 9
    assert f1['unicode_alerts'][0]['end'] == 15
    assert f1['exclusions'][0]['text'] == 'paypal'
    assert f2['unicode_alerts'] == f2['exclusions'] == []
    assert f1['target_sha256'] != f2['target_sha256']
    with pytest.raises(FileExistsError):
        orthography.audit_files(first, a, None, icu_identity=identity,
                                dictionary_identity=dictionary,
                                output=first / 'audit.json')
    assert one == read_json(first / 'audit.json')


def test_bad_dictionary_rejected(tmp_path):
    """Rechaza diccionarios distintos sin persistir un informe vacío."""
    root = tmp_path / 'project'
    policy, dictionary = configuration(root, 'p', 'casa', [])
    dictionary['dic']['sha256'] = '0' * 64
    with pytest.raises(ValueError, match='Dictionary identity mismatch'):
        orthography.audit_files(root, policy, None,
                                dictionary_identity=dictionary,
                                output=root / 'audit.json')
    assert not (root / 'audit.json').exists()
