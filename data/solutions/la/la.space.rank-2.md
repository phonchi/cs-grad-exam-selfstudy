---
id: la.space.rank-2
topic: la.space.rank
source: 國立政治大學 106 學年度 碩士班招生考試 計算機數學 第 7 題（10 分）
---

## 題目

設線性變換 $T : \mathbb{R}^3 \to \mathbb{R}^4$ 定義如下：

$$T(x, y, z) = (x - 2y + z,\ 3x - 5y + 5z,\ 5x - 9y + 7z,\ 0)$$

請計算 $T$ 的秩（$\operatorname{rank}(T)$）以及核空間（null space，$N(T)$）。

## 解答

1. **寫出 $T$ 的標準矩陣表示式 $A$**：
   對標準基底向量計算像向量，將向量寫成行向量形式得 $T(\mathbf{v}) = A\mathbf{v}$，其中：
   $$A = \begin{bmatrix} 1 & -2 & 1 \\ 3 & -5 & 5 \\ 5 & -9 & 7 \\ 0 & 0 & 0 \end{bmatrix}$$

2. **以高斯—喬登消去法將 $A$ 化為最簡列梯形式（Reduced Row Echelon Form，RREF）**：
   $$\begin{bmatrix} 1 & -2 & 1 \\ 3 & -5 & 5 \\ 5 & -9 & 7 \\ 0 & 0 & 0 \end{bmatrix}
   \xrightarrow{\substack{R_2 \leftarrow R_2 - 3R_1 \\ R_3 \leftarrow R_3 - 5R_1}}
   \begin{bmatrix} 1 & -2 & 1 \\ 0 & 1 & 2 \\ 0 & 1 & 2 \\ 0 & 0 & 0 \end{bmatrix}
   \xrightarrow{\substack{R_3 \leftarrow R_3 - R_2 \\ R_1 \leftarrow R_1 + 2R_2}}
   \begin{bmatrix} 1 & 0 & 5 \\ 0 & 1 & 2 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix}$$

3. **求 $\operatorname{rank}(T)$**：
   最簡列梯形式共有 $2$ 個非零列（主元分別位於第 $1$ 行與第 $2$ 行），因此：
   $$\operatorname{rank}(T) = \operatorname{rank}(A) = 2$$

4. **求核空間 $N(T)$**：
   解齊次方程組 $A\mathbf{v} = \mathbf{0}$，由最簡列梯形式對應：
   $$\begin{cases} x + 5z = 0 \\ y + 2z = 0 \end{cases} \implies \begin{cases} x = -5z \\ y = -2z \end{cases}$$
   令自由變數 $z = t$（$t \in \mathbb{R}$），得：
   $$(x, y, z) = (-5t,\ -2t,\ t) = t(-5, -2, 1)$$
   因此核空間為：
   $$N(T) = \{(-5t, -2t, t) \mid t \in \mathbb{R}\} = \operatorname{span}\{(-5, -2, 1)\}$$

   **驗算**：將 $(-5, -2, 1)$ 代回 $T$：
   $$T(-5, -2, 1) = (-5 + 4 + 1,\ -15 + 10 + 5,\ -25 + 18 + 7,\ 0) = (0, 0, 0, 0)$$
   且 $\operatorname{rank}(T) + \dim(N(T)) = 2 + 1 = 3 = \dim(\mathbb{R}^3)$，符合秩—零度定理。

## 答案

- $\operatorname{rank}(T) = 2$
- $N(T) = \{(-5t, -2t, t) \mid t \in \mathbb{R}\} = \operatorname{span}\{(-5, -2, 1)\}$

## 常見錯誤

- **回代自由變數時漏變號**：由 $x + 5z = 0, y + 2z = 0$ 誤寫出核空間基底向量為 $(5, 2, 1)$ 而非 $(-5, -2, 1)$；應移項變號並代回原式驗算。
- **混淆核空間 $N(T)$ 與零度（nullity）**：題目問的是核空間 $N(T)$（它是 $\mathbb{R}^3$ 的一個子空間），只回答數字 $1$（維度）而不寫出子空間或生成集合並不完整。
- **將輸出維度誤當作定義域維度套用秩—零度定理**：$T : \mathbb{R}^3 \to \mathbb{R}^4$ 的定義域維度為 $3$，故 $\dim(N(T)) = 3 - 2 = 1$，不可誤用對應域維度 $4$ 算成 $4 - 2 = 2$。
