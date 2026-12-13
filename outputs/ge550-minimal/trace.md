# GE550 V1 驅動與記憶體追蹤

> **UNTESTED** · 歷史研究紀錄，僅供離線分析，禁止部署。

路徑代碼見 [README](README.md)。以下全為離線來源碼、設定與編譯證據，未經實機驗證。E 位址均指 GPL 所附 ELF 的反組譯位置，[摘錄](logs/elf-symbols.tsv) 可按位址搜尋。未以原廠映像反推出任何板級位址。

## QSDK 與 OpenWrt 的 binding

Linux 6.18.67 原始檔 `work/dtstudy/vanilla.dtsi` 116–120、295–303、1249 起已有零長度 RAM、MDIO 和 NSSCC，未定義這次要引用的 qcom_ppe 與 pcs2_ch0。M/D/ipq9574.dtsi 含 OpenWrt 下游補丁。O0324、0343–0345 依序加入 PCS、PPE、EDMA 和 MDIO pinctrl，0353、0355–0356 追加 NSSCC 時鐘、互連及 reset。下表行號指套用後的檔案，不能把 O 的支援程度直接歸給原生 Linux。

|功能|原廠 QSDK|OpenWrt main 快照與取捨|
|---|---|---|
|板級辨識|K 11–20 的 AL02-C4、al02、ipq9574 三層|新 compatible 是提案。Y/arm/qcom.yaml 317–322 無此板，亦未借用 C7 身分|
|MDIO|L/D/ipq9574.dtsi 355–362，`qcom,qca-mdio`、`qcom,ipq40xx-mdio`，size-cells 1。K 115–128、491–524 列 MDC38、MDIO39、三條 reset、兩個 address fixup 和 clock fixup|M/D/ipq9574.dtsi 327–337、453–467 同一控制器與腳位，`qcom,ipq9574-mdio` 回退到 `qcom,ipq4019-mdio`，size-cells 0。Y/net/qcom,ipq4019-mdio.yaml 19–32。子節點按真實 reg 命名，無原廠私有 fixup|
|MAC 與 PHY|K 187–258 的六個 nss-dp 都填 sgmii，另有數字 ID、MAC 寄存器及輪詢。K 526–568 的 ESS 才列出三組模式和埠表|M/D/ipq9574.dtsi 1494–1531、Y/net/qcom,ipq9574-ppe.yaml 176–233。PPE 下建 ethernet-ports，子節點 reg 是 PPE ID，不是 PHY 位址。用 phy-handle、pcs-handle、phy-mode 和 mac/rx/tx 三組時鐘及 reset|
|PCS 與協商|B 40–78、U/include/dt-bindings/qcom/eth-ipq9574.h 31、39、49–50，0x15 為 UQXGMII、0xd 為 USXGMII|M/D/ipq9574.dtsi 1671–1771，各通道另有 RX/TX clocks。P1–4 以 PR 的 10g-qxgmii 為候選，P5/6 依 mux 和 Y/net/qcom,ipq9574-ppe.yaml 493–518 採 USXGMII。in-band-status 屬參考配置，PHY 端協商仍需確認|
|EDMA|K 570–627 的獨立 edma 節點、ring 起點、數量和中斷表|M/D/ipq9574.dtsi 1531–1668 的 ethernet-dma 內含 clock/reset/IRQ。M/drivers/net/ethernet/qualcomm/ppe/edma.c 26、135、505、601 依名稱查找。未複製舊 ring 配置|
|QCA8084|K 497–515 的四個 fixup 與 B 54–69 的型別。原廠直接管理共用晶片|Y/net/qcom,qca8084.yaml 102–123、287–339 的 package、四個 PHY、xpcs-channel 和七個位址。QCA8084 內部 PCS 與 SoC PCS0–2 屬於不同裝置|

## 原廠啟動與驅動

以下簡寫 N 為 U/drivers/net/，A 為 U/board/qca/arm/，ED 為 N/ipq9574/ipq9574_edma.c。

1. **前置設定**　B 16 繼承 U/arch/arm/dts/ipq9574-al02-c1.dts 159–170。合併結果 [欄位表](logs/ub-switch.tsv) 保留 `aquantia_port = <4 5>` 與 GPIO 38、39，並改用 QCA8084、RTL8251B。A/ipq9574/ipq9574.c 773–792、1079–1094、1142–1190，`board_eth_init` → `ipq9574_eth_initialize` → `eth_clock_init`、NSS/PPE reset、MDC/MDIO 選腳、`bring_phy_out_of_reset`，再進 `ipq9574_edma_init`。E 4a407216、4a40721c。
2. **識別**　ED 2189–2214 的 `get_phy_address` 依子節點次序放入 phy_info，2216–2268 與 2375–2456 判型。aquantia_port 對應的兩個索引另讀 Clause 45 ID，該屬性名不足以認定品牌。N/ipq_common/ipq_mdio.c 51–150 的 `ipq_mdio_write/read` 處理 C45。N/ipq_common/ipq_phy.h 54、70 對應 0x004dd180 與 0x001cc86a。
3. **8084**　ED 2384–2388 在首次遇到該型別時執行 `ipq_phy_addr_fixup` 與 `ipq_clock_init`，E 4a42f4aa、4a42f4ae。N/ipq_common/ipq_mdio.c 321–430，RTL 建置分支指定 8–11，其餘分支用 1–4。N/ipq_common/ipq_qca8084.c 629–663 的 `ipq_qca8084_phy_hw_init` 共用 8081 狀態函式，調 CDT 與 ADC，E 4a42f646。ED 1614–1618、2261、2472–2498 區分 PHY 與 switch 模式，B 合併結果沒有 qca8084_switch_enable，預設 0。PHY 路徑調 `qca8084_phy_uqxgmii_speed_fixup`，定義於同檔 512 起。不能從 switch 函式存在推論已選 switch 模式。
4. **RTL 位址衝突**　ED 94–97、123–160、163–182、318–400。`rtl8251b_init` 第一次呼叫會依序處理兩顆，兩次皆走 `rtl8251b_lan_init`，後者用傳入值設定 g_mdio_num。E 4a42e62c–4a42e650 中 r4 在首次通過條件時為 0，GPIO 0x39 後把 0 存入全域，再於 GPIO 0x24 後存 3。4a42e678 的常數指向 nm 的 g_mdio_num 0x4a47efe8。即 GPIO57 搭 0、GPIO36 搭 3。ED 186–195、1339–1352 的查詢卻用 DTS 位址。P5 初始化與查詢存在 0/2 差異，尚無改址證據能解釋。P6 兩者均為 3。
5. **RTL 初始化差距**　E 4a42f6f2、4a42e560 對應 `rtl8251b_init`、`Rtl8251b_phy_init`。N/rtl8251b/nic_rtl8251b_init.c 1993 起、2614、2702–2716、2758 有 RAM code 分支，ELF 有對應資料符號。ED 318–365 設定自動協商、5G 能力、EEE 和 green，直接指定 USXGMII 的呼叫在註解內。實際執行哪個分支、重置後是否保留均未知。沒有將這些資料搬入移植檔。
6. **PPE 與 UNIPHY**　ED 2465 → 1949–1974 的 `ipq9574_edma_hw_init` → N/ipq9574/ipq9574_ppe.c 907、1022 的 `ipq9574_ppe_provision_init` → 850–902 的 `ipq9574_ppe_interface_mode_init`。該檔 787–818、888–901 顯示 mode1 為 MAX 時 P5 可改用 UNIPHY0，本板填 13，依啟用條件走 UNIPHY1，P6 走 UNIPHY2。N/ipq9574/ipq9574_uniphy.c 624–658 的 `ppe_uniphy_mode_set` 先判斷可用性，再分派 439、560 的 UQXGMII 與 USXGMII。E 4a42f510、4a42ea1a、4a42cf44、4a42c8b0/b8/c0。
7. **原廠 Linux**　P/kernel.config 1951 為 MDIO_QCA，P/sdk.config 3435、3457、8335 選 NSS-DP、SSDK-nohnat、RTL8251B。L/drivers/net/phy/mdio-qca.c 602–680、722–729，`qca_mdio_probe` → `qca_phy_reset`、`qca_phy_gpio_set`（208–264）→ `qca_phy_addr_fixup`（499–600）→ 依旗標 `qca_mht_clock_init`（443–496）→ `of_mdiobus_register`。76–77、530–549 顯示完成四個 fixup 後即停止。依 K 子節點順序，跳過後兩個 C45 位址，從已占用的 11 往上找空位，與 U 的下一個 12 一樣會算出 **12、13、14** 作為三個包內位址。這是給定順序與成功讀寫下的程式推導，沒有加入 DTS。`work/files.txt` 中 qca-ssdk 套件只有 Makefile（94539–94540），沒有找到本版 NSS-DP、完整 SSDK 或 Linux RTL 擴充實作，故無法證明這些套件實際打包與初始化順序。

## OpenWrt 的單埠路徑

以下相對 M/drivers/net/，F 為 ethernet/qualcomm/ppe/。

- `mdio/mdio-ipq4019.c` 68、325–373、388–399 用 fallback compatible，註冊 C22/C45 存取。`phy/realtek/realtek_main.c` 230–231、2926–2941、4067–4074 的 RTL8251B 匹配 0x001cc86a，與 0x001cc862 的 BE 型不同。probe 清除 C22PRESENT，後續用 2186–2248 的 rtl822x_c45 系列。這不能證明等效於上述 RAM code 初始化。
- `phy/qcom/qca808x.c` 1063–1105、1167–1183 的 `qca8084_probe`、`qca8084_phy_package_probe_once` 預設 0–6，前四個是 PHY，後三個是內部 PCS。914–970 做 package 初始化。**刪去 QCA 節點並不會把它從匯流排移除。** 不應將鄰板的 1–7 搬入，亦不應在未確認的情況下主動復位共享裝置。
- F/ppe.c 176–217 的 `qcom_ppe_probe` 依次做時鐘、硬體、EDMA 與 `ppe_port_mac_init`。F/ppe_port.c 1339–1405 在缺 ethernet-ports 時回傳 ENODEV，按可用子節點數配置陣列，陣列序號 i 和 reg 讀出的 port_id 分離。所以單列 ID 6 在解析端成立。1191–1224 以名稱取 clock/reset。F/edma_port.c 352–429 以 port_id−1 登記，呼叫 `ppe_port_phylink_setup`。未給 label 時走 eth%d，沒有有效 MAC 時可隨機產生，均未證明穩定。F/ppe_config.c 1837、1931、2060 仍有全域迴圈，不能宣稱硬體只觸碰一埠。
- F/ppe_port.c 1084–1158 解析 pcs-handle、建立 phylink，742、880、1128 含 5G。`pcs/pcs-qcom-ipq9574.c` 1138–1185、1215–1254 的 `ipq9574_pcs_probe` 和 `ipq_pcs_get` 取資源及 channel，539、672–700、869、905 有 USXGMII 與 5G 處理。程式路徑存在，未驗證收發、協商或效能。
- O/target/linux/qualcommbe/config-6.18 229、404、432 顯示 MDIO_IPQ4019、QCA808X_PHY 和基礎設定中未選的 QCOM_PPE。該 target Makefile 14–18 預選 kmod-qcom-ppe，O/package/kernel/linux/modules/netdevices.mk 2169–2177 會帶入 PCS。595–604 是另需納入的 kmod-phy-realtek。未產生最終 Kconfig、模組或映像，不能將預選當作已編譯。
