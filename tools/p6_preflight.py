# SPDX-License-Identifier: GPL-2.0-only
"""UNTESTED. Read pinned source metadata and compare two scratch DTBs offline."""
from hashlib import sha256
from pathlib import Path
import re
import sys
import tempfile

from libfdt import Fdt, NOTFOUND

from board_check import BOARD, SCHEMA, SOC, diagnostics, rename, require, run

SEED = BOARD.parents[1] / "configs/ge550-p6.UNTESTED"
REV = "4adee008140ab1b145888e83b05d5200212de49b"
TARGET = "target/linux/qualcommbe/"
BASE = "32e7814dd1408b1e1b6bff90cc493785e51bdc657d00d61dac10222c51689129"
PACKAGES = """base-files busybox procd libc libgcc fstools ubox ubus ubusd uci netifd logd
urngd urandom-seed jsonfilter ucode ucode-mod-fs ucode-mod-digest ethtool ip-tiny
kmod-libphy kmod-phylink kmod-i2c-core kmod-hwmon-core kmod-phy-realtek
kmod-pcs-qcom-ipq9574 kmod-qcom-ppe""".split()


def parse(text):
    result = {}
    for line in text.splitlines():
        if line.startswith("# CONFIG_") and line.endswith(" is not set"):
            line = line[2:-11] + "=n"
        if not line or line.startswith("# "):
            continue
        match = re.fullmatch(r'CONFIG_([\w.-]+)=(y|n|"")', line)
        require(match and match[1] not in result, "Bad or duplicate seed setting")
        result[match[1]] = match[2]
    return result


def check_seed(text, profiles):
    cfg = parse(text)
    yes = {"TARGET_qualcommbe", "TARGET_qualcommbe_ipq95xx", "TARGET_MULTI_PROFILE",
           "TARGET_ROOTFS_INITRAMFS", "TARGET_INITRAMFS_COMPRESSION_NONE"}
    yes.update("PACKAGE_" + name for name in PACKAGES)
    values = {key: "y" for key in yes}
    values["EXTERNAL_CPIO"] = '""'
    require({k: v for k, v in cfg.items() if v != "n"} == values, "Unexpected seed selection")
    disabled = """BUILDBOT TARGET_ALL_PROFILES TARGET_PER_DEVICE_ROOTFS TARGET_INITRAMFS_FORCE
    TARGET_ROOTFS_INITRAMFS_SEPARATE TARGET_ROOTFS_SQUASHFS TARGET_ROOTFS_EROFS
    TARGET_ROOTFS_EXT4FS TARGET_ROOTFS_UBIFS TARGET_ROOTFS_JFFS2 TARGET_ROOTFS_JFFS2_NAND
    TARGET_ROOTFS_CPIOGZ TARGET_ROOTFS_TARGZ""".split()
    disabled.extend("TARGET_DEVICE_qualcommbe_ipq95xx_DEVICE_" + p for p in profiles)
    disabled.extend("PACKAGE_" + p for p in """mtd ubi-utils uboot-envtools kmod-usb-core
    kmod-usb3 kmod-usb-dwc3 kmod-usb-dwc3-qcom kmod-mac80211 kmod-ath11k kmod-ath12k
    wpad-basic-mbedtls dropbear firewall4 dnsmasq""".split())
    for key in disabled:
        require(cfg.get(key) == "n", "Expected explicit exclusion " + key)


def metadata(repo):
    def read(name):
        return run("git", "--no-lazy-fetch", "-C", repo, "show", REV + ":" + name).stdout.decode()

    profiles = re.findall(r"^define Device/(\S+)", read(TARGET + "image/ipq95xx.mk"), re.M)
    require(len(profiles) == 4, "Unexpected profile inventory")
    seed = (SEED / ".config").read_text()
    check_seed(seed, profiles)
    for bad in (seed.replace("# CONFIG_PACKAGE_kmod-usb3 is not set", "CONFIG_PACKAGE_kmod-usb3=y"),
                seed.replace("CONFIG_PACKAGE_kmod-phy-realtek=y", ""),
                seed + "CONFIG_TARGET_qualcommbe_ipq95xx_DEVICE_qcom_rdp433=y\n",
                seed.replace("# CONFIG_TARGET_ROOTFS_UBIFS is not set", "CONFIG_TARGET_ROOTFS_UBIFS=y")):
        try:
            check_seed(bad, profiles)
        except ValueError:
            continue
        raise ValueError("Invalid seed accepted")
    print(f"UNTESTED seed {sha256(seed.encode()).hexdigest()} / {len(PACKAGES)} explicit packages")
    print(f"PASS no selected device among {len(profiles)} / 4 negative controls rejected")
    images = read("config/Config-images.in")
    for key in parse(seed):
        if key.startswith(("TARGET_INITRAMFS", "TARGET_ROOTFS", "EXTERNAL_CPIO")):
            require(re.search(r"config " + key + r"$", images, re.M), key)
    mods = "package/kernel/linux/modules/"
    drivers = {"libphy": "PHYLIB", "phylink": "PHYLINK", "phy-realtek": "REALTEK_PHY",
               "pcs-qcom-ipq9574": "PCS_QCOM_IPQ9574", "qcom-ppe": "QCOM_PPE"}
    net = read(mods + "netdevices.mk")
    for name, symbol in drivers.items():
        block = net.split("define KernelPackage/" + name + "\n", 1)[1].split("endef", 1)[0]
        require("CONFIG_" + symbol in block, name)
        for dep in re.findall(r"\+(kmod-[\w-]+)", block):
            require(dep in PACKAGES, dep)
    require("+kmod-i2c-core" in read(mods + "hwmon.mk") and
            "define KernelPackage/i2c-core\n" in read(mods + "i2c.mk"), "HWMON dependencies")
    busybox = read("package/utils/busybox/Config-defaults.in")
    for name in ("DMESG", "PING", "UDHCPC"):
        require(re.search(r"config BUSYBOX_DEFAULT_" + name + r"\s+bool\s+default y\b", busybox), name)
    fragments = "\n".join(read(path) for path in ("target/linux/generic/config-6.18",
                      TARGET + "config-6.18", TARGET + "ipq95xx/config-default"))
    merged = dict(re.findall(r"^(?:# )?CONFIG_(\w+)(=y|=m| is not set)$", fragments, re.M))
    for key in """NETDEVICES ETHERNET NET_VENDOR_QUALCOMM INET PROC_FS PROC_SYSCTL SYSCTL
    INTERCONNECT INTERCONNECT_CLK INTERCONNECT_QCOM COMMON_CLK HWMON I2C MDIO_BUS MDIO_IPQ4019 OF_MDIO PHYLIB QCA808X_PHY
    REGMAP_MMIO IPQ_CMN_PLL IPQ_GCC_9574 IPQ_NSSCC_9574 IPQ_NSSCC_QCA8K PHYLINK
    PINCTRL_IPQ9574 QCOM_SMD_RPM REGULATOR_QCOM_SMD_RPM""".split():
        require(merged.get(key) == "=y", "Target fragments " + key)
    policy = parse((SEED / "kernel-off.UNTESTED.txt").read_text())
    require(policy and set(policy.values()) == {"n"}, "Negative requirements only")
    conflicts = sorted(k for k in policy if merged.get(k) in ("=y", "=m"))
    require(re.search(r"^FEATURES:=.*\bnand\b", read(TARGET + "Makefile"), re.M) and
            "select NAND_SUPPORT" in read("scripts/target-metadata.pl"), "NAND feature")
    for file in ("package/base-files/Makefile", "package/system/fstools/Makefile"):
        require("+NAND_SUPPORT:ubi-utils" in read(file), file)
    print("PASS pinned metadata", REV, "/ driver mappings and BusyBox defaults")
    print("BLOCK target fragment conflicts", len(conflicts), *conflicts)
    print("BLOCK NAND_SUPPORT selects ubi-utils / no GE550 profile / unresolved Kconfig")


def p6_topology(data):
    fdt = Fdt(data)
    offset = fdt.path_offset
    bus = "/soc@0/mdio@90000"
    ppe = "/soc@0/ethernet-switch@3a000000"
    ports = ppe + "/ethernet-ports"
    p6 = ports + "/ethernet-port@6"
    phy = bus + "/ethernet-phy@3"
    pcs = "/soc@0/ethernet-pcs@7a20000/pcs-mii@0"
    for parent, child in [(bus, phy), (ports, p6)]:
        first = fdt.first_subnode(offset(parent))
        require(first == offset(child) and fdt.next_subnode(first, quiet=(NOTFOUND,)) == -NOTFOUND,
                "Expected exactly one child under " + parent)
    for path in (phy, p6, pcs, ppe + "/ethernet-dma"):
        while path:
            status = fdt.getprop(offset(path), "status", quiet=(NOTFOUND,))
            require(status == -NOTFOUND or status.as_str() in ("ok", "okay"), path)
            path = path.rsplit("/", 1)[0]
    for handle, dest in [("phy-handle", phy), ("pcs-handle", pcs)]:
        ref = fdt.getprop(offset(p6), handle).as_uint32()
        require(fdt.node_offset_by_phandle(ref) == offset(dest), handle)
    require(fdt.getprop(offset(p6), "phy-mode").as_str() == "usxgmii" and
            fdt.getprop(offset(p6), "managed").as_str() == "in-band-status" and
            fdt.getprop(offset(phy), "compatible").as_str() == "ethernet-phy-ieee802.3-c45",
            "Unexpected PHY or negotiation mode")
    for node in ("spi@79b0000", "mmc@7804000", "usb@8af8800", "remoteproc@cd00000",
                 "pcie@10000000", "pcie@18000000", "pcie@20000000", "pcie@28000000"):
        require(fdt.getprop(offset("/soc@0/" + node), "status").as_str() == "disabled", node)
    require(fdt.getprop(offset("/memory@40000000"), "reg")[-8:] == bytes(8), "RAM handoff drift")
    print("PASS P6 -> PCS2 ch0 and C45 @3 / QPIC, MMC, USB, WCSS and four PCIe hosts disabled")
    print("BLOCK memory length zero / address handoff Unknown")


def trees(lab, scratch):
    k = lab / "linux-6.18.67"
    q = k / "arch/arm64/boot/dts/qcom"
    soc, schema = q / "ipq9574.dtsi", lab / "schema.json"
    for file, digest in [(soc, SOC), (schema, SCHEMA)]:
        require(sha256(file.read_bytes()).hexdigest() == digest, file.name)
    (scratch / soc.name).write_text("#define GE550_NAMING_STUDY 1\n" + rename(soc.read_text()))
    archive = (BOARD / "logs/board-findings.log").read_text().split("[v2 UNTESTED]\n")[1]
    expected = [line[3:] for line in archive.split("[negative UNTESTED]")[0].splitlines()]
    require(len(expected) == 16, "Missing baseline diagnostics")
    for case in ("v2", "ram"):
        source = BOARD / f"ge550-p6-{case}.UNTESTED.dts"
        cpp = run("clang", "-E", "-P", "-nostdinc", "-undef", "-D__DTS__", "-x",
                  "assembler-with-cpp", "-I", scratch, "-I", k / "include", "-I", q, source)
        dt = run("dtc", "-I", "dts", "-O", "dtb", data=cpp.stdout)
        digest = sha256(dt.stdout).hexdigest()
        warnings = re.findall(rb"Warning .*", dt.stderr)
        blob = scratch / f"{case}.UNTESTED.dtb"
        blob.write_bytes(dt.stdout)
        check = run("dt-validate", "-s", schema, blob)
        raw = (check.stdout + check.stderr).decode()
        require("Traceback" not in raw and diagnostics(raw) == expected, "Schema delta")
        tree = run("dtc", "-I", "dtb", "-O", "dts", data=dt.stdout).stdout.decode()
        if case == "v2":
            require(digest == BASE and len(warnings) == 4, "P6 v2 drift")
            baseline, old = tree, warnings
        else:
            p6_topology(dt.stdout)
            require(warnings == old, "DTC warning delta")
            block = tree.split("ethernet-port@6 {", 1)[1].split("};", 1)[0]
            label = 'label = "p6";'
            require(label in block and tree.count(label) == 1, "P6 label")
            require(re.sub(r'(?m)^[ \t]*label = "p6";\n', "", tree) == baseline,
                    "Unexpected change beyond P6 label")
        print(case, "UNTESTED DTB", digest, "/ 4 dtc warnings / 16 schema findings")
    print("PASS decompiled delta limited to ethernet-port@6 label p6")
    print("NO-GO toolchain, firmware, hardware. Static checks only.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("p6_preflight.py DTSTUDY OPENWRT")
    metadata(Path(sys.argv[2]).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        trees(Path(sys.argv[1]).resolve(), Path(tmp))
