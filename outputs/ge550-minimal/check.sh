#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
set -eu
cd /study
K=linux-6.18.67
D=/out/ge550-minimal
if [ ! -s schema.json ]; then
  dt-mk-schema -j "$K/Documentation/devicetree/bindings" > schema.tmp 2>schema.log
  mv schema.tmp schema.json
fi
for x in draft baseline p6; do
  src="$D/ge550-p6.UNTESTED.dts"
  if [ "$x" = draft ]; then src=/out/ge550-openwrt-prep/ipq9574-archer-ge550-v1.DRAFT.dts; fi
  if [ "$x" = baseline ]; then src="$D/baseline.UNTESTED.dts"; fi
  gcc -E -nostdinc -undef -D__DTS__ -x assembler-with-cpp -I"$K/include" -I"$K/arch/arm64/boot/dts/qcom" "$src" > "$x.cpp.dts"
  if ! dtc -I dts -O dtb -o "$x.UNTESTED.dtb" "$x.cpp.dts" 2>"$x.dtc.log"
  then
    [ "$x" = draft ] && grep -q "ipq9574_s1" draft.dtc.log || exit 1
    echo "draft: expected unresolved ipq9574_s1"
    continue
  fi
  dt-validate -s schema.json "$x.UNTESTED.dtb" > "$x.schema.log" 2>&1
  wc -l "$x.dtc.log" "$x.schema.log"
done
# A negative control checks that the PPE-specific port rule is reached.
# Only an invalid temporary DTS is made. It has no hardware purpose.
sed '/reset-names = "mac", "rx", "tx";/d' p6.cpp.dts > negative.cpp.dts
dtc -I dts -O dtb -o negative.INVALID.UNTESTED.dtb negative.cpp.dts 2>negative.dtc.log
dt-validate -s schema.json -l qcom,ipq9574-ppe negative.INVALID.UNTESTED.dtb > negative.schema.log 2>&1
grep 'ethernet-port@6.*reset-names' negative.schema.log
