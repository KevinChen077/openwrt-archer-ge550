#!/bin/busybox sh
# SPDX-License-Identifier: GPL-2.0-only
# UNTESTED. PID 1 design only. No fallback into normal OpenWrt startup.
export PATH=/sbin:/bin:/usr/sbin:/usr/bin
export INITRAMFS=1
hold() {
    while :; do /bin/busybox sleep 3600; done
}
[ "$$" = 1 ] || exit 1
/bin/busybox mount -o ro -t proc proc /proc || hold
/bin/busybox mount -o ro -t sysfs sysfs /sys || hold
/bin/busybox mount -t tmpfs -o mode=1777 tmpfs /tmp || hold
# Keep all interfaces down. Do not probe modules before handoff is known.
/bin/busybox cat /proc/meminfo
/bin/busybox cat /proc/net/dev
hold
