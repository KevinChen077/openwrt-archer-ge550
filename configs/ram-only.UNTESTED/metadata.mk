# SPDX-License-Identifier: GPL-2.0-only
# UNTESTED. Expand text only, without invoking target or image builds.
include .config
GENERIC_PLATFORM_DIR := target/linux/generic
include include/kernel-defaults.mk

.PHONY: ram-list
ram-list:
	$(call Kernel/SetInitramfs,tmp/UNPOPULATED-rootfs,tmp/ram-config)
