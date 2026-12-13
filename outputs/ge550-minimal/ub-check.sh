#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
set -eu
cd /study
gcc -E -nostdinc -undef -D__DTS__ -x assembler-with-cpp -Iub/include ub/uboot-ipq9574-al02-c4.dts > ub.cpp.dts
dtc -I dts -O dts -o ub.merged.UNTESTED.dts ub.cpp.dts 2>ub.dtc.log
sed -n '/ess-switch {/,/^\t};$/p' ub.merged.UNTESTED.dts > ub.switch.log
