# GE550 US V1.0 RAM-only 配置驗證與編譯前清單

**UNTESTED · 2026-12-15 · 結論**　通過 OpenWrt 與 Linux ARM64 的設定解析。**No-Go** 完整編譯、映像製作與實機測試。工程停在設定階段，等待機主的新硬體證據。本輪沒有操作路由器。

[英文重現步驟](../../configs/ram-only.UNTESTED/README.md) · [設定檔](../../configs/ram-only.UNTESTED/seed.txt) · [核心條件](../../configs/ram-only.UNTESTED/kernel.txt) · [47 個套件](../../configs/ram-only.UNTESTED/packages.txt) · [檢查紀錄](logs/ram-only.log) · [MDIO 與 EDMA](ram-handoff.md)

## 隔離方法與實際檢查

保留[原 P6 v2 預檢](p6-preflight.md)與所有板級草稿。以前未展開的種子仍供舊測試使用。新實驗從 O 的 git archive 建立全新目錄。O 固定為 [4adee008140ab1b145888e83b05d5200212de49b](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b)。除以下相對 O 的路徑，Linux 行號均以 6.18.67 或指定補丁為準。

1. [resolve.sh](../../configs/ram-only.UNTESTED/resolve.sh) 保留 qualcommbe/ipq95xx 名稱，讓原有 Kmod 的 target 條件繼續生效。只在副本縮減 FEATURES 為 ramdisk、fpu、rtc，將原板型 base-files 移出安裝路徑。[image.mk](../../configs/ram-only.UNTESTED/image.mk) 只向 DUMP 提供 DEVICE_ge550_ram，不繼承通用載入位址與 sysupgrade 配方。兩個一般 make 入口都已用 dry run 確認會拒絕。上游工作目錄未修改。
2. 使用 O/include/scan.mk 與 scripts/*-metadata.pl 讀取 3,286 筆基礎套件宣告，未新增 feeds。OpenWrt conf 兩次展開相同。26 個明選套件經預設與相依解析成 47 個 y，無 m 套件。這是設定層結果，尚無套件檔、ELF 相依或實際檔案清單。核對 BusyBox 預設選項以及 /init 的雜湊與 shell 語法。
3. 依 include/target.mk 173–217 和 include/kernel-defaults.mk 115–128 合併 generic、target、subtarget、CONFIG_KERNEL 與套件 override。呼叫原生 Kernel/SetInitramfs 產生文字，根目錄指向刻意不存在的 `tmp/UNPOPULATED-rootfs`。沒有生成 cpio。原廠 DTB 和 P6 DTS 均未被包入。
4. [Linux 設定腳本](../../configs/ram-only.UNTESTED/linux.sh) 只讀取本機既有核心封存檔的選取內容。補入三份 generic Kconfig，依序套用 backport 17、pending 38、hack 59、qualcommbe 6 個 Kconfig 區段。以 Linux 原生 conf 展開平台基準和 RAM 版，再跑 olddefconfig，均無差異。這次沒有編譯 Linux、套件或工具鏈。只編譯 host mkhash、兩個設定解析器並執行編譯器功能探測。
5. 兩份獨立副本的 OpenWrt 設定相同，SHA-256 `6ee4da944bb904130caa6b453ea34aba7f3f43709ce7f59a09a5b52a3864746d`。兩份 Linux RAM 結果同為 `840f8e51c8e6e66921d0fbb5762d924f355715275d5ce2c140684a824fdbe98d`。UID/GID、編譯器版本等會影響完整雜湊，跨環境以選項與驗證摘要為準。另在暫存結果逐項注入八個衝突，分別移除 Realtek、PCS、PPE，共 11 個反例全部被檢查器拒絕。

## 八項衝突的處理

基準使用 O 三層核心預設，不包含其他板型的套件選擇。實驗版包含套件覆蓋。表中的「隱藏」指 Kconfig 前置條件不成立，結果沒有 y 或 m。檢查器同時要求基準存在且為 y，避免把拼錯的名稱算作修復。

|CONFIG_ 符號|基準 → RAM|原始碼與判定|
|---|---|---|
|MMC|y → n|drivers/mmc/Kconfig 6–16，停用主控制器族，無 eMMC rootfs|
|MTD_RAW_NAND|y → 隱藏|drivers/mtd/nand/raw/Kconfig 2–11，移除 MTD 父項，連帶移除 NAND core/ECC 消費者|
|MTD_NAND_QCOM|y → 隱藏|同檔 307–313，屬於 raw NAND 子選單，與 Ethernet 無直接相依|
|MTD_SPI_NAND|y → 隱藏|drivers/mtd/nand/spi/Kconfig 2–9，移除 NAND 路徑，未為此關閉所有 SPI|
|SPI_QPIC_SNAND|y → 隱藏|drivers/spi/Kconfig 968–975，依賴 MTD，另明確取消控制器|
|MTD_UBI|y → 隱藏|drivers/mtd/ubi/Kconfig 2–12，停用 UBI。CRC32 等共用功能由 Kconfig 決定|
|USB|y → 隱藏|drivers/usb/Kconfig 37–49，USB_SUPPORT=n。USB_OHCI_LITTLE_ENDIAN 仍為布林值，未啟用主機驅動|
|QCOM_Q6V5_WCSS_SEC|y → n|O/generic 對應 target/linux/generic/pending-6.18/830-03 第 42–54 行，取消 WCSS secure PIL。保留其他消費者需要的 SCM、SMEM 與 RPM|

另外排除 SPI NOR、SCSI disk、loop、SquashFS、F2FS、Wi-Fi 與常規 USB 路徑。保留 BLOCK 框架、NVMEM/QFPROM、I2C/HWMON、電源、PHY、時鐘、reset 和 interconnect 相依性。保留框架不代表允許實機寫入。**MDIO_IPQ4019、QCA808X_PHY、REALTEK_PHY、PHYLIB、PHYLINK 為 y，PCS_QCOM_IPQ9574、QCOM_PPE 為 m**。OpenWrt 的 kmod 套件 y 和 Linux 的驅動 y 意義不同。沒有驗證 .ko、實際 bind 或封包路徑。

## NAND_SUPPORT 與早期啟動

- O/scripts/target-metadata.pl 18、29、38 將 target features 轉為 EMMC_SUPPORT、NAND_SUPPORT、USES_INITRAMFS。package/base-files/Makefile 42–52 固定依賴 fstools、fwtool，另依 NAND_SUPPORT 引入 ubi-utils。package/system/fstools/Makefile 41 有相同條件，98–101 安裝 mount_root、factoryreset 與別名。實驗保留其必要套件，排除 mtd、ubi-utils、uboot-envtools。獨立反例在相同 target 選回 NAND_SUPPORT，實際解析出 PACKAGE_ubi-utils=y。config/Config-images.in 221–225 的 UBIFS_FREE_SPACE_FIXUP 預設 y 仍可見，僅供 include/image.mk 307 的 UBIFS 配方使用，沒有選 UBIFS 輸出。
- O/target/linux/generic/other-files/init 3–14 原本 export INITRAMFS=1，經 tmpfs、switch_root 交給 /sbin/init。package/base-files/files/etc/preinit 載入 lib/preinit。70_initramfs_test 第 5–9 行處理 initramfs hook，80_mount_root 第 36–55 行依旗標跳過掛載與設定還原。但 etc/init.d/boot 23、done 6 還有 mount_root 入口。僅依賴旗標不足以證明全程無持久化操作。
- [新 PID 1](../../configs/ram-only.UNTESTED/init.sh) 限於讀取診斷。唯讀掛載 proc/sysfs、以 tmpfs 提供 /tmp，讀記憶體及網路統計後等待。失敗時也等待。不進入 procd、preinit、一般 init.d、設定還原或升級流程，不自動載入 PCS/PPE，不啟用介面或開 shell。UEVENT_HELPER 與韌體 userspace fallback 關閉，MODPROBE_PATH 空白。這也代表本版沒有可操作的網路管理功能。
- **限制**　未驗證真正 rootfs 的 /init 可執行性、BusyBox 動態連結、掛載點、kernel cmdline、備援 init、模組載入或早期內建驅動行為。若 /init 不存在或無法執行，仍須防範一般 init 回退。保留的工具也沒有從檔案系統實際剔除。不能據此宣稱已實測零寫入。

## 編譯前清單與停止條件

- [x] 鎖定來源與隔離作業目錄。兩層 Kconfig、NAND 負對照、模組模式與禁止映像配方檢查已通過。
- [x] 查核設定指定 aarch64_cortex-a53、GCC 15.3.0、binutils 2.46.1、musl 1.2.6（O/toolchain/musl/common.mk 11）。這些是未來工具鏈目標。本輪設定探測用 Apple clang 21 與 GNU ELF ld 2.47.20260726，版本尾碼使 LD_VERSION 數字偏大。需在正式編譯前以目標組合重驗。
- [ ] 核對全部 distfiles、雜湊、套件 ABI 與完整補丁。主機曾因 Make 3.81、awk 缺 asort、Perl 模組不足而失敗。改用 Debian 12 arm64 的小型主機工具、補齊 Perl 模組與單獨的 ELF linker，設定解析時斷網。未重抓 GPL 或 Linux。未把主機工具或完整 .config 上傳。
- [ ] 預估 3–4 個並行工作需要 18–32 GiB 工作空間、8–10 GiB 緩衝，建議可用 42 GiB。開始時約 25 GiB。本機 16 GiB，Linux VM 約 7.75 GiB。建議 VM 至少 8 GiB，充裕時 12–16 GiB。預估 2–6 小時，未實測。
- [ ] 取得硬體證據後再審核 RAM banks、保留區、解壓範圍、XO、MP5496/CPR、MDIO 首次回應、EDMA reset、可觀測主控台與不寫 Flash 的受支援載入及復原方式。P6 仍有 16 項 schema 診斷。
- [ ] 另取得大型編譯授權。未來即使完成編譯，也需先審核 rootfs、init 回退和模組實體清單，再另行判定實機條件。**目前停止。**
