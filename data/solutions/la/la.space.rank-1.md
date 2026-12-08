---
id: la.space.rank-1
topic: la.space.rank
source: 國立臺灣大學 110 學年度 碩士班招生考試 數學 第 6(b) 題（5 分）
---

## 題目

設 $V$ 為所有 $2 \times 2$ 實對稱矩陣（symmetric matrices）所構成的向量空間，$P_2(\mathbb{R})$ 為次數不超過 $2$ 的實係數多項式空間。定義線性變換 $T : V \to P_2(\mathbb{R})$ 如下：

$$T\left(\begin{bmatrix} a & b \\ b & c \end{bmatrix}\right) = (a - b) + (b - c)x + (c - a)x^2$$

請計算線性變換 $T$ 的秩（$\operatorname{rank}(T)$）。

## 解答

### 方法一：利用矩陣表示式求秩

選取 $V$ 的標準有序基底 $\mathcal{B} = \left\{ E_1, E_2, E_3 \right\}$，其中：
$$E_1 = \begin{bmatrix} 1 & 0 \\ 0 & 0 \end{bmatrix}, \quad E_2 = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}, \quad E_3 = \begin{bmatrix} 0 & 0 \\ 0 & 1 \end{bmatrix}$$
故 $\dim(V) = 3$。再取 $P_2(\mathbb{R})$ 的標準有序基底 $\mathcal{C} = \{1, x, x^2\}$。

計算基底元素在 $T$ 下的像及其對 $\mathcal{C}$ 的座標向量：
- $T(E_1) = 1 + 0x - x^2 \implies [T(E_1)]_{\mathcal{C}} = \begin{bmatrix} 1 \\ 0 \\ -1 \end{bmatrix}$
- $T(E_2) = -1 + x + 0x^2 \implies [T(E_2)]_{\mathcal{C}} = \begin{bmatrix} -1 \\ 1 \\ 0 \end{bmatrix}$
- $T(E_3) = 0 - x + x^2 \implies [T(E_3)]_{\mathcal{C}} = \begin{bmatrix} 0 \\ -1 \\ 1 \end{bmatrix}$

因此 $T$ 相對於基底 $\mathcal{B}, \mathcal{C}$ 的矩陣表示式為：
$$M = [T]_{\mathcal{B}}^{\mathcal{C}} = \begin{bmatrix} 1 & -1 & 0 \\ 0 & 1 & -1 \\ -1 & 0 & 1 \end{bmatrix}$$

對 $M$ 進行列運算化為列梯形式（row echelon form）：
$$\begin{bmatrix} 1 & -1 & 0 \\ 0 & 1 & -1 \\ -1 & 0 & 1 \end{bmatrix} \xrightarrow{R_3 \leftarrow R_3 + R_1} \begin{bmatrix} 1 & -1 & 0 \\ 0 & 1 & -1 \\ 0 & -1 & 1 \end{bmatrix} \xrightarrow{R_3 \leftarrow R_3 + R_2} \begin{bmatrix} 1 & -1 & 0 \\ 0 & 1 & -1 \\ 0 & 0 & 0 \end{bmatrix}$$

非零列數（主元個數）為 $2$，故 $\operatorname{rank}(T) = \operatorname{rank}(M) = 2$。

### 方法二：利用秩—零度定理（Rank-Nullity Theorem）驗算

求核空間 $\ker(T)$：令 $T\left(\begin{bmatrix} a & b \\ b & c \end{bmatrix}\right) = 0$，即：
$$\begin{cases} a - b = 0 \\ b - c = 0 \\ c - a = 0 \end{cases} \iff a = b = c$$
因此 $\ker(T) = \left\{ a\begin{bmatrix} 1 & 1 \\ 1 & 1 \end{bmatrix} \,\middle|\, a \in \mathbb{R} \right\}$，得 $\operatorname{nullity}(T) = \dim(\ker(T)) = 1$。
由秩—零度定理：
$$\operatorname{rank}(T) = \dim(V) - \operatorname{nullity}(T) = 3 - 1 = 2$$

## 答案

$\operatorname{rank}(T) = 2$

## 常見錯誤

- **誤認 $2 \times 2$ 對稱矩陣空間的維度為 $4$**：所有 $2 \times 2$ 矩陣的維度是 $4$，但對稱矩陣要求 $(1, 2)$ 與 $(2, 1)$ 元素相等（皆為 $b$），自由參數只有 $a, b, c$ 共 $3$ 個，故 $\dim(V) = 3$；若誤取 $\dim(V) = 4$ 並用秩—零度定理會錯算 $\operatorname{rank}(T) = 3$。
- **忽略多項式三個係數和恆為零**：因 $(a - b) + (b - c) + (c - a) = 0$，像空間落在真子空間 $\{p(x) \in P_2(\mathbb{R}) \mid p(1) = 0\}$ 中，維度不可能為 $3$。
- **忘記先將 $T$ 化為基底矩陣或直接求核空間**：直接觀察係數若未做列運算或解聯立方程，容易誤以為三個相異變數對應的像線性獨立。
