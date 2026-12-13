# SPDX-License-Identifier: GPL-2.0-only
"""Run in work/dtstudy after extracting selected Linux sources. Inputs are read-only except the fresh Linux staging tree."""
import pathlib as P, re,shutil,subprocess
root=P.Path("linux-6.18.67")
base=P.Path("../openwrt/target/linux")
dst=root/"arch/arm64/boot/dts/qcom/ipq9574.dtsi"
assert not P.Path("vanilla.dtsi").exists()
shutil.copyfile(dst,"vanilla.dtsi")
prefix=("arch/arm64/boot/dts/qcom/ipq9574.dtsi","include/dt-bindings/","Documentation/devicetree/bindings/","drivers/net/ethernet/qualcomm/","drivers/net/pcs/","drivers/net/phy/","drivers/net/mdio/")
for tree in ("generic/files","qualcommbe/files","qualcommbe/files-6.18"):
    for f in sorted((base/tree).rglob("*")):
        name=str(f.relative_to(base/tree))
        if f.is_file() and name.startswith(prefix):
            (root/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(f,root/name)
            print("overlay",f)
for sub in ("generic/backport","generic/pending","generic/hack","qualcommbe/patches"):
    for patch in sorted((base/(sub+"-6.18")).glob("*.patch")):
        out=[]
        for h in re.split(rb"(?m)(?=^--- (?:a/|/dev/null))",patch.read_bytes()):
            m=re.match(rb"--- (?:a/(\S+)|/dev/null).*?\n\+\+\+ (?:b/(\S+)|/dev/null)",h)
            if m and (m[2] or m[1]).decode().startswith(prefix):
                out.append(h)
        if out:
            print(patch,flush=True)
            subprocess.run(["docker","exec","-i","ge550-dt-study","patch","-d",str(root),"-p1","--batch","--forward","-F0"],input=b"".join(out),check=True)
