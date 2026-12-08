---
id: ds.tree.heap-1
topic: ds.tree.heap
source: 臺灣師範大學 115 學年度 碩士班招生考試 軟體基礎 第 4 題（10 分）
---

## 題目

一個優先佇列（priority queue）存放 $n$ 筆帶有鍵值的元素。使用最大堆積（max-heap）時，插入元素（`MAX-HEAP-INSERT`）與取出並移除最大鍵值元素（`HEAP-EXTRACT-MAX`）的最壞時間複雜度皆為 $O(\log n)$。請設計一種改良版的優先佇列資料結構，使其支援下列兩項操作，且兩者的最壞時間複雜度皆為 $O(\log n)$：

1. `MAX-HEAP-INSERT(x)`：將元素 $x$ 插入優先佇列。
2. `HEAP-EXTRACT-FIRST-QUARTILE()`：取出目前優先佇列中第 $\lceil n/4 \rceil$ 大的元素（假設依照取出的語意同時刪除該元素，且 $n \ge 1$ 為操作前的元素個數）。

## 解答

**核心想法（雙堆積分割法）：**

單一最大堆積只能在 $O(1)$ 時間取得第 $1$ 大元素，無法在 $O(\log n)$ 時間直接定位第 $\lceil n/4 \rceil$ 大元素。我們改以兩個二元堆積共同維護所有 $n$ 筆元素：

- **最小堆積（min-heap）$H_{\text{top}}$**：存放目前最大的 $\lceil n/4 \rceil$ 筆元素。
- **最大堆積（max-heap）$H_{\text{rest}}$**：存放其餘較小的 $n - \lceil n/4 \rceil$ 筆元素。

同時維護總元素數 $n = |H_{\text{top}}| + |H_{\text{rest}}|$ 與下列兩個不變條件（invariants）：

1. **順序不變條件**：$H_{\text{top}}$ 中的每一筆元素鍵值皆大於或等於 $H_{\text{rest}}$ 中的每一筆元素鍵值（兩個堆積皆非空時，等價於 $\min(H_{\text{top}}) \ge \max(H_{\text{rest}})$）。
2. **大小不變條件**：當 $n \ge 1$ 時，$|H_{\text{top}}| = \lceil n/4 \rceil$ 且 $|H_{\text{rest}}| = n - \lceil n/4 \rceil$；當 $n = 0$ 時兩堆積皆空。

在此不變條件下，$H_{\text{top}}$ 恰好包含前 $\lceil n/4 \rceil$ 大的元素，而 $H_{\text{top}}$ 的根節點（最小值）正是整體第 $\lceil n/4 \rceil$ 大的元素。

**輔助平衡程序 `REBALANCE()`：**

設目標大小 $k = \lceil n/4 \rceil$（$n = 0$ 時 $k = 0$）：
- 若 $|H_{\text{top}}| > k$：執行 `v <- EXTRACT-MIN(H_top)` 並 `INSERT(H_rest, v)`。
- 若 $|H_{\text{top}}| < k$：執行 `v <- EXTRACT-MAX(H_rest)` 並 `INSERT(H_top, v)`。

由於每次操作只增減 $1$ 筆元素，$|H_{\text{top}}|$ 與目標值 $k$ 最多相差 $1$，故 `REBALANCE()` 至多只需搬移 $1$ 筆元素，且因搬移的是邊界極值（$H_{\text{top}}$ 的最小值或 $H_{\text{rest}}$ 的最大值），搬移後順序不變條件依然成立。

**兩項操作實作：**

```text
Procedure MAX-HEAP-INSERT(x)
    if |H_top| == 0 or key(x) >= key(MIN(H_top)) then
        MIN-HEAP-INSERT(H_top, x)
    else
        MAX-HEAP-INSERT(H_rest, x)
    end if
    n <- n + 1
    REBALANCE()
```

```text
Procedure HEAP-EXTRACT-FIRST-QUARTILE()
    if n == 0 then
        error "priority queue underflow"
    end if
    ans <- MIN-HEAP-EXTRACT-MIN(H_top)
    n <- n - 1
    REBALANCE()
    return ans
```

**正確性驗證：**

- **`MAX-HEAP-INSERT(x)`**：
  - 若 $n_{\text{old}} = 0$，元素放入 $H_{\text{top}}$，新 $n = 1$ 且 $k = \lceil 1/4 \rceil = 1 = |H_{\text{top}}|$，滿足不變條件。
  - 若 $n_{\text{old}} \ge 1$，當 $x \ge \min(H_{\text{top}})$ 時放入 $H_{\text{top}}$，因原有 $\min(H_{\text{top}}) \ge \max(H_{\text{rest}})$，順序不變條件成立；當 $x < \min(H_{\text{top}})$ 時放入 $H_{\text{rest}}$，順序不變條件同樣成立。新目標大小 $k = \lceil (n_{\text{old}}+1)/4 \rceil$ 等於舊目標大小或增加 $1$，故 $|H_{\text{top}}| - k \in \{-1, 0, 1\}$，呼叫一次 `REBALANCE()` 即可恢復大小與順序不變條件。
- **`HEAP-EXTRACT-FIRST-QUARTILE()`**：
  - 取出前 $H_{\text{top}}$ 必非空，其根節點即為第 $\lceil n_{\text{old}}/4 \rceil$ 大元素。
  - 取出後 $|H_{\text{top}}| = \lceil n_{\text{old}}/4 \rceil - 1$，新元素數為 $n = n_{\text{old}} - 1$，新目標 $k' = \lceil n/4 \rceil$。
  - 若 $n = 0$，則 $|H_{\text{top}}| = 0 = k'$；若 $n \ge 1$ 且 $4 \mid n$，則 $\lceil (n+1)/4 \rceil - 1 = n/4 = k'$，無需搬移；若 $n \ge 1$ 且 $4 \nmid n$，則 $\lceil (n+1)/4 \rceil - 1 = k' - 1$，此時 $|H_{\text{rest}}| = (n+1) - k' \ge 1$，故 `REBALANCE()` 必可從 $H_{\text{rest}}$ 取出最大值補進 $H_{\text{top}}$，恢復兩項不變條件。

**時間複雜度分析：**

二元堆積可用指標實作成完全二元樹。以從 1 起算的層序索引定位要插入或移除的最後節點，將索引寫成二進位並去掉最高位，後續每個位元的 0、1 分別代表向左、向右。定位與往上或往下調整皆最多經過一個樹高，因此插入和取出可達所需的最壞時間。

- 單一二元堆積的 `INSERT`、`EXTRACT-MIN`、`EXTRACT-MAX` 最壞皆為 $O(\log n)$，`MIN` 為 $O(1)$。
- `MAX-HEAP-INSERT` 執行 1 次堆積插入與至多 1 次 `REBALANCE`（1 次取出加 1 次插入），總計至多 3 次堆積操作，最壞時間複雜度為 $O(\log n)$。
- `HEAP-EXTRACT-FIRST-QUARTILE` 執行 1 次取出與至多 1 次 `REBALANCE`，總計至多 3 次堆積操作，最壞時間複雜度亦為 $O(\log n)$。

## 答案

以一個最小堆積 $H_{\text{top}}$ 維護前 $\lceil n/4 \rceil$ 大的元素、搭配一個最大堆積 $H_{\text{rest}}$ 維護其餘 $n - \lceil n/4 \rceil$ 筆元素，使前者的任何鍵值皆不小於後者的任何鍵值。插入時依鍵值與 $\min(H_{\text{top}})$ 比較決定放入哪一堆積，取出第一四分位數時直接從 $H_{\text{top}}$ 執行 `EXTRACT-MIN`，每次操作後最多搬移 1 筆邊界極值以維持 $|H_{\text{top}}| = \lceil n/4 \rceil$。兩操作的最壞時間複雜度皆為 $O(\log n)$。

## 常見錯誤

- **兩個堆積類型設反**：若把前 $\lceil n/4 \rceil$ 大元素放在最大堆積而非最小堆積，根節點會是整體最大值而非第 $\lceil n/4 \rceil$ 大值；必須讓「大元素群」用最小堆積、「小元素群」用最大堆積，邊界元素才會同時出現在兩個堆積的根節點。
- **忽略向上取整 $\lceil n/4 \rceil$ 與向下取整 $\lfloor n/4 \rfloor$ 的差異**：當 $n = 1, 2, 3$ 時 $\lfloor n/4 \rfloor = 0$ 會無法對應第 1 大元素，設計大小不變條件與邊界搬移條件時必須嚴格以 $\lceil n/4 \rceil$ 計算。
- **使用單一最大堆積連續執行 $\lceil n/4 \rceil$ 次 `EXTRACT-MAX`**：此作法單次查詢需耗時 $O(n \log n)$，遠超出題目要求的 $O(\log n)$。
