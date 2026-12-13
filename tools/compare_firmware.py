# SPDX-License-Identifier: GPL-2.0-only
"""Record container evidence only. No extraction to disk or execution."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

# The labelling comes from the US V1 release page and the single BIN in each ZIP.
RELEASES = [
    ("1.0.4", "20240920", "33993"),
    ("1.1.2", "20250828", "57093"),
    ("1.3.0", "20260331", "26942"),
]
MAGIC = {
    "squashfs": b"hsqs", "ubi": b"UBI#", "fit_or_fdt": b"\xd0\x0d\xfe\xed",
    "elf": b"\x7fELF", "uimage": b"\x27\x05\x19\x56", "xz": b"\xfd7zXZ\x00",
    "dropbear_ascii_ci": b"dropbear", "port_ascii": b"20001",
}


def row(path, version, build, rel):
    with ZipFile(path) as z:
        member, = [f for f in z.infolist() if f.filename.lower().endswith(".bin")]
        if (not member.filename.startswith("ge550v1-") or
                f"ver{version.replace('.', '-')}-P1[{build}-rel{rel}]" not in member.filename or
                not 4096 < member.file_size < 100_000_000):
            raise ValueError("Unexpected BIN member for " + version)
        data = z.read(member)
    markers = [(data.lower() if name.endswith("_ci") else data).count(magic)
               for name, magic in MAGIC.items()]
    return (version, build, rel, sha256(path.read_bytes()).hexdigest(),
            sha256(data).hexdigest(), len(data), int.from_bytes(data[:4], "big"),
            data[:4096].find(b"fw-type:Cloud"), *markers)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: compare_firmware.py US_104.zip US_112.zip US_130.zip")
    records = [row(Path(p), *v) for p, v in zip(sys.argv[1:], RELEASES)]
    print("version", "build", "rel", "sha256_zip", "sha256_bin", "bytes", "be32",
          "cloud_offset", *MAGIC, sep="\t")
    for record in records:
        print(*record, sep="\t")
