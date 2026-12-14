# GE550 US V1.0 最小 Initramfs 離線準備

**UNTESTED · 2026-12-15**　僅通過候選設定與 DTS 差異檢查。**Go** 繼續離線核對 Kconfig、初始化相依性及交接資料。**No-Go** 完整工具鏈、製作映像、實機啟動與 Ethernet 測試。沒有操作路由器，沒有執行 OpenWrt make、安裝 feeds、建立 cpio、kernel、FIT 或可刷寫檔案。

本輪從 [P6 v2](binding-v2.md) 延伸。[新 DTS](ge550-p6-ram.UNTESTED.dts) 只在 port 6 加入邏輯標籤 `p6`，讓 EDMA 可使用固定診斷名稱。未指定 WAN/LAN 角色、MAC、IP、載入位址或任何新硬體值。[初始化圖及逐函式證據](p6-dependencies.md) 使用[既有代號](README.md)。M 為套用 O 補丁後的 Linux 6.18.67，下文 D = M/drivers/net，F = D/ethernet/qualcomm/ppe，T = O/target/linux/qualcommbe，Kmod = O/package/kernel/linux/modules。

## 候選範圍

- [OpenWrt .config](../../configs/ge550-p6.UNTESTED/.config) 是**尚未經 Kconfig 展開的輸入**。固定 O [4adee008](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b)。選 qualcommbe/ipq95xx、MULTI_PROFILE，排除目前四個設備，避免單選預設其他板型。O/scripts/target-metadata.pl 220–259、281–323，T/image/ipq95xx.mk 3、17、38、50。沒有杜撰 GE550 選項，也沒有修改上游或登錄舊 profile 草稿。未選設備不構成禁止產出映像的保證。T/image/Makefile 4–13 有通用 load address 與 sysupgrade 配方，未承認其適用性。
- O/config/Config-images.in 7–71，O/include/kernel-defaults.mk 49–66。候選選嵌入式、無壓縮、外部 cpio 空白，不 force、不另拆 initrd，排除其他 rootfs 格式。無壓縮便於後續檢查，RAM 峰值和實際尺寸待算。未來需在最終 kernel 配置查 BLK_DEV_INITRD、INITRAMFS_SOURCE 及實際 /init。
- 27 個明選套件含基本 userspace、procd、ubus、netifd、日誌、BusyBox、ip-tiny、ethtool 及下表模組。O/package/utils/busybox/Config-defaults.in 1551、2581、2743 預選 dmesg、ping、udhcpc。O/package/network/utils/{iproute2,ethtool}/Makefile 36 起使用最小變體。未設自動連線。SSH、Web、路由服務、無線、USB 及額外儲存工具均不在明選清單。最終 applet、套件數、函式庫、init 行為和大小 Unknown。
- **硬體停用**。在實際展開 DTB 用 libfdt 確認 QPIC SPI NAND、MMC、USB 父節點、WCSS remoteproc、四個 PCIe host 均 disabled。PPE 與 MDIO 下各只有一個埠和一顆 C45 PHY。其餘實體埠仍可能受共享硬體影響。未開 UART，尚無可用觀測通道。
- **核心精簡仍受阻**。[Linux 排除條件](../../configs/ge550-p6.UNTESTED/kernel-off.UNTESTED.txt) 僅供比對。generic → T/config-6.18 → T/ipq95xx/config-default 的文字覆蓋仍有 **8 個 y** 違反此目標。T/config-6.18 234、257、259、261、438、622 選 MMC、MTD_NAND_QCOM、MTD_RAW_NAND、MTD_UBI、QCOM_Q6V5_WCSS_SEC、USB。子平台 29、53 另選 MTD_SPI_NAND、SPI_QPIC_SNAND。此清單只涵蓋已列條件，不代表所有相依功能。
- **套件精簡仍受阻**。T/Makefile 6、14–19 的 nand/emmc 及預設套件，O/include/target.mk 21–61，O/scripts/target-metadata.pl 18、29、38。NAND_SUPPORT 使 O/package/base-files/Makefile 42–52 和 O/package/system/fstools/Makefile 41 均要求 ubi-utils。base-files 還依賴 fwtool。手動取消套件無法抵消強制依賴。後續應在隔離的 RAM 專用 target 審核儲存功能、fstools 與 preinit 預設行為，禁止套用到共享 ipq95xx。需檢查最終 OpenWrt 和 Linux 兩份 .config、實際檔案清單及啟動腳本，確認沒有掛載或寫入儲存裝置的路徑。

## 驅動、套件與啟動順序

下列為原始碼要求和平台片段。OpenWrt `CONFIG_PACKAGE_…=y` 要求收進 rootfs。Linux `=y` 才是內建，`=m` 才需對應 .ko。此時沒有任何已解析的模組清單。

|功能|需核對的 Linux CONFIG_ 與 OpenWrt 套件|順序與證據|
|---|---|---|
|核心與資源|ARCH_QCOM、OF、HAS_IOMEM、COMMON_CLK、RESET_CONTROLLER、INTERCONNECT、INTERCONNECT_CLK、INTERCONNECT_QCOM、IPQ_CMN_PLL、IPQ_GCC_9574、IPQ_NSSCC_9574、PINCTRL_IPQ9574、QCOM_SMD_RPM、REGULATOR_QCOM_SMD_RPM|預期早期內建。T/config-6.18 15、67、195–197、286、487，子平台 6、20–23、36、44、49。RPM 驅動存在不代表 S1 安全|
|網路與控制|NETDEVICES、ETHERNET、NET_VENDOR_QUALCOMM、INET、PROC_FS、PROC_SYSCTL、SYSCTL，保留 IRQ、DMA 與中斷控制器|O/target/linux/generic/config-6.18 2150、2963、4335、4659、5296、5303、7163。F/edma.c 870 起檢查 register_sysctl 結果。不要為精簡盲目取消|
|MDIO、phylib、phylink|OF_MDIO、MDIO_IPQ4019、MDIO_BUS、PHYLIB、PHYLINK、SWPHY。kmod-libphy、kmod-phylink|D/mdio/Kconfig 150–155、D/phy/Kconfig 6–24。T/config-6.18 228–229、293、324 及子平台 35 預選。Kmod/netdevices.mk 202–229 若成模組則 libphy、mdio-bus、phylink 為 AutoLoad 15 boot|
|RTL8251B|REALTEK_PHY 選 PHY_COMMON_PROPS。kmod-phy-realtek 額外要求 REALTEK_PHY_HWMON、kmod-hwmon-core → kmod-i2c-core|D/phy/realtek/Kconfig 2–14，HWMON=m 時不能支援內建 Realtek 的 hwmon。T 基礎 182、186 為 y。Kmod/netdevices.mk 595–604，hwmon.mk 10–19，i2c.mk 23–30。realtek.ko AutoLoad 18 boot。I2C 套件另含 I2C_CHARDEV，需核對是否保留|
|SoC UNIPHY/PCS|PCS_QCOM_IPQ9574、kmod-pcs-qcom-ipq9574 → kmod-phylink|D/pcs/Kconfig 48–55，Kmod/netdevices.mk 2225–2231。pcs-qcom-ipq9574.ko AutoProbe。確認 PCS2 ch0 及 NSSCC 引用的所有 PCS 時鐘供應者完成|
|PPE 與 EDMA|QCOM_PPE 選 REGMAP_MMIO、PHYLINK、PCS_QCOM_IPQ9574。kmod-qcom-ppe → kmod-libphy、kmod-pcs-qcom-ipq9574|D/ethernet/qualcomm/Kconfig 63–69、F/Makefile 6–10。EDMA 併入 qcom-ppe，沒有獨立 kmod。T 基礎 432 未選，T/Makefile 17 預選套件。Kmod/netdevices.mk 2169–2177 為 AutoProbe，並未要求 Realtek|
|共享 QCA8084|QCA808X_PHY 選 QCOM_NET_PHYLIB、PHY_PACKAGE，另查 IPQ_NSSCC_QCA8K|D/phy/qcom/Kconfig 18–23，T 基礎 404、428，子平台 23。雖有平台選項，候選沒有對應 package 與 clock controller 節點，不能認定已執行初始化|

**載入策略**　先確保 MDIO 電氣狀態可用且 C45 能讀出正確 ID。D/phy/phy_device.c 786、859–888 會對有效 C45 ID 嘗試 request_module，D/phy/realtek/realtek_main.c 4300–4305 有 vendor alias。若早於 userspace，不能假定 helper 與 .ko 可用。O/include/kernel.mk 191–198、265、320–327 的 boot 標記建立 modules-boot.d 連結。PCS 和 PPE 的 AutoProbe 均未帶這個標記。優先檢查內建 MDIO/phylib，Realtek 內建或早期載入並完成 bind，PCS provider 可用後再讓 PPE attach。若三者內建，仍須查 initcall 與 probe 實序。若用模組，需核對 modules.builtin、modules.dep、modules.alias、modules-boot.d、modules.d 和實際 rootfs 的檔案。不能以檔名排序推斷 bind 成功。

## PPE6 的額外檢查點

1. F/ppe.c 26–66、114–173 對應 M 的 ipq9574.dtsi 1494–1531。先取得七條 ICC 路徑並設 bandwidth，再設 PPE clock、開 clocks、做全域 reset。名稱依次為 ppe、ppe_cfg、qos_gen、timeout_ref、nssnoc_memnoc、memnoc_nssnoc、memnoc_nssnoc_1。不可為消除 schema 訊息刪除 interconnects。
2. F/edma.c 164–184、594–615、623–739、856–898。sys/apb clocks → 硬體 reset → RX/TX ring 分配與 mapping → IRQ 配置與註冊，然後才建立埠。**時序單位存在疑點**。O0342 第 153–160 行及 F/edma.c 607–613 註解寫 100 ms，assert/deassert 後各呼叫 `fsleep(100)`。[Linux delay.h 110–134](https://github.com/gregkh/linux/blob/18432203ad73e7a43af5a25973d8c8f0746a8121/include/linux/delay.h#L110-L134) 參數單位是微秒，每次請求 100 µs。由既有 6.18.67 封存檔取出該檔，SHA-256 `f9149a9b8e6b48317e5cfb2b9100285a25828d8a69e5417fa49cbea7d654ed34`。實際等待和硬體下限 Unknown，未調整驅動。
3. F/ppe_port.c 657–700、873–888 在 USXGMII 選 XGMAC，支援 SPEED_5000。D/pcs/pcs-qcom-ipq9574.c 539–603、672–705、869、905 設模式、等待接收端、開 USXG、啟動 in-band AN，link-up 重啟 AN 並依結果做速率調整。等待超時可只警告。初始 10G/full 宣告不代表 RJ45 實際協商速度。

## 可重現的靜態檢查

從專案根目錄使用[既有準備方式](binding-v2.md)的 DTSTUDY、OPENWRT 和本地完整 Git 物件。Python 3.11、pylibfdt、Apple clang、原生 host dtc 1.7.2-g52f07dcc、dtschema 2026.12、Git 2.54。只從現有核心來源編譯 host dtc，未重建目標工具鏈。

```sh
result=$(mktemp)
python3 tools/p6_preflight.py "$DTSTUDY" "$OPENWRT" > "$result" &&
  cmp "$result" outputs/ge550-minimal/logs/p6-preflight.log
```

[腳本](../../tools/p6_preflight.py) 以 git --no-lazy-fetch show 讀固定提交，檢查明選套件、關鍵依賴與已知排除條件。反例依序開 USB3、移除 Realtek、誤選 RDP433、開 UBIFS，四項均被攔下。暫存 DTB 在結束時刪除。[紀錄](logs/p6-preflight.log) 兩份 DTB 都有 **4 個 dtc 警告、16 個相同的 schema 主診斷**。v2 雜湊吻合，反編譯只差埠名。退出成功只表示重現預期，包含已知阻礙。未做完整 Kconfig 或套件求解，未以 dt-validate 的退出碼代替診斷比對。

## 資源預算與放行條件

本機 Apple M1、8 核心、16 GiB，既有 Linux VM 約 7.75 GiB RAM。工作卷可用約 **25 GiB**。估算單一目標、Linux arm64 原生執行、3–4 個並行工作、無大型 feeds、下載已備齊。首次工具與交叉工具鏈 9–15 GiB、核心及套件 6–11 GiB、下載與中間檔 3–6 GiB，共 **18–32 GiB**，另留 8–10 GiB 緩衝。規劃至少 42 GiB 可用，含 VM backing store 檢查。冷建置估 **2–6 小時**，未實測，未含缺檔取得時間、模擬架構或快取重建。未確認全部 distfiles 已在本機。

|缺口|Kernel 啟動風險|Ethernet 影響|放行前最少證據|
|---|---|---|---|
|RAM 與保留區|硬阻礙，候選長度 0。未證明 bootloader 對候選 DT 做 fixup|EDMA buffer 與 DMA 範圍也無法驗證|相符交接後 banks、保留區、載入與解壓範圍、DTB 和 initramfs 峰值互不重疊，見 [memory](memory.md)|
|XO|參考時鐘未完整宣告，早期 clock probe 可能失敗|CMN PLL、NSSCC、PCS 以及共享晶片 reference clock 不確定|板級 XO、strap、ref-48 分倍頻及輸出可用時序。不可由鄰板反推|
|MP5496|S1 僅為研究片段。無法證實啟動電壓、供電者和允許範圍|CPU 不穩會影響整機。未證明 S1 直接供 PHY|S1 供電關係、RPM 接管與可用範圍，確認不會發生未授權調壓|
|CPR|未證明固定開機點必然需要 CPR。QSDK 和候選 OPP 策略不同，禁止未驗證的動態切換|間接穩定性風險|實際控制權、初始 OPP、允許的轉換，或有證據的固定工作點策略|
|MDIO|通常不阻擋純 RAM userspace，仍不得讓不明 reset/改址路徑介入|P6 硬阻礙，@3 唯一回應、P5 @0/@2、RTL RAM code 均未解|可證明從最後 reset 到首次 C45 的順序、正確 ID、專用 bind、PCS/AN 與 EDMA 條件|

**下一關**　獨立審核 RAM 專用 profile，停用通用映像配方，離線確認全部建置輸入與磁碟預算。取得明確授權後才考慮大型編譯。實機另需解決上述交接、剩餘 binding 診斷、合法 MAC、可觀測主控台、受支援且不寫 Flash 的載入與復原方式，並得到另行授權。現有設定不足以開始任何實機動作。
