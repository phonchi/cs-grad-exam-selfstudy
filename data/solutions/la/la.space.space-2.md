---
id: la.space.space-2
topic: la.space.space
source: 國立中興大學 113 學年度 碩士班招生考試 離散數學與線性代數 第 11 題（10 分）
---

## 題目

設集合 $S$ 由四個 $\mathbb{R}^4$ 中的行向量組成：

$$S = \left\{ \mathbf{v}_1 = \begin{bmatrix} 1 \\ 2 \\ 3 \\ 4 \end{bmatrix},\ \mathbf{v}_2 = \begin{bmatrix} 0 \\ 1 \\ 0 \\ 1 \end{bmatrix},\ \mathbf{v}_3 = \begin{bmatrix} 2 \\ 0 \\ 2 \\ 0 \end{bmatrix},\ \mathbf{v}_4 = \begin{bmatrix} 1 \\ -1 \\ 1 \\ -1 \end{bmatrix} \right\}$$

請將這四個向量排成矩陣 $A = [\mathbf{v}_1\ \mathbf{v}_2\ \mathbf{v}_3\ \mathbf{v}_4]$ 並計算其秩（rank），藉以判斷集合 $S$ 是否為線性獨立（linearly independent）集合。

## 解答

1. **組成矩陣 $A$**：
   $$A = \begin{bmatrix} 1 & 0 & 2 & 1 \\ 2 & 1 & 0 & -1 \\ 3 & 0 & 2 & 1 \\ 4 & 1 & 0 & -1 \end{bmatrix}$$

2. **以高斯—喬登消去法將 $A$ 化為最簡列梯形式（RREF）**：
   - 消去第 $1$ 行下方元素（$R_2 \leftarrow R_2 - 2R_1$、$R_3 \leftarrow R_3 - 3R_1$、$R_4 \leftarrow R_4 - 4R_1$）：
     $$\begin{bmatrix} 1 & 0 & 2 & 1 \\ 0 & 1 & -4 & -3 \\ 0 & 0 & -4 & -2 \\ 0 & 1 & -8 & -5 \end{bmatrix}$$
   - 以第 $2$ 列消去第 $4$ 列第 $2$ 行（$R_4 \leftarrow R_4 - R_2$）：
     $$\begin{bmatrix} 1 & 0 & 2 & 1 \\ 0 & 1 & -4 & -3 \\ 0 & 0 & -4 & -2 \\ 0 & 0 & -4 & -2 \end{bmatrix}$$
   - 以第 $3$ 列消去第 $4$ 列（$R_4 \leftarrow R_4 - R_3$），並將第 $3$ 列除以 $-4$（$R_3 \leftarrow -\frac{1}{4} R_3$）：
     $$\begin{bmatrix} 1 & 0 & 2 & 1 \\ 0 & 1 & -4 & -3 \\ 0 & 0 & 1 & \frac{1}{2} \\ 0 & 0 & 0 & 0 \end{bmatrix}$$
   - 向上消去第 $3$ 行（$R_1 \leftarrow R_1 - 2R_3$、$R_2 \leftarrow R_2 + 4R_3$）：
     $$\begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & -1 \\ 0 & 0 & 1 & \frac{1}{2} \\ 0 & 0 & 0 & 0 \end{bmatrix}$$

3. **由秩判定線性相依性**：
   矩陣 $A$ 僅有 $3$ 個非零列（主元數為 $3$），故：
   $$\operatorname{rank}(A) = 3 < 4$$
   因為行數為 $4$ 而 $\operatorname{rank}(A) = 3 < 4$，故集合 $S$ **不是線性獨立集合（為線性相依，linearly dependent）**。

   由最簡列梯形式的第 $4$ 行可直接看出明確的線性相依關係：
   $$\mathbf{v}_4 = -\mathbf{v}_2 + \frac{1}{2}\mathbf{v}_3 \quad \Longleftrightarrow \quad 2\mathbf{v}_2 - \mathbf{v}_3 + 2\mathbf{v}_4 = \mathbf{0}$$
   （驗算：$-\begin{bmatrix} 0 \\ 1 \\ 0 \\ 1 \end{bmatrix} + \frac{1}{2}\begin{bmatrix} 2 \\ 0 \\ 2 \\ 0 \end{bmatrix} = \begin{bmatrix} 1 \\ -1 \\ 1 \\ -1 \end{bmatrix} = \mathbf{v}_4$，完全成立。）

## 答案

$\operatorname{rank}(A) = 3 < 4$，因此集合 $S$ **不是線性獨立集合**（為線性相依集合，且滿足 $\mathbf{v}_4 = -\mathbf{v}_2 + \frac{1}{2}\mathbf{v}_3$）。

## 常見錯誤

- **以為 $4$ 個 $\mathbb{R}^4$ 向量個數等於空間維度就一定線性獨立**：向量個數等於維度僅代表「有機會」形成基底，必須檢查 $\operatorname{rank}(A) = 4$（或 $\det(A) \ne 0$）才能確認線性獨立。
- **漏看後三個向量的簡單線性組合**：觀察 $\mathbf{v}_2 = [0,1,0,1]^T$ 與 $\mathbf{v}_3 = [2,0,2,0]^T$ 的奇偶分量結構，可直接看出 $\frac{1}{2}\mathbf{v}_3 - \mathbf{v}_2 = [1,-1,1,-1]^T = \mathbf{v}_4$，可作為列運算結果的快速驗算。
- **寫出線性相依關係時符號弄反**：從最簡列梯形式第 $4$ 行 $[0, -1, \frac{1}{2}, 0]^T$ 讀出的是 $\mathbf{v}_4 = 0\mathbf{v}_1 - 1\mathbf{v}_2 + \frac{1}{2}\mathbf{v}_3$，移項成齊次組合時應為 $\mathbf{v}_2 - \frac{1}{2}\mathbf{v}_3 + \mathbf{v}_4 = \mathbf{0}$。
