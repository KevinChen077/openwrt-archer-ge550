# SPDX-License-Identifier: GPL-2.0-only
"""UNTESTED. Verify the RAM experiment at both configuration boundaries."""
from pathlib import Path
from hashlib import sha256
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EIGHT = "MMC MTD_NAND_QCOM MTD_RAW_NAND MTD_SPI_NAND MTD_UBI QCOM_Q6V5_WCSS_SEC SPI_QPIC_SNAND USB"


def check(ok, why):
    if not ok:
        raise SystemExit("FAIL " + why)


def config(path):
    data = {}
    for line in Path(path).read_text().splitlines():
        if line.startswith("CONFIG_") and "=" in line:
            key, value = line[7:].split("=", 1)
            check(key not in data, key)
            data[key] = value
    return data


def expect(data, keys, value="y"):
    for key in keys.split():
        check(data.get(key, "n") == value, key + " should be " + value)


def kernel(before, after):
    base, ram = config(before), config(after)
    expect(base, EIGHT)
    expect(ram, EIGHT, "n")
    expect(ram, """MTD MTD_SPI_NOR USB_SUPPORT USB_DWC3 ATH11K ATH12K CFG80211 MAC80211
           UEVENT_HELPER FW_LOADER_USER_HELPER FW_LOADER_USER_HELPER_FALLBACK QCOM_Q6V5_WCSS SCSI BLK_DEV_SD BLK_DEV_LOOP SQUASHFS F2FS_FS INITRAMFS_FORCE""", "n")
    expect(ram, """ARM64 ARCH_QCOM OF COMMON_CLK REGMAP_MMIO RESET_CONTROLLER INTERCONNECT
           INTERCONNECT_CLK INTERCONNECT_QCOM IPQ_CMN_PLL IPQ_GCC_9574 IPQ_NSSCC_9574
           IPQ_NSSCC_QCA8K PINCTRL_IPQ9574 QCOM_SMEM QCOM_SCM QCOM_SMD_RPM REGULATOR_QCOM_SMD_RPM
           NVMEM NVMEM_QCOM_QFPROM BLK_DEV_INITRD INITRAMFS_COMPRESSION_NONE TMPFS PROC_FS
           SYSFS SYSCTL PROC_SYSCTL NETDEVICES ETHERNET NET_VENDOR_QUALCOMM INET MODULES PHYLIB
           MDIO_BUS MDIO_IPQ4019 OF_MDIO PHYLINK SWPHY PHY_PACKAGE QCA808X_PHY QCOM_NET_PHYLIB
           PHY_COMMON_PROPS REALTEK_PHY REALTEK_PHY_HWMON HWMON I2C""")
    expect(ram, "PCS_QCOM_IPQ9574 QCOM_PPE", "m")
    check(ram.get("MODPROBE_PATH") == '""', "unexpected kernel module helper")
    check(ram.get("INITRAMFS_SOURCE") == '"tmp/UNPOPULATED-rootfs tmp/ram-config.init-cpio-list '
          'target/linux/generic/image/initramfs-base-files.txt"', "ramdisk input plan")
    print("PASS ARM64 Kconfig, eight y -> n or absent", EIGHT)
    print("PASS early MDIO/PHY and system providers built-in, PCS and PPE requested as modules")
    print("UNTESTED configuration only. No rootfs contents, module binding or boot validated.")


def openwrt():
    cfg = config(".config")
    check(cfg.get("TARGET_PROFILE") == '"DEVICE_ge550_ram"', "profile")
    expect(cfg, "TARGET_qualcommbe_ipq95xx_DEVICE_ge550_ram TARGET_ROOTFS_INITRAMFS "
           "TARGET_INITRAMFS_COMPRESSION_NONE USES_INITRAMFS")
    expect(cfg, "NAND_SUPPORT EMMC_SUPPORT TARGET_MULTI_PROFILE TARGET_INITRAMFS_FORCE "
           "TARGET_ROOTFS_INITRAMFS_SEPARATE PACKAGE_ubi-utils PACKAGE_mtd", "n")
    check(cfg.get("EXTERNAL_CPIO") == '""', "external archive")
    check(not any(k.startswith("TARGET_ROOTFS_") and k != "TARGET_ROOTFS_INITRAMFS"
                  and v == "y" for k, v in cfg.items()), "extra filesystem")
    pkgs = {k[8:]: v for k, v in cfg.items() if k.startswith("PACKAGE_") and v in ("m", "y")}
    expected = {p: "y" for p in (HERE / "packages.txt").read_text().splitlines()}
    requested = config(HERE / "seed.txt")
    check(all(cfg.get(k) == v for k, v in requested.items()), "dropped seed request")
    check(pkgs == expected, "unexpected packages " + str(sorted(set(pkgs.items()) ^ set(expected.items()))))
    for app in "ASH SH_IS_ASH MOUNT CAT SLEEP DMESG PING UDHCPC".split():
        expect(cfg, "BUSYBOX_DEFAULT_" + app)
    expect(cfg, "BUSYBOX_CUSTOM", "n")
    init = Path("target/linux/generic/other-files/init")
    check(init.read_bytes() == (HERE / "init.sh").read_bytes(), "PID 1 drift")
    check(sha256(init.read_bytes()).hexdigest() ==
          "9e68806f50f3b14b27fef8ffe598a2cc7744c4b251d99fada0b97962bd7be273",
          "Review the new PID 1 storage and module paths before changing its digest")
    subprocess.run(["sh", "-n", init], check=True)
    check(Path("tmp/ram-config.init-cpio-list").read_text().strip() ==
          "file /init target/linux/generic/other-files/init 0755 0 0", "init list")
    check(Path("tmp/first").read_bytes() == Path(".config").read_bytes(), "OpenWrt config drift")
    print("PASS DEVICE_ge550_ram only, two identical OpenWrt expansions,", len(pkgs), "packages")
    print("PASS init list and BusyBox defaults, no NAND_SUPPORT, EMMC_SUPPORT, mtd or ubi-utils")
    # Resolve a negative control without touching the real input or output.
    target = Path("tmp/.config-target.in").read_text()
    key = "config TARGET_qualcommbe_ipq95xx\n"
    check(target.count(key) == 1, "target definition")
    control = target.replace(key, key + "\tselect NAND_SUPPORT\n")
    Path("tmp/nand.in").write_text(control)
    Path("tmp/target.in").write_text(Path("target/Config.in").read_text().replace(
        "tmp/.config-target.in", "tmp/nand.in"))
    Path("tmp/control.in").write_text(Path("Config.in").read_text().replace(
        "target/Config.in", "tmp/target.in"))
    subprocess.run(["scripts/config/conf", "--defconfig=.config", "tmp/control.in"],
                   env=dict(os.environ, KCONFIG_CONFIG="tmp/control.config"),
                   stdout=subprocess.DEVNULL, check=True)
    expect(config("tmp/control.config"), "NAND_SUPPORT PACKAGE_ubi-utils")
    check(config(".config") == cfg, "control contaminated actual seed")
    print("PASS isolated NAND_SUPPORT control selects ubi-utils")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        os.chdir(sys.argv[1])
        openwrt()
    elif len(sys.argv) == 3:
        kernel(*sys.argv[1:])
    else:
        raise SystemExit("check.py OPENWRT_SCRATCH or check.py BASE_CONFIG RAM_CONFIG")
