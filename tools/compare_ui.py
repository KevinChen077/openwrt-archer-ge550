# SPDX-License-Identifier: GPL-2.0-only
"""Reproduce the pinned GE550 comparison from local inputs. Never execute JS."""
import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "db783e767239d88c855e9d6c6392ea9b2edbe22ea91467b6831872b1a26809e4"
LITERAL = re.compile(r"""(["'\x60])(/?[\w/-]+\?form(?:=[\w-]+)?)\1""")
# Only ordinary UI features get a human-readable label in the public table.
LABELS = {
    "/admin/status?form=all": "status/all",
    "/admin/status?form=router": "status/router",
    "/admin/status?form=internet": "status/internet",
    "/admin/status?form=wan_speed": "status/wan_speed",
    "/admin/status?form=menu_status": "status/menu_status",
    "/admin/status?form=network_map": "status/network_map",
    "/admin/status?form=user_experience_plan_switch": "status/user_experience_plan_switch",
    "/admin/syslog?form": "syslog stem",
    "/admin/syslog?form=save_log": "syslog/save_log",
    "/admin/easymesh_network?form=get_mesh_topo": "easymesh_network/get_mesh_topo",
    "/admin/wireless?form=multi_network": "wireless/multi_network",
    "/admin/system?form=sysmode": "system/sysmode",
    "/admin/system?form=sysmode_v2": "system/sysmode_v2",
    "/admin/system?form=ex_mode_switch": "system/ex_mode_switch",
    "/accessibility?form=accessibility_state": "accessibility state",
    "/login?form=get_logo_url": "logo",
    "/login?form=get_login_mode": "login mode",
    "/admin/firmware?form=upgrade": "firmware information",
}


def verified(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Wrong input digest for " + path.name)
    return data.decode("utf-8")


def compare(baseline, directory):
    raw = verified(baseline, PIN)
    old = {json.loads(s.strip().rstrip(",")): i for i, s in enumerate(raw.splitlines(), 1)
           if s.strip().startswith('"/')}
    if list(old) != json.loads(raw)["routes"] or len(old) != 211:
        raise ValueError("Reference line mapping failed")
    with (ROOT / "evidence/ui-130.tsv").open(encoding="utf-8") as src:
        files = list(csv.DictReader(src, delimiter="\t"))
    hits = defaultdict(list)
    for entry in files:
        name = entry["file"]
        text = verified(directory / name, entry["sha256"])
        matches = list(LITERAL.finditer(text))
        if len(matches) != text.count("?form"):
            raise ValueError("Unclassified literal in " + name)
        for m in matches:
            key = "/" + m[2].lstrip("/")
            hits[key].append((name, m.start(2), m[2] == key))
        if name == "index-DmGvaJtd.js":
            if 'Q="/admin/syslog?form"' not in text:
                raise ValueError("Unexpected syslog stem")
            forms = set(re.findall(r"\$\{Q\}=(\w+)", text))
            if forms != {"types", "filter", "log", "save_log", "mail"}:
                raise ValueError("Unexpected template variants")
    print("reference_line\tclass\tcomparison\tui_label\tfirst_labeled_file\tchar_offset")
    for key in [*old, *sorted(hits.keys() - old.keys())]:
        kind = "form" if re.fullmatch(r"/[\w/-]+\?form=[\w-]+", key) else "fragment"
        where = hits.get(key, [])
        if key not in old:
            status = "sample_only" if any(x[2] for x in where) else "relative_only"
        elif where:
            status = "literal" if any(x[2] for x in where) else "normalized"
        else:
            status = "unseen" if kind == "form" else "incomparable"
        label = LABELS.get(key, "-")
        # Avoid exposing sensitive route strings or private device data.
        file, offset = where[0][:2] if where and label != "-" else ("-", "-")
        print(old.get(key, "-"), kind, status, label, file, offset, sep="\t")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: compare_ui.py ROUTES_JSON LOCAL_JS_DIRECTORY")
    compare(Path(sys.argv[1]), Path(sys.argv[2]))
