#!/usr/bin/env bash
set -euo pipefail

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
state=$(realpath -- "${1:?Pass the local setup state directory}")
header="$state/debian/libhunspell-dev/usr/include/hunspell/hunspell.h"
library=$(realpath -e /usr/lib/x86_64-linux-gnu/libhunspell-1.7.so.0)
expected='1.7.2+really1.7.2-10+b4 amd64'
test "$(dpkg-query -W -f='${Version} ${Architecture}' libhunspell-1.7-0)" = "$expected"
printf '%s  %s\n' \
    adcfed1f9aa673aefbd0ef05f3ab290dd4db8132639ed54847e46b29f05104e0 "$header" \
    7dc4e1d423b3e2c976359ae84a9bd8f6e2c19816322ceeddace6313244c50958 "$library" \
    | sha256sum -c
build=$(mktemp -d "$state/cc12-build.XXXXXX")
trap 'rm -rf -- "$build"' EXIT
gcc -std=c17 -Wall -Wextra -Wpedantic -Werror -I "${header%/*}" \
    "$root/tools/cloud/hunspell_abi.c" "$library" -o "$build/hunspell-abi"
test "$(realpath -e "$(ldd "$build/hunspell-abi" | awk '/libhunspell-1\.7\.so\.0 =>/{print $3}')")" = "$library"
"$build/hunspell-abi" "$root/resources/expanded/es_MX.aff" "$root/resources/expanded/es_MX.dic"
printf '%s\n' 'CC12: nine signatures compiled, linked and exercised.'
