# GE550 US V1.0 單埠初始化依賴與交接

**UNTESTED · 2026-12-14 · 僅供離線分析**。目標版本 1.3.0 Build 20260331 rel.26942(4153)。本輪無實機紀錄。沿用 [來源代號及 GPL 版本限制](README.md)、[原始追蹤](trace.md)、[逐埠表](ports.tsv) 與[鎖定提交的比較矩陣](platform-matrix.md)。O = OpenWrt 4adee008140ab1b145888e83b05d5200212de49b。M 是 O 補丁後的 Linux 6.18.67。下文以 N 表示 U/drivers/net，D 表示 M/drivers/net，F 表示 D/ethernet/qualcomm/ppe。

**結論**　候選 5G WAN 對應 dp2 → PPE 6 → SoC PCS2 ch0 → USXGMII → RTL8251B C45 @3。QCA8084 並不串在這條資料路徑上，但共用 MDIO。如果首次 C45 讀取前不能保證正確且唯一的回應，晚些才載入 Realtek 或改名 p6 都無法補救。實體插孔、改址是否保持、協商與收發均 Unknown。

## 依賴圖

箭頭表示條件或函式內順序。虛線是需要證明的跨驅動條件。左側套件分支在 P6 v2 和本輪候選均不存在。

```mermaid
flowchart TD
  H[GE550 交接狀態 Unknown] --> A{QCA8084 地址穩定且無競爭回應?}
  A -->|待證| STOP[暫停 P6 實測]
  C[另案 QCA8K NSSCC 參考時鐘] --> R[選用外部 GPIO reset 與 provider 註冊]
  R -.需核對先後.-> Q[package probe_once 改寫 4 PHY 與 3 PCS 地址]
  Q --> I[取得 clocks 與 PCS 資源 / 解除 package 與各 PHY reset]
  I --> J[attach 時 config_init / QXGMII PCS 與 XPCS / package clocks]
  Q -.首次 C45 讀取之前須成立.-> A
  A -->|成立才可依賴| B[MDIO C45 @3 讀 ID / PHY 註冊]
  B --> T[RTL8251B 專用 driver 綁定]
  X[XO / CMN PLL / GCC / NSSCC / PCS providers] --> P[SoC PCS2 ch0 可取用]
  X --> E[PPE 全域初始化 / EDMA / MAC6 clocks 與 resets]
  E --> L[phylink 建立與 PHY attach]
  P --> L
  T --> L
  L --> V[register_netdev p6]
  V --> W[open / phylink_start / 協商 / 驗證雙向收發]
```

## 原廠交接證據

|階段|原始碼與 GPL 所附 ELF 呼叫點|Linux 接手的界線|
|---|---|---|
|SoC 起始|U/board/qca/arm/ipq9574/ipq9574.c 1079–1097、1142–1190，board_eth_init → ipq9574_eth_initialize，時鐘、NSS/PPE reset、MDC/MDIO pinmux、釋放 PHY → ipq9574_edma_init。E 4a407216、4a40721c|確認有編入。不能由內部 48 MHz 設定推回板上 XO，也不能認定每次啟動都走 Ethernet|
|改址先於識別|N/ipq9574/ipq9574_edma.c 2384–2398 首遇指定型別，E 4a42f4aa → 4a42f4ae。N/ipq_common/ipq_mdio.c 375–430 的 ipq_phy_addr_fixup 於 RTL 分支寫四個 PHY 8–11，再由 12 起找三個空位，推導 12–14|只代表此分支成功完成時的結果。沒有讀回證據，不能直接寫入新 DTS|
|包內 clock/reset|同檔 321–374 ipq_clock_init 啟用並 reset 雙 SerDes，關閉 GEPHY GMII TX/RX 時鐘，啟用並 reset 四個 EPHY，解除 DSP reset，依版本載入 efuse、啟用類比載入及等待。N/ipq_common/ipq_qca8084.c 629–663 ipq_qca8084_phy_hw_init 處理 CDT/ADC，E 4a42f646|這些內部 reset 不等同外部 GPIO。若跨交接發生重置需重新證實狀態|
|模式與速率|N/ipq9574/ipq9574_edma.c 2465、1949–1974 → ipq9574_ppe.c 850–907、1022 → ipq9574_uniphy.c 439–558、624–658。UQXGMII 分支尾跳 E 4a42d8ba → 4a432eea，ipq_qca8084.c 552–562 設介面後設 GCC。ipq9574_eth_init 下另有 speed_fixup，E 4a42e0e2，EDMA 檔 1614–1618|PHY 模式與 switch 分支不同。Linux 仍須建立其實際使用的 PCS、MAC、EDMA、phylink，不能沿用 U-Boot 資料結構|
|兩顆 RTL|EDMA 檔 123–195、318–400、1339–1352，E 4a42f6f2、4a42e62c–4a42e650。P5 初始化 @0、DTS 查詢 @2，P6 皆 @3。N/rtl8251b/nic_rtl8251b_init.c 1993、2614、2702–2716、2758 有 RAM code 分支|不能證明 0 → 2 改址、RAM code 已載入或斷電後可沿用。Linux C45 支援不等於原廠完整初始化|
|原廠 Linux 重新處理|K 491–525、P/kernel.config 1951，L/drivers/net/phy/mdio-qca.c 602–680 qca_mdio_probe 先處理 reset、qca_phy_reset，再啟用可用 MDIO clock、設控制器，qca_phy_addr_fixup 499–600 → mdio_clk_fixup 條件下 qca_mht_clock_init 443–496 → of_mdiobus_register。四個 fixup 依 K 順序亦推得 8–11、12–14|原廠 Linux **有再做**改址及時鐘處理的程式路徑。M 的 mdio-ipq4019.c 325–399 不提供同一套私有前置動作。未取得該版完整 SSDK、NSS-DP 和 RTL 擴充，原廠 Linux 後續 PCS 順序 Unknown|

上述 E 位址可由本地 `objdump -d` 對 P/ipq_x64/openwrt-ipq9574-u-boot.elf 查核，包含 `b.w` 尾跳。P/uboot_config.mk 106 及 E 有 GE650 痕跡。**實機已執行的 U-Boot 初始化項目目前沒有一項能由 ELF 單獨證實。**

## OpenWrt 的 QCA8084 路徑

1. **時鐘提供者**。Linux 6.18.67 drivers/clk/qcom/nsscc-qca8k.c 2164–2201 的 nss_cc_qca8k_probe 先啟用輸入，再對選配 GPIO 做有效態、等待 100 ms、解除，最後註冊控制器。此時序只在此驅動內成立。MDIO bus 自己的 reset 在掃描前，package reset 又是另一層。
2. **建立 PHY**。D/mdio/of_mdio.c 142–185、198–238 走訪可用節點及 package。D/mdio/fwnode_mdio.c 113–117 以明列 ID 的非 C45 節點建立 phy_device，可先於地址改寫。P6 的 C45 則必須實際讀取。DT 排序無法保證跨驅動 probe 已完成。
3. **首次 probe**。D/phy/qcom/qca808x.c 1167–1203 的 qca8084_probe 加入 package。1063–1156 的 qca8084_phy_package_probe_once 先改寫 EPHY_CFG、PCS_CFG，再取 package clocks、讀模式、探測 PCS/XPCS 子裝置、解除 package reset。每顆接著 qca808x_probe，啟用自己的 clock 再解除 reset。**取 clock 可發生在改址之後**，provider 尚未就緒時不可假定重試無副作用。
4. **首次 config_init**。同檔 914–998 設 work mode、允許類比 efuse 載入與等待。僅 10G-QXGMII 路徑進 qca8084_serdes.c 620–633、542–617 的時鐘父源選擇 → PCS clock、解除 reset、IPG → assert XPCS、設介面、reset 四通道、校準、SSC、解除 XPCS → XPCS 模式。回到 qca808x.c 861–912，APB bridge 設率、switch core、APB、AHB 設率及啟用，接著 SEC、TLMM、CNOC、MDIO 時鐘。逐 PHY 處理 ADC/MSE。998–1046 與 serdes 673 起另按 link 處理速率。包內 PCS1 與 IPQ9574 的 PCS2 無共用編號意義。
5. **對單埠的含義**。只要求沒有其他裝置干擾 @3，未必需要把四埠 QXGMII 全部啟動。若原廠交接不能保證隔離，另需有證據的跨驅動初始化順序，能在首次讀取前完成並避免後續 reset 清掉結果。現階段不增設 package、GPIO 或私有 fixup。

|板與既有證據|外部 reset 和 package|與 GE550 的差距|
|---|---|---|
|Route10 [e0cc021](https://github.com/SkytheFolf/openwrt-r10/blob/e0cc02197d99f53e4c74ee933eb2fa76a73116a7/target/linux/qualcommbe/dts/ipq9574-route10.dts#L301-L359) 301–386、619，第三方日誌|NSSCC @18 擁有 reset GPIO，先開參考時鐘。package@0，明列 PHY ID，fixup 1–7|PCS2 是 SFP。沒有雙 RTL 的地址約束|
|BE800 common 402–458、630–645、885–900，[PR 26162](https://github.com/openwrt/openwrt/pull/26162)，作者報告|package@1 在 NSSCC 前，明列 ID，1–7，該控制器未列 reset GPIO|PCS2 可對照，無法證明 GE550 reset 由誰控制|
|GE800 common 6、247 起，同一 PR，第三方報告|繼承 BE800 common，調整埠標籤。無獨立 1–7 改址時序證據|不能推論面板次序或 MAC|
|BE550 V1 146–216、372–376、496，[PR 25470](https://github.com/openwrt/openwrt/pull/25470)，作者報告|MDIO 自己帶 reset GPIO，package@1，明列 ID，1–7|P6 為 QCA8081 SGMII，時鐘起始條件不同|

完整 SHA 見[來源表](platform-matrix.md#固定原始碼與可驗證程度)。**地址風險**　省略 package 節點時根本不執行上述改址。宣告 package 但省略 fixup 時驅動會主動使用 0–3 和 4–6，並非維持既有值。鄰板 1–4 和 5–7 也涵蓋 3。這兩種配置都有數字重疊，並不能單憑重疊認定 C22、C45 同時驅動匯流排。硬體 strap、reset 後值、實際回應協定及時序均 Unknown。

## RTL8251B、PCS2 與資料路徑

|條件|M 的可核對程式|失敗含義|
|---|---|---|
|MDIO 先有可辨識的 C45 @3|D/mdio/mdio-ipq4019.c 325–399，D/mdio/fwnode_mdio.c 113–139，D/phy/phy_device.c 1133–1163|讀不到正確 ID 時，載入模組無法替代首次識別|
|專用 PHY 綁定|D/phy/realtek/realtek_main.c 230–231、2849–2877、2926–2941、4067–4074。rtl8251b_c45_match_phy_device 對應 0x001cc86a，另有 0x001cc862 BE 型。比對 MMD 1 的 device_ids[1]，值為全 1 且 bus 支援 C45 時才回讀 PMA/PMD PKGID1/2。probe 清除 C22PRESENT，features、AN、status 走 rtl822x_c45 系列|未證明實機 ID、RAM code、5G 能力或 in-band 行為|
|SoC PCS2 與時鐘|D/pcs/pcs-qcom-ipq9574.c 1138–1185、1215–1254、539、672–700、869、905。ipq9574_pcs_probe 建 channel，ipq_pcs_get 取 handle。NSSCC 仍引用三組 PCS 時鐘|provider 尚未就緒可回 -EPROBE_DEFER。不能因只有 P6 就刪 PCS0/1|
|PPE/EDMA|F/ppe.c 176–217 qcom_ppe_probe → clock、硬體、EDMA、ppe_port_mac_init。F/ppe_port.c 1191–1224、1339–1405 分開列舉索引與 reg 6，取 mac/rx/tx clocks 及 reset。F/edma_port.c 365–432 以 port_id−1 登記|一個前面板埠可通過解析，F/ppe_config.c 1837、1931、2060 仍有全域設定。缺合法 MAC 可能隨機生成|
|attach 早於 netdev 註冊|F/ppe_port.c 1104–1153 取得 PCS、phylink_create、phylink_of_phy_connect。D/phy/phylink.c 2644–2698、phy_device.c 1856–1884、1980、1501–1527 取 PHY、phy_attach_direct、phy_init_hw|有 handle 卻找不到 PHY 可回 -ENODEV，不能期待一律延後重試。已有 PHY 但無驅動時可被 generic C45 接手|
|啟用與收發|F/edma_port.c 421–432 之後才 register_netdev，94–116 open 時 phylink_start。F/ppe_port.c 742、880、1128 有 5G 能力|埠名、介面存在、carrier、5G 協商及雙向 EDMA 收發是五種不同證據|

**下一步**　先取得可核對版本的交接紀錄，覆蓋 reference clock、reset 負責者、最後一次改址、P5 與 P6 分別讀到的 ID，以及 Linux 第一次查詢前是否有另一次 reset。缺一項都不能把原廠地址視為已保持。另見[建置、載入時序及 Go／No-Go](p6-preflight.md)。
