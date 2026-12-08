---
id: dm.logic.proof-1
topic: dm.logic.proof
source: 國立中山大學 114 學年度 碩士班考試入學招生考試 離散數學 第 2 題（10 分）
---

## 題目

請利用良序原理（Well-Ordering Principle）證明數學歸納法原理（Principle of Mathematical Induction）。

## 解答

### 1. 陳述前提與欲證命題

- **良序原理（Well-Ordering Principle，WOP）**：正整數集合 $\mathbb{Z}^+ = \{1, 2, 3, \dots\}$ 的每一個**非空子集**都必然存在一個最小元素。
- **數學歸納法原理（Principle of Mathematical Induction，PMI）**：設 $P(n)$ 為定義於所有正整數 $n \in \mathbb{Z}^+$ 的命題。若滿足：
  1. （基礎步驟）$P(1)$ 為真；
  2. （歸納步驟）對任意 $k \in \mathbb{Z}^+$，若 $P(k)$ 為真，則 $P(k + 1)$ 為真；
  則對所有 $n \in \mathbb{Z}^+$，$P(n)$ 皆為真。

### 2. 以反證法結合良序原理證明

假設命題 $P(n)$ 滿足上述條件 (1) 與 (2)，但結論不成立，即存在至少一個正整數 $n \in \mathbb{Z}^+$ 使 $P(n)$ 為假。

1. **定義反例集合 $S$**：
   $$S = \{n \in \mathbb{Z}^+ \mid P(n) \text{ 為假}\}$$
   依反證假設，$S \subseteq \mathbb{Z}^+$ 且 $S \ne \emptyset$。

2. **套用良序原理取得最小反例**：
   由良序原理，非空子集 $S$ 必存在最小元素，記為 $m = \min S \in \mathbb{Z}^+$。因此 $P(m)$ 為假，且對任何滿足 $1 \le j < m$ 的正整數 $j$ 皆有 $j \notin S$（即 $P(j)$ 為真）。

3. **驗證 $m \ge 2$**：
   由條件 (1) 知 $P(1)$ 為真，故 $1 \notin S$，因此 $m \ne 1$。因 $m \in \mathbb{Z}^+$，必有 $m \ge 2$，從而 $m - 1 \in \mathbb{Z}^+$ 且 $1 \le m - 1 < m$。

4. **導出矛盾**：
   因 $m - 1 < m = \min S$，故 $m - 1 \notin S$，意即 $P(m - 1)$ 為真。
   將 $k = m - 1$ 代入條件 (2)，由 $P(m - 1)$ 為真可推得 $P\big((m - 1) + 1\big) = P(m)$ 為真，亦即 $m \notin S$。
   此與 $m \in S$ 產生矛盾。

因此反證假設不成立，必有 $S = \emptyset$，也就是對所有 $n \in \mathbb{Z}^+$，$P(n)$ 皆為真。證畢。

## 答案

採反證法，設反例集合 $S = \{n \in \mathbb{Z}^+ \mid P(n) \text{ 為假}\} \ne \emptyset$。由良序原理得 $S$ 有最小元素 $m$；由 $P(1)$ 為真知 $m \ge 2$，故 $m - 1 \in \mathbb{Z}^+$ 且 $m - 1 \notin S$，即 $P(m - 1)$ 為真；再由歸納步驟得 $P(m)$ 為真，與 $m \in S$ 矛盾，故 $S = \emptyset$，數學歸納法原理成立。

## 常見錯誤

- **忘記驗證 $m - 1 \in \mathbb{Z}^+$（未先排除 $m = 1$）**：若未引用基礎步驟 $P(1)$ 為真來證明 $m \ne 1$（即 $m \ge 2$），則 $m - 1$ 可能為 $0$ 而不在正整數論域中，無法套用歸納步驟。
- **未確認反例集合 $S$ 非空即套用良序原理**：良序原理只適用於**非空**正整數子集，必須先透過反證假設確認 $S \ne \emptyset$ 後才能取最小元素 $m$。
- **循環論證**：在證明過程中使用了數學歸納法或強歸納法本身來推論，應嚴格只依賴反證法、良序原理與題設的兩條歸納條件。
