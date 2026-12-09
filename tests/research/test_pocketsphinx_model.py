"""Comprueba la identidad y resolución del modelo externo."""
import os
from pathlib import Path
import shutil

import pytest

from tools.research.pocketsphinx_model import DEFAULT_MODEL, resolve_model

ROOT = Path(__file__).resolve().parents[2]
INSTALLED = Path(os.environ.get('TTQA_POCKETSPHINX_MODEL') or DEFAULT_MODEL)


def test_default():
    """Resuelve el recurso instalado, no la copia histórica."""
    assert resolve_model(ROOT) == INSTALLED.resolve()


def test_explicit(tmp_path):
    """Permite seleccionar una instalación equivalente."""
    model = tmp_path / 'model'
    shutil.copytree(INSTALLED, model)
    assert resolve_model(ROOT, model) == model.resolve()


def test_missing(tmp_path):
    """Rechaza un directorio ausente sin recurrir a una copia."""
    with pytest.raises(ValueError, match='Missing model'):
        resolve_model(ROOT, tmp_path / 'missing')


@pytest.mark.parametrize('name', ['en-us/mdef', 'en-us-phone.lm.bin'])
def test_missing_member(tmp_path, name):
    """Verifica incluso los recursos no utilizados por el decodificador."""
    model = tmp_path / 'model'
    shutil.copytree(INSTALLED, model)
    (model / name).unlink()
    with pytest.raises(ValueError, match='Missing model member'):
        resolve_model(ROOT, model)


def test_same_size_corruption(tmp_path):
    """Rechaza contenido modificado de igual tamaño."""
    model = tmp_path / 'model'
    shutil.copytree(INSTALLED, model)
    path = model / 'en-us/noisedict'
    data = path.read_bytes()
    path.write_bytes(bytes([data[0] ^ 1]) + data[1:])
    with pytest.raises(ValueError, match='Model identity mismatch'):
        resolve_model(ROOT, model)


def test_symlink(tmp_path):
    """Rechaza un miembro que apunta fuera del recurso."""
    model = tmp_path / 'model'
    shutil.copytree(INSTALLED, model)
    path = model / 'en-us/noisedict'
    path.unlink()
    path.symlink_to(INSTALLED / 'en-us/noisedict')
    with pytest.raises(ValueError, match='Symbolic model member'):
        resolve_model(ROOT, model)


def test_inventory_tamper(tmp_path):
    """Rechaza modificaciones del inventario de referencia."""
    path = tmp_path / 'evidence/engineering/wp06_06/model_inventory.json'
    path.parent.mkdir(parents=True)
    path.write_text('[]')
    with pytest.raises(ValueError, match='Model inventory identity'):
        resolve_model(tmp_path, INSTALLED)


def test_environment_does_not_fall_back(monkeypatch, tmp_path):
    """Rechaza la configuración inválida sin cambiar de proveedor."""
    missing = tmp_path / 'configured-model'
    monkeypatch.setenv('TTQA_POCKETSPHINX_MODEL', str(missing))
    with pytest.raises(ValueError, match='configured-model'):
        resolve_model(ROOT)


def test_explicit_model_precedes_environment(monkeypatch, tmp_path):
    """Conserva prioridad del parámetro explícito sobre el entorno."""
    configured = tmp_path / 'configured-model'
    monkeypatch.setenv('TTQA_POCKETSPHINX_MODEL', str(configured))
    with pytest.raises(ValueError, match='explicit-model'):
        resolve_model(ROOT, tmp_path / 'explicit-model')


def test_unconfigured_model_preserves_historical_path(monkeypatch):
    """Caracteriza la ruta Debian cuando no se configura otra."""
    monkeypatch.delenv('TTQA_POCKETSPHINX_MODEL', raising=False)
    if DEFAULT_MODEL.is_dir():
        assert resolve_model(ROOT) == DEFAULT_MODEL.resolve()
    else:
        with pytest.raises(ValueError, match=str(DEFAULT_MODEL)):
            resolve_model(ROOT)
