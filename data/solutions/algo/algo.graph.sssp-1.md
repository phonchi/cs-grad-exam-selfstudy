---
id: algo.graph.sssp-1
topic: algo.graph.sssp
source: 臺灣大學 107 學年度 碩士班招生考試 資料結構與演算法 第 VI(b)(2) 題（10 分）
---

## 題目

某校園路網以無向圖 $G = (V, E)$ 表示，其中頂點 $v_i \in V$ 代表建築物，每條邊 $e_{ij} = \{v_i, v_j\} \in E$ 代表連接 $v_i$ 與 $v_j$ 的道路，並附有正權重 $w_{ij} > 0$，代表沿該道路通行一次所需的時間（假設每條道路的通行時間與選定的單行方向無關）。現在規定所有道路皆須規劃為單行道（即每條邊必須指定唯一方向 $v_i \to v_j$ 或 $v_j \to v_i$），給定起點建築 $v_a$ 與終點建築 $v_b$（已知在無向圖 $G$ 中 $v_b$ 可由 $v_a$ 抵達），且各邊權重可能互不相同。請設計一個高效率的演算法來決定 $G$ 中所有道路的方向，使得從 $v_a$ 前往 $v_b$ 所需的最短通行時間最小，並分析演算法的時間複雜度。

## 解答

**問題等價性觀察：**

1. 任何將 $G$ 的所有邊定向後所得的有向圖 $\vec{G}$ 中，每一條從 $v_a$ 到 $v_b$ 的有向簡單路徑，在原無向圖 $G$ 中都對應一條總權重完全相同的無向簡單路徑。因此，任何定向方案所能達成的最短通行時間都不可能小於原無向圖 $G$ 中 $v_a$ 到 $v_b$ 的最短路徑長度 $d_G(v_a, v_b)$。
2. 反之，設 $P^* = (v_a = u_0, u_1, \dots, u_k = v_b)$ 為無向圖 $G$ 中一條從 $v_a$ 到 $v_b$ 的最短簡單路徑。由於簡單路徑不會重複經過同一條邊，我們可以直接將 $P^*$ 上的每一條邊 $\{u_t, u_{t+1}\}$ 定向為 $u_t \to u_{t+1}$（$0 \le t < k$），其餘不在 $P^*$ 上的邊則任意指定方向。在此定向方案下，$P^*$ 成為一條合法的有向路徑，通行時間恰好等於下界 $d_G(v_a, v_b)$，故必為最佳解。

**演算法設計（Dijkstra 演算法）：**

由於所有邊權重皆嚴格大於 $0$（$w_{ij} > 0$），可對無向圖 $G$（將每條無向邊視為雙向邊權皆為 $w_{ij}$）執行 Dijkstra 單源最短路徑演算法，並以優先佇列（priority queue）維護候選頂點。`NIL` 代表無前驅。

```text
Algorithm OrientRoadsMinTime(G = (V, E, w), v_a, v_b)
    for each v ∈ V do
        dist[v] <- ∞
        pred[v] <- NIL
    end for
    dist[v_a] <- 0
    建構最小優先佇列 Q，將所有 v ∈ V 以 dist[v] 為鍵值插入

    while Q ≠ ∅ do
        u <- Extract-Min(Q)
        if u == v_b then
            break   // 已確定 v_b 的最短路徑，可提前終止
        end if
        for each neighbor v of u with edge weight w(u, v) do
            if dist[u] + w(u, v) < dist[v] then
                dist[v] <- dist[u] + w(u, v)
                pred[v] <- u
                Decrease-Key(Q, v, dist[v])
            end if
        end for
    end while

    // 回溯最短路徑並設定邊方向
    curr <- v_b
    while pred[curr] ≠ NIL do
        將邊 {pred[curr], curr} 的方向設為 pred[curr] -> curr
        curr <- pred[curr]
    end while

    for each 尚未設定方向的邊 {x, y} ∈ E do
        任意指定方向（例如由編號較小者指向較大者）
    end for
```

**正確性說明：**

- 所有邊權重為正，Dijkstra 演算法保證在頂點 $v_b$ 從最小優先佇列彈出時，`dist[v_b]` 即為無向圖 $G$ 中 $v_a$ 至 $v_b$ 的真正最短距離，且由 `pred` 回溯所得路徑 $P^*$ 不含環（為簡單路徑），因此同一條邊絕不會被要求同時指定兩個相反方向。
- 依上述方向設定後，從 $v_a$ 到 $v_b$ 的最短有向路徑權重達到理論下界 $d_G(v_a, v_b)$。

**時間複雜度分析（設 $|V|$ 為頂點數、$|E|$ 為邊數，採相鄰串列儲存圖）：**

- 初始化 `dist` 與 `pred` 陣列：$O(|V|)$。
- Dijkstra 演算法最多執行 $|V|$ 次 `Extract-Min` 與至多 $2|E|$ 次 `Decrease-Key`：
  - 若優先佇列以**二元最小堆積（binary min-heap）**實作，每次操作為 $O(\log |V|)$，耗時 $O\bigl((|V| + |E|)\log |V|\bigr)$（在連通圖中 $|E| \ge |V| - 1$，可簡寫為 $O(|E|\log |V|)$）。
  - 若以**費氏堆積（Fibonacci heap）**實作，`Decrease-Key` 均攤為 $O(1)$、`Extract-Min` 均攤為 $O(\log |V|)$，耗時 $O(|E| + |V|\log |V|)$。
- 回溯最短路徑與指定所有邊的方向：$O(|V| + |E|)$。
- 因此總時間複雜度為 $O\bigl((|V| + |E|)\log |V|\bigr)$（二元堆積）或 $O(|E| + |V|\log |V|)$（費氏堆積）。

## 答案

將無向圖 $G$ 視為雙向正權圖，從 $v_a$ 執行 Dijkstra 演算法求出到 $v_b$ 的最短路徑 $P^*$，將 $P^*$ 上所有邊順著 $v_a \leadsto v_b$ 方向定向，其餘非路徑邊任意定向即可。使用相鄰串列搭配二元最小堆積的時間複雜度為 $O\bigl((|V| + |E|)\log |V|\bigr)$（搭配費氏堆積可達 $O(|E| + |V|\log |V|)$）。

## 常見錯誤

- **誤用廣度優先搜尋（Breadth-First Search, BFS）求解**：BFS 僅在所有邊權重相同時才能找出最短路徑；當邊權重不同時，邊數最少的路徑總權重未必最小，可用 Dijkstra 演算法處理正邊權。
- **忽略「剩餘非路徑邊也要決定方向」**：題目要求決定 $G$ 中所有道路的方向；雖然非路徑邊的方向不影響 $v_a$ 到 $v_b$ 的最佳值，演算法中仍應明確交代對剩餘邊任意定向。
- **擔心最短路徑會對同一條邊指定相反方向**：因為所有邊權重皆大於 $0$，最短路徑必為簡單路徑，不會重複經過同一條邊，不會發生方向衝突。
