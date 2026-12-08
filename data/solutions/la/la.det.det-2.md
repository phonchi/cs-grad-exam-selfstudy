---
id: la.det.det-2
topic: la.det.det
source: 國立中興大學 113 學年度 碩士班招生考試 離散數學與線性代數 第 12 題（10 分）
---

## 題目

計算下列 $5 \times 5$ 實矩陣的行列式（determinant）：

$$A = \begin{bmatrix}
3 & 4 & 0 & 0 & 0 \\
2 & 5 & 0 & 0 & 0 \\
0 & -9 & 2 & 0 & 0 \\
4 & 5 & 0 & 6 & -7 \\
-2 & 0 & -6 & -13 & 16
\end{bmatrix}$$

## 解答

觀察矩陣 $A$ 的右上半部有大量零元素，整體呈現**分塊下三角矩陣（block lower triangular matrix）**結構：

$$A = \left[\begin{array}{cc|c|cc}
3 & 4 & 0 & 0 & 0 \\
2 & 5 & 0 & 0 & 0 \\
\hline
0 & -9 & 2 & 0 & 0 \\
\hline
4 & 5 & 0 & 6 & -7 \\
-2 & 0 & -6 & -13 & 16
\end{array}\right] = \begin{bmatrix}
B_1 & O & O \\
* & B_2 & O \\
* & * & B_3
\end{bmatrix}$$

其中三個對角方塊分別為：
$$B_1 = \begin{bmatrix} 3 & 4 \\ 2 & 5 \end{bmatrix}, \qquad B_2 = \begin{bmatrix} 2 \end{bmatrix}, \qquad B_3 = \begin{bmatrix} 6 & -7 \\ -13 & 16 \end{bmatrix}$$

由分塊三角矩陣（block triangular matrix）的行列式定理，下三角非對角區塊的元素（如 $-9, 4, 5, -2, -6$）皆不影響行列式的值，整體行列式即為各對角方塊行列式的乘積：
$$\det(A) = \det(B_1) \cdot \det(B_2) \cdot \det(B_3)$$

分別計算各塊行列式：
1. $\det(B_1) = 3 \times 5 - 4 \times 2 = 15 - 8 = 7$
2. $\det(B_2) = 2$
3. $\det(B_3) = 6 \times 16 - (-7)(-13) = 96 - 91 = 5$

相乘即得：
$$\det(A) = 7 \times 2 \times 5 = 70$$

## 答案

$\det(A) = 70$

## 常見錯誤

- **計算 $\det(B_3)$ 時負負得正的符號搞錯**：$(-7)(-13) = +91$，因此 $\det(B_3) = 96 - 91 = 5$；若多帶一個負號算成 $96 + 91 = 187$ 就會得到錯誤結果。
- **未辨識分塊下三角結構而硬做 $5 \times 5$ 高斯消去或餘因子展開**：雖然逐步沿第 $3$ 列或前兩列展開也能算出同樣答案，但先切出 $2 \times 2$、$1 \times 1$、$2 \times 2$ 分塊下三角結構可立即消除左下角所有干擾數字。
- **誤把分塊下三角當成「對角線元素直接相乘」**：只有當每個對角塊都是 $1 \times 1$（真正的三角矩陣）時才等於主對角線乘積；這裡 $B_1$ 與 $B_3$ 皆為 $2 \times 2$ 非三角方塊，必須分別算出其 $2 \times 2$ 行列式（$7$ 與 $5$），而非只乘 $3 \times 5 \times 2 \times 6 \times 16$。
