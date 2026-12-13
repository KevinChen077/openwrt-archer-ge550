# Archer GE550 (US) V1.0｜硬體證據與移植決策

> **UNTESTED** · 歷史研究紀錄，僅供離線分析，禁止部署。

2026-12-14 · 實機韌體 `1.3.0 Build 20260331 rel.26942(4153)` · 單埠 Ethernet，暫停編譯

**下一階段建議先取得原廠板級資料。可繼續離線驗證，暫不把 P6 做成預定上機的 Initramfs。** 送測板的記憶體、Flash、電源晶片已可辨識。最有價值的缺口是本機啟動時實際交給 Linux 的裝置樹、時鐘和網路初始化紀錄。現階段不建議拆機。

|決策|範圍|理由|
|---|---|---|
|Go|離線比較、修訂 binding、整理原廠支援需求|既有資料足以界定候選硬體。保留原始草稿與所有未驗證標記|
|有條件 Go，尚未執行|只檢查工具鏈、套件依賴、連結及打包的離線 Initramfs 試編|硬體未知不會阻止編譯器產檔。但要先完成隔離的測試 profile、評估工作空間與最終 Kconfig。沿用暫停編譯指示|
|No-Go|當作可啟動的 GE550 P6 候選、RAM Boot 或部署|尚無有效 RAM 交接、XO、供電和共享 MDIO 證據，P6 沒有主控台，binding 未通過。未證實正式支援的載入與救援途徑|
|No-Go|現階段拆機、通電量測、接 UART 或重啟|未授權。照片只確定候選位置，沒有接腳定義|

**證據分級**　【實機】本機介面、匯出及使用者盒標。【原始碼】含原廠前端、GPL、PR、Linux 及 OpenWrt，另註明實際二進位證據。【公開旁證】認證樣品、文件與晶片規格。【推測】由這些資料作的條件性推導，不能直接填入 DTS。

## 1　原廠管理介面與正常讀取

【實機】透過授權介面讀取網路地圖、系統日誌、診斷與韌體頁，使用一次「保存至本機」，完成後關閉管理分頁。沒有改動日誌篩選、清除紀錄、寄信、啟動診斷或更新。登入和網頁輪詢可能留下例行紀錄。

- 韌體頁顯示 Archer GE550 v1.0 及上述版本。US 來自盒標，並可對上 [TP-Link 台灣 V1 的 US 下載項](https://www.tp-link.com/tw/support/download/archer-ge550/v1/)。管理頁 `index.html:6` 的 `GE550v1_1.12.1_2026-03-23T09:01:52.933Z` 是前端版本。
- 效能卡顯示 4 核，顯示 CPU 和記憶體用量百分比，面板標示 LAN1–3 為 2.5G、LAN4 為 5G。不能由協商速率決定 PHY 或 MDIO 位址。
- 原廠匯出包只包含系統日誌，唯一獨立的 boot 字樣是 classifier 服務事件。未命中 Linux、U-Boot、DRAM、NAND、MDIO、PHY 等目標欄位。[檢查詞及程式](../../tools/logcheck.py)可核對。保留範圍可能早已輪替。壓縮檔含私人資料，未納入公開版本。
- **仍未由實機確認** CPU 料號與時脈、RAM 總量、板載儲存容量、PHY 型號及位址、Kernel、Bootloader 版本與早期日誌。GPL 的 Linux 5.4、U-Boot 2016 目錄名不代表這個 Build 的執行版本。

### 前端讀取鏈

【原始碼】[JS 證據索引](web-evidence.tsv)列出工作區 `work/evidence2/` 內各模組的行號、從零開始的字元位置、搜尋詞、SHA-256。沿用先前貼出的入口與 XHR 資料，另核對實機提供的相關靜態模組。只透過原廠網頁讀取動態資料，未重播舊工作階段或探測額外 API。

|正常用途|前端及請求|實際能判斷的範圍|
|---|---|---|
|裝置效能|`status-BE93PXft.js:1` 的 o → `status?form=all`，`allStatus-Npr34ikZ.js:1` 的 init → `PerformanceCard-DoOlh5A2.js:1`|取 cpu_usage、mem_usage，從 cpu1_usage 起連續計數得到核心欄位數。storage_capacity 等欄位歸在 connectedUsbStatus，另有 usb_storages，不能當內建 Flash|
|實體埠|`PortConfig.model-BYIW_PxL.js:1` 的 p → `status?form=router` → `EthernetStatusCard-Do23Rlx2.js:1`|映射 name、status、speed、duplex、is_wan、link_status、feature。此映射無 PHY ID、PCS 或 MDIO|
|版本|`update-store-FpNH4axE.js:25` 的 getUpdateInfo 使用 read 讀 `firmware?form=upgrade`，`firmware-Ch6b4_Bk.js:1` 的 init|firmware_version、hardware_version。只讀版本，沒有提交更新|
|日誌|`index-DmGvaJtd.js:1` 的 ae、oe、se → `syslog` 的 types、filter、log。save_log 使用檔案匯出|se 將 time、type、level、content 組成顯示行。save_log 的 operation 為 save，本次內容見上|
|診斷|`index-BRgjpNLf.js:1` 的 diag 工具|程式有 Ping 與 TraceRoute，實機預設 Ping。沒有執行測試。未在上述路徑找到硬體支援包匯出|

`update-store-FpNH4axE.js:19` 的 read、load 以 POST 傳遞讀取語意。decryptResponse 視請求條件處理回傳。先前提供的 JSON 頂層只有 data 字串，長 13,184 字元。未取得其完整明文欄位清單，以上對照以**介面實際顯示、匯出檔、前端映射**為限，不能據此排除伺服器另有未顯示資料。

[GE650／GE550 V1 原廠手冊](https://static.tp-link.com/upload/manual/2024/202409/20240924/1910013678_Archer%20GE650%26GE550_V1_UG.pdf)記載系統日誌、網路診斷、設定備份復原、原廠預設與韌體更新。設定復原無法證明可救回無法啟動的裝置。[原廠韌體復原 FAQ](https://www.tp-link.com/us/support/faq/1482/) 限定適用機種，未點名本機，AX 專用方法不予套用。先前 GPL 的 HTTP Recovery 程式也不足以當作本機受支援的救援保證。未找到對應版的正式 RAM Boot 或 TFTP 救援承諾。

## 2　FCC 文件、樣品與照片

【公開旁證】[文件索引](https://fccid.io/2BCGWGE550/Internal-Photos/2401TW0104-UI-Internal-Photograph-7426029) · [公開 PDF](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf) · [28 張照片索引與雜湊](../../evidence/fcc-renders.tsv)

文件 2401TW0104-UI，共 14 頁、28 張 EUT 照片。索引標 3,649,118 bytes，實際匯出 3,649,116 bytes，相差 2 bytes，原因不明。SHA-256 與索引完全相同，為 `32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee`。由 PDF 可列印頁面逐張渲染 PNG，依原有約 1126 × 843 的取樣尺寸，保留頁上方向和標註，邊界取整可能多一像素。放大圖不增加辨識精度。未依賴 [4PDA 附件](https://4pda.to/forum/index.php?showtopic=1101299&st=20)。

**樣品歸屬是關鍵限制。** [同一 FCC ID 的測試報告 7425884，產品說明段](https://fcc.report/FCC-ID/2BCGWGE550/7425884.pdf) 指 GE550 以軟體關閉 GE650 支援的 5 GHz 240 MHz 模式，該份測試採 GE650。照片有 GE650 字樣的子板。此證據強化共板推論，未證明照片就是手上 US V1.0 的量產批次。不要把該測試的樣品範圍擴大為所有地區或版本。

|頁|EUT|逐頁判讀|
|---|---|---|
|1|1、2|底殼及帶屏蔽罩的主板背面|
|2|3、4|主板與外殼分離，線束及按鍵板位置|
|3|5、6|內部支架、LED 子板正面|
|4|7、8|[LED 絲印](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=4)為 2309122GE650LED-1.0sp1，另有按鍵板正面|
|5|9、10|[按鍵板](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=5)含 GXE75Button-DVT Rev1.0sp1，天線示意分 2.4/5 與 6 GHz|
|6|11、12|雙頻天線板 [GE650_CE_dual_Rev1.0sp3](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=6)|
|7|13、14|6 GHz 天線板 [GE650_CE_6G_Rev1.0sp3](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=7)|
|8|15、16|主板散熱片、導熱墊、屏蔽位置|
|9|17、18|[正面全圖](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=9)、[QCA8084 與排針](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=9)。主板上緣可讀 [2050502441](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=9)，沒有可靠的主板 Rev 對照|
|10|19、20|[QCN5024](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=10) 與 [QCN6274](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=10) 均有照片標註及封裝字樣。附近金屬件不能指認為 SoC XO|
|11|21、22|射頻前端及[兩顆 Micron D8BPK](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=11)|
|12|23、24|[Qualcomm IPQ9574，001](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=12) 旁可見 [Y1](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=12)，頂部字樣無法可靠解碼。另有底面帶罩全圖|
|13|25、26|[背面全圖](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=13)，可比對兩顆 PHY、NAND、供電區與板邊焊點|
|14|27、28|[兩顆 RTL8251B、NAND、PMIC](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=14) 及四個天線接點標註|

快速瀏覽 [第 1–4 頁](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=1) · [第 5–8 頁](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=5) · [第 9–12 頁](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=9) · [第 13–14 頁](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=13)

### 容量、供電與新增的 ECC 差異

- 【公開旁證＋推測】[D8BPK 對應表](https://lo01.g77k.com/aeb/docs/en/Common/AVL/Rockchip_Support_List_DDR_Ver2.61.pdf#page=6)對應 MT40A512M16TB-062E:R，DDR4，每顆 512M × 16 bit。兩顆合計標稱 **2 GiB**，與 [24Wireless 判讀](https://24wireless.info/tp-link-archer-ge550-japan?PageSpeed=noscript)一致。這是樣品封裝容量，尚無本機 DRAM 偵測與可用容量。
- 【公開旁證】[第 14 頁原圖](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=14)可讀 GigaDevice 5F2GM7REYIG 及 MP5496。[GigaDevice GD5F2GM7RE](https://www.gigadevice.com/product/flash/spi-nand-flash/gd5f2gm7re) 為 2 Gbit SPI NAND，標稱 **256 MiB**。不含 OOB，未扣壞塊，沒有據此推算分區。[MP5496 資料表](https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MP5496GR/document_id/6906/)支持 PMIC 類型，無法決定此板 CPU 供電接法與出廠電壓。
- 【原始碼＋二進位】以下 K、U、P、E、M、O、R 沿用 [路徑表](README.md)。U/drivers/mtd/nand/qpic_nand.c:63、304–319 的 qpic_serial_nand_tbl 含 GD5F2GM7REYIG，ID C8 82，2048 × 64 × 2048 bytes，OOB 128，ECC 8。1341–1365 的 qpic_nand_read_id_serial 比對後調 995–1028 的 qpic_serial_update_dev_params，列印廠牌、容量及 ECC。E 內料號字串在檔案偏移 `0x7bfb7`，亦有其他型號。此為支援表，未在本機讀到該 ID。
- 【原始碼】從既有 Linux 6.18.67 封存檔僅取 [drivers/mtd/nand/spi/gigadevice.c](https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git/tree/drivers/mtd/nand/spi/gigadevice.c?h=v6.18.67#n557) 第 557–566 行，GD5F2GM7RExxG 對應 0x82，NAND_ECCREQ(8,512)。K:268–281 卻寫 4/512。須核對出貨核心、實際 ECC 引擎、OOB 佈局及是否採用 DT 值。不同層次的數值未必造成實際錯誤。O/target/linux/qualcommbe/config-6.18:598 未選 SPI_QPIC_SNAND，ipq95xx/config-default:53 又選取，須核對最終 .config。維持 P6 的 NAND 停用，這一差異不阻止純 RAM 工具鏈試編。

## 3　其他機種及 GPL

【公開旁證】另核對下表三份 FCC 文件的 SHA-256 和板型概覽。XO、電壓與網路設定來自本機既有 PR 快照，並非量測值。詳細行號與 ref 見 [README 比較表](README.md)。

|機種與 PCB 旁證|時鐘與供電的原始碼證據|網口差異|
|---|---|---|
|GE550／GE650，7426029 第 9、13–14 頁。長形主板，正反兩面有 IC，子板有 GE650 字樣|樣品 MP5496，原始 XO 未讀出。GPL 僅找到 ge550v1 產品目錄，P/uboot_config.mk:106 及 E 偏移 `0x78e85` 有 ge650v1|[GE650 規格](https://static.tp-link.com/upload/product-overview/2024/202404/20240419/Archer%20GE650%28US%29%201.6_Datasheet.pdf#page=5)與 [GE550 規格](https://static.tp-link.com/upload/product-overview/2024/202404/20240419/Archer%20GE550%28US%26EU%26CA%26JP%29%201.0_Datasheet.pdf) 都有兩個 5G、三個 2.5G。不能直接推導面板接線|
|[BE550，6599497](https://fccid.io/2AXJ4BE550/Internal-Photos/EUTPhoto-Internal-Archer-BE550-6599497) 第 4–7 頁。長板、獨立長條燈板，屏蔽分區不同|[PR 25470](https://github.com/openwrt/openwrt/pull/25470) 的 R/be550.dts:535–548、626–641 填 48 MHz、MP5496 S1 最低 725000 µV|QCA8084 與 QCA8081，後者在 P6 @12。缺少 GE550 的兩顆 RTL 組合|
|[BE800，7892260](https://fccid.io/2BH7FBE800V1/Internal-Photos/FCC-Internal-Photograph-SZ-7892260) 第 3–6、8–14 頁。可見大型燈陣及多板結構|[PR 20373](https://github.com/openwrt/openwrt/pull/20373) 及 [26162](https://github.com/openwrt/openwrt/pull/26162) 的 BE800 設定有修訂。R/be800-common.dtsi:140–159、227–249 選 48 MHz、MP5496 S1 最低 587500 µV|P5/P6 採 Aquantia 路徑，見 779–901 及銅纜版覆寫。不能重用其 PHY 韌體|
|[GE800，7113347](https://fccid.io/2BCGWGE800/Internal-Photos/2311TW0102-UI-Internal-Photograph-7113347) 第 2–11 頁。分板、風扇及不同散熱結構|R/ge800-common.dtsi:6、12–33 繼承 BE800 並另配風扇。共用 XO 與 S1 寫法不證明實裝同料|同 PR 26162，247–269 的 LAN 排序不同，銅纜版另接 P6|

【公開旁證】[TP-Link GPL 中心](https://www.tp-link.com/uk/support/gpl-code/?model=Archer%20GE550) 的[型號查詢結果](https://www.tp-link.com/phppage/gpl-res-list.html?model=Archer%20GE550&appPath=uk)已核對。V1 仍指向 2025-03-07 的 GE550v1＋GE650v1 共用包，2026-01-07 條目是 V2。US、TW 同型號清單查詢返回空內容。**未找到能對應指定 US Build 的新版 V1 GPL**，不能推斷原廠沒有更新。未重抓 GPL 或 Linux，未把 V2 當 V1。

## 4　移植阻礙與最少追加證據

|對照既有研究|本次更新|下一項能改變判斷的證據|
|---|---|---|
|[memory.md](memory.md) 的 RAM 和保留區|樣品容量可信度提高，未解決交接。K 兩份靜態表均只描述 1 GiB，512 profile 名稱也無法決定實裝容量。P6 的 memory 長度仍為 0，由 bootloader 填入的設計尚未實證|同版啟動後的 memory/reg、reserved-memory、memreserve 與 bootloader fixup 結果，或具有等效範圍的原廠記錄。只有「2 GB」或 MemTotal 均不足|
|[memory.md](memory.md) 的 XO|只定位到 Y1。QSDK 的 24 MHz、cmnblk_init 的 48 MHz 參考及 PR 提及的 48／96 MHz 輸入是不同層次|主板版本對應 BOM 或可解碼的 Y1 料號及時鐘路徑，或可信原廠記錄同時指明原始頻率與分頻。不能從下游 24 MHz 反推|
|[trace.md](trace.md) 的 MDIO|一顆 QCA8084、兩顆 RTL8251B 的樣品配置支持兩條 5G 路徑。P6 @3 與 QCA8084 預設 0–6 仍有潛在重疊。P5 初始化 0、DTS 查詢 2 仍未解釋|原廠啟動各階段的 PHY ID 和位址、QCA8084 改址與 reset 保持、RTL RAM code 及協商交接，並提供 WAN 與 P6 對照。P5 可暫緩，但須排除對共用 bus 的干擾|
|[memory.md](memory.md) 的 CPU 電源|MP5496 樣品可辨識。原廠透過 CPR，主線直接引用 S1。[s1-study.dtsi](s1-study.dtsi) 仍只是語法研究|同版 S1 到 CPU 的供電關係、RPM 初始狀態、安全上下限、OPP／CPR 策略。鄰板電壓不能作設定依據|
|[validation.md](validation.md) 及 [audit.log](logs/audit.log)|沿用 P6 176 個節點、129 個可達、47 個受阻。dtc 成功有 4 警告，dt-validate 有 19 項，對基準新增 0 項。未重跑，沒有宣稱任何錯誤已消失|補板名與 XO，逐項處理或記錄下游 schema 差異。確認最終 Kconfig 和 Initramfs 內 PPE、PCS、Realtek 依賴，保留觀測管道|
|[前一輪硬體報告](hardware-evidence-2026-12-14.md)|已解決 FCC 文件缺失及日誌匯出內容不明。尚無實機 Kernel、Bootloader、完整板修訂或已確認的 UART|先向原廠索取同版技術摘要、匹配 GPL、經遮蔽的啟動紀錄及核准救援方式。若仍無，才考慮實體量測|

**不拆機優先順序**　先核對機底標籤 FCC ID 和硬體版本，僅需這兩項，遮蔽序號、MAC、SSID、密碼和 QR code。再透過 [TP-Link 支援](https://www.tp-link.com/tw/support/contact-technical-support/) 詢問是否有同 Build 的正常硬體報告、開機摘要、板級資料與 GPL。未替使用者送出任何資料。若可取得上述證據，就無須為相同問題拆機。若只取得開機文字，仍可能沒有最終 FDT、XO 或 PMIC 資訊。

## 5　有條件的 UART 唯讀計畫

**目前無需為離線研究拆機。** 若原廠不能提供早期開機記錄，要觀察這台機器開機時的實際輸出，UART 是候選途徑。尚未證明目標板有連接、會輸出或能涵蓋全部缺口。

- 【公開旁證】以第 9 頁 EUT 17 的網口朝左，主板上緣、QCA8084 右上方、2050502441 左側有一列四接點。[EUT 18](https://fccid.io/m/32ebd34336739c4695039292e2ebe3abd6b9817d0cccb5ddce02b141122470ee.pdf#page=9) 的絲印可辨為 JP1，左側附近有三角形。第 13 頁 EUT 26 對應板緣可見焊點。這些資訊均不能指定 GND、電源、TX、RX 或電平。不得按照片順序接線。
- 【原始碼＋二進位】K:23–34、71–73、175–181 指 serial0、blsp1_uart2、GPIO34/35。U/include/configs/ipq9574.h:34、56、273 和 E 字串偏移 `0x6dddd` 支持 115200、8N1 作為**解碼候選**。沒有 JP1 到 GPIO 的網表。P6 所有序列埠停用，即使能觀察原廠開機，也不保證可觀察未來 P6 核心。
- 【規劃】由熟悉低電壓板級量測的人員準備 ESD 防護、絕緣支架與微型夾、萬用表、高阻抗示波器及 10× 探棒，建議取樣至少 10 MS/s。選具明確輸入規格且能匹配實測電平的邏輯分析儀或 USB-UART，確認 1.8／3.3 V 等選項是否真的切換 I/O 門檻。不可使用 RS-232 正負電壓介面。電壓未知前不接轉接器。
- 【規劃】另獲授權後，由技術人員核對同版板號、斷電以已知參考點確認地線。帶電時只用適當絕緣或差動高阻抗量測確認地電位、訊號高低電平與位元寬度。恆高可能是電源或閒置線，需可重複解碼的主動輸出或原廠網表才認列板端 TX。無須識別或刺激 RX。接地條件或訊號不明即停止。
- 【規劃】只在已確認電氣相容時讓接收器 RX 監聽板端 TX，採安全參考地或隔離接收。轉接器 TX、VCC、DTR、RTS 均保持物理斷開。於另行核准的正常開機前開始本機時間戳記錄，不送按鍵、不干預倒數。只摘錄版本、RAM bank、保留區、NAND ID／ECC、時鐘、供電、PHY／PCS 初始化訊息，遮蔽憑證與網路識別資訊。無輸出即記為未知。
- 【風險與授權】依實際銷售地及通路確認保固。[台灣保固條款](https://www.tp-link.com/tw/support/replacement-warranty/)列有非授權拆裝的排除項目。靜電、探針滑動、接地短路、過壓、反向供電都可能永久損壞設備。誤送訊號可能干擾啟動，斷電也會中斷服務。需使用者另行決定是否委託合格人員、接受保固影響，分別授權拆機、量測、接線與停機再開機。**本輪均未操作。**

## 6　檔案與重現範圍

沿用 OpenWrt `4adee008140ab1b145888e83b05d5200212de49b`，依 [SHA-256 清單](logs/inputs-and-build.sha256) 核對第 2–9 行的兩份原廠 DTS、ELF、三份 DTB 及兩份 Linux DTSI，全部相符。原先報告、DTS、DTB、OpenWrt 及設備設定保留原狀。沒有重編、寫入 Flash、拆機、重啟、重設或繞過驗證。新增 [PDF 渲染程式](../../tools/render.py)、[前端證據索引](web-evidence.tsv)、公開來源連結。研究成果僅供離線判讀，既有 OpenWrt 產物均未經實機驗證。
