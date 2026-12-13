# 記憶體、電源與時鐘交接

> **UNTESTED** · 歷史研究紀錄，僅供離線分析，禁止部署。

路徑代碼見 [README](README.md)。以下未經實機驗證。行號指本次檔案，編譯證據見 [ELF](logs/elf-symbols.tsv) 與 [節點表](nodes.tsv)。

## 兩個 profile 和真正的記憶體大小

K 11–13 包含 L/D/ipq9574-wkk-default-memory.dtsi。該檔 9–11 依 `__IPQ_MEM_PROFILE_512_MB__` 切換至 `ipq9574-wkk-512MB-memory.dtsi`。L/scripts/Makefile.lib 183–188 由 CONFIG_IPQ_MEM_PROFILE 選擇巨集。P/kernel.config 386 為 512，但 P/sdk.config 413 的 CONFIG_KERNEL_IPQ_MEM_PROFILE 是 0。前者直接餵入該規則時會選 512 分支，缺最終生成的 .config，不能把兩份不同層級的輸入視為同一次出貨建置。

|區塊|default 表 112–204|512MB 表 106–192|M/D/ipq9574.dtsi 118–122、205–237 及 P6|
|---|---|---|---|
|memory|起點 0x40000000，長度 0x40000000|同左，檔名與靜態 RAM 長度不能互推|同起點，長度 0，明示交給 bootloader|
|NSS|0x40000000，32 MiB，disabled|同左|未新增|
|TZAPP|0x49b00000，6 MiB，no-map|同左|基底沒有，P6 第 15–21 行補入這一份共同定義|
|uboot、sbl、tz、smem|0x4a100000、0x4a500000、0x4a600000、0x4aa00000，各 4、1、4、1 MiB|同左|同範圍，首項名為 bootloader，保留四段|
|Q6|0x4ab00000，43 MiB|相同起點，29 MiB|43 MiB，disabled|

K 632–672 開啟整合無線及多個 QCN9224、MHI 專用區域，兩個 profile 的後續位置不同。P6 沒照搬，這不證明這些範圍在出貨 boot chain 中可分配。也不能用產品規格覆蓋零長度或由 profile 名推測 RAM。

## GPL 附 ELF 可對上的 fixup

1. U/arch/arm/cpu/armv7/qca/common/smem.c 995–1037 的 `smem_ram_ptable_init`、`smem_ram_ptable_init_v2` 讀 SMEM_USABLE_RAM_PARTITION_TABLE 並檢查 magic。U/board/qca/arm/common/board_init.c 461–508 的 `dram_init` 走一般分支時累加符合 SDRAM 及 SYS_MEMORY 的項目。版本 2 的 `ram_ptable_init_v2` 在第一筆符合後立即返回。讀表失敗時讀 U-Boot 自身 DT 的 ddr_size，缺省為 256 MiB。E 4a40414c、4a40415a、4a4040e4。這些是選擇規則，沒有提供實機 SMEM 內容。
2. U/common/image-fdt.c 482–490 的 `image_setup_libfdt` 先調 `arch_fixup_fdt`，再依 IMAGE_OF_BOARD_SETUP 調 `ft_board_setup`。E 4a4198bc、4a4198ce 兩個呼叫皆存在。前者見 U/arch/arm/lib/bootm-fdt.c 27–52，使用 bi_dram 各 bank，E 4a40228e。
3. U/board/qca/arm/common/fdt_fixup.c 1052–1055、1086 的板級步驟再以 CONFIG_SYS_SDRAM_BASE 和 gd->ram_size 傳入一個 bank，E 4a404bf4。起點來源 U/include/configs/ipq9574.h 86。U/common/fdt_support.c 431–475 的 `fdt_fixup_memory_banks` 查找或建立 memory，寫入 device_type 與打包後的 reg。第二次成功時可能蓋過第一次資料，未取得實際傳給核心的 FDT，尚不能確認結果。
4. 同一 fdt_fixup.c 357–397、1088–1090、1177–1179 的 `ipq_fdt_mem_rsvd_fixup` 有編譯條件與環境條件。E 的 ft_board_setup 可見 4a404d38–4a404d40 先判斷再呼叫，不能宣稱每次執行。U/board/qca/arm/ipq9574/ipq9574.c 1247–1251 的 del_node 只列 uboot、sbl，新增清單空白。M 的 bootloader@4a100000 與 uboot 基名不同，不能假定會被刪除。fdt_fixup.c 836–850、1166–1168 的 low-memory、CPR、CPU hooks 在 E 仍為弱符號，未證明另有板級修正。
5. P6 的離線 DTB 實測儲存 `<0 0x40000000 0 0>`。靜態檢查不會執行以上任一 fixup。實機能否取得正確 RAM 和保留範圍仍為阻斷項。

## 供電和參考時鐘

- L/D/ipq9574.dtsi 3624–3651 定義 MP5496 S1、S2、S4。L/D/ipq9574-cpu.dtsi 39–58 透過 apc_vreg，L/D/ipq9574-cpr-regulator.dtsi 55–67 再引用 S1。M/D/ipq9574.dtsi 61、74、87、100 直接引用 S1，並在 124–180 使用 OPP。新 [s1-study.dtsi](s1-study.dtsi) 只為解析 phandle 而採用 QSDK 的 S1 範圍和 always-on，未證明 CPR 可省略。M/D/ipq9574-rdp-common.dtsi 91–106 對註冊時最低電壓有特別說明，使用 725000 µV。不能把本草稿的 587500 µV 當作安全操作值。
- L/D/ipq9574.dtsi 26–36 定義 sleep 32 kHz 和 XO 24 MHz。U/board/qca/arm/ipq9574/ipq9574.c 1079–1086 的 cmnblk_init 選內部 48 MHz。M/D/ipq9574.dtsi 24–46 拆為 xo_clk → ref_48mhz_clk → xo_board_clk。M/D/ipq9574-rdp-common.dtsi 219–240、R/be800-common.dtsi 227–249 指出 48 或 96 MHz 原始輸入均可產生 48 MHz 參考，再除二。P6 只補 32 kHz 與後段 1/2，前段保持未決。這是根據參考設計的模型，無法據此證明 GE550 晶振頻率。
