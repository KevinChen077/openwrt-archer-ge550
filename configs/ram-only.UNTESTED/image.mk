# SPDX-License-Identifier: GPL-2.0-only
# UNTESTED. Metadata only. No image recipes, load addresses or flash paths.
ifneq ($(DUMP),1)
  $(error GE550 RAM study is metadata-only)
endif
include $(TOPDIR)/rules.mk
include $(INCLUDE_DIR)/image.mk

define Device/ge550_ram
  DEVICE_VENDOR := TP-Link
  DEVICE_MODEL := Archer GE550 V1 RAM study UNTESTED
  IMAGES :=
endef
TARGET_DEVICES := ge550_ram
$(eval $(call BuildImage))
