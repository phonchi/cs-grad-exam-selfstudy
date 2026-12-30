---
id: co.memory.translation-2
topic: co.memory.translation
source: 臺灣師範大學 113 學年度 碩士班招生考試 計算機系統 第 3 題（10 分）
---

## 題目

某電腦系統採用單層分頁（single-level paging），並配置轉譯後備緩衝區（Translation Lookaside Buffer, TLB）以減少存取主記憶體中的分頁表次數。已知查詢一次 TLB 需耗時 $30\text{ ns}$，存取一次主記憶體需耗時 $90\text{ ns}$。假設 TLB 命中率（hit ratio）為 $70\%$，系統先查詢 TLB 再依結果存取主記憶體，且所有存取頁面皆常駐主記憶體（無缺頁中斷）。請計算此系統的有效記憶體存取時間（Effective Memory Access Time, EMAT）。

## 解答

```fig-graph
title: TLB 失誤要**多讀一次記憶體查分頁表**，從 120 變成 210 ns
caption: 寬度照時間畫，單位是 ns。兩條只差粗橘框那段 90。
terms: co/TLB, co/page table, co/hit=要查的那一頁在 TLB 裡找得到, co/miss=要查的那一頁不在 TLB，得去記憶體查分頁表
height: 128
t 4,22 | 命中 | b start
t 4,38 | 70% | start
n a | 48,6,38,38 | TLB / 30 | own
n b | 86,6,113,38 | 讀資料 / 90 | shared
t 206,30 | 共 120 | b start
t 4,82 | 失誤 | b start
t 4,98 | 30% | start
n c | 48,66,38,38 | TLB / 30 | own
n d | 86,66,113,38 | 查分頁表 / 90 | warn
n e | 199,66,113,38 | 讀資料 / 90 | shared
t 312,122 | 共 210 | b end
```

在單層分頁搭配循序 TLB 查詢的架構下，一次記憶體存取分成兩種情況：

1. **TLB 命中（機率 $h = 70\% = 0.7$）**：
   - 先查詢 TLB（$30\text{ ns}$）立即取得實體頁框號，接著存取 $1$ 次主記憶體讀取目標資料（$90\text{ ns}$）：
     $$T_{\text{hit}} = 30 + 90 = 120\text{ ns}$$

2. **TLB 未命中（機率 $1 - h = 30\% = 0.3$）**：
   - 先查詢 TLB（$30\text{ ns}$）未命中，須存取 $1$ 次主記憶體查詢單層分頁表（$90\text{ ns}$）以取得實體頁框號（並更新 TLB），再存取 $1$ 次主記憶體讀取目標資料（$90\text{ ns}$）：
     $$T_{\text{miss}} = 30 + 90 + 90 = 210\text{ ns}$$

3. **計算有效記憶體存取時間（EMAT）**：
   $$\begin{aligned}
   \text{EMAT} &= h \cdot T_{\text{hit}} + (1 - h) \cdot T_{\text{miss}} \\
               &= 0.7 \times 120 + 0.3 \times 210 \\
               &= 84 + 63 \\
               &= 147\text{ ns}
   \end{aligned}$$

（亦可直接化簡為 $\text{EMAT} = T_{\text{TLB}} + T_{\text{mem}} + (1 - h) \cdot T_{\text{mem}} = 30 + 90 + 0.3 \times 90 = 147\text{ ns}$。）

## 答案

$$147\text{ ns}$$

## 常見錯誤

- **TLB 未命中時漏算「查詢 TLB 本身的時間」**：在循序查詢模型中，必須先花費 $30\text{ ns}$ 查過 TLB 才知道未命中，因此未命中總時間是 $30 + 2 \times 90 = 210\text{ ns}$，而不是 $2 \times 90 = 180\text{ ns}$（若漏算會錯得 $138\text{ ns}$）。
- **TLB 命中時忘記存取目標資料**：TLB 只存放「虛擬頁號 $\to$ 實體頁框號」的位址對應，不存放實際資料內容；命中後仍須存取一次主記憶體取得資料，不可把 $T_{\text{hit}}$ 誤算成僅 $30\text{ ns}$。
- **把命中率與未命中率代反**：$70\%$ 對應較短的命中時間 $120\text{ ns}$，$30\%$ 對應較長的未命中時間 $210\text{ ns}$；代反會誤得 $0.3 \times 120 + 0.7 \times 210 = 183\text{ ns}$。
