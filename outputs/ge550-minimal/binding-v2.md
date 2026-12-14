# P6 v2 板級靜態驗證

**UNTESTED · 2026-12-14**　GE550 US V1.0，單埠 Ethernet 實驗。沒有可安裝映像。**19 項降為 16 項，binding 仍未通過。** 這輪驗證沒有連接設備，未更改 flash、電源、時脈、記憶體、GPIO、MDIO 位址或 PCS 模式。

## 對照方法

以 [OpenWrt 4adee008140ab1b145888e83b05d5200212de49b](https://github.com/openwrt/openwrt/tree/4adee008140ab1b145888e83b05d5200212de49b/target/linux/qualcommbe) 和同一份 Linux 6.18.67 已套用補丁的選檔子樹作為輸入。沒有放寬 schema。原版 [P6](ge550-p6.UNTESTED.dts) 重新產生的 DTB 與原封存檔逐位元組相同。原本 [baseline](baseline.UNTESTED.dts) 含 GE550 的板名及未完成時鐘，因此另選兩份有上游 profile 的板檔驗證來源歸屬。

|UNTESTED 案例|dtc 警告|dt-validate 主診斷|用途|
|---|---:|---:|---|
|歷史 baseline|4|23|沿用[上輪](validation.md)資料|
|重建 P6|4|19|原始對照組|
|RDP433|10|16|套入 O0347–0351 的參考板，有 15 項與 P6 同類|
|Askey SBE1V1K|10|31|原樣讀取 OpenWrt DTS，也有相同 15 類|
|[P6 v2](ge550-p6-v2.UNTESTED.dts)|4|16|移除 3 項，縮小第 16 項的錯誤範圍|
|v2 負測試|4|17|僅拿掉 port 6 必要 reset-names，額外命中恰好一項|

[每次 DTB 雜湊](logs/board-runs.tsv) · [所有主診斷](logs/board-findings.log) · [重現腳本](../../tools/board_check.py)。主診斷以 .dtb 開頭的工具紀錄計數，忽略 oneOf 候選解釋。比對參考板時將數值 specifier 陣列正規化，TLMM 僅比對共同的 mdio-pins 拒絕原因。其餘保留節點、規則及訊息，不能用總數相減推論差異。15 項指同類規則，並不代表 Linux 主線本身有 15 個問題。

## 原 P6 的 19 項逐條判讀

序號對應 [p6 區段](logs/board-findings.log#L1-L20)。D 為套補丁後 `arch/arm64/boot/dts/qcom/ipq9574.dtsi`，Y 為 `Documentation/devicetree/bindings`，O 編號為 `target/linux/qualcommbe/patches-6.18`。R/A 表示兩個參考板皆重現。板級四項分為一個板名及三個缺漏的時鐘屬性，後三項其實只涉及同一條輸入時鐘鏈。

|#|來源與位置|診斷|v2 處理及理由|
|---:|---|---|---|
|1|GE550，Y/arm/qcom.yaml 315–322|compatible 未登記|保留，須送審真實板名，不能冒用 Qualcomm RDP|
|2|板級，D 25–29|ref_48mhz_clk 缺 clock-div|保留，需輸入來源及 strap 證據|
|3|板級，D 25–29|同節點缺 clock-mult|保留，Route10 與 RDP 的倍頻不同|
|4|板級，D 42–46|xo_clk 缺 clock-frequency|保留，48 MHz 參考輸出無法決定原始 XO|
|5|R/A，O0345，D 453–467|TLMM 拒絕 mdio-pins|**修正**，父節點改為 mdio-state，兩個子節點為 mdc-pins、mdio-pins。Y/pinctrl/qcom,ipq9574-tlmm.yaml 33–40。GPIO 與電氣屬性不變|
|6|R/A，原版 Linux 769，D 832|USB interrupt-names 僅一個|保留，Y/usb/qcom,dwc3.yaml 143–145 至少兩個，無第二個具名來源|
|7|R/A，原版 Linux 768，D 831|USB interrupts-extended 僅一組|保留，Y/usb/qcom,dwc3.yaml 122–141。停用依然會驗證，禁止虛構 IRQ|
|8|R/A，O0353，D 1453–1493|NSSCC clock-names 14 對 11|保留，Y/clock/qcom,ipq9574-nsscc.yaml 42–54 未列 nssnoc、snoc、snoc_1|
|9|R/A，同上|NSSCC clocks 過長|保留成對的時鐘。O0352–0353 記錄 PM 與啟動依賴|
|10|R/A，O0355|NSSCC interconnects 未收錄|保留，需協調 interconnect 與供應者 binding，不能直接刪除|
|11|R/A，O0343，D 1494|PPE 節點名稱不合 Ethernet switch 規則|**修正**為 ethernet-switch@3a000000，Y/net/ethernet-switch.yaml 40–42 與 qcom,ipq9574-ppe.yaml 243 的範例一致|
|12|R/A，O0344，D 1531–1537|EDMA 多餘 reset-names|**修正**，只刪 EDMA 名稱，保留唯一 resets。Y/net/qcom,ipq9574-ppe.yaml 129–174，驅動按索引讀取|
|13|R/A，O0343，D 1496–1499|PPE 的 ranges 與兩個 cells|保留，需另核對位址轉譯及所有子裝置。與 ports 自身的 cells 不同|
|14|R/A，PCS0，O0356|多出 reset-names|保留 sys 與 soft 依名稱查找的資源|
|15|R/A，PCS0，D 1671 起|3 組 resets 超出 1 組|保留，不能因 P6 使用 PCS2 就刪除共用供應者資源|
|16|R/A，PCS1，D 1721–1738|reset-names 和 uniphy-ch@0 同時被拒|**部分修正**，子節點改 pcs-mii@0，保留 pcs1_ch0 標籤與 reg。仍有 reset-names，一項仍計一項|
|17|R/A，PCS1，O0356|3 組 resets 超限|保留，待平台同步三組 reset 定義|
|18|R/A，PCS2，O0356|多出 reset-names|保留，這是 P6 實際引用的 PCS|
|19|R/A，PCS2，D 至 1771|3 組 resets 超限|保留，不能為消除診斷而撤掉 USXGMII 初始化資源|

### 驅動和驗證邊界

- `drivers/net/ethernet/qualcomm/ppe/edma.c:26,594–615,641` 的 edma_hw_reset 取得 ethernet-dma 子節點，以 NULL 取唯一 reset。`ppe_port.c:1191–1224` 則按名稱取得埠的 reset，故保留 mac、rx、tx。負測試證明規則仍有效。
- `drivers/net/pcs/pcs-qcom-ipq9574.c:1171–1184` 先以索引取 XPCS，再依名稱取選用 sys 及 soft。Y/net/pcs/qcom,ipq9574-pcs.yaml 101–110、135–147 只收一組 reset 且不收 reset-names。O0356、0359 解釋下游 reset 序列。後續應以驅動及硬體資料完善共用規則，並保留單 reset 舊板相容性。
- 修訂分兩層。腳本只在新目錄生成改名的 SoC include。v2 DTS 引入歷史 P6，固定停用儲存、整合無線與候選 UART，並移除 EDMA 名稱。未使用專用 include 會明確報錯。反編譯逐字比對只准 5 個節點名稱和 1 個屬性改變。原有 176 節點、129 可達、47 受阻、P6 至 C45 PHY 3 和 PCS2 channel 0、零長度 RAM、全部 clocks 與 resets 的值不變。
- 節點改名會改變路徑，可能影響依賴絕對路徑的 bootloader fixup、sysfs 或使用者空間。現有 GPL 與執行映像未建立一對一關係，尚未驗證這些相依性。四項警告仍是停用的 I²C/SPI 共址。**本次沒有證實任何硬體功能。**

## 重現

從儲存庫根目錄執行。沿用[舊流程](validation.md)建立的 DTSTUDY 和 OPENWRT，另外提供 Linux 6.18.67 的 `include/uapi/linux/input-event-codes.h`。若使用選檔工作區，依下列指令將該檔存成私有副本。首次對照缺少此符號連結的目標，補入後兩個參考板均可編譯。腳本驗證此檔、SoC include 和 schema 雜湊，並對照封存 P6。使用 Python 3.11.18、Apple clang 21.0.0、dtc 1.7.2、dtschema 2026.12、pylibfdt 1.7.2.post2、patch -F0。dtc 透過斷網容器的標準輸入輸出執行。未另下載核心或建立完整工具鏈。

```sh
# Only for the partial tree with a missing UAPI header
mkdir -p "$DTSTUDY/../board2"
tar -xOf "$DTSTUDY/../linux-6.18.67.tar.xz" linux-6.18.67/include/uapi/linux/input-event-codes.h > "$DTSTUDY/../board2/linux-event-codes.h"
# NEW must be a fresh, previously absent scratch directory
python3 tools/board_check.py "$DTSTUDY" "$OPENWRT" "$NEW"
cmp "$NEW/board-findings.log" outputs/ge550-minimal/logs/board-findings.log
cmp "$NEW/board-runs.tsv" outputs/ge550-minimal/logs/board-runs.tsv
```

所有產物 **UNTESTED**，只保留文字摘要與雜湊。原始準備腳本沒有套用 RDP 專屬檔案，這次只在暫存區補套 O0347–0351。第一次自動比對因工具將第 16 項由複數改成單數而失敗，已把這條預期訊息變化納入精確檢查。未忽略其他錯誤。
