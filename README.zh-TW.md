# TP-Link Archer GE550 V1 的 OpenWrt 移植研究

[English](README.md) · [最新硬體證據](outputs/ge550-minimal/hardware-followup-2026-12-14.md) · [驗證紀錄](outputs/ge550-minimal/validation.md) · [參與開發](CONTRIBUTING.zh-TW.md)

> **UNTESTED · 僅供研究。** 尚未驗證可開機映像、升級途徑或救援程序。請勿使用這些草稿啟動或刷機。

這個社群專案研究 Archer GE550 (US) V1.0。第一階段希望先讓單一乙太網路埠收發封包。候選路徑是 5G WAN → PPE 6 → PCS2 → RTL8251B，MDIO 位址為 3。共享匯流排可能仍有其他裝置回應相同位址，尚未實測收發。

## 板級移植進度 · UNTESTED

[獨立 RAM-only 設定](outputs/ge550-minimal/ram-only.md) 已展開 **47 個套件**。Linux ARM64 設定的八項衝突均已排除。[驗證紀錄](outputs/ge550-minimal/logs/ram-only.log)確認 MDIO 與 Realtek 為內建，PCS 和 PPE 為模組。被動式 PID 1 不啟用網路。[首次 C45 讀取與 EDMA 時序](outputs/ge550-minimal/ram-handoff.md)仍需硬體證據。**工程暫停，未進行完整交叉編譯或實機測試。**

[P6 初始化追蹤](outputs/ge550-minimal/p6-dependencies.md)分開檢查首次 C45 讀取，以及接上 PHY 前的驅動綁定。[RAM 候選 DTS](outputs/ge550-minimal/ge550-p6-ram.UNTESTED.dts) 只將埠名固定為 `p6`。舊版[候選設定](configs/ge550-p6.UNTESTED/.config) 未選板型，也未經 Kconfig 展開。[離線檢查](outputs/ge550-minimal/p6-preflight.md)找到 8 個核心設定衝突及強制引入的儲存套件。**完整編譯與實機測試均為 No-Go。**

[P6 v2](outputs/ge550-minimal/ge550-p6-v2.UNTESTED.dts) 將 binding 診斷從 **19 項降到 16 項**。[逐項比對](outputs/ge550-minimal/binding-v2.md)確認原本有 15 項也出現在 RDP433 和 Askey SBE1V1K。修訂在暫存目錄產生專用 SoC include，原始 P6 維持不變。反例仍能抓到遺漏的埠重設名稱。實機測試維持暫停。

[IPQ95xx 相容性矩陣](outputs/ge550-minimal/platform-matrix.md)比較第三方開機日誌、各板 DTS 與 PHY 驅動。下一步優先釐清 QCA8084 參考時鐘、重設及改址順序。[JP1 照片與唯讀準備](outputs/ge550-minimal/jp1-review.md)保留接點位置，腳位與電平仍未知。

## 原廠管理介面與韌體差異

[離線報告](outputs/ge550-minimal/api-firmware-2026-12-14.md)比對了 [211 筆參考字串](outputs/ge550-minimal/api-diff.tsv)與 20 個既有 JS 檔。57 筆吻合，另有 16 筆只見於樣本。資料不足以判定移除。[三份 US 韌體](evidence/us-firmware-UNTESTED.tsv)已核對指紋。原廠明列 1.1.2 與 1.3.0 不可降版。第三方在 1.1.2 的 SSH 觀察不能證明 1.3.0 可用主控台。救援條件、RAM 交接及 PHY 設定仍待確認。

## 目前知道什麼

|項目|證據|仍須確認|
|---|---|---|
|平台|管理頁顯示 V1.0、四核心、1.3.0 Build 20260331 rel.26942(4153)。原廠 DTS 和送測板指向 IPQ9574|量產板版次與實際時脈|
|記憶體|送測板的兩顆 Micron D8BPK 推算合計 2 GiB。離線 DTB 的 RAM 長度為零，等待引導程式填入|核心取得的有效範圍及保留區|
|網路|送測板可見 QCA8084、兩顆 RTL8251B。[六條邏輯路徑](outputs/ge550-minimal/ports.tsv)在原廠描述中相符|實體孔位、重置時序與改址交接|
|電源與時鐘|送測板可見 MP5496，Y1 字樣無法可靠解碼|原始 XO、分頻、CPU 供電限制與 CPR|
|儲存|候選 SPI NAND 為 256 MiB，原廠與 Linux 的 ECC 資料有差異|控制器與佈局，NAND 維持停用|
|無線與主控台|樣品可辨 QCN5024、QCN6274，JP1 僅為候選接點|腳位、電平、無線校準皆未驗證，暫不啟用|

FCC 文件涵蓋 GE550 和 GE650。送測樣品不能代表每台零售機。詳見[相容性矩陣](outputs/ge550-openwrt-prep/README.md)與[後續判讀](outputs/ge550-minimal/hardware-followup-2026-12-14.md)。

## 離線檢查

在專案根目錄用 Python 3.9 以上版本執行，無需網路、路由器或廠商檔案。

```sh
python3 tools/check_evidence.py
```

腳本檢查封存統計、埠位對照、雜湊格式與本地連結。P6 曾通過 dtc 語法編譯，有 4 項警告與 **19 項 binding 診斷**。v2 仍有 4 項警告和 16 項診斷。封存檢查通過仍不能證明硬體可啟動。

## 研究導覽

1. [開機與復原](outputs/GE550_V1_離線研究報告.md)、[官方韌體及相關移植](outputs/ge550-openwrt-prep/README.md)
2. [板級配置與路徑代碼](outputs/ge550-minimal/README.md)、[驅動追蹤](outputs/ge550-minimal/trace.md)、[記憶體交接](outputs/ge550-minimal/memory.md)
3. [P6 草稿](outputs/ge550-minimal/ge550-p6.UNTESTED.dts)、[基準草稿](outputs/ge550-minimal/baseline.UNTESTED.dts)、[測試摘要](outputs/ge550-minimal/logs/audit.log)
4. [初次查核](outputs/ge550-minimal/hardware-evidence-2026-12-14.md)、[Web 前端索引](outputs/ge550-minimal/web-evidence.tsv)、[FCC 照片索引](evidence/fcc-renders.tsv)
5. [工具說明](tools/README.md)、[變更紀錄](CHANGELOG.md)、[公開範圍與授權](NOTICE.md)

專案獨立保存板級研究，基準為 [OpenWrt 4adee008](https://github.com/openwrt/openwrt/commit/4adee008140ab1b145888e83b05d5200212de49b) 和 Linux 6.18.67。尚未註冊正式機型或指定刷寫配置。主分支為 `main`，開發分支為 `dev/ge550-ipq9574`。提交前請閱讀[貢獻指南](CONTRIBUTING.zh-TW.md)與[授權條款](LICENSE)。
