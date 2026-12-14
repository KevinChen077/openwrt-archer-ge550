# OpenWrt for TP-Link Archer GE550 V1

[繁體中文](README.zh-TW.md) · [Hardware evidence](outputs/ge550-minimal/hardware-followup-2026-12-14.md) · [Validation](outputs/ge550-minimal/validation.md) · [Contribute](CONTRIBUTING.md)

> **UNTESTED · Research only.** No installable firmware, supported upgrade path or verified recovery procedure is available. Do not boot or flash these fixtures.

This independent community project investigates the Archer GE550 (US) hardware revision 1.0. The first milestone is a single Ethernet link on Qualcomm IPQ9574. The working hypothesis connects the 5 GbE WAN jack to PPE port 6 through PCS2 and an RTL8251B at MDIO address 3. Other devices on that bus may still respond at the same address. No packet transfer has been demonstrated.

## Board engineering · UNTESTED

The [isolated RAM-only profile](configs/ram-only.UNTESTED/README.md) now resolves **47 packages** and clears all eight earlier conflicts in an ARM64 Kconfig comparison. The [checked outputs](outputs/ge550-minimal/logs/ram-only.log) retain built-in MDIO and Realtek support. PCS and PPE resolve as modules. The passive PID 1 intentionally leaves networking down. [First C45 access and EDMA timing](outputs/ge550-minimal/ram-handoff.md) still need hardware evidence. **Paused before cross-compilation and hardware testing.**

The [P6 dependency trace](outputs/ge550-minimal/p6-dependencies.md) separates the first Clause 45 read from driver binding before PHY attachment. The [RAM candidate](outputs/ge550-minimal/ge550-p6-ram.UNTESTED.dts) changes only the port label to `p6`. The historical [unresolved OpenWrt seed](configs/ge550-p6.UNTESTED/.config) selects no device. [Offline checks](outputs/ge550-minimal/p6-preflight.md) found eight kernel configuration conflicts and a forced storage dependency. **No-Go for a full build or hardware testing.**

[P6 v2](outputs/ge550-minimal/ge550-p6-v2.UNTESTED.dts) reduces the schema count from **19 to 16**. [The controlled comparison](outputs/ge550-minimal/binding-v2.md) reproduces 15 original findings on both RDP433 and Askey SBE1V1K. It uses a temporary SoC include and keeps the archived P6 intact. The named port resets still pass a negative control. Hardware testing remains on hold.

The [IPQ95xx matrix](outputs/ge550-minimal/platform-matrix.md) compares boot logs, board trees and PHY drivers. The next priority is to establish when the QCA8084 reference clock becomes valid relative to reset and address assignment. [The JP1 review](outputs/ge550-minimal/jp1-review.md) records visible landmarks. Pin functions and logic levels are unknown.

## Stock interface and firmware comparison

The [offline report](outputs/ge550-minimal/api-firmware-2026-12-14.md) compares [211 reference strings](outputs/ge550-minimal/api-diff.tsv) with 20 archived JS modules. There are 57 matches and 16 sample-only strings. The incomplete sample cannot establish endpoint removals. [Three US releases](evidence/us-firmware-UNTESTED.tsv) were fingerprinted. TP-Link documents a downgrade restriction for 1.1.2 and 1.3.0. A third-party SSH observation on 1.1.2 does not establish console access on 1.3.0. Recovery behavior and the live memory and PHY configuration remain open.

## What the evidence supports

| Area | Evidence | Open question |
|---|---|---|
| Board | Stock UI reports V1.0, four cores and 1.3.0 Build 20260331 rel.26942(4153). The vendor DTS and FCC sample point to IPQ9574. | Production PCB revision and actual clocks |
| RAM | Two Micron D8BPK packages on the sample suggest 2 GiB. The offline tree leaves RAM size at zero for bootloader fixup. | Final memory banks, carve-outs and ownership |
| Ethernet | The sample shows QCA8084 and two RTL8251B devices. [Six logical mappings](outputs/ge550-minimal/ports.tsv) agree across vendor descriptions. | Physical port order, reset sequencing and address handoff |
| Power and clocks | MP5496 is visible on the sample. The Y1 marking remains unresolved. | XO input, divider, CPU supply constraints and CPR |
| Storage | A 256 MiB SPI NAND candidate matches the vendor device table. ECC declarations differ. | Controller configuration and layout. NAND stays disabled. |
| Radio and console | QCN5024 and QCN6274 are visible on the sample. JP1 is a candidate header only. | No verified pinout, voltage or radio calibration. Both remain disabled. |

The FCC filing covers related GE550 and GE650 hardware. A photographed component establishes evidence for a sample. It cannot establish what every retail unit contains. The [full compatibility matrix](outputs/ge550-openwrt-prep/README.md) and [latest findings](outputs/ge550-minimal/hardware-followup-2026-12-14.md) document these distinctions.

## Reproduce the evidence check

Run from the repository root with Python 3.9 or later. This check needs no network, router, vendor files or additional packages.

```sh
python3 tools/check_evidence.py
```

The check compares recorded counts, port mappings, checksum formats and local links. The archived P6 tree compiled with four warnings and produced **19 binding diagnostics**. The v2 experiment retains four warnings and 16 diagnostics. The archive check only verifies recorded evidence. A separate negative control confirms that removing a required reset name is detected.

## Research map

1. [Boot chain and recovery review](outputs/GE550_V1_離線研究報告.md) and [US firmware identification](outputs/ge550-openwrt-prep/README.md)
2. [Board model and source aliases](outputs/ge550-minimal/README.md), [driver paths](outputs/ge550-minimal/trace.md) and [memory handoff](outputs/ge550-minimal/memory.md)
3. [UNTESTED P6 DTS](outputs/ge550-minimal/ge550-p6.UNTESTED.dts), [baseline](outputs/ge550-minimal/baseline.UNTESTED.dts) and [audit log](outputs/ge550-minimal/logs/audit.log)
4. [Initial hardware notes](outputs/ge550-minimal/hardware-evidence-2026-12-14.md), [stock UI index](outputs/ge550-minimal/web-evidence.tsv) and [FCC page index](evidence/fcc-renders.tsv)
5. [Tool requirements](tools/README.md), [changelog](CHANGELOG.md) and [publication scope](NOTICE.md)

The detailed research records are in Traditional Chinese. This repository tracks board research separately from [OpenWrt at 4adee008](https://github.com/openwrt/openwrt/commit/4adee008140ab1b145888e83b05d5200212de49b) and Linux 6.18.67. The device profile is a draft. It does not register a target or define a flash layout.

## Development

Use `main` for reviewed snapshots and `dev/ge550-ipq9574` for board development. Contributions documenting a single reproducible observation are welcome. Read the [contribution guide](CONTRIBUTING.md) before sharing evidence. See [LICENSE](LICENSE) and [third-party notices](NOTICE.md).
