---
topic: co.memory.translation
---

## 白話導讀

程式用的位址是假的，要查表才知道資料真正放在哪。表也放在記憶體裡。先假設只有一層表，每次都查就要多讀一次記憶體，所以把最近查過的結果記在 TLB。

轉譯時只換頁號，頁內的位置不變。例如頁大小 4096、虛擬位址 8200：$8200=2\times4096+8$，頁號是 2，頁內位置是 8（都從 0 算起）。若頁號 2 對應到頁框號 5，實體位址就是 $5\times4096+8=20488$。

## 名詞解釋

- 虛擬位址、實體位址＝程式用的位址，和記憶體真正的位址
- 頁、頁框（page, frame）＝虛擬空間和實體空間各切成同樣大小的塊，前者叫頁，後者叫頁框
- 頁號、頁內偏移（VPN, offset）＝位址分成兩段：第幾頁、在頁裡的哪個位置；轉換時偏移不變
- 分頁表、PTE（page table, page table entry）＝記著每一頁放在哪個頁框的表，和表裡的一筆
- MMU＝負責把虛擬位址換成實體位址的硬體
- TLB＝存最近查過的分頁表項目的小快取，命中就不用去記憶體查表
- 缺頁（page fault）＝要的頁還沒準備好，得由作業系統處理；它和 TLB 失誤是兩回事
- 走訪分頁表（page walk）＝TLB 沒有時，一層一層去記憶體查表

## 核心觀念

- 記憶體管理單元（Memory Management Unit，MMU）負責在每次記憶體存取時將程式產生的**虛擬位址（virtual address）**轉譯為**實體位址（physical address）**：保留低位的頁內偏移（page offset）不變，僅將高位的虛擬頁號（Virtual Page Number，VPN）經分頁表（page table）查出對應的實體頁框號（Physical Page Number，PPN）並檢查存取權限與有效位元。
- 由於分頁表本身存放於主記憶體，若每層都須存取主記憶體且查到最後一層，走完 $L$ 層分頁表需額外 $L$ 次存取；為此硬體在 MMU 內加入專門快取分頁表項目（Page Table Entry，PTE）的高速全關聯或集合關聯快取，稱為**轉譯後備緩衝區（Translation Lookaside Buffer，TLB）**。TLB 的涵蓋範圍（TLB reach）定義為「可同時保有的有效 TLB 項目數 $\times$ 單頁大小（各項映射不同且等大的頁時）」，改用大分頁（huge page / superpage）可在相同項目數下擴大涵蓋範圍，且可能提早結束頁表走訪或減少 TLB 失誤。
- 行程切換（context switch）時不同行程的虛擬位址空間各自獨立，若 TLB 未標記歸屬行程時，切換位址空間時須使可能誤用的轉譯失效；在每個 TLB 項目中加入**位址空間識別碼（Address Space Identifier，ASID）**，即可讓多行程的轉譯項目共存於 TLB 中，命中時比對 VPN 與 ASID。重新使用識別碼前，須使同識別碼的過期轉譯失效。
- **虛擬索引實體標籤（Virtually Indexed, Physically Tagged，VIPT）**快取讓「用虛擬位址低位算快取 index」與「查 TLB 轉出實體位址中對應的標籤」**平行進行**，隱藏位址轉譯延遲；若要完全避免同義字問題（aliasing，兩個虛擬位址映射到同一個實體位址卻掉進不同快取集合），一個充分條件是快取單路大小 $\le$ 頁大小，即 `index` 與 `offset` 位元完全落在頁內偏移範圍內（不需借用 VPN 位元）。
- 現代作業系統為每個行程各維護獨立的分頁表（除非採用全系統共用單一表的反轉分頁表 inverted page table）；在硬體虛擬化環境中，客體虛擬位址（Guest Virtual Address，GVA）須先經客體分頁表轉為客體實體位址（Guest Physical Address，GPA），再經主機的巢狀分頁表（nested page table）轉為主機實體位址（Host Physical Address，HPA），造成嚴重的二維頁表走訪（2D page table walk）延遲。

## 必背公式與結論

- 有效記憶體存取時間（Effective Access Time，EAT）（設 TLB 命中率為 $h$，TLB 存取時間為 $t_{\text{TLB}}$，主記憶體存取時間為 $t_m$，分頁表層數為 $L$，假設存取依序進行、忽略快取與分頁表走訪快取且無缺頁）：
  $$\text{EAT} = h \cdot (t_{\text{TLB}} + t_m) + (1 - h) \cdot \big(t_{\text{TLB}} + (L + 1) \cdot t_m\big) = t_{\text{TLB}} + \big(1 + L(1 - h)\big) t_m$$
  （若硬體設計為 TLB 失誤不重算或與快取重疊，依題目文字逐項列出命中時間與失誤總時間再以 $h$、$1-h$ 加權即可。）
- 位址與多層分頁表切分公式（設虛擬位址寬 $V$ 位元、實體位址寬 $P$ 位元、頁大小 $2^p$ 位元組、每筆 PTE 佔 $e$ 位元組）：
  - 頁內偏移（offset）$= p$ 位元；$\text{VPN} = V - p$ 位元；$\text{PPN} = P - p$ 位元。
  - 單頁可容納 PTE 數 $= 2^p / e$，若各層用單頁大小且每項大小為 $2$ 的冪，則每滿一層使用的索引位元數為 $k = \log_2(2^p / e) = p - \log_2 e$。
  - 在每個內層以 $k>0$ 位索引、虛擬位址有至少一個頁號位元的切法中，頂層可只用剩餘索引位元。支援全部虛擬位址所需分頁表層數 $L = \lceil (V - p) / k \rceil$。
  - 若集合關聯 TLB 以 VPN 低位索引 $S$ 個集合，$S$ 為 $2$ 的冪，則 $\text{TLB index} = \log_2 S$ 位元，TLB 的頁號標籤為 VPN 剩餘的 $(V-p)-\log_2 S$ 個高位。ASID 如有使用另比對。
- VIPT 快取避免同義字進入不同集合的充分條件（區塊大小與集合數為 $2$ 的冪，快取容量只計資料位元組，關聯度是每集合的路數）：
  $$\text{index bits} + \text{offset bits} \le \log_2(\text{Page Size}) \iff \frac{\text{Cache Size}}{\text{Associativity}} \le \text{Page Size}$$
  若快取單路大小大於頁大小，則從 VPN 借來當快取 index 的位元數為 $\log_2\left(\frac{\text{Cache Size}}{\text{Associativity} \cdot \text{Page Size}}\right)$。
- 虛擬化二維巢狀頁表走訪最壞記憶體存取次數（客體頁表 $g$ 層、主機頁表 $h$ 層，這裡的 $h$ 不是上面的命中率。假設各層均需讀取，沒有快取命中，也不計更新存取及髒位元）：
  - 走訪客體頁表每一層本身各需做一次完整主機頁表轉譯（$h$ 次存取）加上讀該客體 PTE（$1$ 次），最後解析出的最終客體資料頁址仍須再做一次完整主機頁表轉譯（$h$ 次）加上實際讀取資料（$1$ 次），總計共需 **$(g + 1)(h + 1)$ 次記憶體存取**（光位址轉譯不含最後資料讀取為 $gh + g + h$ 次；例如 $g = 4, h = 4$ 時轉譯需 $24$ 次、連同讀資料共 $25$ 次）。

## 易混淆

- TLB 失誤（TLB miss）和缺頁（page fault）的差別在：TLB 失誤只是該筆 VPN 的轉譯項目不在高速 TLB 中，查詢記憶體分頁表後通常發現該頁仍在實體記憶體內（在映射有效且權限符合時，將轉譯填入 TLB 即可）；缺頁例外可能由分頁表標示不在記憶體、位址無效或權限不符引發，須由作業系統按原因處理。
- 實體索引實體標籤（Physically Indexed, Physically Tagged，PIPT）、虛擬索引實體標籤（VIPT）和虛擬索引虛擬標籤（Virtually Indexed, Virtually Tagged，VIVT）快取的差別在：PIPT 必須先等 TLB 轉譯完才查快取，慢但絕無別名問題；VIVT 可直接用虛擬位址查快取。若未標記位址空間，切換時需清除可能誤用的項目，另要處理不同虛擬位址指向同一實體位址的問題；VIPT 平行查 TLB 與快取 index，只要單路大小 $\le$ 頁大小即可兼顧速度與無同義字。
- 「反轉分頁表（inverted page table）」和「一般多層分頁表」歸屬的差別在：一般分頁表是**每個行程各有一份**（依 VPN 索引）；反轉分頁表是**整個作業系統共用唯一一份**（依實體頁框 PPN 索引，表長正比於實體記憶體大小，每項記錄 `(ASID, VPN)`）。
- TLB 變大後「全關聯」和「集合關聯」的差別在：當 TLB 項目數只有數十筆（如第一級 TLB）時全關聯查詢夠快；但當 TLB 擴大至數百甚至數千筆（如第二級 TLB）時，全關聯需要極多平行比較器導致面積、功耗與存取時間劇增，因此大型 TLB 常採集合關聯以減少平行比較器數量。

## 考前速查

- **計算 EAT 或反推目標 EAT 所需的最低 TLB 命中率**　以 $h$ 表示轉譯後備緩衝區（TLB）命中率，EAT 表有效記憶體存取時間。列出命中耗時 $T_{\text{hit}}$ 與失誤耗時 $T_{\text{miss}}$（特別留意頁表層數 $L$ 與題目是否規定 TLB 命中與失誤皆含 $t_{\text{TLB}}$），代 $\text{EAT} = h \cdot T_{\text{hit}} + (1 - h) \cdot T_{\text{miss}} \le \text{EAT}_{\text{target}}$ 解出 $h$。
- **依記憶體傾印手算多層分頁表走訪（兩層或三層）**　先把虛擬位址轉二進位並依各層索引位元數由高到低切段（如 `L1_idx | L2_idx | L3_idx | offset`）；從頁表基底暫存器開始，每層計算 $\text{PTE 位址} = \text{當前層表基底} + \text{idx} \times \text{PTE 位元組數}$，到記憶體讀出該 PTE 取出下一層頁表基底（清掉低位旗標位元），直到最後一層取出 PPN 並接上原始 `offset` 即得實體位址。
- **模擬全關聯最近最少使用（Least Recently Used，LRU）TLB 與分頁表存取串流**　令 $p$ 為頁內偏移的欄位寬度，將每筆虛擬位址右移 $p$ 位元得虛擬頁號（VPN）；先查 TLB，命中則更新 LRU 並直接讀出 PPN；TLB 失誤則查分頁表——若有效位元為 $1$ 則為 TLB 失誤但頁命中，將該 `(VPN, PPN)` 依 LRU 填入 TLB；若項目不可用，先由作業系統判斷原因。可處理的缺頁在映射建立後重試，無效存取依系統規則回報。
- **寫出 TLB 運作與 VIPT 位元切分**　TLB 運作五步驟依序為：(1) 中央處理器（Central Processing Unit，CPU）送虛擬位址至 MMU；(2) 以 VPN（與 ASID）平行比對 TLB；(3) 若命中直接輸出 PPN 並接上 offset；(4) 若失誤則硬體或作業系統走訪分頁表取得 PTE（若無效則觸發缺頁例外）；(5) 將該筆轉譯填入 TLB 並重試存取。VIPT 借用 VPN 位元數直接算 $\max(0, \text{index bits} + \text{block offset bits} - \text{page offset bits})$。
