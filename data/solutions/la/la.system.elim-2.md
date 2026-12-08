---
id: la.system.elim-2
topic: la.system.elim
source: 國立臺灣師範大學 115 學年度 碩士班招生考試 數學基礎 第 1(a) 題（8 分）
---

## 題目

設 $3 \times 6$ 實矩陣 $A = \begin{bmatrix} \mathbf{a}_1 & \mathbf{a}_2 & \mathbf{a}_3 & \mathbf{a}_4 & \mathbf{a}_5 & \mathbf{a}_6 \end{bmatrix}$ 經基本列運算化為最簡列梯形式（Reduced Row Echelon Form，RREF）後，得到矩陣：

$$R = \begin{bmatrix}
1 & -1 & 0 & -2 & 0 & 2 \\
0 & 0 & 1 & 3 & 0 & -4 \\
0 & 0 & 0 & 0 & 1 & 1
\end{bmatrix}$$

已知矩陣 $A$ 的第 $2$、第 $4$ 與第 $6$ 行向量分別為：

$$\mathbf{a}_2 = \begin{bmatrix} -1 \\ 0 \\ -1 \end{bmatrix}, \qquad \mathbf{a}_4 = \begin{bmatrix} 1 \\ 6 \\ -2 \end{bmatrix}, \qquad \mathbf{a}_6 = \begin{bmatrix} -1 \\ -7 \\ 3 \end{bmatrix}$$

請還原出完整的矩陣 $A$。

## 解答

### 核心原理：列運算不改變行向量之間的線性關係

基本列運算等價於在 $A$ 左側乘上一個可逆矩陣 $E$（即 $R = EA$），因此對任意係數向量 $\mathbf{c}$ 皆有 $A\mathbf{c} = \mathbf{0} \iff R\mathbf{c} = \mathbf{0}$。換言之，$A$ 的各行向量之間的線性組合關係與 $R$ 的各行向量完全相同。

觀察 $R$ 的主元行（pivot columns）為第 $1, 3, 5$ 行（對應 $\mathbf{r}_1 = \mathbf{e}_1,\ \mathbf{r}_3 = \mathbf{e}_2,\ \mathbf{r}_5 = \mathbf{e}_3$），非主元行（第 $2, 4, 6$ 行）可由主元行線性表出：
- $\mathbf{r}_2 = -\mathbf{r}_1$
- $\mathbf{r}_4 = -2\mathbf{r}_1 + 3\mathbf{r}_3$
- $\mathbf{r}_6 = 2\mathbf{r}_1 - 4\mathbf{r}_3 + \mathbf{r}_5$

因此 $A$ 的各行向量必然滿足完全相同的三個等式：
$$\begin{cases}
\mathbf{a}_2 = -\mathbf{a}_1 \\
\mathbf{a}_4 = -2\mathbf{a}_1 + 3\mathbf{a}_3 \\
\mathbf{a}_6 = 2\mathbf{a}_1 - 4\mathbf{a}_3 + \mathbf{a}_5
\end{cases}$$

### 逐步反推未知行向量 $\mathbf{a}_1, \mathbf{a}_3, \mathbf{a}_5$

1. **求 $\mathbf{a}_1$**：
   $$\mathbf{a}_1 = -\mathbf{a}_2 = -\begin{bmatrix} -1 \\ 0 \\ -1 \end{bmatrix} = \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix}$$

2. **求 $\mathbf{a}_3$**：
   由 $\mathbf{a}_4 = -2\mathbf{a}_1 + 3\mathbf{a}_3$ 得 $3\mathbf{a}_3 = \mathbf{a}_4 + 2\mathbf{a}_1$：
   $$3\mathbf{a}_3 = \begin{bmatrix} 1 \\ 6 \\ -2 \end{bmatrix} + 2\begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix} = \begin{bmatrix} 3 \\ 6 \\ 0 \end{bmatrix} \implies \mathbf{a}_3 = \begin{bmatrix} 1 \\ 2 \\ 0 \end{bmatrix}$$

3. **求 $\mathbf{a}_5$**：
   由 $\mathbf{a}_6 = 2\mathbf{a}_1 - 4\mathbf{a}_3 + \mathbf{a}_5$ 得 $\mathbf{a}_5 = \mathbf{a}_6 - 2\mathbf{a}_1 + 4\mathbf{a}_3$：
   $$\mathbf{a}_5 = \begin{bmatrix} -1 \\ -7 \\ 3 \end{bmatrix} - 2\begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix} + 4\begin{bmatrix} 1 \\ 2 \\ 0 \end{bmatrix} = \begin{bmatrix} -1 - 2 + 4 \\ -7 - 0 + 8 \\ 3 - 2 + 0 \end{bmatrix} = \begin{bmatrix} 1 \\ 1 \\ 1 \end{bmatrix}$$

### 組合完整矩陣 $A$ 並驗證

$$A = \begin{bmatrix} \mathbf{a}_1 & \mathbf{a}_2 & \mathbf{a}_3 & \mathbf{a}_4 & \mathbf{a}_5 & \mathbf{a}_6 \end{bmatrix} = \begin{bmatrix}
1 & -1 & 1 & 1 & 1 & -1 \\
0 & 0 & 2 & 6 & 1 & -7 \\
1 & -1 & 0 & -2 & 1 & 3
\end{bmatrix}$$

驗算：主元行所成子矩陣 $P = [\mathbf{a}_1\ \mathbf{a}_3\ \mathbf{a}_5] = \begin{bmatrix} 1 & 1 & 1 \\ 0 & 2 & 1 \\ 1 & 0 & 1 \end{bmatrix}$，其行列式為 $\det(P) = 1(2) - 1(-1) + 1(-2) = 1 \ne 0$，故 $P$ 可逆且 $A = P R$，因此 $A$ 的最簡列梯形式確為 $R$。

## 答案

$$A = \begin{bmatrix}
1 & -1 & 1 & 1 & 1 & -1 \\
0 & 0 & 2 & 6 & 1 & -7 \\
1 & -1 & 0 & -2 & 1 & 3
\end{bmatrix}$$

## 常見錯誤

- **誤以為可以直接把 $R$ 的主元行 $e_1, e_2, e_3$ 填入 $\mathbf{a}_1, \mathbf{a}_3, \mathbf{a}_5$**：列運算會改變行向量本身（將主元行 $\mathbf{a}_1, \mathbf{a}_3, \mathbf{a}_5$ 變成標準單位向量），但不會改變「非主元行是主元行的哪一種線性組合」。
- **移項解 $\mathbf{a}_3$ 或 $\mathbf{a}_5$ 時正負號算錯**：例如由 $\mathbf{a}_4 = -2\mathbf{a}_1 + 3\mathbf{a}_3$ 移項時錯寫成 $3\mathbf{a}_3 = \mathbf{a}_4 - 2\mathbf{a}_1$；求出 $P = [\mathbf{a}_1\ \mathbf{a}_3\ \mathbf{a}_5]$ 後可透過快速驗證 $P R = A$（檢查第 $2, 4, 6$ 行是否與題設完全吻合）來防錯。
- **忘記檢查還原後的主元行是否線性獨立**：若 $\mathbf{a}_1, \mathbf{a}_3, \mathbf{a}_5$ 算錯而變得線性相依，則 $A$ 的秩會小於 $3$，不可能化出秩為 $3$ 的 $R$；檢查 $\det([\mathbf{a}_1\ \mathbf{a}_3\ \mathbf{a}_5]) \ne 0$ 是非常有效的檢驗步驟。
