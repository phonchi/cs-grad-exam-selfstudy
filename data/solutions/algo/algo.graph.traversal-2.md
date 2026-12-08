---
id: algo.graph.traversal-2
topic: algo.graph.traversal
source: 政治大學 110 學年度 碩士班招生考試 資料結構及演算法 第 7 題（15 分）
---

## 題目

設計一個多項式時間演算法解決下列問題：
- **輸入**：一個含有 $n$ 個頂點的簡單無向圖 $G = (V, E)$（假設無自迴圈與重邊，$V$ 為頂點集合，$E$ 為邊集合）。
- **輸出**：若 $G$ 中存在長度不超過 $n/2$ 的簡單環（即包含至少 $3$ 個、至多 $\lfloor n/2 \rfloor$ 個頂點的環），輸出 `"Yes"`；否則輸出 `"No"`。

請說明演算法的核心想法、步驟，並分析為何其執行時間為多項式時間。

## 解答

**核心想法（計算圖的圍長 Girth）：**

判斷圖 $G$ 是否存在長度不超過 $n/2$ 的簡單環，完全等價於求出圖 $G$ 中**最短環的長度（即圍長 $g(G)$）**，再檢查是否滿足 $g(G) \le \lfloor n/2 \rfloor$（若圖無環則 $g(G) = \infty$）。

我們可以透過「以每個頂點 $s \in V$ 為起點各執行一次廣度優先搜尋（Breadth-First Search, BFS）」來精確求得無向圖的圍長 $g(G)$：

1. 從起點 $s$ 執行 BFS，記錄每個可達頂點 $v$ 到 $s$ 的最短距離 `dist[v]` 與在 BFS 樹中的父節點 `parent[v]`。
2. 當從佇列取出頂點 $u$ 並檢視其鄰居 $v \in \text{Adj}[u]$ 時：
   - 若 $v$ 尚未造訪：設定 `dist[v] <- dist[u] + 1`、`parent[v] <- u` 並加入佇列。
   - 若 $v$ **已經造訪過**且 $v \neq \text{parent}[u]$：表示邊 $(u, v)$ 是一條非樹邊，它與 BFS 樹中從 $s$ 到 $u$、$s$ 到 $v$ 的兩條路徑共同構成一個閉合迴路，產生一個候選環長上界 `dist[u] + dist[v] + 1`，並據此更新全域最小環長 `min_cycle`。

虛擬碼用 `NIL` 表示沒有父節點。

```text
Algorithm HasShortCycle(G = (V, E))
    n <- |V|
    min_cycle <- ∞

    for each source s ∈ V do
        for each v ∈ V do
            dist[v] <- ∞
            parent[v] <- NIL
        end for

        dist[s] <- 0
        Q <- empty queue
        Enqueue(Q, s)

        while Q ≠ ∅ do
            u <- Dequeue(Q)
            for each v ∈ Adj[u] do
                if dist[v] == ∞ then
                    dist[v] <- dist[u] + 1
                    parent[v] <- u
                    Enqueue(Q, v)
                else if parent[u] ≠ v then
                    min_cycle <- min(min_cycle, dist[u] + dist[v] + 1)
                end if
            end for
        end while
    end for

    if min_cycle ≤ n / 2 then
        return "Yes"
    else
        return "No"
    end if
```

**正確性證明：**

1. **上界合法性（$\text{min\_cycle} \ge g(G)$）**：
   - 每當發現已造訪頂點 $v \neq \text{parent}[u]$（搜尋樹的一條邊只會在發現子節點與掃回父節點時被檢視，這兩種情況都不會產生候選值），令 $w$ 為 $u$ 與 $v$ 在 BFS 樹中的最低共同祖先（Lowest Common Ancestor, LCA）。
   - 由 $w$ 到 $u$ 的樹路徑、邊 $(u, v)$ 與 $v$ 回到 $w$ 的樹路徑，因路徑在 $w$ 之後完全不相交，構成一條**簡單環**，其長度為：
     $$(\text{dist}[u] - \text{dist}[w]) + (\text{dist}[v] - \text{dist}[w]) + 1 = \text{dist}[u] + \text{dist}[v] + 1 - 2\,\text{dist}[w] \le \text{dist}[u] + \text{dist}[v] + 1$$
   - 故每次更新的候選值必大於或等於某條簡單環的長度，進而必 $\ge g(G)$。

2. **精確達成最短環長**：取長度 $g=g(G)$ 的最短環，以環上一點為廣度優先搜尋的起點 $s$。環上至少有一條邊 $(u,v)$ 不在搜尋樹內，因為搜尋樹無環。沿環從 $s$ 到 $u$、$v$ 的較短距離之和至多為 $g-1$。廣度優先搜尋求得的距離不大於這兩個沿環的距離，因此這條非樹邊產生的候選值 $\text{dist}[u]+\text{dist}[v]+1$ 至多為 $g$。結合前一個方向，最小候選值恰為 $g$。

**多項式時間複雜度分析：**

設 $|V| = n$、$|E| = m$。
- 單次以 $s$ 為起點的 BFS 最多走訪每個頂點與每條邊各一次，時間複雜度為 $O(n + m)$。
- 外層迴圈對所有 $n$ 個頂點各執行一次 BFS，總時間複雜度為：
  $$O\bigl(n(n + m)\bigr)$$
- 因為簡單無向圖的邊數滿足 $m \le \binom{n}{2} = O(n^2)$，總執行時間最壞為 $O(n^3)$，屬於輸入規模的多項式時間。

## 答案

對每個頂點 $s \in V$ 各執行一次 BFS，於展開頂點 $u$ 遇到已造訪且非 `parent[u]` 的鄰居 $v$ 時，以 `dist[u] + dist[v] + 1` 更新最短環長 `min_cycle`；全部完成後若 `min_cycle <= n / 2` 輸出 `"Yes"`，否則輸出 `"No"`。總時間複雜度為 $O(|V|(|V| + |E|)) = O(n^3)$，為多項式時間演算法。

## 常見錯誤

- **只執行一次深度優先搜尋（Depth-First Search, DFS） 並用深度差計算環長**：DFS 樹的路徑未必是最短路徑，單次 DFS 遇到回邊時算出的環長可能遠大於真正的最短環（例如可能算出長度大於 $n/2$ 的大環而漏掉長度 $\le n/2$ 的短環）。
- **只從單一頂點執行一次 BFS**：若起點 $s$ 不在最短環 $C^*$ 上，從 $s$ 到 $C^*$ 的距離會被重複計算（即 $2\,\text{dist}[w] > 0$），導致 `dist[u] + dist[v] + 1` 高估真實環長；必須以所有頂點輪流當起點才能確保 $s$ 落在最短環上。
- **忘記排除無向邊回到父節點的情況**：在無向圖中，若未判斷 `parent[u] != v`，由 $u$ 沿原路看回 `parent[u]` 會將單條無向邊誤判成環長 `dist[u] + dist[parent[u]] + 1` 的假環。
