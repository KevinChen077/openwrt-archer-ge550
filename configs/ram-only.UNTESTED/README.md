# GE550 RAM-only configuration lab · UNTESTED

[繁體中文研究報告及放行條件](../../outputs/ge550-minimal/ram-only.md) · [Recorded checks](../../outputs/ge550-minimal/logs/ram-only.log) · [Driver handoff](../../outputs/ge550-minimal/ram-handoff.md)

This experiment resolves configuration and produces text only. **Stop before compilation or hardware use.** The isolated profile has no image builder, board address, firmware recipe or populated rootfs. It does not register a device in the upstream checkout. The older P6 seed remains a historical input for the earlier regression test.

## Inputs

Use a clean, case-sensitive Linux scratch volume, an unprivileged account and a local OpenWrt Git object database. Disable network access for both configuration stages. Set `OPENWRT` to the existing OpenWrt checkout and `LINUX_TAR` to the existing Linux 6.18.67 archive. Start at the GE550 repository root. Paths should contain no whitespace. Use a trusted source archive, the Git tar comment only checks revision selection.

- OpenWrt [4adee008140ab1b145888e83b05d5200212de49b](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b), base packages only, no feed updates. Linux SHA-256 from [kernel-6.18](https://github.com/openwrt/openwrt/blob/4adee008140ab1b145888e83b05d5200212de49b/target/linux/generic/kernel-6.18).
- GNU Make 4.x, Bash, POSIX shell, GNU awk, sed, grep, tar, find, xz, Perl with Time::Piece, Digest::MD5 and JSON::PP, Python 3.9+, host C compiler, Bison 3.8, Flex 2.6, patch, clang with AArch64 support and an ELF linker. The helper programs are host tools. No target toolchain build is invoked.
- The recorded run used Debian 12 arm64 for OpenWrt metadata with Make 4.3 and `HOSTCC=tcc` 0.9.27. Its host-only C flag suppresses a glibc regex array bound unsupported by TinyCC. Five return-path warnings in OpenWrt scripts/config/util.c were observed. Bison 3.8.2 and Flex 2.6.4 generated the Linux parser. The Linux configuration step ran on macOS arm64 with Apple clang 21 and GNU aarch64-elf-ld 2.47.20260726. Its date suffix inflates the numeric LD_VERSION field. The selected target is aarch64_cortex-a53 with GCC 15.3.0, binutils 2.46.1 and musl 1.2.6. Repeat with that compiler before any future build. On Linux the script defaults to host cc and ld.lld. That combination has not been tested here.

## Reproduce without building firmware

```sh
set -eu
lab="$PWD/configs/ram-only.UNTESTED"
scratch=$(mktemp -d)
rev=4adee008140ab1b145888e83b05d5200212de49b
git --no-lazy-fetch -C "$OPENWRT" archive --format=tar "$rev" > "$scratch/ow.tar"
echo "5101aecb9198c8153f6915b5f5186333b8e5f01b7f19ae465f39c14dc3a0a54c  $LINUX_TAR" | sha256sum -c -
sh "$lab/resolve.sh" "$scratch/ow.tar" "$scratch/ow" > "$scratch/openwrt.log"
mkdir "$scratch/linux"
tar -xJf "$LINUX_TAR" -C "$scratch/linux" --strip-components=1 --wildcards \
  'linux-6.18.67/*Kconfig*' 'linux-6.18.67/scripts/*' \
  'linux-6.18.67/arch/arm64/tools/*' 'linux-6.18.67/include/linux/compiler*'
sh "$lab/linux.sh" "$scratch/ow" "$scratch/linux" "$scratch/ow/ram.baseline" \
  "$scratch/ow/tmp/ram-config/.config" > "$scratch/linux.log"
{
  echo 'GE550 RAM-only metadata / UNTESTED'
  grep '^PASS' "$scratch/openwrt.log"
  grep -E '^(generic/|qualcommbe/|PASS|UNTESTED)' "$scratch/linux.log"
} > "$scratch/summary.log"
cmp "$scratch/summary.log" outputs/ge550-minimal/logs/ram-only.log
```

For the split-host run, generate `parser.tab.c`, `parser.tab.h` and `lexer.lex.c` under the extracted scripts/kconfig with `bison -t -d -o parser.tab.c parser.y` and `flex -o lexer.lex.c lexer.l` on Linux before copying the selective extract. Pass the same pinned OpenWrt source, both text requests and the path of the verified ELF linker via `LD` to the second host. Use fresh directories for every run.

## What passes

1. [resolve.sh](resolve.sh) edits only the new Git archive. It retains the qualcommbe/ipq95xx identifiers required by the kmod metadata, replaces the available device set with [one metadata profile](image.mk), removes NAND and eMMC features and excludes the board-specific base-files. The regular top-level and image make entry points reject dry runs after resolution.
2. The native OpenWrt scanner reads package and target declarations. The host conf parser expands [seed.txt](seed.txt) twice. [check.py](check.py) checks the exact [47-package list](packages.txt), the requested options and PID 1. A second Kconfig input selects NAND_SUPPORT and must restore ubi-utils. The [metadata makefile](metadata.mk) invokes only Kernel/SetInitramfs on text. The rootfs input deliberately does not exist.
3. [linux.sh](linux.sh) compares the unmodified platform defaults with the experiment including [kernel.txt](kernel.txt), CONFIG_KERNEL selections and package overrides. [kconfig_layers.py](kconfig_layers.py) adds three generic Kconfig files and applies 120 Kconfig patch sections in OpenWrt order. Both Linux outputs must survive olddefconfig unchanged. This is a selective configuration check. There is no headers_install, kernel object build, package compilation, module packaging, DT integration or link test.
4. [init.sh](init.sh) is reviewed source for a passive PID 1. It uses read-only proc/sysfs and a volatile tmpfs. It skips procd, preinit, persistent storage and explicit module loading. Packages such as fstools remain selected. The kernel can still probe built-in drivers before PID 1. **No Ethernet traffic or storage safety has been verified on hardware.**

## Pre-build checklist

- [x] Reproduce the two configuration levels, package closure at Kconfig level and negative NAND control. Preserve the P6 v2 checks.
- [x] Exclude the eight conflicting kernel features while preserving the required providers.
- [ ] Verify all distfiles, hashes, patches, package ABI and the exact OpenWrt compiler, libc and binutils versions. Repeat kernel configuration with that toolchain.
- [ ] Budget 18–32 GiB plus 8–10 GiB headroom. Plan for 42 GiB free on both the build volume and its backing storage. Allow 8 GiB guest RAM, preferably 12–16 GiB, and 3–4 jobs. The 2–6 hour cold build budget is an estimate.
- [ ] Inspect the future rootfs contents, executable /init, BusyBox interpreter, device nodes, module files, aliases, init selection and any fallback paths. Verify the absence of persistent writes. The lists here do not prove file-level results.
- [ ] Resolve hardware handoff, RAM reservations, clock and supply constraints, early MDIO responses, EDMA timing, safe observation and recovery. Obtain owner approval before any large build or hardware activity. **Current decision is No-Go.**
