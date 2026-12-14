# SPDX-License-Identifier: GPL-2.0-only
"""Check the published snapshot offline. No firmware, network or third-party modules."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote
import csv
import re

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "outputs/ge550-minimal"
LOG = BOARD / "logs"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        data = list(csv.DictReader(source, delimiter="\t"))
    check(data and all(None not in r and None not in r.values() for r in data),
          f"Malformed TSV: {path.name}")
    return data


def check_releases():
    files = rows(ROOT / "evidence/ui-130.tsv")
    sizes = {f["file"]: int(f["bytes"]) for f in files}
    check(len(files) == len(sizes) == 20, "Expected 20 archived JS files")
    check(all(re.fullmatch("[a-f0-9]{64}", f["sha256"]) for f in files), "JS hashes")
    delta = rows(BOARD / "api-diff.tsv")
    check([r["reference_line"] for r in delta] ==
          [str(i) for i in range(4, 215)] + ["-"] * 16, "Reference coverage")
    check(Counter((r["class"], r["comparison"]) for r in delta) == {
        ("form", "literal"): 56, ("fragment", "literal"): 1,
        ("form", "unseen"): 149, ("fragment", "incomparable"): 5,
        ("form", "sample_only"): 14, ("form", "relative_only"): 2,
    }, "UI evidence counts")
    for r in delta:
        if r["first_labeled_file"] != "-":
            check(0 <= int(r["char_offset"]) < sizes[r["first_labeled_file"]], "UI offset")
    firmware = rows(ROOT / "evidence/us-firmware-UNTESTED.tsv")
    check([(r["version"], r["build"], r["rel"]) for r in firmware] == [
        ("1.0.4", "20240920", "33993"), ("1.1.2", "20250828", "57093"),
        ("1.3.0", "20260331", "26942")], "US release set")
    for f in firmware:
        check(f["bytes"] == f["be32"] and f["cloud_offset"] == "20", "BIN envelope")
        for key in ("sha256_bin", "sha256_zip"):
            check(re.fullmatch("[a-f0-9]{64}", f[key]), "Release hash")
        for marker in ("squashfs", "ubi", "fit_or_fdt", "elf", "uimage", "xz",
                       "dropbear_ascii_ci", "port_ascii"):
            check(f[marker] == "0", "Revisit firmware observations")


def validate():
    check_releases()
    nodes = rows(BOARD / "nodes.tsv")
    check(len(nodes) == len({n["path"] for n in nodes}) == 176, "Node count")
    check(Counter(n["p6_effective"] for n in nodes) == {"available": 129, "blocked": 47},
          "Effective status changed")
    check(len(rows(BOARD / "draft-source.tsv")) == 170, "Draft count")
    ports = [n for n in nodes if "/ethernet-ports/ethernet-port@" in n["path"]]
    check(len(ports) == 1 and ports[0]["path"].endswith("@6"), "Expected P6 only")
    check(ports[0]["phy_target"].endswith("/ethernet-phy@3") and
          ports[0]["pcs_target"].endswith("/ethernet-pcs@7a20000/pcs-mii@0"),
          "Unexpected PHY or PCS")
    mappings = rows(BOARD / "ports.tsv")
    facts = rows(LOG / "ub-switch.tsv")
    addresses = {int(r["node"].split("@")[1]) + 1: int(r["decimal_values"])
                 for r in facts if r["property"] == "phy_address"}
    check(len(mappings) == 6 and addresses == {int(r["PPE_ID"]): int(r["DTS位址_十進位"])
                                                for r in mappings}, "Vendor address mismatch")
    for name, expected in (("baseline", 23), ("p6", 19)):
        lines = (LOG / f"{name}.schema.log").read_text().splitlines()
        check(sum(line.startswith(f"{name}.UNTESTED.dtb: ") for line in lines) == expected,
              f"{name} diagnostic count")
    check("reset-names" in (LOG / "negative.schema.log").read_text(), "Negative control")
    photos = rows(ROOT / "evidence/fcc-renders.tsv")
    check(len(photos) == 28 and all(int(r["photo"]) == i and int(r["page"]) == (i + 1) // 2
                                  for i, r in enumerate(photos, 1)), "FCC page order")
    for record in photos + rows(BOARD / "web-evidence.tsv"):
        check(re.fullmatch("[a-f0-9]{64}", record["sha256"]), "Invalid digest")
    for doc in [*ROOT.glob("*.md"), *(ROOT / "outputs").rglob("*.md"), *(ROOT / "configs").rglob("*.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            if link.startswith(("https://", "http://", "#")):
                continue
            path = (doc.parent / unquote(link.split("#")[0])).resolve()
            check(ROOT in path.parents and path.exists(), f"{doc.name} missing {link}")
    seed = ROOT / "configs/ge550-p6.UNTESTED/.config"
    report = (LOG / "p6-preflight.log").read_text()
    check(sha256(seed.read_bytes()).hexdigest() in report, "P6 seed digest")
    check("BLOCK target fragment conflicts 8 " in report and
          report.count("4 dtc warnings / 16 schema findings") == 2 and
          "NO-GO toolchain, firmware, hardware." in report, "P6 preflight report")
    lab = ROOT / "configs/ram-only.UNTESTED"
    summary = (LOG / "ram-only.log").read_text()
    packages = (lab / "packages.txt").read_text().splitlines()
    check(len(set(packages)) == len(packages) == 47 and "ubi-utils" not in packages
          and "fstools" in packages and "kmod-phy-realtek" in packages, "RAM package list")
    check(sha256((lab / "init.sh").read_bytes()).hexdigest() in (lab / "check.py").read_text(),
          "RAM init digest")
    check("47 packages" in summary and "eight y -> n or absent" in summary
          and "control selects ubi-utils" in summary, "RAM configuration record")
    runs = rows(LOG / "board-runs.tsv")
    expected = {"p6": (4, 19), "rdp": (10, 16), "askey": (10, 31),
                "v2": (4, 16), "negative": (4, 17)}
    check(len(runs) == len(expected), "Board run count")
    sections = {}
    for line in (LOG / "board-findings.log").read_text().splitlines():
        if line.startswith("["):
            name = line[1:].split()[0]
            sections[name] = []
        else:
            sections[name].append(line[3:])
    check(list(sections) == [r["fixture"] for r in runs] == list(expected), "Board cases")
    for run in runs:
        name = run["fixture"]
        check(re.fullmatch("[a-f0-9]{64}", run["sha256_UNTESTED_dtb"]), "Board digest")
        check((int(run["dtc_warnings"]), int(run["diagnostics"])) == expected[name]
              and len(sections[name]) == expected[name][1], "Board counts")
    check(Counter(sections["negative"]) - Counter(sections["v2"]) == Counter([
        "ethernet-switch@3a000000 (qcom,ipq9574-ppe): ethernet-ports:ethernet-port@6: "
        "'reset-names' is a required property"]), "P6 v2 negative control")
    print("PASS: archived evidence and links. P6 19, P6 v2 16 diagnostics. UNTESTED.")


if __name__ == "__main__":
    validate()
