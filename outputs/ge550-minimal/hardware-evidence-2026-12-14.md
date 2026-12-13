# GE550 V1 硬體證據補充

> **UNTESTED** · 歷史研究紀錄，僅供離線分析，禁止部署。

2026-12-14 在授權管理介面查閱資料。未變更設定、重啟、刷機或執行診斷測試。

## 實機管理介面

- 「進階 → 系統 → 韌體升級」顯示 Archer GE550 v1.0，1.3.0 Build 20260331 rel.26942(4153)。這是實機顯示的版本，頁面顯示已是最新版本。
- 「系統日誌」提供類型篩選和保存至本機。所顯示的日誌包含服務、網路事件及私人連線資訊，未發現可確認 CPU 型號、RAM 總量、PHY ID、Linux 或 U-Boot 版本的內容。未複製或公開日誌。顯示數量受頁面限制，因此不能推定完整日誌沒有這些內容。
- 「診斷」頁顯示 Ping 等網路診斷工具，沒有看到匯出完整硬體診斷報告的功能。未執行測試。未獨立查詢其他 API，無法斷言韌體沒有其他正式支援的報告介面。


## 公開資料

- [FCC ID 2BCGWGE550 的 14 頁內部照片記錄](https://fccid.io/2BCGWGE550/Internal-Photos/2401TW0104-UI-Internal-Photograph-7426029) 同時關聯 GE550 與 GE650。頁面列出文件 SHA-256 為 32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee。本次僅取得索引，未能取得並逐頁查看照片，尚無法確認標籤、晶片或 UART 接點。須核對機身 FCC ID 與樣品板版，亦不可混用 [GE550V2 的認證](https://fccid.io/2BH7FGE550V2)。
- [24Wireless 報導](https://24wireless.info/tp-link-archer-ge550-japan?PageSpeed=noscript) 表示其根據 FCC 資料辨識 IPQ9574、兩顆 Micron MT40A512M16TB-062E:R 共 2 GB、QCA8084 及 RTL8251B。這是第三方對樣品的判讀，支持現有 GPL 的 SoC/PHY 線索，無法證明使用者手上 US V1 板子的實際容量、PHY 布線或啟動後可用 RAM。
- 已搜尋拆機與 UART，沒有找到足以確認 GE550 V1 接點、腳位、電平與鮑率的可靠資料。
- [TP-Link GPL Code Center](https://www.tp-link.com/uk/support/gpl-code/?model=ER707-M2) 列有 GE550，但本次沒有找到能明確對應 1.3.0 Build 20260331 rel.26942(4153) 的新版 V1 GPL。現有 [2025 共用 GPL](https://static.tp-link.com/upload/gpl-code/2025/202503/20250307/GPL_Archer_GE550v1%2BGE650v1.tar.gz) 的來源與雜湊記錄在既有研究。US 網站請求 V1 頁面時返回 V2 選擇頁，不能以該結果認定 V1 原始碼已不存在。V2 GPL 不能直接作為 V1 的對應版本。

## 對現有移植研究的影響

| 項目 | 本輪狀態 |
|---|---|
| memory.md 的實際 RAM | 公開第三方辨識 2 GB，為新的旁證。實機可用 RAM、保留區與 fixup 結果仍未知 |
| trace.md 的 SoC、兩類 PHY | 第三方報導提供旁證。MDIO 位址、QCA8084 改址、RTL 初始化與實體埠對應仍未實機確認 |
| validation.md 的 19 項 binding 診斷 | 沒有新的驗證，仍未通過。DTS 可編譯不代表可啟動 |
| XO 頻率、UART | 未解決 |
| Kernel 與 bootloader 實機版本 | Web 頁面及所見日誌未提供 |

## UART 唯讀研究的準備

需要可切換或支援目標邏輯電平的 USB-UART 接收器、萬用電表、絕緣探針及接地連線。先以板號和可靠板圖確認接點，再測量實際電壓、確認 GND、TX、接收器輸入耐壓與鮑率。不要假設 3.3V 或任何焊盤腳位。唯讀接收只連共同 GND 和裝置 TX 到接收器 RX，不接接收器 TX 或供電腳。接觸帶電電路仍有短路與設備損壞風險。

目前使用者禁止重啟，故即使日後確認接點，當前也不能為取得開機日誌重啟。後續若要取得完整開機過程，需另行取得對停機、拆機與重新啟動的明確授權。現階段沒有進行任何實體接線。
