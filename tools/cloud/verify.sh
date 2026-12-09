#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
state=$(realpath -- "${1:?Pass the local setup state directory}")
debian="$state/debian"
python="$state/venv/bin/python"
export TTQA_POCKETSPHINX_MODEL="${TTQA_POCKETSPHINX_MODEL:-$debian/pocketsphinx-en-us/usr/share/pocketsphinx/model/en-us}"
export PATH="$debian/clang/usr/lib/llvm-19/bin:$PATH"
export LD_LIBRARY_PATH="$debian/clang/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PYTHONDONTWRITEBYTECODE=1

cd -- "$root"
"$python" -c 'from pathlib import Path; from tools.research.pocketsphinx_model import resolve_model; print(resolve_model(Path.cwd()))'
"$python" -m pytest -q -rs -p no:cacheprovider tests
