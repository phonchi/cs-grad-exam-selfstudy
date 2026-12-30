## 複雜度分析
- time complexity | running time; runtime | 時間複雜度 | 執行時間 |  | algo.analysis.asymp
- space complexity |  | 空間複雜度 |  | 用多少記憶體；只算額外空間時叫 auxiliary space | algo.analysis.asymp
- asymptotic notation |  | 漸近符號 | 漸近記號 | $O$、$\Omega$、$\Theta$ 的總稱，只看 $n$ 很大時的量級 | algo.analysis.asymp
- big-O | O-notation; big-Oh; asymptotic upper bound | 大 O | 漸近上界 | 成長不會比它快，是「至多」；不等於最壞情況 | algo.analysis.asymp
- big-Omega | Ω-notation; asymptotic lower bound | 大 Omega | 漸近下界 | 成長不會比它慢，是「至少」 | algo.analysis.asymp
- big-Theta | Θ-notation; asymptotically tight bound | 大 Theta | 漸近緊界 | 上下都夾住，成長量級剛好相同 | algo.analysis.asymp
- upper bound |  | 上界 |  | 保證不會超過的值；問演算法時多指最壞要花多少 | algo.analysis.asymp
- worst case | worst-case | 最壞情況 | 最差情況 |  | algo.analysis.asymp
- average case | average-case | 平均情況 |  | 對所有輸入取平均，要先假設輸入怎麼分布 | algo.analysis.asymp
- amortized analysis | amortized cost; amortized time | 攤銷分析 | 均攤分析; 平攤分析 | 一連串操作的總成本除以次數；不是機率上的平均 | algo.analysis.amortized
- potential method |  | 位能法 | 勢能法 | 用一個位能函數記「存了多少」，攤銷成本＝實際成本＋位能變化 | algo.analysis.amortized
- lower bound |  | 下界 |  | 至少要花多少；比較排序最壞至少 $\Omega(n\log n)$ 次比較 | algo.analysis.lowerbound
- decision tree |  | 決策樹 | 判定樹 | 把每次比較畫成分岔，樹高就是最壞比較次數 | algo.analysis.lowerbound
- Introduction to Algorithms | CLRS | 《演算法導論》 | 陸：算法導論 | 最常被指定的演算法教科書；CLRS 是四位作者姓氏的第一個字母 | algo.analysis.asymp
- convolutional neural network | CNN | 卷積神經網路 | 陸：卷積神經網絡 | 用小視窗滑過資料、重複做加權相加的神經網路；考題多半只要數迴圈次數 | algo.analysis.asymp

## 分治與遞迴式
- divide and conquer | divide-and-conquer | 分治法 | 各個擊破法; 陸：分治算法 |  | algo.dc.divide
- recurrence | recurrence relation; recurrence equation | 遞迴式 | 遞迴關係式 |  | algo.analysis.recurrence
- master theorem | master method | 主定理 | 支配定理; 大師定理 | 解 $T(n)=aT(n/b)+f(n)$ 的公式，分三種情況 | algo.analysis.recurrence
- substitution method |  | 代換法 | 代入法 |  | algo.analysis.recurrence
- recursion tree | recursion-tree method | 遞迴樹 |  |  | algo.analysis.recurrence
- inversion |  | 逆序對 | 反序對 | 前面的數比後面大的一對；可用合併排序順便數 | algo.dc.divide
- selection problem | order statistic; k-th smallest | 選擇問題 | 順序統計量 | 找第 $k$ 小的元素，不必整個排序 | algo.dc.select
- median of medians |  | 中位數的中位數 |  | 五個一組取中位數，再取這些中位數的中位數當基準 | algo.dc.select
- fast Fourier transform | FFT | 快速傅立葉轉換 | 快速傅立葉變換; 陸：快速傅里葉變換 | 用分治在 $O(n\log n)$ 算出多項式在一組特殊點上的值，可加速多項式相乘 | algo.dc.divide

## 動態規劃
- dynamic programming | DP | 動態規劃 | 動態規畫 |  | algo.dp.design
- optimal substructure |  | 最佳子結構 | 最優子結構 |  | algo.dp.design
- overlapping subproblems |  | 重疊子問題 |  |  | algo.dp.design
- memoization | memoized | 記憶化 | 備忘錄法 |  | algo.dp.design
- bottom-up | tabulation | 由下而上 | 填表法 | 從最小的子問題開始，依序把表格填滿 | algo.dp.design
- subsequence |  | 子序列 |  | 刪掉一些元素、剩下的維持原順序，可以不連續 | algo.dp.sequence
- substring |  | 子字串 | 子串 | 一定要連續的一段；別和 subsequence 混淆 | algo.dp.sequence
- longest common subsequence | LCS | 最長共同子序列 | 陸：最長公共子序列 |  | algo.dp.sequence
- longest increasing subsequence | LIS | 最長遞增子序列 |  | 一個序列裡由小到大、最長的子序列 | algo.dp.sequence
- edit distance | Levenshtein distance | 編輯距離 |  | 用插入、刪除、取代把一個字串改成另一個的最少次數 | algo.dp.sequence
- 0/1 knapsack | 0-1 knapsack | 0/1 背包 | 0-1 背包 |  | algo.dp.knapsack
- pseudo-polynomial time | pseudo-polynomial | 偽多項式時間 | 擬多項式時間 | 時間是數值大小的多項式，不是輸入位元數的多項式 | algo.dp.knapsack
- matrix-chain multiplication | matrix chain multiplication; matrix-chain | 矩陣鏈乘 | 矩陣連乘 |  | algo.dp.interval

## 貪婪法
- greedy algorithm | greedy method | 貪婪法 | 貪心法 |  | algo.greedy.greedy
- greedy-choice property |  | 貪婪選擇性質 |  |  | algo.greedy.greedy
- activity selection | activity-selection problem; interval scheduling | 活動選擇 | 活動選擇問題 |  | algo.greedy.greedy
- exchange argument |  | 交換論證 |  |  | algo.greedy.greedy
- Huffman coding | Huffman code | 霍夫曼編碼 | 赫夫曼編碼; 陸：哈夫曼編碼 |  | algo.greedy.greedy
- prefix code | prefix-free code | 前綴碼 | 字首碼 |  | algo.greedy.greedy
- fractional knapsack |  | 分數背包 | 部分背包 | 物品可以切，按單位重量價值由高到低拿就最佳 | algo.greedy.greedy
- weighted path length | WPL; weighted external path length | 加權路徑長 | 陸：帶權路徑長度 | 每個葉的權重乘上它到根的距離，再全部相加；霍夫曼樹讓它最小 | algo.greedy.greedy

## 圖的走訪與生成樹
- topological sort | topological ordering; topological order | 拓樸排序 | 拓撲排序 |  | algo.graph.traversal
- directed acyclic graph | DAG | 有向無環圖 | 有向非循環圖 |  | algo.graph.traversal
- strongly connected component | SCC | 強連通元件 | 陸：強連通分量 |  | algo.graph.traversal
- articulation point | cut vertex | 關節點 | 割點; 切點 | 拿掉它，連通元件的數目會變多 | algo.graph.traversal
- bridge | cut edge | 橋 | 割邊 | 拿掉這條邊，連通元件的數目會變多 | algo.graph.traversal
- back edge |  | 回邊 | 後向邊 |  | algo.graph.traversal
- in-degree | indegree | 入度 | 內分支度 |  | algo.graph.traversal
- cycle | circuit | 環 | 迴路; 循環 | 繞回起點、中間頂點不重複的路徑 | algo.graph.traversal
- critical path |  | 關鍵路徑 | 要徑; 臨界路徑 | 工作排程圖裡最長的路徑，決定最短完工時間 | algo.graph.traversal
- spanning tree |  | 生成樹 | 擴張樹; 展開樹 |  | algo.graph.mst
- minimum spanning tree | MST; minimum-cost spanning tree | 最小生成樹 | 最小成本擴張樹 |  | algo.graph.mst
- Kruskal's algorithm | Kruskal | Kruskal 演算法 |  | 邊由小到大看，不形成環就收，用 union-find 判斷 | algo.graph.mst
- Prim's algorithm | Prim | Prim 演算法 |  | 從一個頂點長出去，每次收連到樹外最便宜的邊 | algo.graph.mst
- cut |  | 切割 | 割 | 把頂點分成兩邊；網路流裡還要求源點、匯點各在一邊 | algo.graph.mst
- cut property |  | 切割性質 |  |  | algo.graph.mst
- union-find | disjoint set | 不相交集合 | 互斥集合; 陸：並查集 |  | algo.graph.mst
- biconnected component | BCC | 雙連通元件 | 陸：雙連通分量 | 拿掉任何一個頂點都還連在一起的最大一塊；慣例上單獨一條橋也算一塊 | algo.graph.traversal
- activity-on-vertex network | AOV; activity on vertex | 頂點活動網路 | AOV 網路; 陸：頂點表示活動的網 | 頂點是工作、邊是先後順序的有向圖，用拓樸排序排出做法 | algo.graph.traversal
- activity-on-edge network | AOE; activity on edge | 邊活動網路 | AOE 網路; 陸：邊表示活動的網 | 邊是工作、邊權是工期、頂點是事件的有向圖，用來找關鍵路徑 | algo.graph.traversal
- lowest common ancestor | LCA; least common ancestor | 最低共同祖先 | 陸：最近公共祖先 | 樹上兩個節點共同的祖先裡，離它們最近的那一個 | algo.graph.traversal

## 最短路徑與網路流
- shortest path |  | 最短路徑 |  | 兩點之間邊權總和最小的路徑 | algo.graph.sssp
- single-source shortest path | SSSP | 單源最短路徑 | 單一源點最短路徑 |  | algo.graph.sssp
- relaxation | relax | 鬆弛 |  |  | algo.graph.sssp
- Dijkstra's algorithm | Dijkstra; Dijkstra algorithm | Dijkstra 演算法 | 戴克斯特拉演算法 | 每次取距離最小的頂點定案；邊權不能有負的 | algo.graph.sssp
- Bellman-Ford algorithm | Bellman-Ford | Bellman-Ford 演算法 |  | 所有邊鬆弛 $V-1$ 輪；再一輪還能變短，就有負環 | algo.graph.sssp
- negative cycle | negative-weight cycle | 負權環 | 負環; 負迴路 |  | algo.graph.sssp
- all-pairs shortest path | APSP | 全點對最短路徑 | 所有頂點對最短路徑 |  | algo.graph.apsp
- Floyd-Warshall algorithm | Floyd-Warshall | Floyd-Warshall 演算法 |  | 逐一開放中繼頂點的 $O(V^3)$ 動態規劃 | algo.graph.apsp
- flow network |  | 流量網路 | 流網路 | 每條邊有容量上限、有源點和匯點的有向圖 | algo.graph.flow
- maximum flow | max flow; max-flow | 最大流 | 最大流量 | 從源點送到匯點的最大總流量 | algo.graph.flow
- minimum cut | min cut; min-cut | 最小割 | 最小切割 | 把源點和匯點分開的切割中，由源點側往匯點側容量最小的 | algo.graph.flow
- source | source vertex | 源點 | 起點 | 流量出發的頂點；最短路徑題裡指起點 | algo.graph.flow
- sink |  | 匯點 | 終點; 匯集點 | 流量最後到達的頂點 | algo.graph.flow
- residual network | residual graph | 殘餘網路 | 剩餘網路 |  | algo.graph.flow
- augmenting path |  | 增廣路徑 | 擴充路徑 |  | algo.graph.flow
- Ford-Fulkerson method | Ford-Fulkerson algorithm | Ford-Fulkerson 方法 |  | 反覆找增廣路徑；改用 BFS 找就叫 Edmonds-Karp | algo.graph.flow
- bipartite graph |  | 二分圖 | 二部圖 |  | algo.graph.matching
- matching |  | 匹配 | 配對 |  | algo.graph.matching
- maximum matching |  | 最大匹配 |  | 邊數最多的配對；maximal 只表示不能再直接加邊 | algo.graph.matching
- max-flow min-cut theorem | | 最大流最小割定理 | | 最大流的值等於最小割的容量 | algo.graph.flow
## NP 與其他技巧
- polynomial time | polynomial-time | 多項式時間 |  |  | algo.np.npc
- decision problem |  | 決策問題 | 判定問題 |  | algo.np.npc
- P |  | P |  |  | algo.np.npc
- NP | nondeterministic polynomial time | NP |  |  | algo.np.npc
- NP-complete | NPC; NP-completeness | NP 完全 | NP 完備 | 屬於 NP，而且所有 NP 問題都能多項式時間歸約到它 | algo.np.npc
- NP-hard | NP-hardness | NP 難 | NP 困難 |  | algo.np.npc
- reduction | polynomial-time reduction; polynomial-time reducible; reducible | 歸約 | 化約; 陸：約化 | 把 A 轉成 B 來解；$A\le_P B$ 表示 B 至少和 A 一樣難 | algo.np.npc
- certificate | witness | 憑證 | 證書 | 交給驗證程式檢查的一份答案，例如選出的那幾個頂點 | algo.np.npc
- satisfiability | SAT | 可滿足性問題 | 滿足性問題 | 問有沒有一組真假值讓式子成立；3-SAT 每個子句三個文字 | algo.np.npc
- vertex cover | VC | 頂點覆蓋 | 點覆蓋 | 一群頂點，讓每條邊至少有一端被選到；計算機網路的 VC 是虛擬電路 | algo.np.npc
- independent set |  | 獨立集 | 獨立集合 |  | algo.np.npc
- clique | CLIQUE | 團 | 分團; 完全子圖 | 一組兩兩之間都有邊的頂點 | algo.np.npc
- traveling salesman problem | TSP; travelling salesman problem; traveling salesperson | 旅行推銷員問題 | 旅行業務員問題 | 每個城市剛好走一次再回起點，求最短總路程 | algo.np.npc
- approximation algorithm |  | 近似演算法 |  | 多項式時間內給出和最佳解差距有保證的解 | algo.np.approx
- backtracking |  | 回溯 | 回溯法 | 一步步試，發現走不通就退回上一步改試別的 | algo.other_tech.backtrack
- branch and bound | branch-and-bound | 分支界限 | 分支定界 | 搜尋時用界限估計，提早丟掉不可能更好的分支；不限深度優先 | algo.other_tech.backtrack
- randomized algorithm |  | 隨機化演算法 | 隨機演算法 | 會用到隨機選擇；多半問期望時間或出錯機率 | algo.other_tech.random
- string matching | pattern matching | 字串比對 | 字串匹配 | 在長文字 text 裡找樣式 pattern 出現的位置 | algo.other_tech.string
- KMP algorithm | KMP; Knuth-Morris-Pratt | KMP 演算法 |  | 比對失敗時靠失敗函數跳位置，文字不回頭 | algo.other_tech.string
- failure function | prefix function | 失敗函數 | 前綴函數 | 比對失敗時該跳回哪；看最長的相同真前綴和真後綴 | algo.other_tech.string
- linear programming | LP | 線性規劃 |  | 在線性不等式限制下，求線性目標函數的最大或最小 | algo.other_tech.lp
- subset sum | subset-sum problem; SUBSET-SUM | 子集和問題 | 部分和問題 | 問能不能從一堆整數裡挑幾個，加起來剛好等於目標值 | algo.np.npc
