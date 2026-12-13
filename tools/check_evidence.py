# SPDX-License-Identifier: GPL-2.0-only
"""Check the published snapshot offline. No firmware, network or third-party modules."""
from collections import Counter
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


def validate():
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
    for doc in [*ROOT.glob("*.md"), *(ROOT / "outputs").rglob("*.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
            if link.startswith(("https://", "http://", "#")):
                continue
            path = (doc.parent / unquote(link.split("#")[0])).resolve()
            check(ROOT in path.parents and path.exists(), f"{doc.name} missing {link}")
    print("PASS: archived evidence and local links. P6 still has 19 schema diagnostics. UNTESTED.")


if __name__ == "__main__":
    validate()
