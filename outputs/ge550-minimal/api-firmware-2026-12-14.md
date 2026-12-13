# GE550 (US) V1.0 原廠管理介面、SSH 與降級限制

**UNTESTED · 2026-12-14** · 實機紀錄為 1.3.0 Build 20260331 rel.26942(4153)。本輪只取得缺少的公開輸入並離線讀取檔案。未接觸路由器、執行第三方程式或 Debug 功能，也未重編、降級或測試救援。

**移植決策**　可繼續離線修訂 binding。P6 可開機候選與實機測試仍為 **No-Go**。現有介面可以對照核心數與連線狀態，無法給出 RAM 交接、XO、供電或 MDIO 初始化值。請勿把 SSH、降版或雙映像機制當成開發主控台或復原保證。保留既有 [19 項 P6 診斷](validation.md)及暫停編譯決定。

## 1. 前端差異

【第三方】[tolmachevmaxim/ge550 固定版本](https://github.com/tolmachevmaxim/ge550/tree/10be7a43e6637373f5246fb5ebf7ab8fbbe8f049) 的 [protocol.md 第 3、46 行](https://github.com/tolmachevmaxim/ge550/blob/10be7a43e6637373f5246fb5ebf7ab8fbbe8f049/references/protocol.md#L46) 將 340 個 JS 檔與 1.1.2 Build 20250828 關聯。[routes.json](https://github.com/tolmachevmaxim/ge550/blob/10be7a43e6637373f5246fb5ebf7ab8fbbe8f049/references/routes.json) 有 211 個唯一字串，205 個符合完整單一 form 的格式，另 6 個為路徑、前綴或未完成查詢。原始 340 檔與地區配置 Unknown。

【原廠前端】本地 [20 個 JS 的指紋](../../evidence/ui-130.tsv) 來自先前的 1.3.0 管理頁樣本，入口標記為 GE550v1_1.12.1，見 [index.html 第 6 行與模組索引](web-evidence.tsv)。取樣偏向狀態、日誌與診斷。無法由兩邊的檔案數推算功能覆蓋率。

[逐筆差異表](api-diff.tsv) 依第三方原檔第 4–214 行對照，末尾 16 筆為樣本獨有字串。字元位置以 UTF-8 解碼後、從零起算，指首見字串，可能位於共用清單。只有一般 UI 功能列出可讀名稱。表中的「-」表示未列名稱、缺少原列或無可列位置。前端字串本身無法證明伺服器提供該功能。

|比對類別|筆數|正確解讀|
|---|---:|---|
|literal|57|56 個完整 form、1 個 syslog 前綴。包含只在共用設定出現的項目|
|unseen|149|本次 20 檔未見的完整舊字串。是否移除 Unknown|
|incomparable|5|其餘不完整字串，排除路由頁名或子字串誤配|
|sample_only|14|本次有前導斜線、舊表沒有的完整字串|
|relative_only|2|相對路徑補上前導斜線後仍未在舊表出現。可能是舊擷取方式漏列|

合計在樣本識別 94 處帶 form 的引號字串，去重得 73 筆。比對保留大小寫及名稱，只正規化前導斜線。**可確認的差異是字串集合。實際新增、移除、重新命名及參數變更均為 Unknown。** 需同區域、同一套擷取規則的完整前端與版本對應的介面契約，才可定案。

### 16 筆候選與容易誤判的變更

|功能與數量|1.3.0 來源與用途|限制|
|---|---|---|
|網路地圖、使用體驗、Mesh 拓撲，3|`index-DOZStgYe.js` 第 1 行 getSelectInfo 讀取 show_router_info。`status-BE93PXft.js` 第 1 行 s、f 引用另外兩個相對路徑|網路地圖有先前頁面請求旁證。顯示旗標無法識別 PHY|
|多網路，1|`model-cDEJdleT.js` 第 1 行 getTableData 載入表格|未取得舊版對應實作|
|系統模式及延伸模式，2|`update-store-FpNH4axE.js` 第 25 行 getPortableSystemMode、getExtenderReloadTime|舊表第 139 行的 sysmode 仍由 getSystemMode$1 讀取。sysmode_v2 與其並存，不能判為取代|
|管理權限讀取，1|同檔第 25 行 UserPermissionRepo.getSettings|一般權限設定資料無法證實特定功能的後端授權|
|無障礙、標誌、登入模式，3|`index-BDb10glr.js` 第 1 行 getData 與頁面提供者，同一 update-store 第 25 行 getLoginMode|登入模式另有先前頁面請求旁證|
|網域轉向、登入安全與復原，5|update-store 第 19 行共用清單|未找到這五筆的直接呼叫證據。官方 1.3.0 提及管理員密碼恢復，無法逐條對應|
|使用行為記錄，1|update-store 第 25 行 sendAppEventTrack|非硬體讀取功能，未執行|

**另計動態組合**　`index-DmGvaJtd.js` 第 1 行以同一 syslog 前綴組合 5 種用途。類型、篩選、日誌、檔案匯出、郵件分別首見於 1980、2096、2289、9004、10650。舊表第 135–136 行已含前綴和匯出。其餘四個組合不併入新增，因舊表可能只記前綴。相同 form 在前端可同時負責讀取與變更，不能據此判定唯讀。

## 2. Debug 的靜態證據與權限界線

【第三方與前端】三個舊表項目在目前樣本各出現一次，均在 update-store 第 19 行的共用傳輸清單。此處沒有功能畫面或業務呼叫。另有第三方渲染套件的 debug 記錄函式，不列入端點。

|推測用途，僅依命名|可見的參數證據|實際處理與授權|
|---|---|---|
|診斷指令類|僅見表單分類，業務欄位及合法值 Unknown|執行對象、角色、回應及可用性 Unknown|
|資料上傳類|格式、大小、內容驗證 Unknown|接收器、儲存位置與權限 Unknown|
|狀態更新類|目標及資料型別 Unknown|是否輪詢、是否改變狀態及權限 Unknown|

【較早 GPL】下文 `P`、`U` 沿用[離線研究的來源、SHA-256 與路徑](../GE550_V1_離線研究報告.md)。`L` 指 `Iplatform/openwrt/ibase/luci/src/libs/web/luasrc/`，`O` 指 `Iplatform/packages/opensource/`。所有路徑相對於 GPL_Archer_GE550v1。

- `P/iplatform.config:250` 選入 luci-lib-web。`L/service.lua:270–272,285–297` 的 data_need_encrypt 以路徑與表單分類傳輸。`L/dispatcher.lua:166–205` 的 httpdispatch 使用此分類。對應前端 isEncryptRequired 位於第 19 行字元 511881。
- `L/dispatcher.lua:257,389–423` 的 dispatch 另依路由屬性處理工作階段與授權，可回傳拒絕。沒有找到三項功能各自的控制器註冊、參數驗證或處理函式。不能推定允許匿名、管理者可用，或現行版本有這些控制器。未提供隱藏功能的操作參數、請求範本或呼叫工具。

## 3. 正常管理功能可以回答什麼

【實機】沿用[先前授權觀察及匯出摘要](hardware-followup-2026-12-14.md)，沒有重新登入。下表 Unknown 指從現有管理證據無法判定。[欄位與偏移](web-evidence.tsv)可核對原廠程式。【第三方】[cmd_status](https://github.com/tolmachevmaxim/ge550/blob/10be7a43e6637373f5246fb5ebf7ab8fbbe8f049/scripts/ge550.py#L223-L245) 亦只投影部分狀態，不能視為完整回應綱要。

|管理頁或來源|可以核對|尚缺的移植證據|
|---|---|---|
|網路地圖 → 效能，allStatus.init 與 PerformanceCard|4 核，CPU 與 RAM 百分比。核心欄位由前端計數|CPU 料號、時脈、RAM 總量、使用位元組、記憶體保留區 Unknown|
|網路地圖 → 乙太網路，PortConfig.model 與 EthernetStatusCard|協商速率、雙工、連線狀態及 WAN 角色|PHY ID、MDIO 位址、PCS 及改址次序 Unknown|
|韌體升級頁，firmware.init|硬體 v1.0、正式 Build 及 rel|Kernel 與 Bootloader 執行版本 Unknown|
|系統日誌、診斷|原廠匯出中 5,627 行符合時間戳，唯一 boot 分類命中為服務事件。頁面有 Ping 與 TraceRoute，未執行|早期開機紀錄、硬體報告或完整技術支援包 Unknown。日誌可能輪替|
|USB 狀態，allStatus 第 1 行 3596、3672|storage_capacity 與 usb_storages 歸於外接儲存|內建 Flash 容量、分區及 ECC Unknown|

## 4. 三份 US V1 韌體與 SSH

【官方檔案】[TP-Link 台灣下載頁](https://www.tp-link.com/tw/support/download/archer-ge550/v1/) 明列以下三筆 US V1。沿用 1.3.0，補齊前兩份 ZIP。[完整 SHA-256 與指紋表](../../evidence/us-firmware-UNTESTED.tsv) 同時記錄 ZIP 和 BIN。rel 取自 BIN 檔名，只有 1.3.0 有本機版本頁可對照。

|US 版本與官方包|BIN 位元組|Dropbear 套件、啟動條件|TCP 20001|官方降級說明|
|---|---:|---|---|---|
|[1.0.4 20240920 rel33993](https://static.tp-link.com/upload/firmware/2024/202412/20241205/Archer%20GE550_V1_240920.zip)|63,181,529|Unknown、Unknown|Unknown|此筆未列限制，能否降級 Unknown|
|[1.1.2 20250828 rel57093](https://static.tp-link.com/upload/firmware/2025/202509/20250912/Archer%20GE550_V1_250828.zip)|56,234,713|官方包均 Unknown。第三方報告辨識為 2019.78|第三方報告有服務，互動、一般命令及 SFTP 受限。未確認地區與 rel|無法降至舊版|
|[1.3.0 20260331 rel26942](https://static.tp-link.com/upload/firmware/2026/202606/20260602/Archer%20GE550_V1_260331.zip)|63,836,889|Unknown、Unknown|Unknown，無此實機紀錄|無法降至舊版|

三個 BIN 開頭的大端 32 位整數皆等於成員長度，`fw-type:Cloud` 均位於位元組 20。全檔未直接命中表列 SquashFS、UBI、FDT、ELF、uImage、XZ 標記、Dropbear 字串或 ASCII 20001。此檢查不解碼封裝，未取得 rootfs 清單，不能排除封裝內的元件或以整數表示的連接埠。檔名 sign 或 nosign 也不能判定驗簽行為。**無法建立服務在哪個版本加入、移除或改埠的時間線。**

【第三方】[protocol.md 第 17–19 行](https://github.com/tolmachevmaxim/ge550/blob/10be7a43e6637373f5246fb5ebf7ab8fbbe8f049/references/protocol.md#L17-L19) 及 [README 第 151 行](https://github.com/tolmachevmaxim/ge550/blob/10be7a43e6637373f5246fb5ebf7ab8fbbe8f049/README.md#L151) 出自同一專案，算單一來源。這項觀察不能證明本機提供 shell。

### 較早 GPL 的四個獨立條件

`D` 指 `O/dropbear/`。此共用 GPL 發布於 2025 年 3 月，未與上述任一份正式 rootfs 建立一對一關係。

1. **選包與安裝**　`P/iplatform.config:1007,2175–2181,2799,2815,2821` 選 Dropbear 2019.78，未選 udt-dropbear，另列埠更新、使用者同意及預設限制旗標。`D/Makefile:9–13,50,77–79,124–126,187–201` 的 Build/Prepare 與 Package/dropbear/install 指向 2019.78 原始碼、伺服器、設定及 init。補足早期報告只定位到 LuCI 範例的缺口。
2. **啟動與監聽**　`D/filesystem_2019_78/dropbear.init:157–176` 的 start 準備主機金鑰、檢查可選存取控制輔助檔並載入設定。dropbear_start 在 43–46、62–68、99–101 行依區段啟用狀態、介面與連接埠組合後啟動。安裝範本 `dropbear.config:4` 及讀取預設值為 22，套用產品設定後的埠 Unknown。沒有在該 init 確認使用者同意旗標的完整處理鏈。
3. **管理流量**　`P/iplatform.config:2183` 與 `O/firewall/Makefile:39–41` 選入防火牆與腳本。`O/firewall/filesystem/lib/firewall/tpcmd.sh:115–127` 的 fw_load_local_mgnt 與 fw_unload_local_mgnt 同時列出 22 及 20001。這是流量分類證據，無法辨識程序、埠轉換、實際放行狀態或服務是否啟動。
4. **登入與會話**　`D/src_2019_78/svr-runopts.c:124,156` 的 svr_getopts 將 sessionEnable 初始化為 0。上述 init 第 86–88 行的會話設定段是註解。`svr-chansession.c:366,388–397,587–590,661–681,684–757` 中 chansessionrequest 分流，sessionpty 和 sessioncommand 會拒絕一般終端及 shell，命令受允許清單限制，子系統另受編譯條件約束。`svr-authpasswd.c:174,280–294` 與 `common-session.c:293–320` 的 SSH_DISABLE_DEFAULT 涉及成功驗證後的用戶端狀態與清理。**驗證成功、允許互動和服務是否監聽是三項不同問題。** 這可解釋第三方所述現象，仍缺版本相符的建置與執行證據。

## 5. 降級政策與實際執行位置

【官方政策】[同一 US V1 下載頁](https://www.tp-link.com/tw/support/download/archer-ge550/v1/) 的 1.1.2 與 1.3.0 發行說明均明列不可降回先前版本。此政策適用於各該發布版本，未交代具體檢查層級或救援例外。不要規劃透過降級取得舊版功能。

|證據層|確認事項|仍為 Unknown|
|---|---|---|
|1.3.0 Web 前端|update-store 第 25 行 getUpdateInfo、getUpdateStatus、uploadLocalFirmware 位於 1088226、1088441、1088630。分別讀版本、查狀態、準備檔案交付。firmware.init 第 1 行 427、458 接收軟硬體版本|這些函式未顯示新舊版本大小比較。完整頁面與伺服器拒絕條件不明|
|GPL Web 層|`L/service.lua:262,285–297` 僅能連到傳輸分類。`P/iplatform.config:136` 未選通用 luci-mod-admin-full|無法把通用 flashops 或 QSDK platform.sh 當成此產品 Web 後端|
|GPL HTTP Recovery|`U/lib/nvrammanager/nm_fwup.c:449–478,482–523` 顯示長度、簽章處理與後續升級呼叫。見[既有流程](../GE550_V1_離線研究報告.md)|直接路徑未定位到明確的版本遞增比較，無法推論可接受舊映像|
|GPL 啟動層|`U/include/configs/ipq9574.h:416` 定義版本回滾分區資訊。`U/board/qca/arm/common/cmd_bootqca.c:512,560–572` 與 `cmd_sec_auth.c:59–104` 傳遞槽位給安全世界|安全世界內部規則、實機 fuse、最低版本及與 Web 的共用程度|

【ELF 交叉核對】`P/ipq_x64/openwrt-ipq9574-u-boot.elf` 的 [SHA-256](logs/inputs-and-build.sha256) 對應 GPL 隨附檔。下列為離線反組譯呼叫位置，無實機驗證。

|呼叫端|指令位址及目標|
|---|---|
|handle_update|0x4a44531a → nm_upgradeFirmware|
|nm_upgradeFirmware|0x4a43fb50 → handle_fw_cloud，0x4a43fb76 → nm_upgradeFwupFile|
|do_boot_signedimg|0x4a4031aa → qca_scm_part_info|
|do_secure_authenticate|0x4a403636 → qca_scm_part_info，0x4a403658 → qca_scm_secure_authenticate|

兩條路徑提供不同類型的證據。簽章驗證、傳遞槽位與產品版本排序不可互相替代。**已確認禁止降級的官方政策，未確認兩條升級路徑使用相同版本比較器。** 開機失敗時選擇另一個現有槽位也不能證明支援手動降級。

## 6. 離線重現與下一步

由儲存庫根目錄執行，Python 3.9 以上。公開檔案足以執行第一項一致性檢查。完整重算需自行持有上列固定版 JSON、雜湊相符的 20 個私有靜態模組與三份官方 ZIP。`LAB` 指向本地輸入目錄，`ELF` 指向上述 GPL 檔案。無須提供帳密。不要上傳這些輸入。

```sh
python3 tools/check_evidence.py
python3 tools/compare_ui.py "$LAB/routes.json" "$LAB/ui" | cmp - outputs/ge550-minimal/api-diff.tsv
python3 tools/compare_firmware.py "$LAB/1.0.4.zip" "$LAB/1.1.2.zip" "$LAB/1.3.0.zip" | cmp - evidence/us-firmware-UNTESTED.tsv
objdump -d "$ELF" | grep -E 'bl[[:space:]].*<(qca_scm_part_info|qca_scm_secure_authenticate|handle_fw_cloud|nm_upgradeFwupFile|nm_upgradeFirmware)>'
```

使用可辨識 ARM 的 objdump。JS 比對器核對固定原檔 SHA-256，拒絕混用其他版本。未執行 JS。文字搜尋另覆核共用 GPL 下 Iplatform 和 U-Boot 目錄的非二進位檔，排除其他產品設定與超過 4,000,000 位元組的檔案。搜尋包含 SSH 組態、升級狀態與版本限制相關名稱。其他命名、二進位或不公開元件可能改變結論。

**取得新證據的優先順序**

1. 原廠提供的 US V1 對應版本套件清單、啟動服務清單與正式復原條件，可直接裁決 SSH 及降級問題。
2. 同區域完整靜態前端與正式介面文件，可把「未見」縮小為可信差異。無需測試 Debug。
3. 對板級移植最有價值的仍是脫敏後的原廠啟動交接紀錄、最終記憶體配置、XO 與電源規格、MDIO/PHY 初始化順序。沒有充分證據更改 DTS 或接線。
