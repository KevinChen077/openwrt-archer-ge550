# SPDX-License-Identifier: GPL-2.0-only
"""Offline UNTESTED DT experiments. Read-only inputs, new empty output directory."""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
import sys

BOARD = Path(__file__).resolve().parents[1] / "outputs/ge550-minimal"
SOC = "fefbae8781addc0e8c33224a2bdb511e94a1439bb1050322d20c70636bbac9bb"
SCHEMA = "c8c0acf747b223b19126a25b4418faacb2fa5f8e65735a3a87d9be2f52efdd23"
RENAMES = [
    ("mdio-pins", "mdio-state"),
    ("mdc-state", "mdc-pins"),
    ("mdio-state", "mdio-pins"),
    ("ethernet@3a000000", "ethernet-switch@3a000000"),
    ("uniphy-ch@0", "pcs-mii@0"),
]


def require(test, why):
    if not test:
        raise ValueError(why)


def run(*args, data=None, cwd=None):
    proc = subprocess.run(args, input=data, cwd=cwd, capture_output=True)
    if proc.returncode:
        sys.stderr.buffer.write(proc.stderr)
        proc.check_returncode()
    return proc


def rename(text):
    # A single pass prevents re-substituting the parent and child in TLMM.
    names = dict(RENAMES)
    pattern = r"(?<![\w-])(" + "|".join(map(re.escape, names)) + r")(?=\s*\{)"
    require(sorted(re.findall(pattern, text)) == sorted(names), "Unexpected node names")
    return re.sub(pattern, lambda m: names[m[1]], text)


def diagnostics(text):
    return [s.split(".dtb: ", 1)[1] for s in text.splitlines() if ".dtb: " in s]


def study(lab, openwrt, dest):
    k = lab / "linux-6.18.67"
    q = k / "arch/arm64/boot/dts/qcom"
    soc = q / "ipq9574.dtsi"
    schema = lab / "schema.json"
    for path, expected in [(soc, SOC), (schema, SCHEMA)]:
        require(sha256(path.read_bytes()).hexdigest() == expected, path.name)
    target = openwrt / "target/linux/qualcommbe"
    dest.mkdir()
    header = k / "include/uapi/linux/input-event-codes.h"
    if not header.is_file():
        header = lab.parent / "board2/linux-event-codes.h"
    require(sha256(header.read_bytes()).hexdigest() ==
            "bebc815d1009c147215b3e642bed07bea47c3c684f53f5b91269f108cdc04a48",
            "Linux input header mismatch")
    shutil.copyfile(header, dest / "linux-event-codes.h")
    alt = dest / "names"
    alt.mkdir()
    (alt / soc.name).write_text("#define GE550_NAMING_STUDY 1\n" + rename(soc.read_text()))
    # The original preparation script only patched the common SoC file.
    rdp = dest / "rdp"
    rdp.mkdir()
    for f in ["ipq9574-rdp433.dts", "ipq9574-rdp-common.dtsi"]:
        shutil.copyfile(q / f, rdp / f)
    for num in range(347, 352):
        patch, = (target / "patches-6.18").glob(f"{num:04d}-*.patch")
        result = run("patch", "-p6", "-F0", "-f", data=patch.read_bytes(), cwd=rdp)
        require(b"offset" not in result.stdout and b"fuzz" not in result.stdout, patch.name)
    sources = {
        "p6": BOARD / "ge550-p6.UNTESTED.dts",
        "rdp": rdp / "ipq9574-rdp433.dts",
        "askey": target / "dts/ipq9570-sbe1v1k.dts",
        "v2": BOARD / "ge550-p6-v2.UNTESTED.dts",
    }
    results = {}
    summary = ["fixture\tdtc_warnings\tdiagnostics\tsha256_UNTESTED_dtb"]
    for name in [*sources, "negative"]:
        if name == "negative":
            cpp = v2_cpp
            line = b'reset-names = "mac", "rx", "tx";'
            require(cpp.count(line) == 1, "Negative control target")
            cpp = cpp.replace(line, b"")
        else:
            extra = ["-I", alt] if name == "v2" else []
            cpp = run("clang", "-E", "-P", "-nostdinc", "-undef", "-D__DTS__",
                      "-x", "assembler-with-cpp", *extra, "-I", k / "include",
                      "-I", q, "-I", dest, sources[name]).stdout
        if name == "v2":
            v2_cpp = cpp
        binary = run("dtc", "-I", "dts", "-O", "dtb", data=cpp)
        blob = dest / (name + ".UNTESTED.dtb")
        blob.write_bytes(binary.stdout)
        (dest / (name + ".warnings")).write_bytes(binary.stderr)
        tree = run("dtc", "-I", "dtb", "-O", "dts", data=binary.stdout).stdout.decode()
        if name == "p6":
            require(binary.stdout == (lab / "p6.UNTESTED.dtb").read_bytes(), "P6 drift")
            expected, removed = re.subn(r'(?m)^\s*reset-names = "edma";\n', '', rename(tree))
            require(removed == 1, "Expected exactly one EDMA name")
        if name == "v2":
            require(tree == expected, "Unexpected change to tree properties or topology")
        validation = run("dt-validate", "-s", schema, blob)
        raw = (validation.stdout + validation.stderr).decode().replace(str(blob), blob.name)
        require("Traceback" not in raw, "Validation exception")
        (dest / (name + ".schema.log")).write_text(raw)
        results[name] = diagnostics(raw)
        summary.append("\t".join([name, str(binary.stderr.count(b"Warning (")),
                                 str(len(results[name])), sha256(binary.stdout).hexdigest()]))
        print(summary[-1], flush=True)
    require(results["p6"] == diagnostics((BOARD / "logs/p6.schema.log").read_text()), "P6 diagnostics")
    # Keep node identity and rule. Ignore board-specific numeric phandles.
    def key(msg):
        if "pinctrl@1000000 " in msg and "'mdio-pins'" in msg:
            return "TLMM mdio-pins"
        return re.sub(r"\[\[.*?\]\]", "[specifiers]", msg)
    common = {key(s) for s in results["rdp"]} & {key(s) for s in results["askey"]}
    require([i for i, s in enumerate(results["p6"], 1) if key(s) in common] ==
            list(range(5, 20)), "Reference board overlap changed")
    wanted = [s.replace("ethernet@3a000000", "ethernet-switch@3a000000")
              .replace(", 'uniphy-ch@0' do not match", " does not match") for i, s in enumerate(results["p6"], 1)
              if i not in (5, 11, 12)]
    require(results["v2"] == wanted, "Unexpected diagnostic change")
    require(len(results["negative"]) == len(wanted) + 1, "Negative diagnostic delta")
    require(any("ethernet-port@6" in s and "reset-names" in s for s in results["negative"]),
            "Missing negative control")
    require(not any("ethernet-port@6" in s for s in results["v2"]), "P6 port regression")

    (dest / "board-runs.tsv").write_text("\n".join(summary) + "\n")
    with (dest / "board-findings.log").open("w") as log:
        for name, records in results.items():
            print(f"[{name} UNTESTED]", file=log)
            for i, msg in enumerate(records, 1):
                print(f"{i:02} {msg}", file=log)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("board_check.py DTSTUDY OPENWRT NEW_SCRATCH_DIR")
    study(*(Path(p).resolve() for p in sys.argv[1:]))
