# SPDX-License-Identifier: GPL-2.0-only
"""UNTESTED. Apply Kconfig file hunks only to a fresh Linux metadata extract."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

source = Path(sys.argv[1]).resolve() / "target/linux"
kernel = Path(sys.argv[2]).resolve()
if not (kernel / "Kconfig").is_file() or (kernel / "Makefile").exists() or (kernel / ".git").exists():
    raise SystemExit("Expected a fresh selective Linux metadata extract")
files = source / "generic/files"
for file in files.rglob("Kconfig*"):
    dest = kernel / file.relative_to(files)
    dest.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(file, dest)
for layer in ("generic/backport", "generic/pending", "generic/hack", "qualcommbe/patches"):
    folder = source / (layer + "-6.18")
    if not folder.is_dir() or (folder / "series").exists():
        raise SystemExit("Unexpected patch layout")
    count = 0
    for item in sorted(folder.glob("*.patch")):
        text = item.read_bytes()
        for part in re.split(rb'(?m)(?=^--- (?:a/|/dev/null))', text):
            match = re.match(rb'--- (\S+)[^\n]*\n\+\+\+ (\S+)', part)
            if not match:
                continue
            origin, dest = match.groups()
            name = Path((origin if dest == b"/dev/null" else dest).decode())
            if not name.name.startswith("Kconfig"):
                continue
            if name.is_absolute() or ".." in name.parts:
                raise ValueError(name)
            result = subprocess.run(["patch", "-p1", "-F0", "-f"], input=part,
                                    cwd=kernel, capture_output=True)
            if result.returncode:
                raise ValueError((item.name, result.stdout, result.stderr))
            count += 1
    print(layer, count, "Kconfig sections")
