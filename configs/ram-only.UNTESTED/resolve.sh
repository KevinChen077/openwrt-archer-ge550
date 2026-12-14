#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# UNTESTED. Use an empty scratch path on a case-sensitive Linux filesystem.
set -eu
export LC_ALL=C
unset KCONFIG_CONFIG KCONFIG_AUTOCONFIG KCONFIG_OVERWRITECONFIG MAKEFLAGS MAKEFILES
here=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
test "$#" = 2 || { echo 'resolve.sh PINNED_ARCHIVE NEW_DIRECTORY' >&2; exit 2; }
python3 - "$1" <<'PYTHON'
import sys, tarfile
with tarfile.open(sys.argv[1]) as archive:
    if archive.pax_headers.get("comment") != "4adee008140ab1b145888e83b05d5200212de49b":
        raise SystemExit("Use git archive of the pinned OpenWrt commit")
PYTHON
mkdir "$2"
tar -xf "$1" -C "$2"
cd "$2"
test ! -e .git && test ! -e .config || exit 1
export TOPDIR="$PWD" OPENWRT_BUILD=1 REVISION=4adee008140a SOURCE_DATE_EPOCH=1797191325
export PATH="$TOPDIR/staging_dir/host/bin:$PATH"
target=target/linux/qualcommbe
grep -qx 'FEATURES:=squashfs ramdisk fpu nand rtc emmc' "$target/Makefile"
sed -i -e 's/^FEATURES:=.*/FEATURES:=ramdisk fpu rtc/' \
    -e '/^DEFAULT_PACKAGES +=/,$d' "$target/Makefile"
cat >> "$target/Makefile" <<'END'
DEFAULT_PACKAGES := base-files busybox libc libgcc netifd logd uci
$(eval $(call BuildTarget))
END
cp "$here/image.mk" "$target/image/Makefile"
cp "$here/init.sh" target/linux/generic/other-files/init
chmod 755 target/linux/generic/other-files/init
# Remove vendor storage upgrade scripts and unrelated board defaults in this archive.
mv "$target/ipq95xx/base-files" "$TOPDIR/excluded-board-files"
scripts/kconfig.pl + + target/linux/generic/config-6.18 "$target/config-6.18" \
    "$target/ipq95xx/config-default" > ram.baseline
cat "$here/kernel.txt" >> "$target/ipq95xx/config-default"
cp "$here/seed.txt" .config
mkdir -p tmp/info feeds staging_dir/host/bin
ln -s ../package feeds/base
cc=${HOSTCC:-cc}
"$cc" -o staging_dir/host/bin/mkhash scripts/mkhash.c
# Only mkhash and the host configuration parser are compiled.
if [ "$cc" = tcc ]; then
    make -s -C scripts/config conf HOSTCC=tcc CC=tcc CFLAGS="'-D_REGEX_NELTS(n)='"
else
    make -s -C scripts/config conf HOSTCC="$cc" CC="$cc"
fi
scan() {
    make -r -s -f include/scan.mk SCAN_TARGET="$1info" SCAN_NAME="$1" \
        SCAN_DIR="$2" SCAN_DEPTH="$3" SCAN_MAKEOPTS="$4"
    test -s "tmp/.$1info"
    ./scripts/"$1"-metadata.pl config "tmp/.$1info" > "tmp/.config-$1.in"
}
scan package package 5 ""
scan target target/linux 3 TARGET_BUILD=1
if [ -d logs ] && find logs -name dump.txt | grep -q .; then
    echo 'Incomplete metadata scan' >&2
    exit 1
fi
./scripts/feeds feed_config > tmp/.config-feeds.in
scripts/config/conf --defconfig=.config Config.in
cp .config tmp/first
scripts/config/conf --defconfig=.config Config.in
cmp tmp/first .config
scripts/package-metadata.pl kconfig tmp/.packageinfo .config 6.18 > tmp/modules
scripts/kconfig.pl + + target/linux/generic/config-6.18 "$target/config-6.18" \
    "$target/ipq95xx/config-default" > tmp/target
awk '/^(#[[:space:]]+)?CONFIG_KERNEL_/{sub("CONFIG_KERNEL_","CONFIG_");print}' .config >> tmp/target
echo '# CONFIG_KALLSYMS_ALL is not set' >> tmp/target
echo 'CONFIG_KALLSYMS_UNCOMPRESSED=y' >> tmp/target
scripts/kconfig.pl 'm+' '+' tmp/target /dev/null tmp/modules > tmp/kernel.request
# Exercise only the OpenWrt text-generation macro. No rootfs is populated.
mkdir tmp/ram-config
cp tmp/kernel.request tmp/ram-config/.config
make -s -r -f "$here/metadata.mk" ram-list
# Lock out the regular top-level build even after a successful scan.
printf '%s\n' '$(error UNTESTED metadata snapshot only)' > Makefile
# Negative control using the real generated target Kconfig in another file.
python3 "$here/check.py" .
if make -n > tmp/guard.log 2>&1; then exit 1; fi
grep -q 'UNTESTED metadata snapshot only' tmp/guard.log
if make -n -C "$target/image" > tmp/image-guard.log 2>&1; then exit 1; fi
grep -q 'GE550 RAM study is metadata-only' tmp/image-guard.log
echo 'PASS both normal build entry points reject dry runs'
