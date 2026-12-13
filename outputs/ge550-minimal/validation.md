# 離線檢查與重現

> **UNTESTED** · 歷史研究紀錄，僅供離線分析，禁止部署。

全數未經實機驗證。路徑代碼見 [README](README.md)。只驗證所列 DTS、DTB 與 binding，未建置 kernel、模組、Initramfs 或可刷入映像。沒有改 OpenWrt 來源、裝置 profile 或原草稿。

## 檢查結果

|輸入|dtc 結果|節點總數／祖先過濾後可用／受阻|dt-validate|
|---|---|---|---|
|舊草稿原樣|4 個 CPU 的 ipq9574_s1 引用未定義，未出 DTB|170／126／44，僅預處理來源|無 DTB，不能執行|
|[基準版](baseline.UNTESTED.dts)，只補 S1|成功，4 警告|172／128／44|23 項，未通過|
|[P6](ge550-p6.UNTESTED.dts)|成功，4 警告|176／129／47|19 項，未通過，對基準新增 0 項|
|反例，僅移除 P6 的 reset-names|刻意無效的結構測試|不作候選|PPE 限定測試準確報出該埠缺 reset-names|

每一個 `dtb: …` 開頭診斷計一次，已排除 oneOf 的多行候選說明。工具退出碼為 0 仍有診斷。見 [差異](logs/schema.diff)、[原錯誤](logs/draft.dtc.log)、[基準](logs/baseline.schema.log)、[P6](logs/p6.schema.log)、[反例](logs/negative.schema.log)。兩份 dtc 的警告都來自 M/D/ipq9574.dtsi 620–738 的四組共址 I²C/SPI，兩側皆 disabled。另有 [schema 建表警告](logs/schema.log) 指向 rtl8152 的 led-data，未計入上述數字。U-Boot 另以 dtc 合併來源，保留 [原有警告](logs/ub.dtc.log)，不代表其通過 Linux binding。

### 19 項分布

|項數|診斷位置及原因|判斷|
|---|---|---|
|1|Y/arm/qcom.yaml 317–322 未登記板名|待提出板級 binding|
|3|M/D/ipq9574.dtsi 24–46，XO 頻率及 ref_48mhz 的乘除值|待板級證據|
|1|同檔 443–467，TLMM 不接受 mdio-pins 名稱|O0345 引入的群組，MDIO 啟用後尤其要追蹤|
|2|807–851，DWC3 中斷數及名稱數不足|節點停用仍會檢查|
|3|1453–1493，NSSCC clocks、clock-names 過長與 interconnects|下游擴充與 schema 差異|
|3|1494–1538，PPE 名稱、額外 bus 屬性和 ethernet-dma 的 reset-names|Y/net/ethernet-switch.yaml 42–68、Y/net/qcom,ipq9574-ppe.yaml 129–180、220–233|
|6|1671–1771，三組 PCS 各有 resets 長度和屬性診斷，PCS1 還有 uniphy-ch@0|Y/net/pcs/qcom,ipq9574-pcs.yaml 101–110、135–147 只接受一個 reset。驅動 1171–1183 卻取三個|

P6 消除 sleep、xo-board 三項時鐘缺漏及 PPE 沒有 ports 的一項。沒有為消除診斷而刪除驅動需要的資源或放寬 schema。下游 PR 用 `port@6`，本次依 PPE 專有規則 176–218 與範例 513–518 用 `ethernet-port@6`，以便比對該埠必備欄位。`ppe_port_mac_init` 走可用子節點，會讀 reg。反例只證明規則有命中。

### 實際繼承結果

- [來源節點表](draft-source.tsv) 的 170 筆由舊草稿完整 CPP 輸出擷取。逐筆核對 [基準 DTB](nodes.tsv) 的路徑與本地狀態，只差補入的 regulators 及 s1。`-` 表示沒有 status。沒有 status、okay 或 ok 視為本地可用，另外記錄最先停用的祖先。這是樹的可達性統計，包含容器、時鐘、保留區、pinctrl 狀態及 thermal 子節點，不能當作 probe 成功的裝置數。舊稿 42 個本地 disabled，另有 2 個受祖先影響。
- 舊稿含可用的 RPM、GCC、NSSCC、CMN PLL、TLMM、TSENS、watchdog、BLSP DMA、SMP2P-WCSS、PPE、ethernet-dma 和三組 PCS。MDIO、UART、NAND、SDHC、PCIe、USB、Wi-Fi、WCSS remoteproc 與 WCSS 保留區均停用。PPE 沒有 ethernet-ports，參照 [驅動追蹤](trace.md) 會在埠解析時失敗。
- P6 增 TZAPP、開 MDIO、新增一個 C45 PHY 與 ports/單埠，停用 SMP2P-WCSS 和 BLSP DMA。所有序列埠停用，沒有可用主控台的主張。M/D/ipq9574.dtsi 1453–1486 的 NSSCC 引用三組 PCS 的 RX/TX，故保留共用 provider，只建立 P6 的資料連結。未主張其他 PHY 斷電。基準與 P6 的標記差異詳見 [audit.log](logs/audit.log)。
- 從二進位 DTB 解出 PHY @3 與 PCS2 channel 0、C45、USXGMII、in-band-status。NSSCC clock ID 為 68/69/72，reset ID 為 34/106/107，對應 M/include/dt-bindings/clock/qcom,ipq9574-nsscc.h 77–81 和 reset/qcom,ipq9574-nsscc.h 43、115–116。沒有設定板級 reset GPIO、MAC、aliases、Flash 分區或啟動參數。

## 重現範圍與順序

原始研究環境保留 `work/dtstudy`，包含已套補丁來源、已建 schema、預處理檔、兩份 UNTESTED DTB 與一份負測試 INVALID.UNTESTED DTB。僅供讀取比對。本次工具容器已移除，重跑容器內指令須依下列掛載方式另建同名環境。工具及斷網狀態見 [版本](logs/versions.txt)，輸入及產物摘要見 [SHA-256](logs/inputs-and-build.sha256)。

1. O/target/linux/qualcommbe/Makefile 11 與 O/target/linux/generic/kernel-6.18 1–2 指定 Linux 6.18.67。新增的 [kernel.org 封存檔](https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.18.67.tar.xz) 雜湊與 OpenWrt 的 5101aecb…a54c 相符。重跑既有檢查無需重新下載或重新套補丁。
2. 只有從空目錄重建時，才從這份 tar.xz 取出 arch/arm64/boot/dts/qcom、include/dt-bindings、Documentation/devicetree/bindings 和 drivers/net 下的 ethernet/qualcomm、pcs、phy、mdio。在工作區 `work/dtstudy` 下建立同名 Linux 子樹。以已裝好工具且無網路的容器 `ge550-dt-study` 將此目錄掛載至 `/study`，outputs 唯讀掛載至 `/out`。主機從 work/dtstudy 執行 `python3 ../../outputs/ge550-minimal/prepare.py`。它保存 vanilla.dtsi 並只對選定路徑套用 overlay 與 generic backport/pending/hack、qualcommbe 補丁，GNU patch 使用 -F0。共觸及 189 份補丁，其中 14 份動到 ipq9574.dtsi。見 [套用紀錄](logs/prepare.log)。此為選檔重建，不代表完整 OpenWrt build。
3. `work/dtstudy/ub` 放 B 和 U/arch/arm/dts 下的 ipq9574-al02-c1.dts、ipq9574-soc.dtsi、skeleton.dtsi，ub/include/dt-bindings/qcom 放 U 同相對位置的 eth-ipq9574.h、gpio-ipq9574.h。容器內執行 `sh /out/ge550-minimal/ub-check.sh`，只合併 U-Boot 板檔。再執行 `sh /out/ge550-minimal/check.sh`，檢查原稿、基準、P6 與反例。schema.json 只適用這份固定快照。
4. 主機從 work/dtstudy 執行 `python3 ../../outputs/ge550-minimal/audit.py` 及 `python3 ../../outputs/ge550-minimal/ports.py`。前者解析 FDT token、驗證引用與狀態、比對 schema 診斷，後者交叉核對 K 與合併的 B。腳本只為這套固定輸入而寫。ELF 證據另以主機 objdump -d、nm 和精確字串檢查擷取。
