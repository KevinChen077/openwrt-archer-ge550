# Archer GE550 (US) Ver 1.0 單埠移植研究

> **UNTESTED** · 歷史研究紀錄，僅供離線分析，禁止部署。

**僅供離線分析，所有產物均未經實機驗證，不能用來啟動或刷機。** 目標機回報 1.3.0 Build 20260331 rel.26942(4153)。本輪沒有連線路由器、讀寫設備、操作 Reset 或修改韌體。既有 GPL、ELF、OpenWrt checkout、PR 及舊草稿維持原樣。只補齊先前缺少的對應 Linux 原始碼與驗證工具，從既有 GPL 封存檔取出缺少的檔案。

**優先驗證機殼上的 5G WAN 孔**。原廠有兩份 DTS 和一條初始化程式路徑指向位址 3。新草稿只宣告一個 PPE 前面板埠，不建立 WAN 網路角色。最重要的阻礙是同一條 MDIO 上，QCA8084 的預設位址範圍涵蓋 3。若交接時沒有完成改址，即使 DTS 只列一顆 PHY，電氣上仍可能有衝突。此外 RAM 大小仍為 0，原始 XO 時鐘和啟動後保留區未確認。**不進入 Initramfs 或開機測試。**

- [單埠 DTS](ge550-p6.UNTESTED.dts) 與 [獨立供電片段](s1-study.dtsi)
- [逐埠證據表](ports.tsv)、[原草稿展開結果](draft-source.tsv)、[兩份 DTB 的節點差異](nodes.tsv)
- [驅動與初始化](trace.md)、[記憶體與啟動修正](memory.md)、[驗證方法及重現方式](validation.md)、[測試摘要](logs/audit.log)

## 證據定位

下文路徑以工作區根目錄為基準。行號對應本地快照。**來源碼**表示定義、設定或分支存在。**編譯**表示隨 GPL 附的 ELF 確有符號或呼叫，或這次離線 DTB 實際包含的內容。**實機**只採用使用者提供的標籤、介面版本及網口畫面。這三者不能互相替代。

|代碼|路徑|
|---|---|
|P|`work/GPL_Archer_GE550v1/Iplatform/build/product_configs/ge550v1/`|
|K、B|P 下的 `kernel-ipq9574-al02-c4-64bit.dts`、`uboot-ipq9574-al02-c4.dts`。P/product.mk 66–78 為 Linux 板檔複製與 SDK 設定分支|
|U、L|`work/GPL_Archer_GE550v1/qca_95xx_12_1/qca/src/` 下的 `u-boot-2016/`、`linux-5.4/`|
|E|P/ipq_x64/openwrt-ipq9574-u-boot.elf，見 [ELF 摘錄](logs/elf-symbols.tsv)|
|O|`work/openwrt/`，main 快照 `4adee008140ab1b145888e83b05d5200212de49b`。O0349 代表 `target/linux/qualcommbe/patches-6.18/0349-*.patch`，其餘類推|
|M|`work/dtstudy/linux-6.18.67/`，套用此 O 版本相關檔案的補丁後。L、M 下的 D 均指 `arch/arm64/boot/dts/qcom/`，Y 指 M/Documentation/devicetree/bindings/|
|R|`work/prs/`。PR 名稱代表擷取當時的 Git ref，沒有合併進 O|

**來源限制**　P/uboot_config.mk 94、99 有 RTL8251B 選項，但 106 行的 CONFIG_NAME 是 `ge650v1`，E 也包含該字串。P/profile.xml 614–633 有 GE650 適配與 AQ PHY 0、8，64–71 還有 combo 6、0、9。這些與 K、B 不完全一致，未找到把這些欄位確切套到本機的執行證據。不能用它們認定有 SFP、Aquantia 或決定插孔順序。E 僅能代表這份 GPL 附件，未證明與指定 US 韌體中的 bootloader 同版。

## 實體孔與資料路徑

所有列共用 K 491–524 的 `/soc/mdio@90000`，位址為十進位。P/profile.xml 48–54 列出 4 LAN 與 eth1 WAN，602 列出 5000。實機畫面可辨 LAN1、2、3 各 2.5G、LAN4 5G 和一個 5G 網際網路孔，沒有顯示 PHY ID。下列 PCS 是 SoC 端候選，依 U 的 mux、M/D/ipq9574.dtsi 1671–1771 和 O0349 79–198 比對，並非量測。

|外部插孔候選|alias → dp|PPE ID|PHY 及位址|UNIPHY → PCS|來源行號|
|---|---|---:|---|---|---|
|5G WAN，優先|ethernet1 → dp2|6|RTL8251B C45，3|2 → pcs2_ch0，USXGMII|K 26、199–210、520–523、560–564，B 74–77|
|5G LAN4，有位址矛盾|ethernet0 → dp1|5|RTL8251B C45，DTS 2，初始化 0|1 → pcs1_ch0，USXGMII|K 25、187–198、516–519、555–559，B 70–73|
|LAN1–3 或未外接，未知|ethernet2 → dp3|1|QCA8084，8|0 → pcs0_ch0，10g-qxgmii|K 27、211–222、500–503、539–542，B 54–57|
|同上|ethernet3 → dp4|2|QCA8084，9|0 → pcs0_ch1，10g-qxgmii|K 28、223–234、504–507、543–546，B 58–61|
|同上|ethernet4 → dp5|3|QCA8084，10|0 → pcs0_ch2，10g-qxgmii|K 29、235–246、508–511、547–550，B 62–65|
|同上|ethernet5 → dp6|4|QCA8084，11|0 → pcs0_ch3，10g-qxgmii|K 30、247–258、512–515、551–554，B 66–69|

[ports.py](ports.py) 逐一比對 dp、MDIO 子節點 `reg`、ESS、合併後 U-Boot 共四處，六組位址一致。K 的 `ethernet-phy@5` 寫 `reg = <3>`，節點尾碼是索引。K 529–534 的 LAN bitmap 0x3e 含 ID 1–5，WAN 0x40 對應 ID 6。兩份材料均不足以判明哪條 8084 通道沒接到面板。LAN1、LAN2、LAN3 三者各自的候選集合都是 dp3–dp6。

## 與既有移植逐項比較

|項目|BE550 V1 #25470|BE800 V1 #20373|BE800 #26162|GE800 #26162|GE550 取捨|
|---|---|---|---|---|---|
|SoC 與供電|IPQ9554，共用 9574 dtsi，S1 最低 725000 µV|IPQ9574，S1 587500 µV，另列 L2|S1 同前，刪除 L2 等|繼承 BE800|保留原廠 S1 範圍供結構檢查，沒有驗證 DVFS|
|MDIO 與 QCA8084|6.25 MHz，標準 reset-gpios 60，package 改址 1–7|舊 phy-reset-gpio 60，1–7|同左，6.25 MHz|同左|1–7 會佔 2、3。保留 SoC MDIO 預設，不放 package 或推測 GPIO|
|P1–4|PCS0 ch0–3，lan1–4|同左|同左|依序 lan2、lan1、lan4、lan3|不複製面板順序，不開這四埠|
|P5|未列|AQR 韌體，C45 @8，PCS1|同左，加 EEE 限制|繼承並加溫度感測|RTL8251B 位址未解，暫不列|
|P6 銅纜|QCA8081 @12，SGMII，GPIO36|AQR 韌體，C45 @0，USXGMII|AQR113C @0，USXGMII，另有 SFP 版|RJ45 版同左|僅重用 PCS2、P6 時鐘與 reset 的連接方式。C45 @3，不用 AQR 韌體、GPIO 或 SFP 設定|
|板級資源|另有無線保留區、USB、LED 控制|加 TZAPP、PCIe、USB|調整按鍵、供電與 PHY|改風扇、按鍵、無線及 LAN 標籤|只加兩份 QSDK 記憶體表一致的 TZAPP，無 MAC、儲存分區或無線資料|

對照來源均為 O 下 `target/linux/qualcommbe/dts/` 對應 ref 的檔案。保留檔已比對 Git 內容。

- #25470 `7368cf1d189a4708bac8be035bf9098e5e27056d`。R/25470.patch 1377–1391，R/be550.dts 即 `ipq9554-archer-be550-v1.dts` 8–16、47–63、146–222、370–377、422–508、535–548、626–641。
- #20373 `eb27f1f172a0a30401f3c628c20ca93827382469`。`ipq9574-archer-be800-common.dtsi` 已留在 `work/dtstudy/be800-old.dtsi`，見 30–36、128–157、400–455、607–624、773–895。`ipq9574-archer-be800.dts` 10–18 覆寫銅纜端。R/20373.patch 7–15 說明 Aquantia 相關變更。
- #26162 `4cf02320f0a6eb95448bea12e6eacbd4c32dd044`。R/26162.patch 10、2507。R/be800-common.dtsi 29–35、140–159、227–249、402–461、609–630、779–901，R/ge800-common.dtsi 6、12–33、247–269 為兩份 `ipq9574-archer-*-common.dtsi`。銅纜版 `ipq9574-archer-be800.dts` 11–19、`ipq9574-archer-ge800.dts` 12–20 才啟用 phy5 並把 P6 接上它。

## 只為下一個判斷所需的最少材料

1. **可否交接記憶體與電源**　同硬體與版本既有的、經 bootloader 修正後的 Linux FDT，至少含 memory、reserved-memory、CPU/OPP、RPM 及時鐘。若只拿到出廠靜態 DTB，還需既有 RAM/保留區日誌和晶振頻率或板圖。只有 24 MHz 衍生頻率無法判別原始 XO。
2. **能否只開 P6**　既有初始化紀錄或板圖，需能確定 RTL8251B ID、地址 3、GPIO36 的歸屬及 PHY 初始化狀態，尤其要知道 Linux 接手前 QCA8084 是否已改址、由誰保持，以及 PCS2 的 in-band 協商。若缺交接保證，單埠可能仍需共享 PHY 初始化支援。
3. **要完成所有插孔才需要**　原廠同版 switch/LED/網口對照檔、原理圖或既有逐孔連線紀錄，辨別 P1–4 與三個插孔、P5 的 0/2 差異。若要追到原廠 Linux 每個函式，另需相同版本 NSS-DP、SSDK、RTL 擴充實作或帶符號模組。這些不影響本次單埠靜態檢查。

未要求產生任何新的實機紀錄。上述材料以既有離線檔案為限。
