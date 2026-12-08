---
id: dm.logic.proof-2
topic: dm.logic.proof
source: 國立中興大學 112 學年度 碩士班招生考試 離散數學與線性代數 第 10 題（5 分）
---

## 題目

請使用反證法（proof by contradiction）證明 $\sqrt{13}$ 為無理數（irrational number）。

## 解答

假設 $\sqrt{13}$ 為有理數（rational number）。

1. **寫成最簡分數形式**：
   根據有理數定義，存在兩個整數 $a, b \in \mathbb{Z}$（其中 $b \ne 0$）且滿足互質條件 $\gcd(a, b) = 1$（即 $\frac{a}{b}$ 已化為最簡分數），使得：
   $$\sqrt{13} = \frac{a}{b}$$

2. **推導 $13 \mid a$**：
   將等式兩邊平方並同乘 $b^2$：
   $$13 = \frac{a^2}{b^2} \implies a^2 = 13 b^2$$
   因此 $13 \mid a^2$。由於 $13$ 為質數，依歐幾里得引理（Euclid's Lemma：若質數 $p$ 整除乘積 $xy$，則 $p \mid x$ 或 $p \mid y$），由 $13 \mid a \cdot a$ 必得：
   $$13 \mid a$$

3. **推導 $13 \mid b$**：
   既然 $13 \mid a$，可設 $a = 13k$（其中 $k \in \mathbb{Z}$）。將 $a = 13k$ 代回 $a^2 = 13b^2$：
   $$(13k)^2 = 13b^2 \implies 169k^2 = 13b^2 \implies b^2 = 13k^2$$
   因此 $13 \mid b^2$。再次因 $13$ 為質數，由歐幾里得引理必得：
   $$13 \mid b$$

4. **導出矛盾**：
   由上述步驟同時得到 $13 \mid a$ 與 $13 \mid b$，故 $13$ 是 $a$ 與 $b$ 的公因數，從而 $\gcd(a, b) \ge 13 > 1$。此與原先所設 $\gcd(a, b) = 1$ 矛盾。

因此假設錯誤，$\sqrt{13}$ 必為無理數。證畢。

## 答案

採反證法假設 $\sqrt{13} = \frac{a}{b}$（$a, b \in \mathbb{Z}, b \ne 0, \gcd(a, b) = 1$），平方得 $a^2 = 13b^2$；因 $13$ 為質數推得 $13 \mid a$，設 $a = 13k$ 代回得 $b^2 = 13k^2$ 再推得 $13 \mid b$，與 $\gcd(a, b) = 1$ 矛盾，故 $\sqrt{13}$ 為無理數。

## 常見錯誤

- **忘記先設 $\gcd(a, b) = 1$（最簡分數）**：若僅設 $\sqrt{13} = \frac{a}{b}$ 而未要求 $a, b$ 互質，推得 $13 \mid a$ 與 $13 \mid b$ 並不會產生矛盾。
- **未說明為何 $13 \mid a^2 \implies 13 \mid a$**：此步成立的關鍵在於 **$13$ 是質數**（對合數不必然成立，例如 $4 \mid 2^2$ 但 $4 \nmid 2$），證明中應明確指出 $13$ 為質數並引用質數整除性質。
- **漏設 $b \ne 0$ 與 $a, b \in \mathbb{Z}$**：有理數定義必須包含分母非零與分子分母皆為整數的基本條件。
