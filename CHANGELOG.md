# Changelog

## 2026-12-15 · RAM-only configuration · UNTESTED

- Isolated one metadata-only device in disposable OpenWrt archives. Two independent runs produced identical configuration files. The [configuration lab](configs/ram-only.UNTESTED/README.md) checks all 47 selected packages, the NAND control and both build guards.
- Cleared the eight kernel conflicts in ARM64 configuration. Preserved early providers and made the passive PID 1 independent of normal storage startup. No image or target binary was built.
- [Traced first C45 access](outputs/ge550-minimal/ram-handoff.md) and matched vendor and Linux EDMA reset bits. Preserved existing delays. Paused for hardware evidence.

## 2026-12-15 · P6 Ethernet and RAM preparation · UNTESTED

- Traced QCA8084 reset and address changes across the supplied U-Boot ELF, QSDK and OpenWrt. Separated first C45 access, Realtek driver binding and PPE attachment. Flagged the EDMA reset delay unit discrepancy.
- Preserved P6 v2 and added a label-only RAM study. Reproduced its 16 diagnostics and four warnings. Checked the active port, PHY, PCS and disabled devices in the compiled tree.
- Added a device-free [configuration seed](configs/ge550-p6.UNTESTED/.config), kernel exclusions and an [offline preflight](outputs/ge550-minimal/p6-preflight.md). Eight platform settings conflict with the intended exclusions. No toolchain or firmware build.

## 2026-12-14 · P6 v2 board comparison · UNTESTED

- Rebuilt the original P6 byte-for-byte and checked RDP433 and Askey SBE1V1K against the same schema. Both reproduce 15 of the original 19 findings.
- Aligned five node names in a scratch SoC include. Removed only the unused EDMA reset name and preserved its reset resource. Verified the decompiled tree delta, 16 remaining findings, four unchanged warnings and the port reset negative control.
- Added an [IPQ95xx evidence matrix](outputs/ge550-minimal/platform-matrix.md), [19-item review](outputs/ge550-minimal/binding-v2.md) and [JP1 assessment](outputs/ge550-minimal/jp1-review.md). No board-specific clock, voltage, GPIO or memory values were imported.

## 2026-12-14 · Stock UI and US release comparison · UNTESTED

- Compared the 211 pinned reference strings against 20 archived frontend modules. Separated missing coverage, partial strings, relative paths and template expansion.
- Recorded ZIP and BIN fingerprints for 1.0.4, 1.1.2 and 1.3.0. Traced the older GPL Dropbear package, session policy, LuCI transport classification and bootloader calls.
- Documented vendor downgrade restrictions and the outstanding runtime questions in the [offline report](outputs/ge550-minimal/api-firmware-2026-12-14.md). Added local comparison scripts and extended the archive check.

## 2026-12-14 · First public research snapshot · UNTESTED

- Recorded US V1 firmware identification, the earlier shared GE550/GE650 GPL bundle, U-Boot symbol evidence and the limits of the recovery analysis.
- Pinned OpenWrt, three related port proposals and Linux 6.18.67. Documented the six logical Ethernet paths and the single-port P6 hypothesis.
- Preserved the initial draft failure, baseline and P6 fixtures, the negative control and 19 outstanding P6 binding diagnostics.
- Correlated the FCC sample with stock UI observations. Flagged the unresolved XO, CPU supply, RAM fixups, shared MDIO address space and NAND ECC discrepancy.
- Added a standalone offline evidence check, bilingual contribution guidance and a public data review. No firmware or DTB binaries are distributed.
