"""Compatibilidad con el adaptador nativo recuperado."""

import sys
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.linguistics.hunspell import Hunspell

__all__ = ['Hunspell']
