---
id: ds.graph.traversal-2
topic: ds.graph.traversal
source: 政治大學 111 學年度 碩士班招生考試 資料結構及演算法 第 4 題（10 分）
---

## 題目

假設已有一組以鏈結串列實作的堆疊（stack）基本操作可用：
- `initStack(S)`：初始化空堆疊 $S$
- `isEmpty(S)`：判斷堆疊 $S$ 是否為空
- `push(S, x)`：將元素 $x$ 推入堆疊頂端
- `pop(S)`：移除堆疊頂端元素
- `top(S)`：取得堆疊頂端元素的值（不移除）

給定以相鄰串列（adjacency list）表示的圖 $G = (V, E)$，其中 $V$ 為頂點集合、$E$ 為邊集合，另給定起始頂點 $s \in V$，請使用上述堆疊操作設計非遞迴的深度優先搜尋（Depth-First Search, DFS）演算法 `DFS-search(G, s)`，走訪所有由 $s$ 可抵達的頂點，並分析時間與空間複雜度。

## 解答

**設計要點：**

在圖（可能含有環）上執行非遞迴深度優先搜尋時，除了以顯式堆疊 $S$ 取代遞迴呼叫堆疊外，還必須維護布林陣列 `visited[v]` 來記錄每個頂點是否已被造訪，避免陷入無窮迴圈。

為了確保走訪順序與標準遞迴深度優先搜尋一致，關鍵設計在於：**在頂點從堆疊彈出時才檢查並標記 `visited[u] = true`**，而不是在推入堆疊當下就標記 `visited`：
- 若某頂點 $w$ 同時是早期頂點 $a$ 與深層頂點 $b$ 的鄰居，$w$ 會先因 $a$ 被推入堆疊底部，之後再因 $b$ 被推入堆疊頂端。
- 採「彈出時才標記」策略，$w$ 會在從 $b$ 探索時最先被彈出並造訪（符合真正的深度優先順序），之後堆疊底部的舊副本彈出時因 `visited[w]` 已為 `true` 而直接略過。

**虛擬碼：**

```text
Algorithm DFS-search(G, s)
Input: 以相鄰串列表示的圖 G = (V, E)，起始頂點 s ∈ V
Output: 依深度優先順序走訪所有由 s 可達的頂點

    for each vertex v ∈ V do
        visited[v] <- false
    end for

    initStack(S)
    push(S, s)

    while not isEmpty(S) do
        u <- top(S)
        pop(S)

        if visited[u] == false then
            visited[u] <- true
            visit(u)    // 輸出或處理頂點 u

            // 若欲依相鄰串列原本順序走訪，可將鄰居反序推入
            for each vertex v ∈ Adj[u] (in reverse order) do
                if visited[v] == false then
                    push(S, v)
                end if
            end for
        end if
    end while
```

**複雜度分析：**

- **時間複雜度**：
  - 初始化 `visited` 陣列需 $O(|V|)$。
  - 每個頂點 $u$ 最多只會進入 `if visited[u] == false` 分支一次，因此其相鄰串列 `Adj[u]` 最多被掃描一次。
  - 每筆相鄰串列項目 $(u, v)$ 至多觸發一次 `push(S, v)`，故整個過程的 `push`、`top` 與 `pop` 次數皆為 $O(|V| + |E|)$，且單次堆疊操作均為 $O(1)$。
  - 總時間複雜度為 $O(|V| + |E|)$。
- **空間複雜度**：
  - `visited` 陣列佔用 $O(|V|)$。
  - 由於同一尚未造訪的頂點可能透過不同邊被重複推入堆疊，堆疊大小最壞為 $O(1+|E|)$。
  - 總額外空間複雜度為 $O(|V| + |E|)$。（若改為於堆疊中儲存「頂點與目前相鄰串列迭代器」配對，則可進一步壓縮至 $O(|V|)$。）

## 答案

以 `visited` 陣列搭配顯式堆疊 `S` 實作 `DFS-search(G, s)`：初始化後執行 `push(S, s)`，於 `while not isEmpty(S)` 迴圈內以 `u <- top(S); pop(S)` 取出頂點；若 `u` 尚未造訪，則標記 `visited[u] <- true`、處理 `u`，並將 `Adj[u]` 中尚未造訪的鄰居（反序）依序 `push` 進堆疊。時間與空間複雜度皆為 $O(|V| + |E|)$。

## 常見錯誤

- **在 `push` 時就標記 `visited[v] = true`**：此作法雖仍能走訪全部可達頂點，但會使較早被發現的鄰居鎖死在較淺層而無法在深層優先被展開，產生的走訪序列可能不是任何合法的深度優先搜尋樹順序。
- **彈出頂點後未再次檢查 `visited[u]`**：因同一個頂點可能被多個鄰居推入堆疊多次，若彈出時不檢查 `visited[u]`，同一個頂點與其相鄰串列會被重複處理，導致輸出重複且時間複雜度惡化。
- **忽略圖可能不連通的情況**：`DFS-search(G, s)` 僅走訪從 $s$ 出發可抵達的頂點；若題目要求走訪整張不連通圖的所有頂點，必須在外層再加一層迴圈對所有未造訪頂點逐一呼叫。
