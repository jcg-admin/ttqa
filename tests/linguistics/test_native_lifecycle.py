"""Caracteriza el cierre de recursos reales en el consumidor de archivos."""

import json
from pathlib import Path

import pytest

from src.linguistics import orthography
from src.linguistics.hunspell import Hunspell
from src.linguistics.icu_spoof import SpoofChecker
from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json

ROOT = Path(__file__).resolve().parents[2]
NATIVE = ROOT / 'evidence/engineering/wp06_04/native_final/native.json'
DICT = ROOT / 'resources/expanded'


@pytest.mark.parametrize('failure', [
    'none', 'icu_identity', 'processing', 'persistence', 'existing',
])
def test_owned_handles_close(tmp_path, monkeypatch, failure):
    """Cierra los manejadores propios aun cuando falle el consumidor."""
    identity = read_json(NATIVE)['libraries']
    dictionary = {
        ext: {'path': str(DICT / f'es_MX.{ext}'),
              'sha256': file_digest(DICT / f'es_MX.{ext}')}
        for ext in ('aff', 'dic')
    }
    raw = json.dumps({'target': 'paypal pаypal casa'},
                     ensure_ascii=False).encode()
    (tmp_path / 'candidate.json').write_bytes(raw)
    policy = {'policy': 'lifecycle', 'terms': ['paypal'], 'files': [
        {'path': 'candidate.json', 'sha256': digest(raw)}]}
    output = tmp_path / 'audit.json'
    closed = []

    def observe(cls):
        """Registra el cierre sin sustituir la liberación nativa."""
        original = cls.close

        def close(self):
            """Comprueba que el manejador quede liberado."""
            if self.handle:
                original(self)
                closed.append((cls.__name__, self.handle))
            else:
                original(self)

        monkeypatch.setattr(cls, 'close', close)

    observe(Hunspell)
    observe(SpoofChecker)
    errors = {
        'icu_identity': FileNotFoundError,
        'processing': ValueError,
        'persistence': FileNotFoundError,
        'existing': FileExistsError,
    }
    if failure == 'icu_identity':
        identity['libicui18n']['path'] = str(tmp_path / 'missing.so')
    elif failure == 'processing':
        policy['files'][0]['sha256'] = '0' * 64
    elif failure == 'persistence':
        output = tmp_path / 'missing' / 'audit.json'
    elif failure == 'existing':
        output.write_bytes(b'original')

    def run():
        """Ejecuta el consumidor real con recursos configurados."""
        return orthography.audit_files(
            tmp_path, policy, None, icu_identity=identity,
            dictionary_identity=dictionary, output=output)

    if failure == 'none':
        result = run()
        assert result == read_json(output)
    else:
        with pytest.raises(errors[failure]):
            run()
        if failure == 'existing':
            assert output.read_bytes() == b'original'
        else:
            assert not output.exists()
    expected = [('Hunspell', None)]
    if failure != 'icu_identity':
        expected.insert(0, ('SpoofChecker', None))
    assert closed == expected
    assert (tmp_path / 'candidate.json').read_bytes() == raw
