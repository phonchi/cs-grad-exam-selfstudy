---
id: algo.np.npc-2
topic: algo.np.npc
source: 中央大學 109 學年度 碩士班招生考試 資料結構與演算法 第 III-4(b) 題（5 分）
---

## 題目

考慮固定選取個數的子集和判定問題（$k$-SUBSET-SUM）：給定一個包含 $n$ 個互異數字的集合 $S$、一個目標值 $M$ 以及一個非負整數 $k$（假設集合 $S$ 中的元素與目標值 $M$ 皆為以二進位有限位元表示的整數，或可經通分轉為整數的有理數），請判定 $S$ 中是否存在恰好 $k$ 個元素，其總和等於 $M$。

請證明 $k$-SUBSET-SUM 問題為 NP 完全（NP-complete）。NP 指非確定性多項式時間（nondeterministic polynomial time）。

## 解答

欲證明 $k$-SUBSET-SUM 為 NP 完全，須證明：(1) $k$-SUBSET-SUM $\in \text{NP}$，以及 (2) $k$-SUBSET-SUM 為 NP 困難。

### 一、證明 $k$-SUBSET-SUM $\in \text{NP}$

- **憑證（Certificate）**：一個由 $S$ 中選出的元素子集 $A \subseteq S$。
- **多項式時間驗證演算法**：
  1. 確認 $A$ 中所有元素皆屬於 $S$ 且互不重複，並檢查 $|A| = k$。
  2. 將 $A$ 中的 $k$ 個數相加（有理數可乘上所有分母的乘積，該乘積的位元長度至多為各分母位元長度之和），檢查總和是否等於 $M$。
- 整數加法與成員檢查皆可在輸入總位元長度的多項式時間內完成，因此 $k$-SUBSET-SUM $\in \text{NP}$。

### 二、證明 $k$-SUBSET-SUM 為 NP 困難

將已知的 NP 完全問題——**正整數子集和問題（SUBSET-SUM）**多項式時間多對一歸約（Karp reduction）至 $k$-SUBSET-SUM，即證明 $\text{SUBSET-SUM} \le_p k\text{-SUBSET-SUM}$。

回顧正整數 SUBSET-SUM：給定由 $n$ 個正整數構成的清單 $S' = (a_1, a_2, \dots, a_n)$（$a_i \ge 1$）與正整數目標值 $T \ge 1$，問是否存在索引子集 $I\subseteq\{1,\dots,n\}$ 使得 $\sum_{i\in I} a_i = T$。

**歸約構造 $f(\langle S', T \rangle) = \langle S, M, k \rangle$：**

設 $W = \sum_{i=1}^{n} a_i$。
- 若 $T > W$，顯然無解，直接輸出固定的「否」實例 $S = \{1\}, M = 2, k = 1$。
- 否則（$1 \le T \le W$），令基底 $B = 2W + 2$。對每個索引 $i \in \{1, 2, \dots, n\}$，建立兩個整數：
  $$x_i = B^i + a_i, \qquad y_i = B^i$$
  其中 $x_i$ 代表「選取 $a_i$」，$y_i$ 代表「不選取 $a_i$」。定義目標實例：
  $$S = \{x_1, y_1, x_2, y_2, \dots, x_n, y_n\}, \qquad k = n, \qquad M = T + \sum_{i=1}^{n} B^i$$

**元素互異性與多項式時間檢查：**

- 對每個 $i$，因 $1 \le a_i \le W < B - 1$，恆有 $B^i = y_i < x_i = B^i + a_i < B^{i+1} = y_{i+1}$（比較下一組時取 $i<n$），故 $S$ 中的 $2n$ 個整數嚴格遞增且兩兩互異（無重複元素）。
- 最大數值不超過 $B^{n+1}$，其二進位位元長度為 $O(n \log B) = O(n \log(W+1))$，為原輸入位元長度的多項式；建立 $2n$ 個數字與計算 $M$ 總耗時皆為輸入位元長度的多項式時間。

**正確性證明（$\langle S', T \rangle \in \text{SUBSET-SUM} \iff \langle S, M, k \rangle \in k\text{-SUBSET-SUM}$）：**

- **（$\Rightarrow$）** 假設存在索引子集 $I\subseteq\{1,\dots,n\}$ 滿足 $\sum_{i\in I} a_i = T$。構造 $A \subseteq S$：對每個 $i = 1, \dots, n$，若 $i \in I$ 則取 $x_i$，否則取 $y_i$。此時 $|A| = n = k$，且總和為：
  $$\sum_{z \in A} z = \sum_{i\in I} (B^i + a_i) + \sum_{i\notin I} B^i = \sum_{i=1}^{n} B^i + \sum_{i\in I} a_i = \sum_{i=1}^{n} B^i + T = M$$
  故 $\langle S, M, k \rangle \in k\text{-SUBSET-SUM}$。

- **（$\Leftarrow$）** 假設存在子集 $A \subseteq S$ 滿足 $|A| = n$ 且 $\sum_{z \in A} z = M$。對每個 $i \in \{1, \dots, n\}$，令 $c_i = |A \cap \{x_i, y_i\}| \in \{0, 1, 2\}$，並令 $I = \{i \mid x_i \in A\}$。則：
  $$\sum_{i=1}^{n} c_i B^i + \sum_{i\in I} a_i = \sum_{z \in A} z = M = \sum_{i=1}^{n} B^i + T$$
  移項得：
  $$\sum_{i=1}^{n} (c_i - 1) B^i = T - \sum_{i\in I} a_i$$
  右側絕對值至多為 $W<B$，左側是 $B$ 的整數倍，所以兩側都等於 $0$。在 $\sum_{i=1}^n c_i B^i = \sum_{i=1}^n B^i$ 中，每個 $c_i$ 均介於 $0$ 與 $2$，小於基底 $B$。由表示法的唯一性，所有 $c_i$ 都等於 $1$。
  於是 $\sum_{i\in I}a_i=T$，原實例有解。

綜上所述，$k$-SUBSET-SUM $\in \text{NP}$ 且為 NP 困難，故為 NP 完全問題。

## 答案

$k$-SUBSET-SUM 屬於 $\text{NP}$（給定 $k$ 個元素的子集即可在多項式時間驗證個數與總和），且可透過基底編碼 $x_i = B^i + a_i$、$y_i = B^i$（$B = 2\sum a_i + 2$、$k = n$、$M = T + \sum B^i$）將正整數 SUBSET-SUM 多項式時間歸約至 $k$-SUBSET-SUM，故證得 $k$-SUBSET-SUM 為 NP 完全問題。

## 常見錯誤

- **誤以「枚舉 $k = 1, \dots, n$ 呼叫 $n$ 次」當成多對一（Karp）歸約**：標準 NP 完全定義採用多對一歸約，必須把原問題實例轉換為**單一個**目標問題實例；枚舉 $n$ 個不同的 $k$ 屬於圖靈（Cook）歸約而非標準 Karp 歸約。
- **直接往集合中塞入 $n$ 個 $0$ 卻忽略「集合不可有重複元素」**：若題目允許重複元素（多重集），加入 $n$ 個 $0$ 並令 $k = n$ 確實可行；但對嚴格意義的「集合」，不能放入重複的 $0$，採用 $B^i + a_i$ 與 $B^i$ 配對編碼即可確保所有 $2n$ 個元素兩兩相異。
- **忽略歸約後的數值位元長度**：驗證多項式時間歸約時，必須確認所構造整數的**位元數**（$\log$ 值）而非數值本身是輸入長度的多項式；$B^n$ 的數值雖是指數級，但位元長度僅為 $O(n \log B)$，符合多項式時間要求。
