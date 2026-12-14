# GE550 US V1.0 · MDIO 首次讀取與 EDMA reset

**UNTESTED · 2026-12-15**。沿用[路徑代號](README.md)、[前次依賴圖](p6-dependencies.md)及 [P6 RAM 候選](ge550-p6-ram.UNTESTED.dts)。D 指 M/drivers/net。下文均為原始碼與 GPL 所附 ELF 證據。原廠實機執行順序 Unknown。沒有改 DTS、GPIO、PHY 位址或延遲。

## 最早的必要條件

**位址 3 必須在 MMD 1 的 Devices In Package 讀取之前就已可用。** 這早於 PHY 註冊、專用 driver probe 及 PPE 模組載入。停用 userspace 網路服務仍無法阻止內建 MDIO 控制器探測。

|順序|實際路徑與行號|判讀|
|---|---|---|
|1|M 的 ipq9574.dtsi 327–337，D/mdio/mdio-ipq4019.c 325–373。ipq4019_mdio_probe 設 MDC 分頻、掛接 C22/C45 與 ipq_mdio_reset，進 of_mdiobus_register|P6 只有一個 MDIO reg 範圍及 GCC_MDIO_AHB_CLK。沒有增加共用 reset GPIO|
|2|D/mdio/of_mdio.c 198–238 設 phy_mask 全 1 → D/phy/mdio_bus_provider.c 340–375 處理可選 bus GPIO，再呼叫 bus reset。D/mdio/mdio-ipq4019.c 250–279 開 clock、等待 10 ms、恢復分頻|這 10 ms 不構成 QCA8084 package 改址或外部 reset。provider 207–238 的兩類掃描均受 mask 限制|
|3|D/mdio/of_mdio.c 142–185 遞迴處理有 reg 的 package。D/mdio/fwnode_mdio.c 113–117 對 C45 呼叫 get_phy_device。D/phy/phy_device.c 1133–1163、964–1047、922–938|先從 MMD 1 讀 MDIO_DEVS2 再讀 MDIO_DEVS1，按回應搜尋，然後才逐一讀 MII_PHYSID1/2。無回應可能回 -ENODEV，子節點被略過，bus 仍可能註冊成功|
|4|D/phy/phy_device.c 782–800、859–888、1270–1292，D/phy/mdio_bus.c 63–90。phy_device_create 嘗試 module request，其後 phy_device_register 才處理個別 reset、fixups 與 device_add|不能把 PHY 節點的 reset 或 Realtek probe 當作首次 C45 讀取前的隔離機制。RAM 設定將 MODPROBE_PATH 留空，Linux kernel/module/kmod.c 145–146 回 -ENOENT，此處 phylib 接受此返回值。Realtek 必須內建並完成綁定|
|5|D/phy/realtek/realtek_main.c 2849–2877、2926–2941，D/phy/phylink.c 2650–2698。核對 C45 量產 ID 0x001cc86a，之後才能依賴專用驅動|當前只選入模組，PID 1 不要求 PCS/PPE 載入。尚無 link 或收發證據|

### 為何先列 QCA8084 仍不足

明列 PHY ID 可先建立非 C45 PHY，而 QCA8084 的改址由 **driver probe** 觸發。D/phy/qcom/qca808x.c 1167–1203、1063–1156 先加入 package，先後在 1089 和 1102 行更新 EPHY_CFG 與 PCS_CFG，然後才取 package clocks。236–267 行的 mdio_lock 各自保護單次間接讀改寫。這兩筆操作及後續供應者初始化沒有一把涵蓋全程的匯流排鎖。

Linux 6.18.67 drivers/net/phy/phy_package.c 159–179 的 probe_once 和 init_once 分別用兩個 test_and_set_bit。取得一次執行權不代表工作已成功。316–346 行顯示最後一位使用者離開時會釋放共享物件。drivers/base/dd.c 665–682、912 起允許延遲 probe。重試必須考慮物件是否重新建立及硬體是否已部分改址。沒有證據顯示本機已發生競爭或錯誤重試。

P6 v2 與 RAM 版都沒有 QCA8084 package。原廠對 8–11、12–14 的推導與 P5 @0/@2 的矛盾仍見[交接表](p6-dependencies.md)。需同版紀錄串起最後一次外部 reset、reference clock 有效、最後一次改址，以及上述首次有效 C45 回應。不能只靠模組順序或指定 ID 替代。

## EDMA 等待時間的來源

|來源|可確認的行為|
|---|---|
|[OpenWrt 初始 IPQ95xx 提交 93173aee](https://github.com/openwrt/openwrt/blob/93173aee96e7496f3ff158046d3d19cd42c2e031/target/linux/qualcommbe/patches-6.6/103-38-net-ethernet-qualcomm-Add-EDMA-support-for-QCOM-IPQ9.patch#L338-L343)|6.6 的 103-38 在引入時就有註解 100 ms 與兩次 fsleep(100)。郵件補丁頭 f9246c9597e89510ae016c33ffa3b367ed83cf2d，不能當作 Linux 主線提交|
|[6.12 f3fc278f](https://github.com/openwrt/openwrt/blob/f3fc278fcb7d7929a65cd008bce4a3b8971e2ff4/target/linux/qualcommbe/patches-6.12/0342-net-ethernet-qualcomm-Add-EDMA-support-for-QCOM-IPQ9.patch#L337-L342) → [複製至 6.18](https://github.com/openwrt/openwrt/commit/0efbee297a73085f71e766859cabbfdd046a3f97) → [重新編號](https://github.com/openwrt/openwrt/commit/7ea10c70152dbd5b2783b20549f52a0c37462c74)|6.12 同樣兩次 100。O 的 0331 第 339–344、0342 第 150–160 和展開後 D/ethernet/qualcomm/ppe/edma.c 594–615 保留相同單位疑點。不是本專案 P6 修改引入|
|[Linux 6.18.67 delay.h](https://github.com/gregkh/linux/blob/18432203ad73e7a43af5a25973d8c8f0746a8121/include/linux/delay.h#L110-L134)|fsleep 參數單位為 µs。assert 後與解除後各要求 100 µs，實際經過時間未知|
|[上游 Linux 0c2bc7e7 Makefile](https://github.com/torvalds/linux/blob/0c2bc7e77f8a46125d6da37a048612fe7dd4be24/drivers/net/ethernet/qualcomm/ppe/Makefile) 和 [ppe.c 239–250](https://github.com/torvalds/linux/blob/0c2bc7e77f8a46125d6da37a048612fe7dd4be24/drivers/net/ethernet/qualcomm/ppe/ppe.c#L239-L250)|該提交只列 ppe、ppe_config、ppe_debugfs。10–11 ms 用於整個 PPE reset，不能套到 EDMA|
|[Linux PPE 文件](https://www.kernel.org/doc/html/latest/networking/device_drivers/ethernet/qualcomm/ppe/ppe.html) 與 M 的 Documentation/devicetree/bindings/net/qcom,ipq9574-ppe.yaml 131–151|描述資料路徑、時鐘與 reset 資源。未找到公開的 IPQ9574 EDMA 最小脈寬、解除後等待或 ready 判斷規格|
|U/drivers/net/ipq9574/ipq9574_edma.c 1937–1943、1972–1974 與 E 的 ipq9574_edma_hw_reset 0x4a42e9ec|原廠 assert 後 mdelay(500)，解除後 mdelay(100)。E 0x4a42e9f4、0x4a42e9fa 為 500 與呼叫，0x4a42ea00、0x4a42ea08 為 100 與尾跳。這是 GPL 附件的等待策略，沒有證明是硬體下限|

**比對同一組 reset 位元**。U/board/qca/arm/ipq9574/ipq9574.h 29–30、66 的位址 0x39b28a08、遮罩 0x18000，與 M 的 ipq9574.dtsi 1453–1455 所列基底加 [Linux nsscc-ipq9574.c 3019](https://github.com/gregkh/linux/blob/18432203ad73e7a43af5a25973d8c8f0746a8121/drivers/clk/qcom/nsscc-ipq9574.c#L3019) 的 0x28a08、位元 16–15 一致。3003 行的 PPE_FULL_RESET 使用同一暫存器的位元 20–17。U-Boot 寫整個暫存器，Linux 提供者有個別 mask，不能推論兩者其他條件相同。

**決議**　未調整任何延遲。需晶片文件或維護者提供具體 IPQ9574 revision 的 EDMA reset 規格，並區別 assert 時間、解除後等待與其他 clock/ready 條件。單一成功開機也不足以推導最短時間。
