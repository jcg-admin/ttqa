#!/usr/bin/env bash
set -euo pipefail

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
state=${1:?Pass a private, writable state directory outside the checkout}
mkdir -p -- "$state"
state=$(realpath -- "$state")
case "$state/" in "$repo/"*) echo 'Use state outside the checkout' >&2; exit 2;; esac
test "$(dpkg --print-architecture)" = amd64
test "$(/usr/bin/python3.13 --version)" = 'Python 3.13.5'
export UV_CACHE_DIR="$state/uv-cache"
if [[ ! -x "$state/venv/bin/python" ]]; then
    uv --no-python-downloads venv --python /usr/bin/python3.13 "$state/venv"
fi
test "$("$state/venv/bin/python" --version)" = 'Python 3.13.5'
uv pip sync --python "$state/venv/bin/python" --require-hashes \
    --index-url https://pypi.org/simple "$repo/requirements-cloud.lock"
mkdir -p "$state/debian"
while IFS=$'\t' read -r package version architecture sha256 filename group; do
    artifact="$state/debian/${filename##*/}"
    if [[ ! -f "$artifact" ]]; then
        curl -fsSL "https://deb.debian.org/debian/$filename" -o "$artifact.part"
        printf '%s  %s\n' "$sha256" "$artifact.part" | sha256sum -c
        mv -- "$artifact.part" "$artifact"
    fi
    printf '%s  %s\n' "$sha256" "$artifact" | sha256sum -c
    test "$(dpkg-deb -f "$artifact" Package)" = "$package"
    test "$(dpkg-deb -f "$artifact" Version)" = "$version"
    test "$(dpkg-deb -f "$artifact" Architecture)" = "$architecture"
    target="$state/debian/$package"
    if [[ "$group" == clang ]]; then target="$state/debian/clang"; fi
    dpkg-deb -x "$artifact" "$target"
done < "$repo/tools/cloud/debian-amd64.tsv"
