---
id: prob.event.conditional-2
topic: prob.event.conditional
source: 國立政治大學 113 學年度 碩士班暨碩士在職專班招生考試 計算機數學 第 21 題（4 分）
---

## 題目

設 $A$ 與 $B$ 為同一個樣本空間中的兩個事件，已知其機率與條件機率滿足：
$$P(A) = \frac{1}{3},\quad P(B) = \frac{1}{5},\quad P(A \mid B) = \frac{2}{7}$$
若條件機率 $P(B \mid A)$ 可表示為 $\dfrac{a}{b}$，假設 $\dfrac{a}{b}$ 為最簡正分數（亦即 $a, b$ 為互質正整數，$\gcd(a, b) = 1$），請問分子 $a$ 之值為何？（單選題）

- (A) $3$
- (B) $4$
- (C) $5$
- (D) $6$

## 解答

### 1. 由條件機率定義求交集機率 $P(A \cap B)$

依據條件機率定義 $P(A \mid B) = \dfrac{P(A \cap B)}{P(B)}$（因 $P(B) = \frac{1}{5} > 0$），移項得乘法公式：
$$P(A \cap B) = P(A \mid B) \cdot P(B) = \frac{2}{7} \times \frac{1}{5} = \frac{2}{35}$$

（合理性檢查：$P(A \cap B) = \frac{2}{35} \le \min\left(\frac{1}{3}, \frac{1}{5}\right)$，且 $P(A \cup B) = \frac{1}{3} + \frac{1}{5} - \frac{2}{35} = \frac{50}{105} \le 1$，滿足機率公理。）

### 2. 套用貝氏定理（Bayes' Theorem）求 $P(B \mid A)$

依據條件機率定義（因 $P(A) = \frac{1}{3} > 0$）：
$$P(B \mid A) = \frac{P(A \cap B)}{P(A)} = \frac{P(A \mid B) P(B)}{P(A)} = \frac{\frac{2}{35}}{\frac{1}{3}} = \frac{2}{35} \times 3 = \frac{6}{35}$$

### 3. 確認最簡分數並對應選項

因 $\gcd(6, 35) = 1$，$\dfrac{6}{35}$ 已為最簡正分數，故 $a = 6$、$b = 35$。對照選項得 **(D) $6$**。

## 答案

**(D) $6$**

## 常見錯誤

- **誤將 $P(A)$ 與 $P(B)$ 在貝氏公式中的分子分母放反**：計算 $P(B \mid A)$ 時，分子乘的是 $P(B)$、分母除的是 $P(A)$（可從交集 $P(A \cap B) = P(A \mid B)P(B) = P(B \mid A)P(A)$ 快速驗證）；若誤算成 $\frac{2}{7} \times \frac{1/3}{1/5} = \frac{10}{21}$ 會完全偏離正確值。
- **直接假設 $A$ 與 $B$ 獨立而誤用 $P(A \cap B) = P(A)P(B)$**：此處 $P(A \mid B) = \frac{2}{7} \ne \frac{1}{3} = P(A)$，明確顯示 $A$ 與 $B$ 並非獨立事件，若誤假設獨立會錯得 $P(B \mid A) = P(B) = \frac{1}{5}$。
- **分數相除時忘記倒數**：$\frac{2/35}{1/3}$ 應為 $\frac{2}{35} \times 3 = \frac{6}{35}$，而非 $\frac{2}{35} \times \frac{1}{3} = \frac{2}{105}$。
