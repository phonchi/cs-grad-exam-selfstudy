---
id: la.space.transform-1
topic: la.space.transform
source: 國立中正大學 114 學年度 碩士班招生考試 數學 第 1 題（10 分）
---

## 題目

設 $T : \mathbb{R}^2 \to \mathbb{R}^2$ 為一線性變換，且滿足：

$$T\left(\begin{bmatrix} 1 \\ 1 \end{bmatrix}\right) = \begin{bmatrix} 1 \\ -2 \end{bmatrix}, \qquad T\left(\begin{bmatrix} 2 \\ 3 \end{bmatrix}\right) = \begin{bmatrix} -2 \\ 5 \end{bmatrix}$$

請計算線性變換 $T$ 的標準矩陣（standard matrix）$A$。

## 解答

### 方法一：矩陣方程 $AB = C$ 求解

設 $T(\mathbf{x}) = A\mathbf{x}$，其中 $A$ 為 $2 \times 2$ 標準矩陣。將題設兩個條件合併寫成矩陣乘法形式：
$$A \begin{bmatrix} 1 & 2 \\ 1 & 3 \end{bmatrix} = \begin{bmatrix} 1 & -2 \\ -2 & 5 \end{bmatrix}$$
令 $B = \begin{bmatrix} 1 & 2 \\ 1 & 3 \end{bmatrix}$、$C = \begin{bmatrix} 1 & -2 \\ -2 & 5 \end{bmatrix}$。

計算 $\det(B) = 1 \cdot 3 - 2 \cdot 1 = 1 \ne 0$，故 $B$ 可逆，其反矩陣為：
$$B^{-1} = \frac{1}{1}\begin{bmatrix} 3 & -2 \\ -1 & 1 \end{bmatrix} = \begin{bmatrix} 3 & -2 \\ -1 & 1 \end{bmatrix}$$

兩邊同右乘 $B^{-1}$：
$$A = C B^{-1} = \begin{bmatrix} 1 & -2 \\ -2 & 5 \end{bmatrix}\begin{bmatrix} 3 & -2 \\ -1 & 1 \end{bmatrix} = \begin{bmatrix} 1(3) + (-2)(-1) & 1(-2) + (-2)(1) \\ (-2)(3) + 5(-1) & (-2)(-2) + 5(1) \end{bmatrix} = \begin{bmatrix} 5 & -4 \\ -11 & 9 \end{bmatrix}$$

### 方法二：以線性組合直接求 $T(\mathbf{e}_1), T(\mathbf{e}_2)$ 驗算

將標準基底 $\mathbf{e}_1 = \begin{bmatrix} 1 \\ 0 \end{bmatrix}, \mathbf{e}_2 = \begin{bmatrix} 0 \\ 1 \end{bmatrix}$ 表為已知向量的線性組合：
- $\mathbf{e}_1 = 3\begin{bmatrix} 1 \\ 1 \end{bmatrix} - \begin{bmatrix} 2 \\ 3 \end{bmatrix} \implies T(\mathbf{e}_1) = 3\begin{bmatrix} 1 \\ -2 \end{bmatrix} - \begin{bmatrix} -2 \\ 5 \end{bmatrix} = \begin{bmatrix} 5 \\ -11 \end{bmatrix}$
- $\mathbf{e}_2 = -2\begin{bmatrix} 1 \\ 1 \end{bmatrix} + \begin{bmatrix} 2 \\ 3 \end{bmatrix} \implies T(\mathbf{e}_2) = -2\begin{bmatrix} 1 \\ -2 \end{bmatrix} + \begin{bmatrix} -2 \\ 5 \end{bmatrix} = \begin{bmatrix} -4 \\ 9 \end{bmatrix}$

故標準矩陣 $A = \begin{bmatrix} T(\mathbf{e}_1) & T(\mathbf{e}_2) \end{bmatrix} = \begin{bmatrix} 5 & -4 \\ -11 & 9 \end{bmatrix}$。

**驗算**：$A\begin{bmatrix} 1 \\ 1 \end{bmatrix} = \begin{bmatrix} 5 - 4 \\ -11 + 9 \end{bmatrix} = \begin{bmatrix} 1 \\ -2 \end{bmatrix}$，$A\begin{bmatrix} 2 \\ 3 \end{bmatrix} = \begin{bmatrix} 10 - 12 \\ -22 + 27 \end{bmatrix} = \begin{bmatrix} -2 \\ 5 \end{bmatrix}$，完全相符。

## 答案

$$A = \begin{bmatrix} 5 & -4 \\ -11 & 9 \end{bmatrix}$$

## 常見錯誤

- **反矩陣乘錯邊**：由 $AB = C$ 誤算成 $A = B^{-1} C$（左乘）而非 $A = C B^{-1}$（右乘），因矩陣乘法不具交換律，左右乘順序錯誤會得到完全不同的矩陣。
- **將輸入與輸出的向量拼錯位置**：將像向量放成 $B$、原向量放成 $C$，算出的實際上是 $A^{-1}$ 而非 $A$；養成將結果 $A$ 代回原題兩個向量驗算的習慣即可立刻發現。
- **忘記標準矩陣的各行是 $T(\mathbf{e}_1), T(\mathbf{e}_2)$**：錯把 $T(\mathbf{e}_1), T(\mathbf{e}_2)$ 橫著排成列（求成了 $A^T$）。
