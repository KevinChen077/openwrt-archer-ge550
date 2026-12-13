# SPDX-License-Identifier: GPL-2.0-only
# UNTESTED
# RESEARCH SCAFFOLD ONLY — NOT A REGISTERED OR BUILDABLE TARGET.
# No IMAGE recipe, factory/sysupgrade artifact or storage layout is specified.
# Do not add to TARGET_DEVICES until the board DTS, dependencies, safe image
# format and test conditions have been independently established.

define Device/tplink_archer-ge550-v1
	DEVICE_VENDOR := TP-Link
	DEVICE_MODEL := Archer GE550
	DEVICE_VARIANT := v1
	SOC := ipq9574
	# DEVICE_DTS, KERNEL_LOADADDR, DEVICE_PACKAGES and image recipe: TODO.
endef
