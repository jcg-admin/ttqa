"""Contratos de auditoría con ICU real y recursos identificados."""
import hashlib
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from src.linguistics import orthography

ROOT = Path(__file__).resolve().parents[2]
IDENTITY = json.loads((ROOT / 'evidence/engineering/wp06_04/native_final'
                       / 'native.json').read_text())['libraries']


def test_native_file_audit(tmp_path):
    """Integra el comparador real con la auditoría de archivos."""
    text = '😀 paypal pаypal café Ελληνικά e\u0301'
    raw = json.dumps({'target': text}, ensure_ascii=False).encode()
    (tmp_path / 'doc.json').write_bytes(raw)
    policy = {'policy': 'first', 'terms': ['paypal'], 'files': [
        {'path': 'doc.json', 'sha256': hashlib.sha256(raw).hexdigest()}]}
    checker = Mock()
    checker.spell.return_value = True
    checker.suggest.return_value = []
    baseline = orthography.audit_files(tmp_path, policy, checker)
    result = orthography.audit_files(tmp_path, policy, checker,
                                     icu_identity=IDENTITY)
    field = result['files'][0]['fields'][0]
    assert field.pop('unicode_alerts') == [
        {'word': 'pаypal', 'start': 9, 'end': 15,
         'reference': 'paypal', 'flags': 2}]
    assert result.pop('unicode_engine')['version'] == '76.1.0.0'
    assert result == baseline
    policy['terms'] = []
    second = orthography.audit_files(tmp_path, policy, checker,
                                     icu_identity=IDENTITY)
    assert second['files'][0]['fields'][0]['unicode_alerts'] == []
    assert (tmp_path / 'doc.json').read_bytes() == raw


def test_invalid_native_identity(tmp_path):
    """No produce resultados vacíos al faltar una dependencia."""
    bad = {key: dict(value) for key, value in IDENTITY.items()}
    bad['libicui18n']['path'] = str(tmp_path / 'missing.so')
    with pytest.raises((FileNotFoundError, RuntimeError)):
        orthography.audit_files(tmp_path, {'files': [], 'terms': [],
                                          'policy': 'test'}, Mock(),
                                icu_identity=bad)


def test_real_unicode_cases():
    """Contrasta escrituras, equivalencias y caracteres suplementarios."""
    from src.linguistics.icu_spoof import SpoofChecker

    with SpoofChecker(IDENTITY) as compare:
        assert compare('paypal', 'pаypal') == 2
        assert compare('casa', 'perro') == 0
        assert compare('é', 'e\u0301') == 1
        assert compare('𝖺', 'a') == 1
        assert compare('Ελληνικά', 'paypal') == 0
        assert compare('𐐀', 'A') == 0
        text = '😀 𝖺 e\u0301 Ελληνικά'
        result = orthography.audit_text(text, ['a', 'é'], Mock(),
                                       confusable=compare)
        assert result['unicode_alerts'] == [
            {'word': '𝖺', 'start': 2, 'end': 3,
             'reference': 'a', 'flags': 1}]
        with pytest.raises(UnicodeEncodeError):
            compare('\ud800', 'a')
    with pytest.raises(RuntimeError, match='closed'):
        compare('a', 'b')
    compare.close()


def test_native_init_error(monkeypatch):
    """Comprueba liberación ante un error de inicialización simulado."""
    import ctypes as ct
    from src.linguistics.icu_spoof import SpoofChecker

    real_load = ct.CDLL
    release = Mock()

    def fail(status):
        """Simula un manejador acompañado de un estado de error."""
        ct.cast(status, ct.POINTER(ct.c_int32))[0] = 1
        return 123

    def load(path):
        """Conserva la biblioteca real excepto la apertura y liberación."""
        library = real_load(path)
        if 'libicui18n' in path:
            library.uspoof_open_76 = fail
            library.uspoof_close_76 = release
        return library

    monkeypatch.setattr(ct, 'CDLL', load)
    with pytest.raises(RuntimeError, match='initialization failed: 1'):
        SpoofChecker(IDENTITY)
    release.assert_called_once_with(123)


def test_native_wrong_hash():
    """Rechaza una identidad alterada antes de cargar una biblioteca."""
    from src.linguistics.icu_spoof import SpoofChecker

    bad = {key: dict(value) for key, value in IDENTITY.items()}
    bad['libicuuc']['sha256'] = '0' * 64
    with pytest.raises(RuntimeError, match='identity mismatch'):
        SpoofChecker(bad)
