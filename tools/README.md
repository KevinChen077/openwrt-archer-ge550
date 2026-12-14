# Offline tools

Start with `python3 tools/check_evidence.py` in the repository root. It reads committed text only. Python 3.9+ is sufficient. Run the historical checks with assertions enabled.

| Tool | Inputs and working directory | Result |
|---|---|---|
| `outputs/ge550-minimal/prepare.py` | Fresh selected Linux tree in `work/dtstudy`, pinned OpenWrt in `work/openwrt`, prepared Docker container | Applies selected patches to the scratch tree |
| `ub-check.sh`, `check.sh` in the same directory | Container paths `/study` for scratch files and `/out` for this repository's read-only `outputs` | UNTESTED DT fixtures, compiler logs and schema diagnostics |
| `audit.py`, `ports.py` in the same directory | Run from the scratch directory with the generated files and local vendor sources | Regenerate TSV tables and schema differences. The vendor switch excerpt stays local. |
| `tools/p6_preflight.py` | Prepared DTSTUDY and local OpenWrt Git objects. See [RAM preparation](../outputs/ge550-minimal/p6-preflight.md). | Checks the unresolved seed, four negative controls, compiled topology and DT delta. Expected blockers are printed. |
| `tools/board_check.py` | Prepared Linux 6.18.67 study tree, pinned OpenWrt and a new scratch directory. See [P6 v2](../outputs/ge550-minimal/binding-v2.md). | Recreates the reference cases, checks allowed DT changes, emits UNTESTED local DTBs and publishes text summaries only. |
| `tools/compare_ui.py` | Pinned reference JSON and previously saved JS files listed in [the manifest](../evidence/ui-130.tsv) | Recomputes the published UI comparison. Inputs must match their hashes. |
| `tools/compare_firmware.py` | Three official US V1 ZIPs in version order, see [reproduction instructions](../outputs/ge550-minimal/api-firmware-2026-12-14.md) | Reads the BIN members in memory and prints a TSV of hashes and outer markers. |
| `tools/refs.py`, `tools/scan.py` | Run from a private scratch directory of previously obtained stock UI files. Pass a regex to scan. | Field index or match offsets. Review outputs before sharing. |
| `tools/logcheck.py` | Pass the path of a trusted local gzip/tar export from the recorded build | Local aggregate checks only. Never submit the source archive. |
| `tools/render.py`, `tools/detail.py` | From the repository root with an independently obtained copy of exhibit 7426029 in `output/pdf/7426029.pdf`, PyMuPDF and Pillow. Run render first. | Local page crops and selected details. Checksum values can depend on renderer versions. |

See [environment and source layout](../outputs/ge550-minimal/validation.md) and [the pinned inputs](../outputs/ge550-minimal/logs/inputs-and-build.sha256). These paths describe the original private workspace. In the public checkout, `work/`, `output/` and `tmp/` are ignored. The committed .log files are offline compiler and analysis results only.
