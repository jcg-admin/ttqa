"""Verifica observaciones de escritura con ICU real y política explícita."""

import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from src.linguistics.orthography import audit_files
from src.persistence.integrity import digest
from src.persistence.json_io import read_json

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / 'evidence/engineering/wp06_04/native_final/native.json'


def test_script_observations_are_optional_and_local(tmp_path):
    """Distingue mezclas de escritura sin decidir si son errores."""
    text = '😀 casa abЖcd Ελληνικά μm e\u0301'
    raw = json.dumps({'target': text}, ensure_ascii=False).encode()
    (tmp_path / 'candidate.json').write_bytes(raw)
    policy = {'policy': 'project-a', 'terms': [], 'files': [
        {'path': 'candidate.json', 'sha256': digest(raw)}],
        'unicode_script_checks': True}
    checker = Mock()
    checker.spell.return_value = True
    identity = read_json(NATIVE)['libraries']
    result = audit_files(tmp_path, policy, checker, icu_identity=identity,
                         output=tmp_path / 'audit-a.json')
    assert result == read_json(tmp_path / 'audit-a.json')
    field = result['files'][0]['fields'][0]
    assert field['unicode_alerts'] == []
    expected = []
    for word, scripts in [('abЖcd', ['Cyrillic', 'Latin']),
                          ('μm', ['Greek', 'Latin'])]:
        start = text.index(word)
        expected.append({'word': word, 'start': start,
                         'end': start + len(word), 'scripts': scripts,
                         'kind': 'mixed_primary_scripts'})
    assert field['script_alerts'] == expected
    assert all(row['status'] == 'recognized' for row in field['tokens'])
    policy['unicode_script_checks'] = False
    policy['policy'] = 'project-b'
    second = audit_files(tmp_path, policy, checker, icu_identity=identity)
    assert 'script_alerts' not in second['files'][0]['fields'][0]
    assert (tmp_path / 'candidate.json').read_bytes() == raw


def test_script_checks_require_qualified_icu(tmp_path):
    """No oculta la ausencia de la dependencia solicitada."""
    policy = {'policy': 'test', 'files': [], 'terms': [],
              'unicode_script_checks': True}
    with pytest.raises(ValueError, match='Script checks require ICU'):
        audit_files(tmp_path, policy, Mock())
    policy['unicode_script_checks'] = 'true'
    with pytest.raises(ValueError, match='Invalid script check setting'):
        audit_files(tmp_path, policy, Mock())
