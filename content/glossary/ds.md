## 陣列與遞迴
- array |  | 陣列 | 陸：數組 | 連續記憶體、用索引直接算出位址的同型資料 | ds.basic.array
- row-major order | row-major | 列優先 | 以列為主 |  | ds.basic.array
- sparse matrix |  | 稀疏矩陣 |  | 大部分元素是 0 的矩陣；可以只存非零元素和位置 | ds.basic.array
- recursion | recursive | 遞迴 | 陸：遞歸 |  | ds.basic.recursion
- base case | base condition | 基底情況 | 終止條件 |  | ds.basic.recursion
- tail recursion | tail-recursive | 尾遞迴 |  |  | ds.basic.recursion
- activation record | stack frame | 活動紀錄 | 堆疊框 |  | ds.basic.recursion

## 串列、堆疊、佇列
- linked list |  | 鏈結串列 | 連結串列; 陸：鏈表 | 知道位置時，插入刪除很快；找位置要從頭走 | ds.linear.linkedlist
- doubly linked list |  | 雙向鏈結串列 |  | 每個節點同時記前一個和下一個 | ds.linear.linkedlist
- node |  | 節點 | 陸：結點 |  | ds.linear.linkedlist
- dummy node | dummy head; sentinel | 虛擬節點 | 哨兵節點 | 不放資料、只用來少處理特例的節點；放最前面的叫 dummy head | ds.linear.linkedlist
- stack |  | 堆疊 | 陸：棧 | 後進先出的結構；作業系統題裡常指記憶體的堆疊區 | ds.linear.stack
- infix expression | infix notation; infix | 中序式 | 中置式 | 運算子寫在兩數中間，如 `2 + 3` | ds.linear.stack
- postfix expression | postfix notation; postfix; reverse Polish notation | 後序式 | 後置式; 逆波蘭式 | 運算子寫在兩數後面，如 `2 3 +`，不需要括號 | ds.linear.stack
- prefix expression | prefix notation; Polish notation | 前序式 | 前置式 | 運算子寫在兩數前面，如 `+ 2 3`；和字串的 prefix 無關 | ds.linear.stack
- queue |  | 佇列 | 陸：隊列 |  | ds.linear.queue
- FIFO | first-in first-out; first in first out | 先進先出 |  | 最早放的最先拿，佇列的規則 | ds.linear.queue
- dequeue |  | 取出 | 出列 | 從佇列前端拿走一筆；別和 deque 看混 | ds.linear.queue
- deque | double-ended queue | 雙端佇列 |  | 兩端都能放、都能拿的佇列 | ds.linear.queue
- circular queue | circular buffer | 環狀佇列 | 循環佇列 |  | ds.linear.queue
- LIFO | last-in first-out; last in first out | 後進先出 |  | 最晚放的最先拿，堆疊的規則 | ds.linear.stack

## 樹的基本名詞
- binary tree |  | 二元樹 | 陸：二叉樹 |  | ds.tree.binary
- root |  | 根 | 樹根 | 樹最上面、沒有父節點的節點；數學題的 root 是方程式的根 | ds.tree.binary
- leaf | leaf node; external node; terminal node | 葉 | 葉節點 | 沒有子節點的節點 | ds.tree.binary
- subtree |  | 子樹 |  |  | ds.tree.binary
- height |  | 樹高 | 高度 |  | ds.tree.binary
- depth |  | 深度 |  | 某節點到根的距離；整棵樹的最大深度就是樹高 | ds.tree.binary
- degree |  | 分支度 | 度數 | 樹：子節點個數；無向圖：接了幾條邊，自環算兩次 | ds.tree.binary
- traversal | traverse | 走訪 | 追蹤; 陸：遍歷 |  | ds.tree.binary
- preorder traversal | pre-order traversal; preorder | 前序走訪 |  | 先自己、再左子樹、再右子樹 | ds.tree.binary
- inorder traversal | in-order traversal; inorder | 中序走訪 |  |  | ds.tree.binary
- postorder traversal | post-order traversal; postorder | 後序走訪 |  | 先左子樹、再右子樹、最後自己 | ds.tree.binary
- level-order traversal | level order; breadth-first traversal | 層序走訪 | 階層走訪 |  | ds.tree.binary
- complete binary tree |  | 完全二元樹 | 完整二元樹 | 除最後一層外都填滿，最後一層靠左；各書中文不同，認英文 | ds.tree.binary
- full binary tree | strictly binary tree | 完整二元樹 | 嚴格二元樹 | 多數指每個節點 0 或 2 個子節點，也有書指全滿；看題目定義 | ds.tree.binary
- perfect binary tree |  | 完滿二元樹 | 全滿二元樹 | 每層都填滿；共 $h$ 層時有 $2^h-1$ 個節點 | ds.tree.binary
- skewed tree | skewed binary tree; degenerate tree | 斜曲樹 | 歪斜樹 |  | ds.tree.bst
- threaded binary tree |  | 引線二元樹 | 陸：線索二叉樹 | 把空指標改指向中序的前一個或後一個節點 | ds.tree.threaded
- internal node | nonleaf node; non-leaf node | 內部節點 | 非葉節點 | 至少有一個子節點的節點 | ds.tree.binary
- sibling | | 兄弟節點 | 手足節點 | 同一個父節點底下的其他子節點 | ds.tree.binary
- ancestor | | 祖先節點 | | 從這個節點往根走會經過的節點；反方向叫後代 descendant | ds.tree.binary
## 搜尋樹與平衡樹
- binary search tree | BST | 二元搜尋樹 | 陸：二叉查找樹 |  | ds.tree.bst
- inorder successor |  | 中序後繼 | 後繼者 |  | ds.tree.bst
- AVL tree | AVL | AVL 樹 | 高度平衡樹 |  | ds.tree.avl
- balance factor | BF | 平衡因子 |  |  | ds.tree.avl
- rotation | single rotation; double rotation; left rotation; right rotation | 旋轉 |  |  | ds.tree.avl
- red-black tree | RB tree; red black tree | 紅黑樹 |  |  | ds.tree.redblack
- black-height | black height | 黑高 | 黑高度 |  | ds.tree.redblack
- 2-3 tree |  | 2-3 樹 |  | 節點放 1 或 2 個鍵值、所有葉都在同一層的搜尋樹 | ds.tree.multiway
- 2-3-4 tree | (2,4) tree; 2-4 tree | 2-3-4 樹 |  | 每個節點放 1 到 3 個鍵值；和紅黑樹可以互相轉換 | ds.tree.multiway
- B-tree | B tree | B 樹 |  | 一個節點放很多鍵值的平衡搜尋樹，給磁碟用；不是 binary tree | ds.tree.btree
- B+ tree | B+-tree | B+ 樹 |  | 資料全放在葉、葉之間串起來的 B 樹，適合範圍查詢 | ds.tree.btree
- order |  | 階 | 階數 | B 樹的階；多半指最多幾個子節點，看題目定義 | ds.tree.btree
- splay tree |  | 伸展樹 | 斜張樹 | 每次存取就把該節點轉到根，攤銷 $O(\log n)$ | ds.tree.balanced_other
- skip list |  | 跳躍串列 | 陸：跳表 | 多層串列、靠擲硬幣決定層數，期望 $O(\log n)$ | ds.tree.balanced_other
- trie | prefix tree; digital tree | 字典樹 | 字首樹; 前綴樹 | 一條邊代表一個字元，從根走下來就是字串的前綴 | ds.tree.trie
- disjoint set | union-find; disjoint-set forest | 不相交集合 | 互斥集合; 陸：並查集 | 支援 find 查代表、union 合併兩群的結構 | ds.tree.unionfind
- union by rank |  | 依秩合併 | 按秩合併 | 並查集合併時，把 rank 小的樹根接到 rank 大的底下 | ds.tree.unionfind
- path compression | | 路徑壓縮 | | 並查集查根時，順手把經過的節點直接接到根 | ds.tree.unionfind
- AVL imbalance cases | LL; RR; LR; RL | AVL 失衡的四種型態 |  | 插入時，從失衡節點往新節點走的前兩步方向，L 是左、R 是右；作業系統的 RR 是循環分時排程 | ds.tree.avl
- NIL | NIL node; null leaf | 空節點 | 空葉; 外部節點 | 該放子節點卻沒有節點的空位置，紅黑樹把它當成黑色的葉 | ds.tree.redblack

## 堆積
- heap | binary heap | 堆積 | 陸：堆 | 二元堆積：父節點不比子節點差的完全二元樹；不是記憶體的堆積區 | ds.tree.heap
- max-heap | max heap; maximum heap | 最大堆積 |  | 父節點大於等於子節點，根是最大值 | ds.tree.heap
- min-heap | min heap; minimum heap | 最小堆積 |  | 父節點小於等於子節點，根是最小值 | ds.tree.heap
- priority queue |  | 優先佇列 |  |  | ds.tree.heap
- heapify | sift down; percolate down | 下沉 | 堆積化 |  | ds.tree.heap
- percolate up | sift up; bubble up | 上浮 |  |  | ds.tree.heap
- build-heap | build heap; bottom-up heap construction; build-max-heap | 建立堆積 | 建堆 | 從最後一個內部節點往前逐一下沉，總共 $O(n)$ | ds.tree.heap
- decrease-key | decrease key | 減鍵 | 降低鍵值 |  | ds.tree.heap
- binomial heap |  | 二項式堆積 | 二項堆積 | 由幾棵二項樹組成，合併只要 $O(\log n)$ | ds.tree.heap
- Fibonacci heap |  | 費氏堆積 | 費波那契堆積 | 減鍵攤銷 $O(1)$ 的堆積，題目多半只考複雜度 | ds.tree.heap
- leftist heap | leftist tree | 左傾堆積 | 左傾樹; 陸：左偏樹 | 每個節點左邊的空路徑長不小於右邊，合併 $O(\log n)$ | ds.tree.heap
## 圖
- vertex | vertices | 頂點 | 節點 | 圖上的點；複數是 vertices | ds.graph.repr
- directed graph | digraph | 有向圖 |  | 邊有方向，$(u,v)$ 和 $(v,u)$ 是不同的邊 | ds.graph.repr
- undirected graph |  | 無向圖 |  | 邊沒有方向，兩頭可以互相走 | ds.graph.repr
- weighted graph | edge-weighted graph | 加權圖 | 權重圖; 帶權圖 | 每條邊附一個數字，代表成本或距離 | ds.graph.repr
- adjacency matrix |  | 相鄰矩陣 | 鄰接矩陣 |  | ds.graph.repr
- adjacency list |  | 相鄰串列 | 鄰接串列 |  | ds.graph.repr
- breadth-first search | BFS; breadth first search | 廣度優先搜尋 | 先廣後深搜尋 |  | ds.graph.traversal
- depth-first search | DFS; depth first search | 深度優先搜尋 | 先深後廣搜尋 |  | ds.graph.traversal
- connected component |  | 連通元件 | 連通單元; 陸：連通分量 |  | ds.graph.traversal

## 雜湊
- hash table |  | 雜湊表 | 陸：哈希表; 陸：散列表 | 用雜湊函數把鍵值直接算成位置的表 | ds.hash.hashing
- hash function |  | 雜湊函數 | 赫序函數 |  | ds.hash.hashing
- collision |  | 碰撞 | 衝突 |  | ds.hash.hashing
- slot |  | 槽位 | 槽 |  | ds.hash.hashing
- load factor |  | 負載因子 | 裝填因子 |  | ds.hash.hashing
- chaining | separate chaining | 鏈結法 | 分離鏈結 | 每格掛一條串列，碰撞的都接在同一條上 | ds.hash.chaining
- open addressing | closed hashing | 開放定址 | 開放定址法 | 碰撞時在表內依序找別的空格，不另掛串列 | ds.hash.open_addressing
- linear probing |  | 線性探查 | 線性探測 | 撞到就往下一格找：$(h(k)+i)\bmod m$ | ds.hash.open_addressing
- quadratic probing |  | 平方探查 | 二次探測 | 第 $i$ 次探查跳 $i$ 的二次式，再對表長取餘數 | ds.hash.open_addressing
- double hashing |  | 雙重雜湊 |  |  | ds.hash.open_addressing
- clustering | primary clustering; secondary clustering | 聚集 | 群聚 |  | ds.hash.open_addressing
- tombstone | deleted marker; DELETED | 墓碑 | 刪除記號 | 刪除時留下的記號，讓後面的搜尋不會提早停 | ds.hash.open_addressing

## 排序與搜尋
- comparison sort | comparison-based sort | 比較式排序 |  |  | ds.sort.compare
- stable | stable sort; stability | 穩定 | 穩定排序 |  | ds.sort.compare
- in-place | in place | 原地 | 就地 |  | ds.sort.compare
- insertion sort |  | 插入排序 |  | 逐一把下一筆插進前面已排好的部分 | ds.sort.compare
- selection sort |  | 選擇排序 |  | 每回合從剩下的挑最小的放到前面 | ds.sort.compare
- bubble sort |  | 泡沫排序 | 氣泡排序; 陸：冒泡排序 | 相鄰兩筆順序不對就交換，每回合最大的沉到最後 | ds.sort.compare
- merge sort | mergesort | 合併排序 | 陸：歸併排序 | 標準版的最好、平均、最壞都是 $\Theta(n\log n)$；要額外空間 | ds.sort.compare
- quick sort | quicksort | 快速排序 |  | 選基準值分成小大兩邊再遞迴，最壞 $O(n^2)$ | ds.sort.compare
- heap sort | heapsort | 堆積排序 |  | 先建最大堆積，再反覆把根換到最後 | ds.sort.compare
- pivot |  | 基準值 | 樞紐 | 快速排序拿來分大小的那個值；線代的 pivot 是主元 | ds.sort.compare
- partition |  | 分割 | 劃分 |  | ds.sort.compare
- counting sort |  | 計數排序 |  | 數每個值出現幾次再依序放回，鍵值範圍要小 | ds.sort.linear
- radix sort |  | 基數排序 |  | 一位一位排；從最低位開始時，每一位都要用穩定排序 | ds.sort.linear
- bucket sort |  | 桶排序 | 桶子排序 | 依範圍分到幾個桶，各桶排好再接起來 | ds.sort.linear
- binary search |  | 二分搜尋 | 二元搜尋; 陸：二分查找 |  | ds.sort.search
