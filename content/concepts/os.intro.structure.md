---
topic: os.intro.structure
---

## 核心觀念

- 現代作業系統透過硬體提供的**雙模式運作（dual-mode operation）**與**模式位元（mode bit）**區分**使用者模式（user mode）**與**核心模式（kernel mode / supervisor mode）**。以下採教材的二元模式表示，以 `1` 代表使用者模式、`0` 代表核心模式，實際編碼及特權層級由指令集定義。這項機制用來防止使用者程式破壞核心或其他行程。管理系統特權狀態的指令（如管理受保護的輸入輸出（Input/Output，I/O）、切換模式位元、修改分頁表基底暫存器、開關中斷、設定計時器、停機 `halt`）皆設為**特權指令（privileged instruction）**，僅能在核心模式執行，在使用者模式嘗試執行將觸發硬體陷阱（trap）交由作業系統攔截。
- 保護作業系統核心與硬體資源必須依賴三項核心硬體機制：**雙模式＋特權指令**（保護控制權與 I/O）、**計時器中斷（timer interrupt）**（防止使用者程式陷入無窮迴圈獨佔中央處理器（Central Processing Unit，CPU），確保作業系統定時奪回控制權）、以及**記憶體保護（base/limit 暫存器或分頁表保護位元）**（防止行程越界讀寫核心或他行程記憶體）。若硬體缺乏特權模式，作業系統僅能仰賴合作式多工、型別安全受管語言執行環境（如沙盒／直譯器）或軟體故障隔離來維持控制權。
- **系統呼叫（system call）**是使用者空間向作業系統核心請求特權服務（如讀寫檔案、建立行程、配置底層記憶體、網路通訊）的程式化入口；應用程式通常透過高階**應用程式介面（Application Programming Interface，API），例如可攜式作業系統介面（Portable Operating System Interface，POSIX）**間接呼叫，API 函式庫再封裝並以受控指令進入核心，提升跨平台可攜性並簡化使用（並非所有 API 呼叫都對應系統呼叫，例如純計算函式 `abs()` 或命中使用者空間緩衝的讀寫就不涉及系統呼叫）。
- **中斷（interrupt）**採事件驅動機制，讓 CPU 不必浪費時間輪詢（polling）慢速 I/O 裝置，大幅提升系統效率與回應性；硬體裝置完成任務後發出中斷訊號，CPU 暫停現行工作並以中斷編號索引**中斷向量表（interrupt vector table）**跳至對應的**中斷服務常式（Interrupt Service Routine，ISR）**，由 ISR 處理事件，之後可以恢復原行程或重新排程。
- 作業系統架構主要分為：**單體核心（monolithic kernel，如傳統 UNIX、Linux）**將所有核心服務置於單一核心空間，效能在內部函式呼叫極高但模組間緊耦合（Linux 進一步支援可載入核心模組（Loadable Kernel Module，LKM））；**微核心（microkernel，如 Mach）**將檔案系統、驅動程式等移至使用者空間，元件間改以**訊息傳遞（message passing）**通訊，具備高安全性、易擴充與錯誤隔離優點，但跨空間通訊開銷較大；**混合核心（hybrid kernel，如 Windows、macOS／Darwin 結合 Mach 微核心與 柏克萊軟體套件（Berkeley Software Distribution，BSD）系統服務）**則折衷效能與模組化。

## 必背公式與結論

- **中斷（Hardware Interrupt）vs. 陷阱／例外（Trap / Exception）**對照表：

| 比較項目 | 硬體中斷（Interrupt） | 陷阱／例外（Trap / Exception） |
| :--- | :--- | :--- |
| 觸發來源 | 外部硬體裝置（I/O 完成、計時器到期） | CPU 內部正在執行的指令 |
| 同步性 | **非同步（asynchronous）**，與當前指令無關 | **同步（synchronous）**，固定發生於特定指令 |
| 常見例子 | 鍵盤輸入、磁碟讀取完成、時脈計時器中斷 | 系統呼叫（軟體中斷 `syscall`/`int`）、除零、非法記憶體位址、缺頁 |

- **機制與政策分離（separation of mechanism and policy）**　**機制（mechanism）**決定「如何做（how）」（例如計時器硬體與上下文切換流程），**政策（policy）**決定「做什麼（what）」（例如時間片要設幾毫秒、哪個行程優先權高）；將兩者分離可讓系統在更改排程或管理策略時不需重寫底層核心實作，大幅提升彈性與可維護性。
- 常見作業系統結構與名詞速查：
  - **POSIX 與 Windows 功能對照**：`fork()` 建立呼叫行程的副本，`CreateProcess()` 建立執行指定程式的新行程。檔案操作可比較`open()` $\leftrightarrow$ `CreateFile()`、`read()`/`write()` $\leftrightarrow$ `ReadFile()`/`WriteFile()`、`close()` $\leftrightarrow$ `CloseHandle()`、`exit()` $\leftrightarrow$ `ExitProcess()`。
  - **核心傾印（core dump）**：行程發生致命錯誤失敗時，作業系統將其當下記憶體映像依設定寫入核心傾印檔案供除錯。
  - **CPU 如何取得儲存資料**。在一般教材模型中，載入與儲存指令使用記憶體位址。磁碟、固態硬碟（Solid-State Drive，SSD）與磁帶的檔案內容，要透過 I/O 傳輸到主記憶體後再由一般程式讀取。記憶體映射 I/O 可用載入與儲存指令存取控制器的暫存器，裝置內的資料區塊仍依控制器介面傳輸。

## 易混淆

- 系統呼叫（system call）和應用程式介面（API）的差別在：API 是使用者空間函式庫提供的程式介面，可能完全不觸發系統呼叫（如字串長度 `strlen`）、可能觸發一次系統呼叫，也可能把多次呼叫合併或拆分；系統呼叫則是真正切換至核心模式的底層介面。
- 單體核心（monolithic kernel）和微核心（microkernel）通訊方式與效能的差別在：單體核心各子系統在同一核心位址空間以直接函式呼叫溝通，速度快但單一驅動程式崩潰可能導致整個核心當機；微核心將多數服務放使用者空間並透過**訊息傳遞**溝通，隔離性與擴充性佳但頻繁跨越模式邊界使效能開銷較高。
- 中斷向量（interrupt vector）以編號索引和逐一輪詢裝置的差別在：中斷向量表是一個存放中斷處理入口資訊的表，硬體可用中斷控制器或架構提供的向量編號 在 $O(1)$ 時間定位對應的 ISR，避免核心逐一查詢所有周邊裝置是誰發出的中斷。
- 非法記憶體存取的「立即結果」和「最終結果」的差別在：當使用者行程存取非法位址時，硬體的**立即反應**是觸發一個**硬體陷阱（trap / exception）**切換至核心模式交由作業系統接管；接著作業系統才在陷阱處理常式中決定**最終處置**（例如送出區段違例訊號 `SIGSEGV`（segmentation violation），是否中止與傾印依處理方式和設定）。

## 考前速查

- **判斷是否需要特權**　先看操作是否改變受保護的硬體狀態，例如改頁表基底或設定計時器。若使用者程式需請核心開檔或配置新的記憶體映射，追蹤其呼叫到系統呼叫介面。若函式只在使用者空間計算或存取自己的緩衝區，追蹤到函式回傳即可。
- **區分 UNIX／Linux、Windows、macOS（Darwin）架構**　Linux 是具可載入核心模組（LKM）的**單體核心**；Windows 與 macOS（Darwin）皆為**混合核心**（Darwin 結合 Mach 微核心負責行程排程、行程間通訊與虛擬記憶體，加上 BSD 子系統負責 POSIX API／檔案系統／網路，並以核心擴充模組支援驅動）。
- **辨認核心保護機制與中斷元件**　核心保護靠雙模式限制特權指令、靠計時器中斷取回控制權，並靠基底與界限暫存器或記憶體管理單元限制存取。
  - 中斷向量表存放各類中斷對應的入口資訊。中斷服務常式（Interrupt Service Routine，ISR）執行裝置所需的處理並清除中斷來源。
- **核對系統呼叫與核心概念名詞填空**　使用者程式主動請求核心服務＝系統呼叫（system call）；UNIX `close()` 在 Windows 對應＝`CloseHandle()`；行程當機留下的記憶體檔案＝核心傾印（core dump）；微核心通訊方式＝訊息傳遞（message passing）。
