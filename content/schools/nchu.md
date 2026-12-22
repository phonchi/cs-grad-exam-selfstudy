## 認識學校
個性：中興的計組作業系統卷以選擇題為主，碰到要挑錯誤敘述的題目，先圈出問法。平常練習時，每個選項旁邊都寫上對或錯和一句理由，再回頭核對答案。{{claim:nchu-style-2}}{{claim:nchu-style-3}}
標籤：英文題幹, 愛問哪句是錯的, 倒扣逐段看
Boss：挑錯倒扣判官｜我要你挑錯的那一句，你可別選了對的。計組作業系統卷的單選題，動筆前先看清楚倒扣規定！
- 卷：計算機組織與作業系統 | 以選擇題為主，113 到 115 的卷末還有一段問答或計算題。{{claim:nchu-style-2}}
- 卷：離散數學與線性代數 | 除了離散和線代，也碰得到條件機率和分類器指標，有的題要把人數整理成表才能判斷選項。{{claim:nchu-style-5}}{{claim:nchu-template-1}}

## 風格分析
- 題目用英文出｜只有 112 計組作業系統卷有一題用中文提問、英文列選項。名詞直接記英文。{{claim:nchu-style-1}}
- 選擇題也要動手算｜108、110、111 的資訊概論卷和拆卷後的計組作業系統卷都以選擇題為主。算缺頁次數這類題，先自己追完再對選項。{{claim:nchu-style-2}}{{claim:nchu-template-3}}
- 愛問「哪一句是錯的」｜計組、作業系統和線代都有這種問法。先圈出要選對還是選錯，再逐句判斷，最後核對編號組合。{{claim:nchu-style-3}}
- 數學卷的題材很多｜漸近成長、最佳二元前綴碼、凱撒密碼都出現過。讀完先寫下題目要你算的量。{{claim:nchu-style-5}}
- 舊題有時連數據都相同｜二維陣列位址、由向量的像求標準矩陣都有過。隔一陣子遮住答案再算一次。{{claim:nchu-style-4}}
近年：112 起，資訊概論拆成資料結構與演算法、計算機組織與作業系統兩卷。收錄卷裡，二元搜尋樹在後期學年更常露面。

## 攻略卡
- 第一關：dm.count.basic | 先寫下「每個位置有幾種選法」，再決定用乘的還是用扣的
- 第二關：co.memory.cache | 指令快取、資料快取各列一行，分開算停頓再相加 {{claim:nchu-template-6}}
- 第三關：dm.logic.prop | 把每句敘述改寫成量詞和符號，否定符號放在哪裡看清楚
考場：先讀每一大題前面的計分規定：答錯扣不扣分、扣多少、複選是不是要全對。{{claim:nchu-strategy-1}}{{claim:nchu-strategy-2}}

## 捷運圖
### 計數與數論
站名：計數數論
考點：dm.count.basic, dm.number.number
說明：出發！計數練排列組合和鴿籠，數論練整除、同餘和整數方程。
過關：算一題著色方法數和一題整數方程，各換一種算法驗算。
練習：q:dm.count.basic-1 | q:dm.number.number-1 | concept:dm.number.number

### 快取停頓與 CPI
站名：快取停頓
考點：co.memory.cache, co.perf.metrics
說明：從失誤率和失誤代價算停頓，再接到實際 CPI。{{claim:nchu-template-6}}
過關：分開算出指令快取和資料快取的停頓，加起來得到總停頓週期。
練習：q:co.memory.cache-2 | q:co.perf.metrics-1

### 邏輯與集合
站名：邏輯集合
考點：dm.logic.prop, dm.set.set
說明：邏輯練量詞翻譯和否定，集合練函數的單射、滿射和遞迴定義的集合。
過關：把「恰有兩人符合條件」寫成量詞式：兩人相異，且沒有其他人符合。
練習：q:dm.set.set-2 | topic:dm.logic.prop | concept:dm.logic.prop | concept:dm.set.set

### 矩陣運算與對角化
站名：矩陣對角化
考點：la.system.matrix, la.eigen.diag
說明：練反矩陣和對角化的手算，再練判斷一整句敘述的真偽。{{claim:nchu-style-3}}
過關：手算一個矩陣的對角化，乘回去對得上原矩陣。
練習：q:la.system.matrix-1 | concept:la.system.matrix | concept:la.eigen.diag

### 投影與最小平方
站名：投影最小平方
考點：la.ortho.ls, la.ortho.inner
說明：先練把向量投影到子空間，再練用資料點求最佳擬合。{{claim:nchu-template-7}}{{claim:nchu-template-8}}
過關：求出投影向量後，檢查剩下的那段和子空間垂直。
練習：concept:la.ortho.ls | topic:la.ortho.ls | concept:la.ortho.inner

### 缺頁、死結與 fork
站名：缺頁死結
考點：os.memory.replacement, os.deadlock.deadlock, os.process.process
說明：缺頁題追頁框內容，銀行家題追可用資源，fork 題追每個行程跑到哪一行。{{claim:nchu-template-3}}{{claim:nchu-template-5}}{{claim:nchu-template-4}}
過關：同一條參考串換三種政策各數一次缺頁；銀行家題寫得出 Need 矩陣。
練習：q:os.memory.replacement-1 | sim:os#replacement | q:os.deadlock.deadlock-1 | q:os.process.process-2

### 管線與排程
站名：管線排程
考點：co.datapath.pipeline, os.sched.sched
說明：管線練畫時序表，排程練畫甘特圖、算等待時間。
過關：自己畫出一段指令的時序表，再畫一題排程的甘特圖。
練習：sim:co#pipeline | sim:os#scheduler | concept:co.datapath.pipeline

### 排序追蹤
站名：排序追蹤
考點：ds.sort.compare
說明：最後一站！先練泡沫排序，每做完一回合就抄一次陣列。
過關：寫得出泡沫排序做完指定回合後的陣列。
練習：q:ds.sort.compare-1 | concept:ds.sort.compare

## 招式
### 快取停頓與 CPI {{claim:nchu-template-6}}
看到：快取失誤率和失誤代價，有的還給基礎 CPI、存取比例或指令數。
出手：先寫「總停頓週期＝存取次數×失誤率×失誤代價」。指令和資料分開算再相加。求實際 CPI 時，總停頓週期除以指令數，再加基礎 CPI。
交卷：實際 CPI，或整個程式的總停頓週期。
小心：直接給每道指令的失誤率時，乘上失誤代價就是平均停頓週期。時間單位先換成週期。
練習：q:co.memory.cache-2 | q:co.perf.metrics-1

### 頁面置換數缺頁 {{claim:nchu-template-3}}
看到：一條參考串或能推出存取順序的規則，加上頁框數和置換政策。
出手：先畫表，一欄一次存取，一列一個頁框。缺頁時打記號，頁框滿了就依指定政策換頁。
交卷：缺頁次數，或選出相符的選項。
小心：先看哪些頁已經載入。題目沒交代初始狀態時，寫明你假設頁框起初全空。
練習：q:os.memory.replacement-1 | sim:os#replacement | concept:os.memory.replacement

### fork 追蹤 {{claim:nchu-template-4}}
看到：一段含 fork 的程式，問行程數、輸出內容或次數、變數的值。
出手：第一筆畫行程樹。每個行程成功執行一次 fork 就多一個子行程。父行程拿到子行程編號，子行程拿到零，再照分支往下追。
交卷：新增的行程數或含原行程的總數、輸出、變數值。
小心：父子行程各改自己的私有變數。exec 成功就停追原程式，失敗才往下看。{{claim:nchu-trap-4}}
練習：q:os.process.process-2 | concept:os.process.process

### 銀行家演算法 {{claim:nchu-template-5}}
看到：各行程的配置量、最大需求，加上可用量或資源總量。
出手：算 Need＝最大需求減配置量。找各項 Need 都不超過可用量的行程，完成後收回配置量，反覆做到全部完成或找不到下一個。
交卷：依題意交 Need、安全序列或判斷理由。
小心：總量先扣掉已配置量。新請求須符合剩餘需求與可用量，再試配並重查安全性。不安全不等於已經死結。
練習：q:os.deadlock.deadlock-1 | concept:os.deadlock.deadlock

### 子空間投影 {{claim:nchu-template-7}}
看到：三維空間中通過原點的平面和一個向量，要投影或最近點。
出手：先找平面的法向量 n。把原向量減掉它在 n 上的投影。要投影矩陣時，寫 P＝I－nnᵀ／(nᵀn)。
交卷：投影向量、投影矩陣或正交分解，照題目要的交。
小心：投影向量要在平面上，原向量減投影的結果要和平面垂直。
練習：concept:la.ortho.ls

### 最小平方 {{claim:nchu-template-8}}
看到：幾個資料點配一個指定模型，或一組解不出來的超定方程。
出手：資料點照模型逐列寫成 Ax≈b。題目已給方程組就直接取出 A 和 b。接著解 AᵀAx＝Aᵀb。
交卷：最佳擬合方程式或參數向量。
小心：只有二次項和常數項時，每列填 x² 和 1。111 基礎數學另問誤差。
練習：topic:la.ortho.ls | concept:la.ortho.ls

### 分類器評估指標 {{claim:nchu-template-1}}
看到：男女各有幾人、被判成男生的有幾人、其中判對的有幾人。
出手：第一筆畫二乘二的表，把題目給的數字填進去，空格用總數減出來。
交卷：填空題填 precision 或 accuracy；選擇題選出正確的敘述。
小心：recall、偽陰性率、特異度和 F1 也會出現在選項裡，每個指標的分母各寫一次再比。

## Boss
### 快取失誤造成的停頓 {{claim:nchu-template-6}}{{claim:nchu-style-4}}
外觀：這題給指令數和載入、儲存指令的比例，還把指令快取與資料快取的失誤率和代價分開列。
拆法：
1. 第一筆畫兩行：指令快取一行、資料快取一行。
2. 每行寫「存取次數×失誤率×失誤代價」，想清楚哪一行的存取次數是全部指令。
3. 兩行相加，答案記得帶著指令數。
提示：這題每道指令都讀一次指令快取，載入和儲存指令各再讀寫一次資料快取。
挑戰：q:co.memory.cache-2

## 地雷
- 是非題把定理的條件換掉｜數學卷的是非題會這樣出：把歐拉迴路的度數條件套到漢米爾頓迴路、歐拉迴路漏掉連通、「至少」寫成「恰好」。看到定理名稱，先默寫它的完整條件再比。{{claim:nchu-trap-2}}
- 頁框變多，缺頁反而變多｜題目並列的幾種政策裡，這件事可能發生在 FIFO。選項把它套到 LRU，或拿區域性當原因時，分開判斷。{{claim:nchu-trap-3}}
- 線代選項偷改公式｜114 數學卷要注意行列式的純量次方、範數的絕對值、欄空間正交補的轉置和柯西不等式的等號條件。115 還改動了夾角公式的分子。先重寫公式再比。{{claim:nchu-trap-7}}
- 二維陣列只給中間某一格的位址｜108、112 出現過。照列優先算兩格之間差幾個元素，乘上元素大小，再加回已知位址。{{claim:nchu-trap-1}}
- 指標、參考和值傳遞混在一起｜107 資訊概論先畫出指標指向哪個變數，111 則標出參考共用的變數。111 原卷還有筆誤，遞迴和讀取 x 的先後也沒指定，先看詳解採用的假設再追。{{claim:nchu-trap-6}}

## 考場流程
1. 讀倒扣｜一段一段找：哪些題號答錯會扣、扣多少、有沒有下限。寫明倒扣、寫明不倒扣、沒寫的，三種分開看。{{claim:nchu-strategy-1}}
2. 圈複選｜113、115 計組作業系統卷的複選段要全對才給分；115 離散線代卷按錯誤選項數給分，未作答得零分。{{claim:nchu-strategy-2}}
3. 看問法｜先圈出要找正確、錯誤還是不符合條件的敘述，再逐句判斷。本站收錄的中興試卷都明訂不可使用計算機，平常就練手算。{{claim:nchu-style-3}}
4. 對舊題｜遇到眼熟的題目，數據和要交的量照樣重新對一次再下筆。{{claim:nchu-style-4}}

## 一起練
依本站收錄卷比較，中央和臺師大的考點分布最接近中興。計數、數論、快取、管線與投影都能互練，計分規定記得回到當年卷面核對。
