---
id: la.system.matrix-1
topic: la.system.matrix
source: 國立臺灣大學 106 學年度 碩士班招生考試 數學 第 1 題（10 分）
---

## 題目

設 $r \in \mathbb{R}$ 為實數參數，求下列 $3 \times 3$ 實矩陣的反矩陣（inverse）：

$$A = \begin{bmatrix} r^2 - 2 & -r & 1 \\ -r & 1 & 0 \\ 3 - r^2 & r & -1 \end{bmatrix}$$

## 解答

利用高斯—喬登消去法（Gauss-Jordan elimination），對增廣矩陣 $[A \mid I]$ 施行基本列運算，將左半部化為單位矩陣 $I$：

$$\left[\begin{array}{ccc|ccc}
r^2 - 2 & -r & 1 & 1 & 0 & 0 \\
-r & 1 & 0 & 0 & 1 & 0 \\
3 - r^2 & r & -1 & 0 & 0 & 1
\end{array}\right]$$

1. **觀察第 $1$ 列與第 $3$ 列相加可直接消去所有參數 $r$**：執行 $R_1 \leftarrow R_1 + R_3$：
   $$\left[\begin{array}{ccc|ccc}
   1 & 0 & 0 & 1 & 0 & 1 \\
   -r & 1 & 0 & 0 & 1 & 0 \\
   3 - r^2 & r & -1 & 0 & 0 & 1
   \end{array}\right]$$

2. **以第 $1$ 列消去第 $2$、$3$ 列第 $1$ 行**：執行 $R_2 \leftarrow R_2 + r R_1$ 與 $R_3 \leftarrow R_3 - (3 - r^2) R_1$：
   $$\left[\begin{array}{ccc|ccc}
   1 & 0 & 0 & 1 & 0 & 1 \\
   0 & 1 & 0 & r & 1 & r \\
   0 & r & -1 & r^2 - 3 & 0 & r^2 - 2
   \end{array}\right]$$

3. **以第 $2$ 列消去第 $3$ 列第 $2$ 行**：執行 $R_3 \leftarrow R_3 - r R_2$：
   $$\left[\begin{array}{ccc|ccc}
   1 & 0 & 0 & 1 & 0 & 1 \\
   0 & 1 & 0 & r & 1 & r \\
   0 & 0 & -1 & -3 & -r & -2
   \end{array}\right]$$

4. **將第 $3$ 列變號**：執行 $R_3 \leftarrow -R_3$：
   $$\left[\begin{array}{ccc|ccc}
   1 & 0 & 0 & 1 & 0 & 1 \\
   0 & 1 & 0 & r & 1 & r \\
   0 & 0 & 1 & 3 & r & 2
   \end{array}\right]$$

由此可知，對所有實數 $r \in \mathbb{R}$ 皆有 $\det(A) = -1 \ne 0$，矩陣 $A$ 恆可逆，其反矩陣為：
$$A^{-1} = \begin{bmatrix} 1 & 0 & 1 \\ r & 1 & r \\ 3 & r & 2 \end{bmatrix}$$

**驗算**：
$$A A^{-1} = \begin{bmatrix} r^2 - 2 & -r & 1 \\ -r & 1 & 0 \\ 3 - r^2 & r & -1 \end{bmatrix} \begin{bmatrix} 1 & 0 & 1 \\ r & 1 & r \\ 3 & r & 2 \end{bmatrix} = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}$$

## 答案

$$A^{-1} = \begin{bmatrix} 1 & 0 & 1 \\ r & 1 & r \\ 3 & r & 2 \end{bmatrix}$$

## 常見錯誤

- **一開始就用 $r^2 - 2$ 作為主元硬除**：直接執行 $R_1 \leftarrow \frac{1}{r^2 - 2} R_1$ 不僅會引入複雜分式，還會誤以為 $r = \pm\sqrt{2}$ 時矩陣不可逆；先觀察列相加 $R_1 + R_3 = [1, 0, 0]$ 可避免分類討論與繁瑣代數。
- **使用伴隨矩陣法時忘記轉置或漏掉 $\det(A) = -1$ 的負號**：伴隨矩陣 $\operatorname{adj}(A)$ 是餘因子矩陣的**轉置**，且須除以 $\det(A) = -1$，漏掉任一步都會使符號或位置出錯。
- **未對所得反矩陣回乘驗算**：將 $A A^{-1}$ 乘開僅需數秒即可檢查所有 $r$ 項是否完全抵消為單位矩陣。
