## 認識學校
個性：政大的作業系統後期卷整張單選，計算機數學有共用題幹的題組，資料結構及演算法有些設計題會給時間界。讀完題目，先圈出要交的答案和限制。{{claim:nccu-style-2}}{{claim:nccu-style-3}}{{claim:nccu-style-4}}
標籤：英文題幹, 數學題組分開問, 有限時間界的設計題
Boss：時間界守門人｜時間界我先寫在題目上了，你的演算法得跑得進來才算數。每個操作花多少，你說得出來嗎？
- 卷：計算機數學 | 有解遞迴和反轉條件機率的題目，後期卷還能練到奇異值分解和受限函數計數。{{claim:nccu-template-5}}{{claim:nccu-template-7}}{{claim:nccu-template-6}}{{claim:nccu-template-8}}
- 卷：資料結構及演算法 | 要你手做生成樹、從程式列遞迴式，還要分清 NP 那幾個類別的關係。{{claim:nccu-template-1}}{{claim:nccu-template-2}}{{claim:nccu-trap-1}}
- 卷：作業系統 | 分頁的位元換算和 TLB 的有效存取時間要動手算。{{claim:nccu-template-3}}{{claim:nccu-template-4}}

## 風格分析
- 題幹以英文為主｜科名和作答指示多用中文。平常讀英文題幹，先圈量詞和時間限制。{{claim:nccu-style-1}}
- 作業系統後期卷改成全卷單選｜早期卷還有問答和計算。練單選時，數值題先算完再看選項。{{claim:nccu-style-2}}
- 計算機數學有共用題幹的單選題組｜有的分題問矩陣分解的各個因子，有的分別問遞迴通式的係數。先圈出各題要的量，算出的結果留著接著用。{{claim:nccu-style-3}}
- 資料結構及演算法有給時間界的設計題｜先抄下時間限制。題目限制整個演算法，就算總成本；分別限制搜尋和插入，就分開檢查。{{claim:nccu-style-4}}
近年：收錄卷裡，奇異值分解、頁面置換、臨界區問題在後期學年比前期更常露面。

## 攻略卡
- 第一關：os.memory.alloc | 先把位址切成頁號和位移兩段，每個量後面都寫上單位 {{claim:nccu-template-3}}
- 第二關：dm.count.recurrence | 左邊抄初值、右邊留給通式，解完代回初值驗算 {{claim:nccu-template-5}}
- 第三關：os.process.process | 畫出行程狀態圖，每條箭頭旁邊寫上造成轉換的事件
考場：先讀卷首的作答規定：選擇題要不要填答案卡；計算機數學卷再找哪些題要寫過程。{{claim:nccu-strategy-2}}{{claim:nccu-strategy-1}}

## 捷運圖
### 分頁與位址換算
站名：分頁位址
考點：os.memory.alloc, os.memory.demand_paging
說明：出發！由虛擬位址長度和頁大小算頁數，再分開練 TLB 命中與缺頁兩種有效存取時間。{{claim:nccu-template-3}}{{claim:nccu-template-4}}
過關：算得出完整單層頁表的項數，分得清命中率和缺頁率。
練習：q:os.memory.alloc-1 | q:os.memory.demand_paging-1 | sim:os#paging

### 遞迴關係與數論
站名：遞迴數論
考點：dm.count.recurrence, dm.number.number
說明：遞迴練求通項和個別係數，數論練同餘、模反元素和中國餘數定理。{{claim:nccu-template-5}}
過關：解完一條遞迴，代回初值都對；手算得出一題模冪。
練習：q:dm.number.number-2 | concept:dm.count.recurrence | concept:dm.number.number

### 行程與系統呼叫
站名：行程管理
考點：os.process.process, os.intro.structure
說明：畫行程狀態圖，再順一次系統呼叫怎麼進到核心模式。
過關：不看書畫出狀態圖，講得出系統呼叫經過哪幾步。
練習：concept:os.process.process | concept:os.intro.structure

### 秩與特徵值
站名：秩與特徵值
考點：la.space.rank, la.eigen.eigen
說明：先看矩陣形狀，算秩和零度；特徵向量代進新的矩陣式；對角化的敘述逐條檢查條件。{{claim:nccu-trap-4}}{{claim:nccu-trap-5}}
過關：秩加核空間維度等於定義域維度；能代回驗證一組特徵對。
練習：q:la.space.rank-2 | q:la.eigen.eigen-1 | concept:la.eigen.diag

### 集合與關係
站名：集合關係
考點：dm.set.relation, dm.set.set
說明：集合題分清「屬於」和「包含於」；關係題列出有序對，逐項檢查自反、對稱、遞移。{{claim:nccu-trap-6}}
過關：列得出小集合的冪集，能替不成立的關係性質找反例。
練習：concept:dm.set.set | concept:dm.set.relation

### 同步工具
站名：同步工具
考點：os.sync.semaphore
說明：讀一段用號誌或互斥鎖的程式，逐行標出誰在等、誰被放行。
過關：講得出一題經典同步問題裡每個號誌擋的是什麼。
練習：topic:os.sync.semaphore | concept:os.sync.cs

### 串列、堆積與 NP
站名：串列堆積
考點：ds.linear.linkedlist, ds.tree.heap, algo.np.npc
說明：串列題算走訪成本，堆積題比較建堆方法，NP 題先看要證明什麼。{{claim:nccu-trap-2}}{{claim:nccu-trap-3}}{{claim:nccu-trap-1}}
過關：能解釋無額外索引的排序串列為何做不到最壞對數時間搜尋，比較建堆與逐筆插入的成本，畫對 NP-hard 的歸約方向。
練習：q:ds.linear.linkedlist-1 | concept:ds.tree.heap | q:algo.np.npc-2

### 遞迴式與生成樹
站名：遞迴生成樹
考點：algo.analysis.recurrence, algo.graph.mst
說明：最後一站！從程式或搬移規則列出遞迴式再求時間界；生成樹照指定的演算法逐邊選。{{claim:nccu-template-2}}{{claim:nccu-template-1}}
過關：從一段遞迴程式解出時間界，Prim 和 Kruskal 各手做一次。
練習：q:algo.analysis.recurrence-2 | q:algo.graph.mst-2 | concept:algo.graph.mst

## 招式
### 分頁位址換算 {{claim:nccu-template-3}}
看到：分頁系統的位址欄位、頁大小、記憶體容量或頁框數。
出手：先把容量換成相同單位。位元組定址時，每頁有多少個位元組，就用它求位移位元數；從虛擬位址長度扣掉位移位元數，得到頁號位元數。
交卷：頁大小、頁數、框數、位址長度或單層頁表項數，或判斷一句敘述對不對。
小心：虛擬頁數看虛擬位址，實體頁框數看實體記憶體，別拿錯容量去除。
練習：q:os.memory.alloc-1 | sim:os#paging

### TLB 有效存取時間 {{claim:nccu-template-4}}
看到：TLB 查找時間、記憶體存取時間，加上命中率或一個時間目標。
出手：先列命中、未命中兩條路。依序查詢且沒有缺頁時，兩條都算查 TLB 和讀資料的時間；未命中再加上逐層讀頁表的時間。最後各乘機率相加。
交卷：有效存取時間、命中率的門檻，或判斷給定命中率夠不夠。
小心：反推命中率時把命中率設成未知數，列同一條式子去解。
練習：q:co.memory.translation-2 | concept:co.memory.translation

### 常係數線性遞迴 {{claim:nccu-template-5}}
看到：一條常係數線性遞迴和初值，有的題直接給閉式的樣子。
出手：左邊抄初值，右邊寫題給的通式；沒給就先解齊次式，有外加項再找特解。把通式代回原遞迴，比較係數，再用初值求剩下的常數。
交卷：通項、指定的係數，或係數和取餘數。
小心：只問一個係數時，先看能不能直接代入初值求出來。
練習：q:dm.count.recurrence-2 | concept:dm.count.recurrence

### 遞迴式與時間界 {{claim:nccu-template-2}}
看到：河內塔的搬移規則、一段遞迴程式、成本式或分治排序的條件。
出手：第一筆寫下這次呼叫分出幾個子問題、各有多大、這次呼叫本身另外做多少事。列出遞迴式和初值，再用遞迴樹或代換求界。
交卷：遞迴式、操作次數的成長階或時間界，題目要求時附初值或推導。
小心：題目改了合併步驟的成本，遞迴式的外加項要跟著改。
練習：q:algo.analysis.recurrence-2 | q:dm.count.recurrence-1 | concept:algo.analysis.recurrence

### 最小生成樹手做 {{claim:nccu-template-1}}
看到：一張加權圖或權重矩陣，題目指定用 Prim 或 Kruskal。
出手：Prim 先圈起點，每一步列出跨出去的候選邊再挑最小；Kruskal 先把邊照權重排好，每選一條檢查會不會成環。
交卷：樹邊、加入的順序或鄰接矩陣。
小心：Prim 只從目前的樹往外挑邊，Kruskal 從全圖挑不成環的邊。題目要加入順序時，照指定的方法逐步記錄。
練習：q:algo.graph.mst-2 | concept:algo.graph.mst

### 奇異值分解 {{claim:nccu-template-6}}
看到：一個具體矩陣和分解等式，後期卷會分題問各個因子。
出手：先求 AᵀA 的正交單位特徵向量，特徵值開根號得到奇異值。正奇異值的左向量用 Av 除以奇異值。完整分解缺左向量就從 Aᵀ 的零空間補，缺右向量就從 A 的零空間補，各自補成正交單位基底。
交卷：奇異值、對應向量、指定的矩陣因子，或一整組分解。
小心：選因子前先核對尺寸，再看等式裡右邊那個因子有沒有轉置。
練習：topic:la.sym.svd

### 反轉條件機率 {{claim:nccu-template-7}}
看到：先驗機率和條件機率，或一張可以估出先驗的分類件數表。
出手：先寫出交集機率，再除以新的條件事件機率。分母沒直接給時，就把通往這個事件的各分支機率加起來。
交卷：後驗機率或它的運算式；分題時照題目和選項分別選分子、分母。
小心：題目要求最簡分數時先約分，再分別選分子和分母。沒指定形式時，兩題的選項要一起核對。
練習：q:prob.event.conditional-2 | concept:prob.event.conditional

### 受限函數計數 {{claim:nccu-template-8}}
看到：兩個有限集合，加上單射、滿射、像集大小或禁用值的限制，後期卷出現。
出手：先寫定義域和對應域的大小。單射就逐次扣掉用過的值；指定像集大小時先選像集。要讓每個值都出現，就用排容，先扣掉漏一個值的情況，再加回漏兩個值的情況，依此交替。
交卷：符合限制的函數個數。
小心：限制只管部分元素時，其餘元素照樣要乘進去。
練習：concept:dm.set.set | concept:dm.count.basic

## Boss
### 給時間界的演算法設計題 {{claim:nccu-style-4}}
外觀：資料結構及演算法卷有些題會指定輸入、輸出和時間界，請你設計符合條件的演算法。
拆法：
1. 這次挑戰找短環。第一筆抄下輸入、輸出和「多項式時間」。
2. 找出最短環的長度，和頂點總數的一半比較；圖裡沒有環就答 No。
3. 說明為什麼找得到最短環，再算每次搜尋的成本和搜尋次數。
提示：輪流從每個頂點做廣度優先搜尋。遇到非樹邊，就把兩端到起點的距離相加再加一，記成候選值。所有搜尋的最小候選值才是最短環長度。
挑戰：q:algo.graph.traversal-2

## 地雷
- NP、NP-hard、NP-complete 的關係題｜先畫 NP 和 NP-hard，把交集標成 NP-complete。要證明新問題是 NP-hard，就從已知的 NP-hard 問題畫箭頭指向新問題。最後看題目是否要求附理由。{{claim:nccu-trap-1}}
- 排序好的鏈結串列能在對數時間內搜尋嗎｜沒有額外索引時，即使每次都排除一半，找到中點仍得沿指標走。比較次數和走訪時間要分開算。{{claim:nccu-trap-2}}
- 排序和建堆的時間界｜先圈題目問的是最壞、最佳還是平均；隨機化快速排序、幾乎排好的輸入、合併成本被改過，都要重新看條件。{{claim:nccu-trap-3}}
- 秩、零度和子空間維度的敘述｜先照題目給的形狀認出定義域是幾維、題目裡的字母代表什麼，再用秩加零度檢查。{{claim:nccu-trap-4}}
- 分頁題一次列好幾個量｜112、113 的作業系統卷把虛擬頁數、實體頁框數、位址位元和位移位元放在同一題。頁框數用實體記憶體除以頁大小。{{claim:nccu-trap-7}}

## 考場流程
1. 讀規定｜先找選擇題的作答位置。115 三張卷的選擇題都寫明要填答案卡，資料結構及演算法卷是前十題。{{claim:nccu-strategy-2}}
2. 找過程要求｜114 計算機數學卷第 1～14 題單選免附過程，第 15～19 題要寫必要過程才可能拿滿分。先看手上這張卷怎麼分段。{{claim:nccu-strategy-1}}
3. 先做獨立題｜112～115 作業系統卷都寫明全卷單選。數值題算完再選最佳答案。{{claim:nccu-style-2}}
4. 處理題組與設計題｜數學題組先對照各小題的條件；設計題有時間界時，寫完再核對成本。{{claim:nccu-style-3}}{{claim:nccu-style-4}}

## 作答節奏
- 作業系統卷題數最多｜115 是四十題單選，每題 2.5 分，平均約 2 分 15 秒。看到長題幹先跳到最後一句，看它問什麼。{{claim:nccu-style-2}}
- 計算機數學是一題 4 分的單選｜115 有二十五題，每題約 3 分半。代選項驗算比從頭推導快時，就代選項。
- 選擇題不要空白｜近年卷面沒有寫答錯倒扣。最後 5 分鐘把空格填滿，前提是當天卷面也沒有倒扣規定。
- 資料結構及演算法卷後半要手寫｜選擇題只占一部分，別在前面耗太久。設計題先寫想法和複雜度，再補細節。{{claim:nccu-style-3}}
練法：拿 115 作業系統卷，先扣掉 10 分鐘檢查，限時 90 分鐘寫四十題，每十題記一次時間。哪一段慢下來，就去看那一段是英文讀不懂，還是計算太慢。

## 一起練
依本站收錄卷比較，政大沒有整體相近的學校。分頁可找中山，數論找中興，遞迴式找中央，NP 找臺大。政大的收錄卷未見計算機組織卷。
