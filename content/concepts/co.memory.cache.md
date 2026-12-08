---
topic: co.memory.cache
---

## 核心觀念

- 快取（cache）利用程式存取的**時間區域性（temporal locality，剛存取的資料近期可能再用）**與**空間區域性（spatial locality，剛存取位址附近的資料近期可能被用）**，以高速小容量的靜態隨機存取記憶體（Static Random-Access Memory，SRAM）暫存主記憶體區塊（block / cache line），縮短平均記憶體存取時間（Average Memory Access Time，AMAT）。
- 快取映射方式分為三種：**直接映射（direct-mapped）**每個主記憶體區塊僅對應單一固定快取列，硬體簡單命中快但衝突失誤高；**$k$-路集合關聯（$k$-way set-associative）**每個區塊對應固定集合內的任一 $k$ 槽位；**全關聯（fully associative）**區塊可放任意槽位，無衝突失誤但平行比對所有標籤（tag）成本極高。提高關聯度可降低衝突失誤，但過高會增加多工器與比較器延遲、拉長命中時間並耗電，最終反而損害效能。
- 快取失誤分為 **強制、容量、衝突失誤（Compulsory, Capacity, Conflict，3C）模型**：**強制失誤（compulsory / cold miss）**為區塊首次被存取；**容量失誤（capacity miss）**因快取總容量裝不下工作集（在同容量全關聯快取下仍會發生的失誤）；**衝突失誤（conflict / collision miss）**因有限關聯度導致不同區塊映射到同一集合而互相驅逐（在全關聯下可避免）。
- 快取寫入策略分為寫入命中（write hit）與寫入失誤（write miss）兩維度：寫入命中採**寫穿（write-through，每次寫入也傳給下一層，流量較大，常配寫入緩衝區 write buffer）**或**寫回（write-back，修改快取資料並設變更位元，區塊被驅逐時才寫回下層）**；寫入失誤採**寫入配置（write-allocate，先載入區塊再寫，常配 write-back）**或**不配置（no-write-allocate，直接寫下層不載入，常配 write-through）**。
- 集合關聯或全關聯快取在集合滿載時須以替換策略決定驅逐對象，常見為最近最少使用（Least Recently Used，LRU）、先進先出（First-In, First-Out，FIFO）或隨機替換（random）；若擴充主記憶體需要更寬的實體位址，而集合數和區塊大小不變，標籤位元數便增加，但快取的資料容量本身無須跟著調整。

## 必背公式與結論

- 實體位址切分（設位址寬度 $A$ 位元，位元組定址，快取資料容量 $C$ 位元組，區塊大小 $B$ 位元組，關聯度 $k$ 路，且區塊大小與集合數皆為 $2$ 的冪）：
  - 區塊數 $= C / B$；集合數 $S = \frac{C}{B \cdot k}$。
  - **區塊偏移（block offset）位元數**：$o = \log_2 B$。
  - **集合索引（index）位元數**：$s = \log_2 S = \log_2\left(\frac{C}{B \cdot k}\right)$（全關聯時 $S = 1 \implies s = 0$）。
  - **標籤（tag）位元數**：$t = A - s - o$。
- 快取總儲存位元數（含額外狀態位元）：
  - 每個快取槽位（entry）位元數 $= (\text{資料 } 8B) + t + 1\text{（valid bit）} + \text{dirty bit（write-back 時 }+1\text{）}$。
  - 全部標籤儲存空間（tag store）$= (\text{總槽位數 } C/B) \times t$。若題目將有效位元、變更位元算在標籤儲存內，須一併加上。替換狀態若以集合計，按集合數另外加總。
- 平均記憶體存取時間（AMAT）與效能計算：
  - 單級快取：$\text{AMAT} = T_{\text{hit}} + MR \times T_{\text{miss penalty}}$（$MR$ 為失誤率。$T_{\text{hit}}$ 為查詢時間，$T_{\text{miss penalty}}$ 為失誤後的額外時間）。
  - 兩級快取（第一級 L1 與第二級 L2）。假設只有 L1 失誤才查 L2，且 $T_{\text{miss,L2}}$ 是 L2 失誤的額外時間。設 $MR_1$ 為 L1 失誤率，$MR_{2,\text{local}}$ 為 L2 區域失誤率。
    $$\text{AMAT} = T_{\text{hit,L1}} + MR_1 \times \left(T_{\text{hit,L2}} + MR_{2,\text{local}} \times T_{\text{miss,L2}}\right)$$
  - 含記憶體停頓的總每指令時脈週期數（Cycles Per Instruction，CPI）：
    $$\text{CPI}_{\text{total}} = \text{CPI}_{\text{base}} + MR_I \cdot P_I + f_{\text{mem}} \cdot MR_D \cdot P_D$$
    $\text{CPI}_{\rm base}$ 是未計快取失誤時的平均 CPI。假設每指令擷取一次，每個載入或儲存存取一次資料快取，且各停頓不重疊。$MR_I, MR_D$ 分別為指令與資料快取失誤率，$f_{\text{mem}}$ 為載入／儲存指令比例，$P_I, P_D$ 為對應失誤懲罰（以時脈週期計）。

## 易混淆

- 區域失誤率（local miss rate）和全域失誤率（global miss rate）的差別在：L2 快取的區域失誤率是「L2 失誤次數 $\div$ L2 存取次數（即 L1 失誤次數）」；L2 的全域失誤率則是「L2 失誤次數 $\div$ 處理器總存取次數」，等於 $MR_1 \times MR_{2,\text{local}}$。套用 AMAT 公式時務必看清題目給的是哪一種，切勿重複乘上 $MR_1$。
- 容量失誤（capacity miss）和衝突失誤（conflict miss）的差別在：判斷某次非首次存取失誤歸屬何者，先想像把同容量、同區塊大小的快取改成**全關聯＋LRU**模擬一次——若在全關聯下依然失誤就是容量失誤；若在全關聯下會命中、只因直接映射或有限組相聯撞到同集合才被擠掉，則是衝突失誤。
- Write-through 和 Write-back 一致性與頻寬成本的差別在：write-through 每次寫入皆立刻同步更新下層記憶體，下層會接收每次更新。若經寫入緩衝區，更新到達的時間可能晚於上層寫入完成，但寫入流量大；write-back 僅改快取並設 dirty bit，寫入快且省頻寬，但主記憶體可能暫存過時資料。
- 區塊大小 $B$ 增大對「強制失誤」和「失誤懲罰／衝突失誤」的差別在：增大區塊可善用空間區域性降低強制失誤，但相同容量下總區塊數減少可能增加容量或衝突失誤，且每次失誤需搬運更多位元組使失誤懲罰增加，故區塊大小過大反使 AMAT 上升。

## 考前速查

- **算位址切分與快取總位元數（或由 tag store 反推資料容量）**　先統一單位（**位元組 byte vs 位元 bit**，以及 **字組寬度依題目而定**），算出區塊大小 $B$（位元組）與集合數 $S = C / (B \cdot k)$；切出 $\text{offset} = \log_2 B$、$\text{index} = \log_2 S$、$\text{tag} = A - \text{index} - \text{offset}$；注意題目是否要求加上 valid bit（$1$ 位元）或 dirty bit（write-back 加 $1$ 位元）。反推資料容量時，設 $C = 2^x$ 代入 $\text{tag\_store} = \frac{C}{B} \cdot (A - \log_2\frac{C}{Bk} - \log_2 B)$ 試算 $x$ 即可精確解出。
- **逐筆模擬位址存取串流（命中／失誤、3C 分類與 LRU 替換）**　先將每筆位址除以 $B$ 取整數商作為區塊號（注意若給的是字組位址，需看區塊含幾個字組）；再對集合數 $S$ 取餘數得集合索引、取商得標籤；列表追蹤每個集合的槽位與 LRU 順序；首次見到的區塊失誤記強制失誤，再見卻不在快取中時比對同容量全關聯是否已被擠出以區分容量或衝突失誤。
- **計算 AMAT、寫穿額外成本與總 CPI**　將存取時間（ns）乘上時脈頻率（GHz）換算成時脈週期（cycles）；若為 write-through 且未隱藏寫入緩衝延遲，讀取失誤與寫入皆依題目給的讀寫比例分開加權：$\text{AMAT} = T_{\text{hit}} + f_{\text{read}} \cdot MR_r \cdot P_r + f_{\text{write}} \cdot P_w$。$T_{\rm hit}$ 是查詢時間，$f_{\rm read},f_{\rm write}$ 是讀寫占比，$MR_r$ 是讀取失誤率，$P_r$ 是讀取失誤懲罰，$P_w$ 是每次寫入平均額外等待。此式假設寫入失誤不需另外讀入區塊。
- **直接映射快取雙陣列抖動（thrashing）分析**　若兩個陣列 `A[i]` 與 `B[i]` 的起始位址差恰好是直接映射快取容量 $C$ 的整數倍，則 `A[i]` 與 `B[i]` 在兩陣列不重疊且元素寬度相同的前提下，會對應相同集合的不同標籤。若每次交替都驅逐對方下一步需要的區塊，便可能每筆失誤。區塊第一次被存取時仍屬強制失誤；解法為提高關聯度（至少 $2$-路）或在陣列間加入填充（padding）錯開索引。
