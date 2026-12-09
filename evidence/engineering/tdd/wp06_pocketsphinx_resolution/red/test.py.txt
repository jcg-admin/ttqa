"""Comprueba la identidad y resolución del modelo externo."""
from pathlib import Path
import shutil

import pytest

from tools.research.pocketsphinx_model import resolve_model

ROOT = Path(__file__).resolve().parents[2]
INSTALLED = Path('/usr/share/pocketsphinx/model/en-us')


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
