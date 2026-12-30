---
id: co.memory.translation-1
topic: co.memory.translation
source: 中山大學 114 學年度 碩士班招生考試 計算機結構 第 2.1 題（10 分）
---

## 題目

考慮一個位元組定址（byte-addressable）的虛擬記憶體系統，其規格如下：
- 實體位址空間（Physical Address Space）：$256\text{ MiB}$
- 虛擬位址空間（Virtual Address Space）：$4\text{ GiB}$
- 分頁大小（Page Size）：$1\text{ KiB}$
- 轉譯後備緩衝區（Translation Lookaside Buffer, TLB）：共 $4$ 組（sets），採 $8$ 路組關聯（8-way set associative）與最近最少使用（Least Recently Used, LRU）替換策略。

假設以虛擬頁號的低位元選組，其餘高位元作為標籤。請分別求出以下五個欄位所需的位元數：
1. 頁偏移（Page Offset）
2. 虛擬頁號（Virtual Page Number, VPN）
3. 實體頁框號（Physical Page Number, PPN）
4. TLB 索引（TLB Index）
5. TLB 標籤（TLB Tag）

## 解答

```fig-graph
title: 位址轉譯**只換 VPN**，頁偏移照抄
caption: 上面兩排是同一個虛擬位址：TLB 把 22 位元的 VPN 再切成標籤和索引。
terms: co/VPN=虛擬位址去掉頁偏移後剩下的部分，用來查分頁表, co/PPN, co/TLB, co/page table, !頁偏移|page offset=在頁裡面的第幾個位元組
height: 192
t 8,14 | 虛擬位址 32 位元 | b start
n a | 8,22,150,38 | TLB 標籤 / 20 位元 | own
n b | 158,22,72,38 | 索引 / 2 位元 | shared
n c | 230,22,102,38 | 頁偏移 / 10 位元 | soft
n v | 8,62,222,26 | VPN 22 位元 | own
n p | 60,130,170,38 | PPN / 18 位元 | own
n q | 230,130,102,38 | 頁偏移 / 10 位元 | soft
e v > p | 查 TLB 或分頁表
e c > q | 照抄 | m
t 60,186 | 實體位址 28 位元 | b start
```

先將系統容量皆轉換為以 $2$ 為底的次方（單位為位元組）：
- 虛擬位址空間 $= 4\text{ GiB} = 2^2 \times 2^{30}\text{ B} = 2^{32}\text{ B} \implies$ 虛擬位址寬度為 $32$ 位元。
- 實體位址空間 $= 256\text{ MiB} = 2^8 \times 2^{20}\text{ B} = 2^{28}\text{ B} \implies$ 實體位址寬度為 $28$ 位元。
- 分頁大小 $= 1\text{ KiB} = 2^{10}\text{ B}$。

依序計算各欄位位元數：

1. **頁偏移（Page Offset）**：
   $$\text{Page Offset} = \log_2(1\text{ KiB}) = \log_2(2^{10}) = 10\text{ bits}$$

2. **虛擬頁號（VPN）**：
   虛擬位址由 VPN 與頁偏移組成：
   $$\text{VPN} = \text{虛擬位址位元數} - \text{Page Offset} = 32 - 10 = 22\text{ bits}$$

3. **實體頁框號（PPN）**：
   實體位址由 PPN 與頁偏移組成：
   $$\text{PPN} = \text{實體位址位元數} - \text{Page Offset} = 28 - 10 = 18\text{ bits}$$

4. **TLB 索引（TLB Index）**：
   TLB 共有 $4$ 組，選擇組別所需的索引位元數為：
   $$\text{TLB Index} = \log_2(4) = 2\text{ bits}$$

5. **TLB 標籤（TLB Tag）**：
   TLB 用來查詢虛擬頁號 VPN，故將 VPN 切分為 TLB Tag 與 TLB Index 兩部分：
   $$\text{TLB Tag} = \text{VPN} - \text{TLB Index} = 22 - 2 = 20\text{ bits}$$

## 答案

- **Page Offset**：$10$ 位元
- **VPN**：$22$ 位元
- **PPN**：$18$ 位元
- **TLB Index**：$2$ 位元
- **TLB Tag**：$20$ 位元

## 常見錯誤

- **計算 TLB Index 時把總項目數（$4 \times 8 = 32$）當成組數**：題目已直接給定 TLB 有「$4$ 組（sets），$8$ 路組關聯」，索引組別只需 $\log_2(4) = 2$ 位元，而非 $\log_2(32) = 5$ 位元（也不可誤把組數再除以 $8$）。
- **用實體位址（PPN）減去 TLB Index 算 TLB Tag**：TLB 是以**虛擬頁號（VPN）**查詢對應的 PPN，因此 TLB Tag 必須由 VPN（$22$ 位元）扣除 TLB Index（$2$ 位元）得 $20$ 位元，不可由 PPN（$18$ 位元）計算。
- **忘記虛擬位址與實體位址共用相同的 Page Offset**：分頁轉譯僅替換高位的頁號（VPN $\to$ PPN），低位的頁偏移（$10$ 位元）在兩者中完全相同。
