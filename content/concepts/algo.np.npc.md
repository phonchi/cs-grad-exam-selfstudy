---
topic: algo.np.npc
---

## 核心觀念

- 時間界中的輸入長度是編碼所用的位元數。例如正整數 $N$ 的二進位表示需要 $\lfloor\log_2 N\rfloor+1$ 位；做 $N$ 步可能已對位元長度呈指數成長。
- 複雜度類別主要針對**決策問題（decision problem，答案為 Yes／No）**定義：多項式時間（Polynomial Time，$\mathbf{P}$）是存在確定性圖靈機在輸入長度的多項式時間內可解的決策問題集合；非確定性多項式時間（Nondeterministic Polynomial Time，$\mathbf{NP}$）是存在多項式時間**驗證器（verifier）**，使輸入為 Yes 若且唯若存在一份多項式長度且可通過驗證的憑證的決策問題集合，顯然 $\mathbf{P} \subseteq \mathbf{NP}$。
- 多項式時間歸約（polynomial-time Karp reduction）記為 $A \le_P B$，指存在多項式時間可計算函數 $f$，使對任意輸入 $x$ 皆有 $x \in A \iff f(x) \in B$；直覺上代表「$A$ 不比 $B$ 難」（或「$B$ 至少跟 $A$ 一樣難」）。
- **非確定性多項式時間困難（NP-hard，亦稱 NP 難）**問題 $H$ 滿足：對所有 $L \in \mathbf{NP}$ 皆有 $L \le_P H$；NP 難問題**不必屬於 $\mathbf{NP}$**（例如停機問題既不可判定，也是 NP 難）。**NP 完全（NP-Complete，NPC）**問題則是同時滿足 (1) 屬於 $\mathbf{NP}$ 且 (2) 為 NP 難的決策問題，代表 $\mathbf{NP}$ 中最難的一群問題。
- 歸約推論方向至關重要：若 $A \le_P B$，則「$B \in \mathbf{P} \implies A \in \mathbf{P}$」（有解往下傳），且「$A \text{ 是 NP 難} \implies B \text{ 是 NP 難}$」（困難往上／往右傳）；因此只要**任何一個** NP 完全問題找到多項式時間演算法，就會立刻導致 $\mathbf{P} = \mathbf{NP}$。
- 擬多項式時間（pseudo-polynomial time）指對輸入個數及整數數值大小呈多項式的時間界。以二進位容量 $W\ge1$ 和 $n$ 件物品的 $0/1$ 背包為例，$O(nW)$ 對容量的位元數 $b=\lfloor\log_2 W\rfloor+1$ 而言可達指數級。這個界本身無法判定問題是否屬於 $\mathbf P$。

## 必背公式與結論

- 證明決策問題 $X$ 為 NP 完全的標準兩步驟：
  1. **證明 $X \in \mathbf{NP}$**：設計多項式時間驗證器（指出憑證結構，並在輸入長度的多項式時間內檢驗憑證是否滿足問題條件）。
  2. **證明 $X$ 為 NP 難**：挑選一個**已知**的 NP 完全問題 $Y$，構造多項式時間歸約 $Y \le_P X$（務必注意方向是**已知 NPC $\le_P$ 目標問題 $X$**），並證明 (a) 轉換本身在多項式時間內完成，且 (b) $x \in Y \iff f(x) \in X$（雙向正確性）。
- 常見決策問題（對最佳化問題，採「是否存在達到給定門檻的解」版本）：

| 類別 | 經典代表問題 |
| :--- | :--- |
| $\mathbf{P}$ | 最短路徑（無負環）、最小生成樹、最大流／最小割、二分圖判定、二分圖最大匹配、歐拉迴路（Euler circuit）、二文字子句布林可滿足性（2-SAT）、線性規劃、質數判定 |
| NPC | 三文字子句布林可滿足性（3-SAT）、團（Clique）、獨立集（Independent Set）、頂點覆蓋（Vertex Cover）、集合覆蓋（Set Cover）、精確覆蓋（Exact Cover）、漢米爾頓迴路／路徑（Hamiltonian Cycle/Path）、旅行推銷員問題決策版、固定 $k\ge3$ 的圖 $k$-著色、子集和（Subset Sum）、分割問題（Partition）、0/1 背包決策版、最長簡單路徑決策版 |
| NP 難但非 $\mathbf{NP}$ | 停機問題（Halting Problem，不可判定） |

- $\mathbf{coNP}$ 與歸約性質：$\mathbf{coNP}$ 為補問題屬於 $\mathbf{NP}$ 的集合；若存在某個 NP 完全問題屬於 $\mathbf{coNP}$，則 $\mathbf{NP} = \mathbf{coNP}$。若 $A \le_P B$ 且轉換時間為 $O(n^k)$、解 $B$ 時間為 $T_B(m)$，則解 $A$ 的總時間為 $O(n^k) + T_B(O(n^k))$（線性歸約且輸出大小 $O(n)$ 時，解 $A$ 時間為 $O(n) + T_B(O(n))$）。

### 完整例題

1. **辨認題型**　已知 CLIQUE 為 NP 完全問題。證明 INDEPENDENT SET（簡單無向圖是否有至少 $k$ 個兩兩不相鄰的頂點）也是 NP 完全。需要同時證明可驗證性與 NP 困難性。
2. **列式與推導**　證書是 $k$ 個相異頂點，檢查每一對之間都沒有邊即可在多項式時間驗證。將 CLIQUE 實例 $(G,k)$ 轉成 $(\overline G,k)$。$\overline G$ 保留 $G$ 的頂點集合 $V$，對每對相異頂點互換有邊與無邊。使用相鄰矩陣逐對建構，共需 $O(\lvert V\rvert^2)$ 時間。
3. **答案檢查**　同一組頂點在 $G$ 中兩兩相鄰，當且僅當在 $\overline G$ 中兩兩不相鄰。故 Yes 與 No 皆被保留，得到由 CLIQUE 到目標問題的多項式歸約；配合證書可知目標問題是 NP 完全。

## 易混淆

- 證明 NP 難時的歸約方向「已知 $\le_P$ 目標」和「目標 $\le_P$ 已知」的差別在：要證目標 $X$ 很難，必須證明「已知 NPC $Y \le_P X$」（代表如果能快速解 $X$ 就能快速解 $Y$）；把方向寫反成 $X \le_P Y$ 只能推出 $X\in\mathbf{NP}$，可先算歸約，再用 $Y$ 的驗證器驗證，完全無法證明 $X$ 很難。
- NP 完全（NPC）和 NP 難（NP-hard）的差別在：NP 完全必須同時屬於 $\mathbf{NP}$ 與 NP 難；NP 難不要求屬於 $\mathbf{NP}$，因此連不可判定問題（如停機問題）也是 NP 難，但絕非 NP 完全。
- $\mathbf{NP}$ 內「某個問題在 $\mathbf{P}$」和「某個 NPC 問題在 $\mathbf{P}$」的差別在：由於 $\mathbf{P} \subseteq \mathbf{NP}$，本來就有無數 $\mathbf{NP}$ 問題屬於 $\mathbf{P}$（如二分圖判定與質數判定），這完全推不出 $\mathbf{P} = \mathbf{NP}$；只有當**某個 NP 難或 NP 完全問題**屬於 $\mathbf{P}$ 時，才能推得 $\mathbf{P} = \mathbf{NP}$。
- 歐拉迴路（Euler circuit）和漢米爾頓迴路（Hamiltonian cycle）複雜度的差別在：歐拉迴路要求每條**邊**走一次，只需檢查連通與度數即為 $\mathbf{P}$；漢米爾頓迴路要求每個**頂點**走一次，為經典 NP 完全問題。同樣地，2-SAT 在 $\mathbf{P}$，3-SAT 為 NPC；2-著色（二分圖）在 $\mathbf{P}$，3-著色為 NPC。

## 考前速查

- **判斷歸約鏈與複雜度推論是非題**　遇到 $A \le_P B$ 立刻在草稿紙寫成直覺不等式「$A \le B$（難度）」；若右邊 $B \in \mathbf{P}$ 則左邊 $A \in \mathbf{P}$；若左邊 $A$ 為 NP 難則右邊 $B$ 為 NP 難；切記若僅知 $A \in \mathbf{NP}$ 且 $A \le_P B$，推不出 $B$ 是 NP 難，也推不出 $B \in \mathbf{NP}$。
- **分辨題目列出的問題屬於 $\mathbf{P}$、NPC 還是不可判定**　優先比對經典邊界對照組——最短路徑門檻判定（$\mathbf P$）對最長簡單路徑門檻判定（NPC）、歐拉（$\mathbf{P}$）對漢米爾頓（NPC）、2-SAT／2-著色（$\mathbf{P}$）對 3-SAT／3-著色（NPC）、最小割／最大流（$\mathbf{P}$）對最大割（NPC）、分數背包決策版（$\mathbf P$）對 0/1 背包決策版（NPC）、停機問題（NP-hard 且不可判定）。
- **設計歸約證明題（如集合覆蓋、固定個數子集和）**　第一步必先寫清楚憑證與多項式驗證步驟以證屬於 $\mathbf{NP}$；第二步選最貼近的已知 NPC（例如頂點覆蓋 $\le_P$ 集合覆蓋：把每條邊視為宇宙元素、每個頂點對應其關聯邊的子集合，目標個數 $k$ 相同。若覆蓋至多 $k$ 個集合，對應頂點便覆蓋所有邊，反向也成立），最後明確分「$\Rightarrow$」與「$\Leftarrow$」兩方向證明等價性並核對構造時間為多項式。
- **由線性歸約推論演算法時間上界**　若 $A$ 可在 $O(n)$ 時間內轉成大小至多 $c \cdot n$ 的 $B$ 實例，且 $B$ 可在 $O(T(m))$ 解出，則 $A$ 可在 $O(n + T(cn))$ 解出；注意不可反過來由 $A$ 的演算法上界推 $B$ 的上界。
