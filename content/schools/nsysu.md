## 考科異動
**116 學年起，甲組改考兩科：**「作業系統與資料結構」和「離散數學與線性代數」（[官方簡章第 37 頁](https://exam-acad.nsysu.edu.tw/exam_netlist/pdf_file/aca_master/TXpNME1URXhObVZzWlY5aWNtbGxabDloWTJGZmJXRnpkR1Z5TWpBeU5qRXhNakE9.pdf#page=37)）。兩科都不可使用計算機。

- 要加讀[線性代數](la.html#guide)。中山過去沒有線代題可以參考，先照線代頁的必考考點準備。
- 甲組考科沒有計算機結構了。下面的統計、第 4 到第 6 步和計算機結構的技能來自 106 到 115 學年的舊制卷，甲組可以跳過。
- 乙組考的是「計算機組織」和「工程數學」。

## 認識學校
個性：中山的卷子以手寫計算和推導為主，116 甲組兩科也都不可使用計算機。平常練習就把式子一行一行列出來，自己算到底。{{claim:nsysu-strategy-1}}
標籤：手寫計算為主, 不可用計算機, 英文題幹
Boss：手算試煉巨像｜計算機收起來，我要看你一筆一筆算。題幹裡的數字還不見得每個都用得上，你挑得出來嗎？
- 卷：計算機結構 | 管線、快取之外，還出過 Tomasulo、多重發射、SIMD、快取一致性這類進階主題。{{claim:nsysu-style-4}}
- 卷：離散數學 | 委員會、球與容器拿來考計數，停車問題考遞迴，賭局則考期望時間。{{claim:nsysu-style-5}}
- 卷：作業系統與資料結構 | i-node、TLB 命中率的計算和遞迴程式追蹤都在這張卷。{{claim:nsysu-template-5}}{{claim:nsysu-template-6}}{{claim:nsysu-template-7}}

## 風格分析
- 題目用英文出｜三張卷的題幹採英文，封面注意事項和頁首頁尾的試務提示可見中文。名詞直接記英文。{{claim:nsysu-style-1}}
- 計算機結構卷也考記憶體管理｜這張卷出過虛擬記憶體、分頁表和 TLB。106 計算機結構卷與作業系統與資料結構卷都要從平均轉譯時間回推 TLB 命中率。兩張卷的舊題放在一起做。{{claim:nsysu-style-3}}
- 演算法題放在作業系統與資料結構卷｜收錄卷未見獨立的演算法考科，最小生成樹、霍夫曼樹這類題出在這張卷。{{claim:nsysu-style-2}}
- 同一種問法會跨年再問｜例如分辨死結預防與避免、證明同餘兩數與模數的最大公因數相同。舊題隔一陣子再寫一次。{{claim:nsysu-style-6}}
近年：三張卷的名稱和科目在收錄學年裡沒有變。離散數學卷 106 到 114 要求每題寫詳細步驟，115 改為 A1～A10 每題一行答案，B1～B3 寫答案與推導，其中 B2 不必說明。頁面置換在後期學年比前期少露面。{{claim:nsysu-strategy-1}}

## 攻略卡
- 第一關：dm.count.basic | 鴿籠題先寫兩行「鴿子是什麼、籠子是什麼」，再比數量 {{claim:nsysu-template-1}}
- 第二關：dm.count.genfunc | 第一筆抄下遞迴式和初值，再寫生成函數或通式 {{claim:nsysu-template-2}}
- 第三關：os.memory.alloc | 先寫下虛擬位址空間和每頁大小，相除求出單層分頁表的項數 {{claim:nsysu-trap-3}}
考場：先確認頁首的計算機規定，再讀離散數學卷卷首對步驟的要求。{{claim:nsysu-strategy-1}}

## 捷運圖
### 計數與鴿籠
站名：計數鴿籠
考點：dm.count.basic, dm.count.ie
說明：出發！計數題先把每小題的限制並排列出來。限制有重疊時練排容，鴿籠題先寫清楚怎麼分組。{{claim:nsysu-template-1}}{{claim:nsysu-trap-6}}
過關：能用排容算一題有限制的計數，也能寫出一題鴿籠證明。
練習：concept:dm.count.basic | topic:dm.count.ie

### 生成函數與遞迴
站名：生成函數
考點：dm.count.genfunc, dm.count.recurrence
說明：有的直接給遞迴式和初值，有的要你從字串或程式執行時間自己建式。{{claim:nsysu-template-2}}
過關：從一條遞迴寫出生成函數和通式，代回初值對得上。
練習：concept:dm.count.genfunc | q:dm.count.genfunc-1

### 分頁與 TLB
站名：分頁 TLB
考點：os.memory.alloc, co.memory.translation, os.memory.demand_paging
說明：先切出頁號與頁內位移，再算分頁表項數。接著從平均時間上限反推 TLB 命中率或缺頁率。{{claim:nsysu-template-6}}{{claim:nsysu-style-3}}{{claim:nsysu-trap-3}}
過關：能算分頁表項數，也能解出命中率或缺頁率的範圍。
練習：q:os.memory.alloc-2 | concept:co.memory.translation | q:os.memory.demand_paging-2

### Amdahl 與平行效能
站名：Amdahl
考點：co.perf.metrics, co.io.multicore
說明：先分開列出各段原本花的時間，再看每段由哪些核心執行、能快多少。{{claim:nsysu-template-3}}
過關：算得出整體加速比；目標達不到時寫得出原因。
練習：q:co.perf.metrics-2

### 快取位元數
站名：快取位元
考點：co.memory.cache
說明：依組數和區塊大小切出位址欄位，再看題目問每塊標籤、整個標籤陣列，還是整個快取。{{claim:nsysu-template-4}}
過關：算得出每塊標籤寬度、標籤陣列大小和快取總位元數。
練習：q:co.memory.cache-1 | sim:co#cache

### 管線與分支誤判
站名：管線分支
考點：co.datapath.pipeline, co.datapath.branch
說明：先標出分支在哪一級判定，數出誤判時要丟掉的指令。再分開算高信心的單路徑取指和低信心的雙路徑取指。{{claim:nsysu-style-6}}
過關：能算一次誤判浪費幾道指令，也能列出各種取指方式的總擷取指令數。
練習：concept:co.datapath.branch | q:co.datapath.branch-1

### i-node 與磁碟
站名：檔案系統
考點：os.storage.fs, os.storage.disk
說明：i-node 題練最大和最小檔案。磁碟題把尋軌、旋轉等待和傳輸時間分開列，比較兩種配置的讀檔時間；條件對不上就寫明採用哪一個。{{claim:nsysu-template-7}}{{claim:nsysu-trap-3}}{{claim:nsysu-trap-1}}
過關：能算最大檔案，也能算不同配置的讀檔時間。
練習：concept:os.storage.fs | q:os.storage.disk-2

### fork 與程式追蹤
站名：程式追蹤
考點：os.process.process, ds.basic.recursion, prog.basic.expression
說明：最後一站！遞迴題照呼叫順序展開，記下每次回傳的值。遇到 fork，分開追父子行程，再核對初值和前後置運算。{{claim:nsysu-template-5}}{{claim:nsysu-trap-2}}
過關：能算出巢狀遞迴的函數值，也能畫出 fork 後的父子行程。
練習：q:ds.basic.recursion-2 | q:os.process.process-2

## 招式
### 鴿籠論證 {{claim:nsysu-template-1}}
看到：一串數、一群點、一個集合或一群人，要你證明某個現象躲不掉，或問最少要幾個才會發生。
出手：第一筆寫出鴿子和籠子各是什麼，再列出兩者的數量。分組可以用餘數、區域、子集和或奇數部分。
交卷：寫出分組與比較的理由。問最少數量時，再舉一個少一個仍能避開的例子。
小心：檢查你的例子有沒有違反題目的其他限制。
練習：concept:dm.count.basic

### 線性遞迴求公式 {{claim:nsysu-template-2}}
看到：一條線性遞迴加初值；或一段情境，要你自己建遞迴。
出手：先列遞迴式和初值。情境題從最小情形找初值。常係數遞迴先解齊次式，有外加項再找特解，最後代初值定係數。
交卷：依題意寫出通式，或生成函數與通式。
小心：指定用生成函數時，把遞迴兩邊乘上 xⁿ 再加總，補回缺少的初始項。
練習：q:dm.count.recurrence-2 | concept:dm.count.genfunc

### Amdahl 定律 {{claim:nsysu-template-3}}
看到：執行時間怎麼分配、哪一段能加速多少；或給目標加速比，反問核心數或循序比例。
出手：把原執行時間分段，各段除以自己的加速倍數，沒改變的照抄。加總後再加題目指定的通訊時間，用原總時間除以新總時間。
交卷：整體加速比、最大值、所需核心數或循序比例。
小心：算出來達不到目標時，要寫出原因。
練習：q:co.perf.metrics-2

### 快取位元數 {{claim:nsysu-template-4}}{{claim:nsysu-trap-4}}
看到：位址寬度、容量或項數、區塊大小、映射方式。
出手：第一筆畫一條位址，切成標籤、索引、位移三段，各寫幾個位元。
交卷：問標籤陣列大小，就用每塊標籤寬度乘區塊數。問整個快取，才加上資料和必要的狀態資訊。
小心：核對有效位元和寫回規定。替換資訊要看映射方式，直接映射不必另存替換順序。
練習：q:co.memory.cache-1 | sim:co#cache

### 遞迴追蹤 {{claim:nsysu-template-5}}{{claim:nsysu-trap-8}}
看到：一個遞迴定義或一段程式，加上指定的引數。
出手：第一筆寫最外層的呼叫，往下縮排展開。旁邊開三欄：印出什麼、回傳什麼、哪個變數被改。
交卷：函數值或輸出。
小心：留意全域陣列被改、static 計數器跨呼叫累加。比較和指定若各呼叫一次，同一段輸出也會印兩次。
練習：q:ds.basic.recursion-2

### 由平均時間回推比率 {{claim:nsysu-template-6}}{{claim:nsysu-trap-3}}
看到：題目給平均時間上限，要你反推 TLB 命中率或缺頁率。
出手：先列兩種結果各自的完整耗時。設第一種的機率為 p，寫 p×第一種耗時＋(1−p)×第二種耗時 ≤ 上限，再解 p。
交卷：所需的 TLB 命中率，或可容許的缺頁率。
小心：若先查 TLB，失誤時也要算查 TLB 的時間。缺頁成本先確認有沒有包含重新存取。
練習：q:os.memory.demand_paging-2 | concept:co.memory.translation

### i-node 檔案大小 {{claim:nsysu-template-7}}
看到：i-node 的直接與間接指標配置、區塊大小、指標大小。
出手：第一筆算一個區塊放得下幾個指標。最大檔案就一層一層累加指得到的資料區塊。
交卷：依小題交位元組數或區塊數。
小心：問最小檔案時，先寫明你對空檔和占用空間的假設。
練習：concept:os.storage.fs

## Boss
### 一行位元運算式 {{claim:nsysu-template-8}}
外觀：給幾個整數初值，printf 裡放一條位元運算式，要你寫出印出的整數。
拆法：
1. 照優先序和原有的括號，在式子上補齊括號。
2. 初值寫成二進位，一組一組算，中間值留在紙上。
3. 照格式字串的順序寫出整數；有負數先寫明整數表示法。
提示：這題補括號時，優先序由高到低是位元取反、移位、AND、XOR、OR。先把 AND 那一段圈起來，看看 XOR 的右邊包含哪些項。
挑戰：q:prog.basic.expression-2

## 地雷
- 題幹的條件互相對不上｜收錄卷裡有題幹、示例、表格或初值彼此衝突的題，也有照所列條件無解的要求。寫出衝突在哪、你採用哪一種解讀，再往下算。{{claim:nsysu-trap-1}}
- 舊題回來，條件改了｜陣列缺頁先對儲存與走訪順序，i-node 對配置和答案單位，快取對起始狀態，位元題把整條式子並排比。條件改了，答案未必跟著變，每小題分開驗。{{claim:nsysu-trap-2}}
- 題幹多給的數字｜求 TLB 命中率時的總頁數、按虛擬頁數求表項數時的實體位址寬度，都可以不進主算式。先列式，再回頭挑數字。{{claim:nsysu-trap-3}}
- 「真」前綴和整包分配｜離散數學卷的計數題：「真」前綴要排除恰好等於那個前綴的字串；以整包為單位分配時，先把數量換成包數再套上下界。{{claim:nsysu-trap-7}}
- 計算機結構卷的是非、選擇要寫理由｜106 第 1 題的是非，判錯要簡短說明；110 第 1 題的選擇，沒選的選項也要交代理由。這兩條只管這兩題，其他題照各自的說明作答。{{claim:nsysu-trap-5}}

## 考場流程
1. 讀規定｜看頁首的計算機規定和離散數學卷卷首的步驟要求。{{claim:nsysu-strategy-1}}
2. 圈題號｜圈出寫明要列算或說明才給分的題，例如 112 計算機結構卷第 6 題。{{claim:nsysu-strategy-4}}
3. 寫假設｜106、109～114 作業系統與資料結構卷要求把必要假設寫在答案開頭。106、113、115 計算機結構卷允許題意不清時自行假設並寫明，115 還要交代理由。{{claim:nsysu-strategy-2}}
4. 對格式｜計算機結構卷 107 第 8 題、112 第 2 題可以保留 2 和 10 的冪次；109 第 1 題要求用 2 的冪的倍數或容量單位。{{claim:nsysu-strategy-3}}

## 作答節奏
- 每張卷都要手算｜116 簡章寫明甲組兩科都不可使用計算機。先列式、代數字，最後才乘開，別在中途反覆化簡。{{claim:nsysu-strategy-1}}
- 作業系統與資料結構小題多｜這張卷名詞解釋、計算和程式追蹤混著出。先寫名詞和短答，把整段時間留給計算與追蹤。
- 會寫的步驟先留在卷上｜離散數學卷有好幾年要求寫詳細步驟。卡住時，把設定、遞迴式和初值寫清楚再跳題。{{claim:nsysu-strategy-1}}
練法：拿 114 作業系統與資料結構卷，限時 100 分鐘，中途不查資料。寫完檢查兩件事：名詞題有沒有寫太長，追蹤題有沒有留下每一步的變數值。

## 一起練
中山沒有整體相近的學校。同一考點的別種出法：生成函數找中興或臺師大，快取位元數找臺大，回推缺頁率找中正。
