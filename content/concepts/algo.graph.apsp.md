---
topic: algo.graph.apsp
---

## 白話導讀

想知道每兩個城市之間的最短距離，可以逐一開放轉運站。一開始只准直達；接著准許在 1 號城市轉車，再准許 1、2 號，一路放寬到全部。這就是 Floyd-Warshall。

例如 $1\to3$ 直達要 11，$1\to2$ 要 4，$2\to3$ 要 2。開放 2 號轉運時，比較 11 和 $4+2=6$，改成 6。每開放一站，就把整張表檢查一遍。邊很少時可改用 Johnson：只要沒有負權環，就能把邊權調成非負，再從每個點各跑一次 Dijkstra。

## 名詞解釋

- 全點對最短路徑（APSP）＝求每一對起點和終點之間的最短距離
- 中繼頂點（intermediate vertex）＝路徑中間經過的點，不含起點和終點
- $d_{ij}^{(k)}$＝只准用 1 到 $k$ 號點轉運時，$i$ 到 $j$ 的最短距離
- 負權環（negative cycle）＝繞一圈總和小於 0 的環，一直繞就越來越短
- 前驅矩陣 $\pi$＝記下路徑上終點的前一站，用來倒推整條路
- Bellman-Ford＝允許負邊的單源最短路徑演算法，也能發現從起點走得到的負權環
- Dijkstra＝邊權都不是負數時用的單源最短路徑演算法
- 勢能 $h(v)$（potential）＝Johnson 給每個點的一個數，用來把邊權調成非負
- 稀疏圖、稠密圖＝邊很少的圖、邊數接近頂點數平方的圖

## 核心觀念

- 在 $G=(V,E)$ 中，$V$ 是頂點集合，$E$ 是邊集合。頂點編號為 $1,\ldots,n$，其中 $n=|V|$。若 $i$ 無法到達 $j$，距離記為 $+\infty$；允許從 $i$ 到自身走零條邊，這條路的權重為 $0$。
- 全點對最短路徑（All-Pairs Shortest Paths，APSP）問題要求在帶權重有向圖 $G = (V, E)$ 上，求每一對頂點 $(i, j)$ 之間的最短路徑距離 $\delta(i, j)$ 與對應路徑；兩大經典演算法為動態規劃導向的 Floyd-Warshall 演算法與適合稀疏圖的 Johnson 演算法。
- Floyd-Warshall 演算法定義子問題 $d_{ij}^{(k)}$ 為「從 $i$ 到 $j$ 且所有中繼頂點（不含端點 $i, j$）僅限取自集合 $\{1, 2, \dots, k\}$ 的最短走法權重」；時間複雜度恆為 $\Theta(|V|^3)$，允許負權邊但不允許負權環，且可直接原地更新單一二維矩陣使空間複雜度降至 $\Theta(|V|^2)$。
- Johnson 演算法結合 Bellman-Ford 與 Dijkstra 來高效處理含負權邊的**稀疏圖**：先新增一個虛擬源點 $s$ 連向所有原頂點（邊權皆為 $0$），執行一次 Bellman-Ford 偵測負環並求得各點勢能值 $h(v) = \delta(s, v)$；再透過勢能函數將每條邊重賦權為非負值，最後對每個頂點各執行一次 Dijkstra，還原真實最短距離。
- Johnson 重賦權的核心數學性質是「路徑頭尾相消（telescoping）」：對任意路徑 $p = \langle v_0, v_1, \dots, v_k \rangle$，重賦權後的路徑總權重 $\hat{w}(p) = w(p) + h(v_0) - h(v_k)$，偏移量僅取決於起點與終點而與路徑邊數無關，因此完全保留每對頂點間的最短路徑集合。
- 偵測負權環的方法：Floyd-Warshall 結束後檢查主對角線是否存在 $d_{ii} < 0$；Johnson 演算法則在第一階段執行 Bellman-Ford 時直接回報負權環。

## 必背公式與結論

- Floyd-Warshall 狀態轉移方程式與前驅矩陣更新（設頂點編號 $1 \dots n$，$|V| = n$）：
  - 設 $w(i,j)$ 為 $i$ 到 $j$ 的最小直接邊權，無邊時設為 $+\infty$。初始 $d_{ij}^{(0)}=w(i,j)$（$i\ne j$），$d_{ii}^{(0)}=\min(0,w(i,i))$。
  - 遞迴式（對 $k = 1, 2, \dots, n$ 依序更新所有 $i, j$）：
    $$d_{ij}^{(k)} = \min\left(d_{ij}^{(k-1)},\; d_{ik}^{(k-1)} + d_{kj}^{(k-1)}\right)$$
  - 前驅矩陣 $\pi_{ij}$（存 $i \to j$ 最短路徑上 $j$ 的前一個頂點）：初始 $\pi_{ij}^{(0)} = i$（若 $i \neq j$ 且 $(i,j) \in E$），其餘為空值；當 $d_{ik}^{(k-1)} + d_{kj}^{(k-1)} < d_{ij}^{(k-1)}$ 時更新 $\pi_{ij}^{(k)} = \pi_{kj}^{(k-1)}$。
- Johnson 演算法重賦權與距離還原公式（設 $h(v) = \delta(s, v)$ 為增廣源點 $s$ 的 Bellman-Ford 最短距離）：
  - 重賦權邊權：
    $$\hat{w}(u, v) = w(u, v) + h(u) - h(v) \ge 0$$
    （非負性由三角不等式 $h(v) \le h(u) + w(u, v)$ 直接保證。）
  - 距離還原（設 $\hat{\delta}(u, v)$ 為重權重圖上 Dijkstra 求得的距離）：
    $$\delta(u, v) = \hat{\delta}(u, v) - h(u) + h(v)$$
- APSP 演算法時間與空間複雜度比較（設 $|V|$ 為頂點數，$|E|$ 為邊數）：

| 演算法 | 適用圖與邊權 | 時間複雜度 | 空間複雜度 |
| :--- | :--- | :--- | :--- |
| Floyd-Warshall | 稠密圖，允許負權（無負環） | $\Theta(\lvert V\rvert^3)$ | $\Theta(\lvert V\rvert^2)$（原地更新） |
| Johnson（二元堆積版） | 稀疏圖，允許負權（無負環） | $O(\lvert V\rvert(\lvert V\rvert+\lvert E\rvert)\log \lvert V\rvert)$ | $\Theta(\lvert V\rvert^2)$（存輸出表） |
| Johnson（費氏堆積版） | 稀疏圖，允許負權（無負環） | $O(\lvert V\rvert^2 \log \lvert V\rvert + \lvert V\rvert\lvert E\rvert)$ | $\Theta(\lvert V\rvert^2)$ |
| 重複執行 $\lvert V\rvert$ 次 Bellman-Ford | 允許負權（無負環） | $O(\lvert V\rvert^2(1+\lvert E\rvert))$ | $\Theta(\lvert V\rvert^2)$ |

## 易混淆

- Floyd-Warshall 迴圈順序「`k` 在最外層」和「`i, j` 在最外層」的差別在：`k` 代表允許使用的中繼點上限，必須放在最外層以確保計算 $d_{ij}^{(k)}$ 時 $d_{ik}^{(k-1)}$ 與 $d_{kj}^{(k-1)}$ 皆已就緒；若把 `k` 放內層會遺漏經過大編號中繼點的多跳路徑而求出錯誤結果。
- Floyd-Warshall 原地更新（不開第 $k$ 維）安全性的差別在：在無負權環前提下，$d_{ik}^{(k)} = d_{ik}^{(k-1)}$ 且 $d_{kj}^{(k)} = d_{kj}^{(k-1)}$（因重複經過 $k$ 只會形成非負環而不縮短距離），故第 $k$ 輪中第 $k$ 列與第 $k$ 行數值不會改變，直接在同一個 $n \times n$ 矩陣覆寫完全正確。
- Johnson「勢能重賦權」和「全邊同加常數」消除負權的差別在：全邊同加常數 $c$ 會讓邊數多的路徑被多加好幾次 $c$，從而扭曲最短路徑；Johnson 用 $\hat{w}(u, v) = w(u, v) + h(u) - h(v)$ 使所有中繼節點的 $-h(v_m) + h(v_m)$ 精確抵銷，只留頭尾常數差 $h(u) - h(v)$，故絕對不改變任何兩點間的最短路徑。
- 選擇 Floyd-Warshall 和 Johnson 演算法效率的差別在：當圖為稀疏圖（如 $|E| = O(|V|)$ 或 $|E| = o(|V|^2 / \log |V|)$）時，Johnson（二元堆積 $O(|V|(|V|+|E|)\log |V|)$、費氏堆積 $O(|V|^2 \log |V| + |V||E|)$）漸近快於 Floyd-Warshall 的 $\Theta(|V|^3)$；當圖為稠密圖（$|E| = \Theta(|V|^2)$）時，Floyd-Warshall 的 $\Theta(|V|^3)$ 與費氏堆積版 Johnson 的時間上界同階。

## 考前速查

- **手算 Floyd-Warshall 第 $k$ 輪距離與前驅矩陣**　第 $k$ 輪時先圈出上一輪矩陣的第 $k$ 列與第 $k$ 行（無負權環時這兩條數值本輪不變）；再只針對「第 $k$ 行值有限的列 $i$」與「第 $k$ 列值有限的行 $j$」交會格檢查 $d[i][k] + d[k][j] < d[i][j]$，若更小則更新 $d[i][j]$ 並把 $\pi[i][j]$ 改成 $\pi[k][j]$；特別注意題目要求「僅算第一輪 $D^{(1)}$」時只允許經過頂點 $1$。
- **逐步執行 Johnson 演算法**　(1) 新增頂點 $s$ 連向全部 $|V|$ 點、權重 $0$（圖變成 $|V|+1$ 點、$|E|+|V|$ 邊，故 Bellman-Ford 需執行 $|V|$ 次全邊鬆弛）；(2) 先檢查是否有負權環，有則停止。無負權環才記下每個原頂點的最短距離 $h(v)$（注意因有 $0$ 權邊故必有 $h(v) \le 0$）；(3) 用 $\hat{w}(u, v) = w(u, v) + h(u) - h(v)$ 重算所有邊權並檢驗全部 $\ge 0$；(4) 在重權重圖上從指定起點跑 Dijkstra 得 $\hat{\delta}(u, v)$；(5) 最後**務必記得**還原 $\delta(u, v) = \hat{\delta}(u, v) - h(u) + h(v)$。
- **由前驅矩陣 $\pi$ 重建最短路徑或抓錯**　欲找 $i$ 到 $j$ 的路徑，先確認 $d[i][j]$ 有限且不受負權環影響。由終點 $j$ 往前查 $\pi[i][j]$ 直到回到 $i$ 再反轉序列；檢查距離表錯誤時，對每條原邊 $(k,j)$ 檢驗 $d[i][j]\le d[i][k]+w(k,j)$ 與主對角線是否為 $0$。
- **說明 Johnson 為何先用 Bellman-Ford 而非 Dijkstra**　因為原圖含有負權邊，Dijkstra 在有負權邊時不保證求得正確最短距離，故必須先以允許負權的 Bellman-Ford 求出合法勢能函數 $h(v)$（同時偵測負權環），重賦權消除所有負權邊後才能安全套用 Dijkstra。
