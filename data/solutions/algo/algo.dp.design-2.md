---
id: algo.dp.design-2
topic: algo.dp.design
source: 政治大學 110 學年度 碩士班招生考試 資料結構及演算法 第 5 題（15 分）
---

## 題目

在無向圖 $G = (V, E)$ 中，若頂點子集 $I \subseteq V$ 滿足其中任意兩個頂點 $u, v \in I$ 皆不相鄰（即 $\{u, v\} \notin E$），則稱 $I$ 為 $G$ 的一個獨立集（independent set）。當輸入圖為一棵樹 $T = (V, E)$ 時，請設計一個動態規劃（dynamic programming）演算法以找出樹 $T$ 中的最大獨立集（頂點數最多的獨立集），說明高階設計想法、遞迴關係式、解的還原方式與時間複雜度。

## 解答

**核心想法（樹狀動態規劃，Tree Dynamic Programming, Tree DP）：**

樹具有無環與階層化的子樹獨立性：任意選定一個頂點 $r \in V$ 作為樹根，將無根樹轉為有根樹後，對任一頂點 $u$ 而言，一旦決定「是否選取 $u$ 加入獨立集」，其各個子節點 $v \in \text{Children}(u)$ 所領導的子樹 $T_v$ 之間便完全沒有邊相連，各自的子問題互不干擾，滿足最佳子結構性質。

**狀態定義：**

對樹中每個頂點 $u \in V$，定義兩個動態規劃狀態值（皆針對以 $u$ 為根的子樹 $T_u$）：
- $\text{in}[u]$：在子樹 $T_u$ 中，**必須選取 $u$** 時能構成的最大獨立集大小。
- $\text{out}[u]$：在子樹 $T_u$ 中，**不選取 $u$** 時能構成的最大獨立集大小。

**基底條件與轉移方程：**

1. **基底條件（葉節點 $u$，即 $\text{Children}(u) = \emptyset$）**：
   $$\text{in}[u] = 1, \qquad \text{out}[u] = 0$$

2. **狀態轉移（非葉節點 $u$）**：
   - **選取 $u$**：因 $u$ 與所有直接子節點相鄰，故所有子節點 $v \in \text{Children}(u)$ 皆**不可選取**，每棵子樹 $T_v$ 只能取 $\text{out}[v]$：
     $$\text{in}[u] = 1 + \sum_{v \in \text{Children}(u)} \text{out}[v]$$
   - **不選取 $u$**：每個子節點 $v \in \text{Children}(u)$ 可各自獨立決定選或不選，取較大者即可：
     $$\text{out}[u] = \sum_{v \in \text{Children}(u)} \max\bigl(\text{in}[v],\; \text{out}[v]\bigr)$$

3. **全域最佳值**：
   $$\text{OPT} = \max\bigl(\text{in}[r],\; \text{out}[r]\bigr)$$

**演算法虛擬碼（以深度優先搜尋（Depth-First Search, DFS）後序計算、前序還原）：**

```text
Algorithm TreeMaxIndependentSet(T = (V, E))
    任選一點 r ∈ V 作為樹根，以 r 建立有根樹（對每個 u 記錄 Children(u)）
    ComputeDP(r)
    I <- ∅
    if in[r] >= out[r] then
        Reconstruct(r, true, I)
    else
        Reconstruct(r, false, I)
    end if
    return I

Procedure ComputeDP(u)
    in[u] <- 1
    out[u] <- 0
    for each v ∈ Children(u) do
        ComputeDP(v)
        in[u] <- in[u] + out[v]
        out[u] <- out[u] + max(in[v], out[v])
    end for

Procedure Reconstruct(u, take_u, I)
    if take_u == true then
        I <- I ∪ {u}
        for each v ∈ Children(u) do
            Reconstruct(v, false, I)
        end for
    else
        for each v ∈ Children(u) do
            Reconstruct(v, (in[v] >= out[v]), I)
        end for
    end if
```

**複雜度分析（設 $n = |V|$，樹的邊數 $|E| = n - 1$）：**

- **時間複雜度**：定根、`ComputeDP`（後序走訪）與 `Reconstruct`（前序走訪）各走訪每個頂點與每條樹邊恰好常數次，每次運算皆為 $O(1)$，總時間複雜度為 $\Theta(n)$。
- **空間複雜度**：儲存 `in`、`out` 陣列與遞迴呼叫堆疊共需 $\Theta(n)$。

## 答案

任選頂點 $r$ 定根，對每個頂點 $u$ 定義子樹 $T_u$ 含 $u$ 與不含 $u$ 的最大獨立集大小 $\text{in}[u]$ 與 $\text{out}[u]$，透過後序走訪由下而上計算：

$$\text{in}[u] = 1 + \sum_{v \in \text{Children}(u)} \text{out}[v], \qquad \text{out}[u] = \sum_{v \in \text{Children}(u)} \max\bigl(\text{in}[v],\; \text{out}[v]\bigr)$$

最大獨立集大小為 $\max(\text{in}[r], \text{out}[r])$，再由樹根前序回溯還原頂點集合 $I$。時間與空間複雜度皆為 $\Theta(|V|)$。

## 常見錯誤

- **只用二分著色（依深度奇偶分層）取較大一層**：樹雖然是二分圖，但最大獨立集未必全落在同一個奇偶層（例如兩個葉節點分別在深度 $1$ 與深度 $2$ 卻不相鄰，可以同時選取）；必須以動態規劃求解。
- **選取 $u$ 時誤跳去加孫節點的 $\max$ 卻未處理好空孫節點或漏掉邏輯**：雖可改寫為單一陣列 $dp[u] = \max\bigl(1 + \sum_{w \in \text{Grandchildren}(u)} dp[w],\; \sum_{v \in \text{Children}(u)} dp[v]\bigr)$，但拆成 $\text{in}[u]$ 與 $\text{out}[u]$ 雙狀態更直觀、不易重複存取子節點，且還原集合時邏輯最清楚。
- **轉移無根樹時未避開父節點**：以無向相鄰串列做 DFS 時，必須傳入 `parent` 參數並跳過 `v == parent`，否則會發生無窮遞迴。
