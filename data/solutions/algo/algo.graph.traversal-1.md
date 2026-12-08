---
id: algo.graph.traversal-1
topic: algo.graph.traversal
source: 臺灣師範大學 113 學年度 碩士班招生考試 軟體基礎 第 13(c) 題（5 分）
---

## 題目

在無向圖 $G=(V,E)$ 中，$V$ 為頂點集合，$E$ 為邊集合。若 $G$能將所有頂點分割為兩個互斥子集 $X$ 與 $Y$，使得每一條邊的兩個端點都分別落在 $X$ 與 $Y$ 中，則稱 $G$ 為二分圖（bipartite graph）。請設計一個使用深度優先搜尋（Depth-First Search, DFS）的演算法，判斷任意給定的無向圖 $G = (V, E)$（可能不連通）是否為二分圖，並分析其時間與空間複雜度。

## 解答

**演算法原理（二著色定理）：**

圖論基本定理指出：一個無向圖是二分圖，若且唯若它可以進行合法的 **2-著色（2-coloring）**（即將每個頂點塗上顏色 $0$ 或顏色 $1$，使任意相鄰兩頂點顏色相異，亦等價於圖中不含奇數長度的環）。

利用深度優先搜尋進行 2-著色：
- 維護陣列 `color[v]`，初始全部設為 `-1`（代表尚未造訪／尚未著色）。
- 由於圖 $G$ 可能包含多個連通元件，外層須掃描所有頂點 $v \in V$；每當遇見未著色頂點，令其顏色為 `0` 並啟動 `DFS`。
- 在 `DFS(u)` 中，對每個鄰居 $w \in \text{Adj}[u]$：
  - 若 `color[w] == -1`：賦予相反顏色 `color[w] <- 1 - color[u]`，並遞迴呼叫 `DFS(w)`；若遞迴回傳 `false`，則立即回傳 `false`。
  - 若 `color[w] == color[u]`：發現同一條邊的兩端顏色相同（形成奇環衝突），回傳 `false`。
- 若所有連通元件皆順利著色而無衝突，則回傳 `true`（此時 $X = \{v \mid \text{color}[v] = 0\}$ 與 $Y = \{v \mid \text{color}[v] = 1\}$ 即為合法的二分劃分）。

**虛擬碼：**

```text
Algorithm IsBipartiteDFS(G = (V, E))
Input: 以相鄰串列表示的無向圖 G = (V, E)
Output: 若 G 為二分圖回傳 true，否則回傳 false

    for each vertex v ∈ V do
        color[v] <- -1      // -1 表示未著色
    end for

    for each vertex v ∈ V do
        if color[v] == -1 then
            color[v] <- 0
            if DFS-Color(G, v, color) == false then
                return false
            end if
        end if
    end for

    return true

Function DFS-Color(G, u, color)
    for each vertex w ∈ Adj[u] do
        if color[w] == -1 then
            color[w] <- 1 - color[u]
            if DFS-Color(G, w, color) == false then
                return false
            end if
        else if color[w] == color[u] then
            return false    // 發現相鄰同色頂點，非二分圖
        end if
    end for
    return true
```

**正確性與複雜度分析：**

- **正確性**：在每個連通元件中，第一個頂點的顏色一旦固定，其餘頂點透過樹邊的顏色即唯一決定（交替為 $0$ 與 $1$）。若所有非樹邊（回邊）皆連接異色端點，則著色方案定義出合法的二分劃分 $(X, Y)$；反之若出現某條邊 $(u, w)$ 兩端同色，則 $u$ 與 $w$ 在 DFS 樹中的路徑長度必為偶數，加上邊 $(u, w)$ 即形成奇數長度的環，圖必非二分圖。
- **時間複雜度**：每個頂點最多被著色並呼叫 `DFS-Color` 一次，每條無向邊 $(u, w)$ 最多被雙向檢查各一次，因此總時間複雜度為 $O(|V| + |E|)$。
- **空間複雜度**：`color` 陣列佔用 $O(|V|)$，遞迴呼叫堆疊深度最壞為 $O(|V|)$，總額外空間複雜度為 $O(|V|)$。

## 答案

透過 DFS 進行 2-著色（如上虛擬碼）：對每個未著色的連通元件起點著色 `0`，DFS 遞迴時將未造訪鄰居著相反色 `1 - color[u]`，若遇見已著色且與當前頂點同色的鄰居立即回傳 `false`；全部無衝突則回傳 `true`。時間複雜度為 $O(|V| + |E|)$，額外空間複雜度為 $O(|V|)$。

## 常見錯誤

- **只從單一頂點啟動 DFS**：若圖 $G$ 不連通，只從第一個頂點做一次 DFS 會漏檢其他連通元件，可能錯過存在於另一元件中的奇環而誤判為二分圖。
- **遇見已造訪的異色鄰居也回傳 `false`**：只有當已造訪鄰居與當前頂點**同色**（`color[w] == color[u]`）才代表衝突；若為異色（偶環或父節點回邊），屬於合法二分邊，應繼續檢查其他鄰居而非回傳 `false`。
- **遞迴呼叫沒有向上傳遞 `false` 結果**：呼叫 `DFS-Color(G, w, color)` 後若沒有檢查其回傳值並立即返回 `false`，深層偵測到的衝突會被忽略。
