"""Verifica manifiestos mediante el contrato canónico de persistencia."""

import argparse
import json
import sys
from pathlib import Path

# Conserva la ejecución directa histórica desde cualquier directorio.
if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.persistence.integrity import digest
from src.persistence.manifest import verify_manifest as verify


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    print(json.dumps(verify(parser.parse_args().path), indent=2))
