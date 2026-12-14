# IPQ95xx 板級相容性與開機證據

**UNTESTED · 2026-12-14**　GE550 (US) V1.0。未測任何設備。以下「日誌」指公開可讀的第三方啟動輸出，「報告」指作者或測試者陳述，「原始碼」只證明該版定義。PR 的 head 供重現原始碼，測試者未必使用完全相同的提交。沒有 Git 版本的郵件、照片及論壇記為 N/A。Unknown 代表此次缺少該板證據。

## 比較矩陣

O 為 [OpenWrt 4adee008140ab1b145888e83b05d5200212de49b](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b/target/linux/qualcommbe)，路徑相對於 target/linux/qualcommbe。另查核 [main c50ee0928dfe93dd772b2cde9b00e47c7fdc93c1](https://github.com/openwrt/openwrt/compare/4adee008140ab1b145888e83b05d5200212de49b...c50ee0928dfe93dd772b2cde9b00e47c7fdc93c1)，多 23 個提交，差異檔名未見 qualcommbe、ipq9574 或 qca8084。本輪固定 O，未將新 main 視為同一建置。

表中「交接」指繼承 ipq9574.dtsi 的零長度 RAM 並預期 bootloader 填值，不能據此決定實機容量。時鐘與 S1 是各板 DTS 的輸入及最低約束，單位為 MHz、mV。**這些數值均不作為 GE550 的選值依據。** 除非另註，實際 CPR 狀態與 bootloader 版本均為 Unknown。

|板型及證據|啟動、RAM 與保留區|XO、MP5496 / CPR|MDIO、PCS、PPE 與 EDMA|對 GE550 的用途|
|---|---|---|---|---|
|GE550 V1，IPQ9574，原廠 GPL、FCC 樣品、歷史 UI|GPL U-Boot 2016 來源及 ELF，實機版本 Unknown。交接未取到，TZAPP 僅依兩份原廠 profile。2 GiB 為送測板推算|XO Unknown，S1 僅解析引用。QSDK 有 CPR 層|QCA8084、雙 RTL8251B。P6 → PCS2 → C45 @3 為待驗證假說|單埠禁止部署。QCN5024、QCN6274 先維持停用|
|Alta Labs Route10，IPQ9574，**日誌** [#25322](https://github.com/openwrt/openwrt/pull/25322)|U-Boot 2016.01，Linux 6.18.52 看到 1 GiB，列出 bootloader、SBL、TZ、SMEM|24 × 2 得 48，MP5496 S1 587.5，另列 S2|QCA8084 1–4 接 PCS0 QXGMII，兩個 SFP 走 PCS1/2。啟動日誌報 EDMA 成功，另有 2.5G 及 10G link 記錄|最有用的時鐘及 reset 次序對照。SFP 無法驗證 GE550 的 5G 銅纜 PHY|
|TP-Link BE800 V1 / GE800，IPQ9574，**報告** [#26162](https://github.com/openwrt/openwrt/pull/26162)|BE800 有啟動與槽位測試，GE800 有 LAN/WAN 與部分無線測試。交接，另列 TZAPP|48，MP5496 S1 587.5|QCA8084 1–4 接 PCS0，P5 用 PCS1，P6 連 PCS2。GE800 調換前四埠標籤，EDMA 透過網路測試間接支持|可重用拓撲分析方式。不能沿用面板順序、外接 PHY 或救援條件|
|TP-Link BE550 V1，IPQ9554，**報告** [#25470](https://github.com/openwrt/openwrt/pull/25470)|作者報告序列主控台、NAND、五個網口運作。交接，加 WCSS 與 dump 保留區|48，MP5496 S1 725|QCA8084 接 PCS0，P6 接 QCA8081 SGMII。QCN6274 有廠商韌體限制|可對照 package 與無線相依性。P6 協定不同|
|Qualcomm RDP433，IPQ9574，原始碼與 [PCIe 測試郵件](https://lkml.iu.edu/2408.0/00037.html)|O image/ipq95xx.mk 50–65 寫 C4，但實際 DTS 15–16 為 C7，02_network 也使用 C7。交接，不能由板名推論 GE550|48，MP5496 S1 725|O0349 為 QCA8075 QSGMII 與 Aquantia，P6 對 PCS2 USXGMII。PCIe 測試不能當作 EDMA 通過|作為 binding 對照板，不能當成 GE550 同版 PCB|
|Askey SBE1V1K，IPQ9570，**報告** [#26466](https://github.com/openwrt/openwrt/pull/26466)|有啟動與 cpufreq 前後紀錄，交接及 TZAPP|48，S1 725。RPM 拒絕無消費者 L5 使 S1 註冊連帶失敗，移除後恢復 cpufreq|P3/4 QSGMII，P5/6 USXGMII，QCA8075、QCA8081、RTL8261BE。此 PR 未驗證 EDMA|最小供電宣告的反例。不能證明 GE550 也應移除或啟用任何電源軌|
|Linksys LN6001，IPQ9554，**報告** [#25449](https://github.com/openwrt/openwrt/pull/25449)|作者報兩次暖啟動與三頻用戶端測試。主線與無線 PR 分開看待|O 板檔 48，MP5496 S1 725|主線 PCS0 PSGMII，P6 PCS2 SGMII。未從無線測試推論特定 PPE 埠|用於區分 WCSS 記憶體需求與 Ethernet 最小需求|
|8devices Kiwi-DVK，IPQ9570，O 原始碼|eMMC profile，交接，無獨立 boot log|48，MP5496 S1 725，另有 L5 消費者|PCS0/1/2 分別 10GBASE-R、2500BASE-X、USXGMII，兩顆 C45 有各自 reset|比較 PCS 分工與 L5 的板級差異|
|Xiaomi BE7000，IPQ9554，**部分報告** [#20604](https://github.com/openwrt/openwrt/pull/20604)|作者只列 NAND 與 serial 可用，U-Boot 版本 Unknown|48，MP5496 S1 725|QCA8084 四埠 QXGMII，作者列 QCN5024。無足夠 Ethernet 成功證據|可對照同款 2.4 GHz 晶片，不能推導校準資料|
|Sirivision SR-S5G3008，RTL9303，**跨平台報告** [#27025](https://github.com/openwrt/openwrt/pull/27025)|作者回報開機、斷電後重新連線|非 IPQ，N/A|8 顆 RTL8251B 分別以 5G 全雙工通過流量測試|只支持 C45 PHY 驅動可行性。無 Qualcomm PCS 或 EDMA 驗證|

## 可採用的工程結論

1. **QCA8084 先有參考時鐘，才可能完成有效重設。** [Linux 6.18.67 nsscc-qca8k.c 第 2164–2201 行](https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git/tree/drivers/clk/qcom/nsscc-qca8k.c?h=v6.18.67#n2164) 的 nss_cc_qca8k_probe 先進入 nss_cc_qca8k_clock_enable_and_reset，啟用來源時鐘後才處理可選的 reset GPIO。Route10 第 301–325 行把 reset 放在時鐘控制器，BE550 第 146–158 行則由 MDIO 層宣告。兩邊都有運作報告，顯示不能假定初始狀態相同。GE550 需確認上電時鐘、reset 負責者、QCA8084 package 改址和兩顆 RTL 首次回應的順序。P6 只宣告一顆 PHY 無法排除其他實體裝置回應。
2. **分清三種時鐘。** Route10 第 704–721 行從 24 MHz 推出 48 MHz，RDP common 則由 48 MHz 直接提供，之後皆可除二得到 24 MHz。QCA8084 的 ETH0_50MHZ_CLK 又是 CMN PLL 下游輸出。無法透過 CPU timer 或單一 48 MHz 標籤反推 GE550 的 XO 與 strap。
3. **電源和記憶體仍有硬性缺口。** [CPRv4 郵件 v7](https://lkml.iu.edu/2408.2/04392.html) 提供設計背景及 schema 結果，無 GE550 驗證。O config-6.18 第 46、74–75、415 行選 cpufreq/nvmem 且未選 QCOM_CPR。不能據此斷言原廠可省略 CPR。需取得 S1 啟動狀態、可用 OPP 與控制權。另見 [WCSS 選用保留區變更](https://github.com/openwrt/openwrt/commit/07d8afca2af32368b1c14fb952d7bd1b4773d79c) 與 [原廠 fixup 追蹤](memory.md)。WCSS 在 v2 停用，沒有據此把相關區域宣告成可用 RAM。
4. **套件與核心設定須分層核對。** O config-6.18 第 201、208–209 行的基礎值由 ipq95xx/config-default 第 20–23、44、49 行補上 CMN PLL、GCC、兩種 NSSCC 及 RPM。基礎檔第 229、404 行選 MDIO_IPQ4019、QCA808X_PHY。O Makefile 第 17 行預選 kmod-qcom-ppe，OpenWrt `package/kernel/linux/modules/netdevices.mk:2169–2175,2225–2231` 透過相依性選 PCS，兩者為 AutoProbe。第 595 行的 kmod-phy-realtek 須在未來 profile 明確核對。僅有 Kconfig 選項無法保證套件在早期系統可用。[上游 #27147](https://github.com/openwrt/openwrt/issues/27147) 提到早期載入問題，僅作測試風險旁證，SHA 未確認。未啟用新 profile。
5. **可重用與需改寫。** 候選沿用 MDIO C45、Realtek、phylink、PPE、PCS、EDMA 的標準框架。須另行設計 GE550 的 package/reset 交接、板級依賴、固定埠名與合法 MAC 來源。RTL8251B 量產 ID 及工程樣品的差別已有 [OpenWrt #27094](https://github.com/openwrt/openwrt/commit/d128899c6d13e281506f29cf9e3fe2b4de5cab10) 與 [既有驅動追蹤](trace.md) 支持。PHY 本身的 RAM code、有效 MDIO 地址、真實鏈路與 EDMA 收發仍是 Unknown。

## 固定原始碼與可驗證程度

下列 GitHub 連結均固定提交。O 的 profile 與各板配置均取自同一快照。Linux [18432203ad73e7a43af5a25973d8c8f0746a8121](https://github.com/gregkh/linux/blob/18432203ad73e7a43af5a25973d8c8f0746a8121/drivers/clk/qcom/nsscc-qca8k.c#L2164-L2201) 以 [6.18.67 發行檔與 SHA-256](logs/inputs-and-build.sha256) 固定，額外從既有封存檔讀取的 nsscc-qca8k.c SHA-256 為 `d94cad41492d33b6ea4c7bd048c72af1c086da2f4174db0ef74a2817eeeb48f0`。郵件不是合併 commit，SHA 為 N/A。

|來源|版本及檔案證據|
|---|---|
|RDP433、Askey、Kiwi、Linksys|[O DTS](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b/target/linux/qualcommbe/dts)，Askey 30–35、204–216、438–605，Kiwi 75–165、219–238、440–455，LN6001 107–156、243–273、401–416。RDP 另套 [O0347–0351](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b/target/linux/qualcommbe/patches-6.18)，產出 rdp433 第 58–95、179–295 行及 common 第 239、397–412 行|
|Route10|[e0cc02197d99f53e4c74ee933eb2fa76a73116a7](https://github.com/SkytheFolf/openwrt-r10/blob/e0cc02197d99f53e4c74ee933eb2fa76a73116a7/target/linux/qualcommbe/dts/ipq9574-route10.dts#L301-L359)，另見 137–149、515–615、704–721|
|BE800 / GE800|[4cf02320f0a6eb95448bea12e6eacbd4c32dd044](https://github.com/virzak/openwrt/blob/4cf02320f0a6eb95448bea12e6eacbd4c32dd044/target/linux/qualcommbe/dts/ipq9574-archer-be800-common.dtsi)，29–34、142–154、233–249、402–454、779–897。[GE800 差異](https://github.com/virzak/openwrt/blob/4cf02320f0a6eb95448bea12e6eacbd4c32dd044/target/linux/qualcommbe/dts/ipq9574-archer-ge800-common.dtsi#L247-L261)|
|BE550|[7368cf1d189a4708bac8be035bf9098e5e27056d](https://github.com/trickpattyFH20/openwrt/blob/7368cf1d189a4708bac8be035bf9098e5e27056d/target/linux/qualcommbe/dts/ipq9554-archer-be550-v1.dts)，47–61、146–231、371–376、398–421、490–493、539–541、629–640|
|Xiaomi BE7000|[3cfe47ed294c18498dbb70e903e8910350b8a1d3](https://github.com/dima424658/openwrt-be7000/blob/3cfe47ed294c18498dbb70e903e8910350b8a1d3/target/linux/qualcommbe/dts/ipq9574-be7000.dts)，144–204、226–237、405–427、695–710。SoC 依 PR 規格，不能只靠檔名|
|Askey 實測、LN6001 無線測試|[#26466 0c517f6d778213f5436579aceb5153af32597632](https://github.com/openwrt/openwrt/commit/0c517f6d778213f5436579aceb5153af32597632)，[#25449 9efab59b2d5a4d08d4514a7964fb1dc848870f5a](https://github.com/ikm-san/openwrt-upstream/commit/9efab59b2d5a4d08d4514a7964fb1dc848870f5a)|
|RTL8251B|[SR-S5G3008 78d2a09cb132ddd727281f8b9a114670c319715f](https://github.com/jm2/openwrt/commit/78d2a09cb132ddd727281f8b9a114670c319715f)，O generic/backport-6.18 的 800-07、800-08 分別標示 [b2902351d87e8c0216ad482154a91774e0a63854](https://git.kernel.org/netdev/net-next/c/b2902351d87e8c0216ad482154a91774e0a63854)、[8e5415da2354670de8be6e852b0ef22d9a6fa989](https://git.kernel.org/netdev/net-next/c/8e5415da2354670de8be6e852b0ef22d9a6fa989)|

**社群討論線索**　[OpenWrt #25405](https://github.com/openwrt/openwrt/pull/25405)（head `472f0b19961a8751ca9d2e8d387c9230aa43d203`）引用 [SBE1V1K 平台討論](https://forum.openwrt.org/t/spectrum-sbe1v1k-ipq9574-openwrt-support/245244) 和 [PPE offload 討論](https://forum.openwrt.org/t/qualcommbe-ppe-offload-on-sbe1v1k/252925)。本次 Forum 搜尋回應 403，兩篇內文無法獨立核實，SHA N/A，未用來判定實機成功。後續應優先釐清時鐘與 reset 交接，待單埠收發成立再研究卸載。
