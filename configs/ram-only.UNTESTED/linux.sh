#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# UNTESTED. Two ARM64 configuration passes. No kernel make or image generation.
set -eu
test "$#" = 4 || { echo 'linux.sh OPENWRT LINUX_METADATA BASE_REQUEST RAM_REQUEST' >&2; exit 2; }
export LC_ALL=C
here=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
base=$(realpath "$3")
ram=$(realpath "$4")
python3 "$here/kconfig_layers.py" "$1" "$2"
cd "$2"
test ! -e .base && test ! -e .ram || exit 1
(
    cd scripts/kconfig
    # A previous host stage may supply Bison/Flex outputs for macOS.
    if [ ! -f parser.tab.c ]; then
        bison -t -d -o parser.tab.c parser.y
        flex -o lexer.lex.c lexer.l
    fi
    "${HOSTCC:-cc}" -DYYDEBUG=1 -O1 -I. -I../include -o conf conf.c confdata.c expr.c \
        lexer.lex.c menu.c parser.tab.c preprocess.c symbol.c util.c
)
export ARCH=arm64 SRCARCH=arm64 srctree=. KERNELVERSION=6.18.67
export CC=clang CLANG_FLAGS="--target=aarch64-linux-gnu -fintegrated-as" RUSTC=rustc
export LD="${LD:-ld.lld}"
CC_VERSION_TEXT=$(clang --version | head -1)
export CC_VERSION_TEXT
expand() {
    export KCONFIG_CONFIG="$1"
    scripts/kconfig/conf --defconfig="$2" Kconfig
    cp "$1" "$1.first"
    scripts/kconfig/conf --olddefconfig Kconfig
    cmp "$1" "$1.first"
}
expand .base "$base"
expand .ram "$ram"
python3 "$here/check.py" .base .ram
