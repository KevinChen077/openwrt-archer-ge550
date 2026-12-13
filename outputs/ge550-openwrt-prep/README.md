# GE550 V1 OpenWrt 移植前置研究

> **UNTESTED** · 歷史研究紀錄，僅供離線分析，禁止部署。

日期：2026-12-14。**研究草稿，未編譯、不可啟動、未經實機驗證。不得刷入或作為升級映像。**

本次只做本地檔案與公開來源分析，沒有連線、重啟、操作或寫入路由器。既有 U-Boot／Recovery 研究另見上層的 [GE550 V1 離線研究報告](../GE550_V1_離線研究報告.md)。此次優先針對 Ethernet-only 板級移植，未嘗試繞過任何驗證。

## 原始碼與來源固定點

- 使用者確認標籤：**Archer GE550(US) Ver:1.0**；系統回報 `1.3.0 Build 20260331 rel.26942(4153)`。TP-Link [V1 下載頁](https://www.tp-link.com/tw/support/download/archer-ge550/v1/)提供 US、V1、1.3.0 Build 20260331。下載檔 `Archer GE550_V1_260331.zip` SHA-256 `116b67e939b6fbc6a98e6ab41639c9d52475f7124f7a94081f39a51745b4e2dd`。包內 `ge550v1-up-ver1-3-0-P1[20260331-rel26942]_nosign_2026-03-31_08.22.24.bin` SHA-256 `8f0d01ea0689f3665b9c68e80a975cbf73c9bb404e74654b86b0fb8240ddfce6`。檔名、型號、地區與 build/rel 相符，但未證實與實機逐位元相同；`(4153)` 未在公開檔名中單獨核實。
- OpenWrt 官方主線：[`4adee008140ab1b145888e83b05d5200212de49b`](https://github.com/openwrt/openwrt/commit/4adee008140ab1b145888e83b05d5200212de49b)，本地 shallow clone；commit 日期 2026-12-13。來源快照與 PR 尚未合併前的差異不可忽略。
- [BE550 V1 PR #25470](https://github.com/openwrt/openwrt/pull/25470)：head `7368cf1d189a4708bac8be035bf9098e5e27056d`；[BE800 V1 PR #20373](https://github.com/openwrt/openwrt/pull/20373)：head `eb27f1f172a0a30401f3c628c20ca93827382469`；[BE800／GE800 PR #26162](https://github.com/openwrt/openwrt/pull/26162)：head `4cf02320f0a6eb95448bea12e6eacbd4c32dd044`。三者於查詢時均為 open、未合併；後者描述為 #20373 的延續。PR 作者對其他設備的測試不等於 GE550 實測。
- Qualcomm RDP433：OpenWrt `target/linux/qualcommbe/image/ipq95xx.mk` 的 `qcom_rdp433` 標示 `SOC := ipq9574`、`AP-AL02-C4`；另外參考 [Linux v6.18 RDP433 DTS](https://github.com/torvalds/linux/blob/v6.18/arch/arm64/boot/dts/qcom/ipq9574-rdp433.dts) 與 OpenWrt 6.18 patches 0349–0351。注意：Linux DTS 的 model 字串是 AP-AL02-C7，而 OpenWrt profile 寫 C4，不能假定兩者是相同的最終 board DTB。
- 原廠 GPL：[共同下載包](https://static.tp-link.com/upload/gpl-code/2025/202503/20250307/GPL_Archer_GE550v1%2BGE650v1.tar.gz) SHA-256 `854ac7df83e27920b9f238d5779109bd1f26015d4beeb34bd83821e4ee4ee417`；GE550 產品目錄 `Iplatform/build/product_configs/ge550v1/` 的 `kernel-ipq9574-al02-c4-64bit.dts`、`sdk.config`、`uboot_config.mk` 和 NAND XML 為主要證據。GPL 早於目前正式韌體。

## 官方韌體的離線結構檢查

US ZIP 解出單一 firmware BIN（63,836,889 bytes）與說明文件。BIN 前四 bytes 是大端長度 `0x03ce12d9`，等於實際長度；偏移 `0x14` 可見 `fw-type:Cloud`。這與既有 GPL Recovery 檢查的外層長度及雲端格式線索一致，不代表驗簽或可安裝性已驗證。

對整個 BIN 掃描標準 `d00dfeed`（FDT/FIT）、`UBI#`、`hsqs`（SquashFS）、uImage、ELF、XZ，均沒有命中；唯一 gzip 開頭候選解碼失敗。抽樣區段的 Shannon entropy 約 7.995–7.998 bits/byte。這些結果只能說**內層無法直接以標準明文特徵識別**，不能區分壓縮、加密或封裝方式，也不能聲稱取得了 kernel、FIT、rootfs、檔案系統清單或簽章驗證結果。檔名的 `nosign` 本身不足以判定安全狀態。本研究沒有解密、繞過保護或取得執行映像；因此任務 1 的內層分析未完成。

## 硬體／驅動相容性矩陣

狀態定義：**可參考**＝上游／PR 已存在同類元件，可研究重用，並非 GE550 已驗證；**改寫**＝需要板級綁定或適配；**未知**＝沒有足夠證據完成。所有原廠 DTS 資訊均屬 2025 GPL 建置設定，非運行中 DTS。

| 項目 | GE550 證據 | 對照設備與可重用程度 | 待解問題 |
|---|---|---|---|
| SoC／CPU | GE550 產品 DTS 第 18–19 行為 IPQ9574/AP-AL02-C4；設備介面顯示 4 核。 | **可參考**主線 IPQ9574 DTS、RDP433、BE800/GE800；BE550 PR 描述為 IPQ9554，不能當作同 SoC。 | 原廠 5.4 QSDK binding 與主線 6.18 物件需移植，不能原樣替換。 |
| RAM／reserved | GPL DTS 第 11–13 行引用 `ipq9574-wkk-default-memory.dtsi`，其中預設為 1 GiB 並列 carve-outs。另一官方 V1 datasheet 寫 2 GB。 | **改寫／未知**：BE800 PR 註明 2 GiB，RDP 及其他 DTS 的記憶體不可直接套用。 | 可能有 bootloader fixup 或不同配置；不得推定實機 RAM/保留範圍。 |
| NAND | 原廠 DTS 第 258–281 行啟用 QPIC NAND；原廠 XML 有 rootfs、rootfs_1。 | **可參考** `qualcommbe/ipq95xx/config-default` 的 QPIC SPI-NAND 支援與 SMEM 分區框架。 | NAND 型號、SMEM 動態分區、UBI 等需從對應正式映像或實機唯讀資料證實；不要硬編碼分區。初版可先停用。 |
| MDIO／QCA8084 | 原廠 DTS 約第 495–540 行列 MDIO、PHY `reg=<8..11>`；外部報導指出 QCA8084。 | **改寫**：主線 `patches-6.18/0301–0303...` 有 QCA8084 binding／driver；BE550、BE800 PR 有 package、clock、PCS 實例。 | 原廠以 8–11 表示，BE550／BE800 PR 中 PHY package 使用 1–4 等；差異不可照搬，需釐清 reset 後位址、總線、PCS 時脈與 QXGMII 連接。 |
| 5G PHY | `uboot_config.mk:94,99` 與 `sdk.config` 選 RTL8251B；原廠 DTS 把 dp1／dp2 指向 MDIO 2／3。 | **可參考但需改寫**：所固定 OpenWrt commit 已有 `target/linux/generic/backport-6.18/800-08-v7.5-net-phy-realtek-add-support-for-the-RTL8251B-5Gbps-PHY.patch`；同目錄 800-07 區分 RTL8251BE engineering sample。 | 原廠 mdio 2/3 與實際 PHY ID、上游 PCS 模式及電氣／reset 設定尚未驗證；現成驅動不等於板級可用。BE800/GE800 為 AQR113C 10G，不能套用。 |
| Ethernet／PPE | 原廠 DTS 約 187–259 行為六個 `qcom,nss-dp` 節點；aliases 標記 5G LAN/WAN 與其他埠。 | **需改寫**：主線 `kmod-qcom-ppe` 與 RDP433 port patch、BE550/BE800 PPE 範例可參考；不是 QSDK NSS-DP binding 的直接替代。 | 原廠列 6 個邏輯 dp，但商用 GE550 V1 規格為 5 個外部 Ethernet 埠；哪個對應實體網口及 PHY 模式不能靠註解猜測。 |
| PCIe／Wi-Fi | 原廠 DTS 包含多個 PCIe 節點及條件式 QCN9224 節點。外部 GE550 報導描述 QCN6274/QCN5024；原始碼可能共用參考板，不能直接斷言全部晶片皆存在。 | **未知／後置**：BE550 PR 用 IPQ9554 整合 2.4 GHz 加 QCN6274 5/6 GHz；BE800/GE800 PR 用多 QCN9224 和不同校準資料。 | 實際枚舉、board data、firmware 簽章與校準資料未知；初版不啟用。 |
| GPIO／UART | GE550 `uboot_config.mk:102` 指定 reset GPIO 44、Wi-Fi 43、LED 64；DTS UART2 GPIO34/35、serial0。 | **可參考但不直接啟用**：BE550 和 GE800 PR 的按鈕／pinctrl 實作。 | 沒有實機 pinout、極性、引腳用途及電壓確認；不以其他設備的 GPIO 宣稱一致。 |
| MAC／校準 | 原廠 DTS 中 `local-mac-address` 為零填充值，未證明實際來源。 | **未知**：BE550/BE800/GE800 PR 的讀取及 board data 僅作方法參考。 | 校準／MAC 分區、偏移、格式與授權未知，不複製他機資料，不啟用 Wi-Fi。 |
| NSS 硬體加速 | 原廠選 QCA NSS/PPE/ECM；主線 `kmod-qcom-ppe` 為不同驅動路徑。 | **需另評估**：PPE 用於主線基本網路與硬體 offload 的能力需分開確認。 | 不能保證等同原廠 NSS 加速、吞吐、QoS。Ethernet-only 首要目標是可識別及基本封包路徑。 |

## GE550 V1 與 GE650 V1

TP-Link 在兩台 V1 下載頁指向同一個 GPL 壓縮包；檔案清單只找到 `product_configs/ge550v1`，沒有第二個可直接 diff 的 `ge650v1` 產品目錄。`ge550v1/uboot_config.mk` 雖含 `CONFIG_NAME="ge650v1"`，只表明共用建置線索，不能推論兩者所有設定相同。[TP-Link 2025 產品指南](https://static.tp-link.com/upload/soho/2025/202511/20251113/8392501226_2025%20SOHO%20Product%20Guide_English_2407_online.pdf) 列兩者都有 5G WAN、5G LAN 和三個 2.5G LAN，5 GHz 標稱速率 GE650 為 4323 Mbps、GE550 為 2882 Mbps；其他版本指南有不一致項目，不能用宣傳規格推算晶片、PHY 佈線或校準資料相同。要做逐項設定 diff 需要獨立 GE650 V1 產品配置或可核對映像。

## PR 與主線比較的實際意義

- #25470：提供 BE550 的 QCA8084、IPQ95xx PPE、SPI-NAND、校準與雙 slot 實作，以及作者回報的 BE550 測試；PR 也指出 QCN6274 需要 TP-Link 簽署的無線韌體。它是現有 PHY 驅動與板級模型的參考，不能將它的 MDIO 位址和安裝流程搬到 GE550。
- #20373：較早 BE800 支援，使用 QCA8084 與 AQR113C；其作者指出版本中的 squashfs 問題。其板上的 UART／啟動條件不適用於 GE550 的實機結論。
- #26162：延續 #20373 並增加 GE800；作者指出 WSI 排序與 board data 等依賴。它包含 boot-slot 修正與多個 10G PHY／Wi-Fi 裝置，值得對照，但與 GE550 的 RTL8251B 5G 路徑不同。
- RDP433：SoC/PPE、PCS、時脈和主線 binding 是基礎參考；OpenWrt profile 的設備／映像參數、定址與原廠分區均不能直接用於 GE550。

## 草稿與驗證紀錄

- `ipq9574-archer-ge550-v1.DRAFT.dts`：只有板名、提議的 OpenWrt compatible 與 SoC include，**沒有宣稱 Ethernet 可運作、沒有自行填入記憶體、MAC、分區、PHY 或 GPIO**。compatible 是移植草案識別字，並非從原廠 DTS 觀測到的原生識別字。
- `ge550-device-profile.DRAFT.mk`：只列廠商、型號、版本和 SoC；未註冊 target、未定義映像配方與下載／刷寫產物。兩檔未加入 OpenWrt checkout。
- **DTB／initramfs：未編譯。** 原廠和上游 MDIO/PCS 拓撲、有效記憶體／reservation、PHY reset 與 kernel load/entry 尚未充分對應，構造可啟動版本會違反不得猜測的限制。這是證據不足，不是聲稱編譯失敗；因此目前沒有編譯錯誤日誌或可測試映像。
- 過程：下載的官方 US ZIP 與 BIN 經 SHA-256、外層長度、格式 magic、局部 entropy、gzip 候選檢查；PR 以 GitHub API 固定 head 並保存 patch；OpenWrt checkout 原樣未修改。

## 後續需要的證據

1. 從 TP-Link 取得或定位對應 **GE550(US) V1 1.3.0 Build 20260331 rel.26942** 的 GPL、build manifest、DTS/DTB 與正常升級格式說明；本次官方 BIN 內層無法識別。
2. 在仍遵守使用者指定的離線與唯讀範圍下，確認 GE550 PCIe/PHY BOM、MDIO address 的 QSDK-to-upstream 映射、QCA8084 package 與 QXGMII/PCS 時脈、RTL8251B C45 ID、各實體埠關係。
3. 確認實際 RAM／保留區、啟動環境傳遞的 DT fixup，以及映像 FIT load／entry 後，才設計可編譯的 initramfs profile。不要以 RDP433 的 load address、partition 或 BE800 的 factory image 為 GE550 的值。
4. 核對實體 MAC 和廠商校準資料來源及授權；Wi-Fi 初版維持停用。正式測試、RAM 啟動、串口或設備任何操作均不在本次授權內。
