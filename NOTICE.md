# Sources, publication scope and licensing

Original project material is distributed under GPL-2.0-only unless a file specifies other terms. Device tree sources retain their individual SPDX choice of GPL-2.0-or-later or BSD-3-Clause. See [GPL v2](LICENSE) and [BSD 3-Clause](LICENSES/BSD-3-Clause.txt). The license texts come from the pinned OpenWrt tree. Third-party works retain their own terms. TP-Link and OpenWrt names identify the hardware and software under study. This is an independent community project.

| Material | What this repository publishes |
|---|---|
| [OpenWrt](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b), Linux 6.18.67 and other port proposals | Commit pins, patch names, source references and board comparisons. Keep the upstream checkout separate with its own history. |
| [Vendor GPL bundle](https://static.tp-link.com/upload/gpl-code/2025/202503/20250307/GPL_Archer_GE550v1%2BGE650v1.tar.gz) and vendor U-Boot | Hashes, source locations, a symbol and call-site index, and factual port data. No binary, raw disassembly, extracted vendor DTS or bundled PHY firmware. |
| [US V1 firmware](https://www.tp-link.com/tw/support/download/archer-ge550/v1/) and stock interface | Build identifiers, public hashes, field names and aggregated observations. No vendor JavaScript, firmware, credentials, sessions, browser captures, configs, raw system logs, device identifiers, partitions or calibration blobs. |
| [FCC 7426029](https://fccid.io/2BCGWGE550/Internal-Photos/2401TW0104-UI-Internal-Photograph-7426029) | Page references, observations and render checksums. The report and photographs are linked externally to avoid redistributing third-party images. |
| [tolmachevmaxim/ge550](https://github.com/tolmachevmaxim/ge550/tree/10be7a43e6637373f5246fb5ebf7ab8fbbe8f049) (MIT) | Independent observations, source line references, counts and comparison labels. The upstream catalog, implementation and documentation are not bundled. |
| [IPQ95xx board references](outputs/ge550-minimal/platform-matrix.md) | Version identifiers, factual observations and locally generated diagnostic summaries. No third-party board source, boot transcript or firmware is bundled. The naming experiment operates on a separately obtained SoC include. |
| Offline tests | Project scripts, build diagnostics, hardware matrices and checksums. All firmware and device tree research is **UNTESTED**. No generated DTB, invalid test binary, kernel, toolchain or image is distributed. |

The dated reports describe successive stages. Later evidence supersedes earlier unknowns. Public copies omit private session details, workstation information and local-only paths. Source path aliases refer to independent inputs described in the reports. Archived build hashes refer to original inputs, including the original draft before adding public safety annotations. Hashes of excluded inputs are for identification only.
