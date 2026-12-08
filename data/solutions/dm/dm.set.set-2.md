---
id: dm.set.set-2
topic: dm.set.set
source: 國立中興大學 111 學年度 碩士班招生考試 基礎數學A 第 I-C1 題（5 分）
---

## 題目

設整數子集合 $S$ 由下列遞迴定義（recursive definition）產生：
- **基礎步驟（Basis step）**：$2 \in S$。
- **遞迴步驟（Recursive step）**：若 $x \in S$ 且 $y \in S$，則 $x + y \in S$ 且 $x - y \in S$。

假設 $S$ 只包含從起點反覆套用上述規則所能得到的整數。請問 $S$ 是哪一個集合？請寫出明確結果並加以證明。

## 解答

集合 $S$ 是**所有偶數所成的集合** $2\mathbb{Z} = \{2k \mid k \in \mathbb{Z}\} = \{\dots, -4, -2, 0, 2, 4, \dots\}$。以下分兩方向證明 $S = 2\mathbb{Z}$：

### 1. 證明 $S \subseteq 2\mathbb{Z}$（結構歸納法）

- **基礎步驟**：$2 = 2 \times 1 \in 2\mathbb{Z}$。
- **歸納步驟**：假設 $x, y \in 2\mathbb{Z}$，即存在整數 $m, n \in \mathbb{Z}$ 使得 $x = 2m$、$y = 2n$。則：
  $$x + y = 2(m + n) \in 2\mathbb{Z}, \qquad x - y = 2(m - n) \in 2\mathbb{Z}$$
由結構歸納法（structural induction），透過上述規則產生的所有元素皆為偶數，故 $S \subseteq 2\mathbb{Z}$。

### 2. 證明 $2\mathbb{Z} \subseteq S$

- **產生 $0$**：因 $2 \in S$，在遞迴步驟中取 $x = 2, y = 2$，得 $0 = 2 - 2 \in S$。
- **產生所有正偶數 $2k$（$k \ge 1$）**：對正整數 $k$ 施以數學歸納法：
  - $k = 1$ 時，$2 \cdot 1 = 2 \in S$（基礎步驟）。
  - 若 $2k \in S$，則取 $x = 2k \in S, y = 2 \in S$，得 $2(k + 1) = 2k + 2 \in S$。
  故所有正偶數皆屬於 $S$。
- **產生所有負偶數 $-2k$（$k \ge 1$）**：對任意正整數 $k$，因 $0 \in S$ 且 $2k \in S$，取 $x = 0, y = 2k$ 得 $-2k = 0 - 2k \in S$。故所有負偶數亦屬於 $S$。

綜合以上，所有正偶數、$0$ 與負偶數皆屬於 $S$，故 $2\mathbb{Z} \subseteq S$。結合 $S \subseteq 2\mathbb{Z}$，得證 $S = 2\mathbb{Z}$。

## 答案

$S = 2\mathbb{Z} = \{2k \mid k \in \mathbb{Z}\}$（所有偶數的集合，包含正偶數、$0$ 與負偶數）。

## 常見錯誤

- **漏掉 $0$ 與負偶數**：只寫「所有正偶數 $\{2, 4, 6, \dots\}$」，忽略了遞迴步驟包含減法 $x - y \in S$，且 $x$ 與 $y$ 可以取相同的元素（$2 - 2 = 0$，再由 $0 - 2k = -2k$ 得負偶數）。
- **誤以為 $x$ 與 $y$ 必須是相異元素**：遞迴定義「若 $x \in S$ 且 $y \in S$」並不要求 $x \ne y$，若誤限制 $x \ne y$ 會以為 $0$ 無法直接用 $2-2$ 產生。此處可令 $x=y=2$。
- **只靠列舉前幾項猜測而未證明雙向包含**：嚴謹回答應同時證明「$S$ 內皆為偶數（$S \subseteq 2\mathbb{Z}$）」與「每個偶數都造得出來（$2\mathbb{Z} \subseteq S$）」。
