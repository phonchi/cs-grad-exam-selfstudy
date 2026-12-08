---
id: la.eigen.eigen-1
topic: la.eigen.eigen
source: 國立政治大學 111 學年度 碩士暨碩士在職專班招生考試 計算機數學 第 12(b) 題（5 分）
---

## 題目

考慮下列向量遞迴關係：

$$(M^T M + 4I)\mathbf{x}_{n+1} = (M^T M - 4I)\mathbf{x}_n \qquad (n \in \mathbb{Z}_{\ge 0})$$

其中 $M \in \mathbb{R}^{5 \times 3}$ 為實矩陣，$I$ 為 $3 \times 3$ 單位矩陣。令遞迴關係改寫為 $\mathbf{x}_{n+1} = A\mathbf{x}_n$（故 $\mathbf{x}_n = A^n \mathbf{x}_0$），其中 $A$ 為與 $\mathbf{x}_i$ 無關的 $3 \times 3$ 矩陣。已知 $\lambda$ 為 $M^T M$ 的一個特徵值，其對應的特徵向量為非零向量 $\mathbf{v} \in \mathbb{R}^3$。請推導矩陣 $A$ 的一組特徵對（eigenpair，包含特徵值與其對應之特徵向量）。

## 解答

### 步驟 1：確認 $M^T M + 4I$ 可逆並寫出矩陣 $A$

對任意非零向量 $\mathbf{y} \in \mathbb{R}^3$：
$$\mathbf{y}^T (M^T M) \mathbf{y} = (M\mathbf{y})^T (M\mathbf{y}) = \|M\mathbf{y}\|_2^2 \ge 0$$
因此 $M^T M$ 為實對稱半正定矩陣（positive semidefinite），其所有特徵值皆為非負實數，特別地 $\lambda \ge 0$。

由此可知 $M^T M + 4I$ 的所有特徵值皆形如 $\lambda + 4 \ge 4 > 0$（絕不為 $0$），故 $M^T M + 4I$ 為對稱正定且**可逆**矩陣。將原遞迴式兩邊左乘 $(M^T M + 4I)^{-1}$，可得：
$$\mathbf{x}_{n+1} = (M^T M + 4I)^{-1}(M^T M - 4I)\mathbf{x}_n$$
亦即：
$$A = (M^T M + 4I)^{-1}(M^T M - 4I)$$

### 步驟 2：由 $M^T M \mathbf{v} = \lambda \mathbf{v}$ 推導 $A$ 的特徵對

已知 $M^T M \mathbf{v} = \lambda \mathbf{v}$（$\mathbf{v} \ne \mathbf{0}$ 且 $\lambda \ge 0$）：

1. 先計算 $(M^T M - 4I)\mathbf{v}$：
   $$(M^T M - 4I)\mathbf{v} = M^T M \mathbf{v} - 4\mathbf{v} = (\lambda - 4)\mathbf{v}$$

2. 再計算 $(M^T M + 4I)^{-1}\mathbf{v}$：
   因為 $(M^T M + 4I)\mathbf{v} = (\lambda + 4)\mathbf{v}$ 且 $\lambda + 4 > 0$，兩邊左乘 $(M^T M + 4I)^{-1}$ 並同除以 $\lambda + 4$ 得：
   $$(M^T M + 4I)^{-1}\mathbf{v} = \frac{1}{\lambda + 4}\mathbf{v}$$

3. 合併求 $A\mathbf{v}$：
   $$\begin{aligned}
   A\mathbf{v} &= (M^T M + 4I)^{-1}(M^T M - 4I)\mathbf{v} \\
   &= (M^T M + 4I)^{-1}\big((\lambda - 4)\mathbf{v}\big) \\
   &= (\lambda - 4)(M^T M + 4I)^{-1}\mathbf{v} \\
   &= \frac{\lambda - 4}{\lambda + 4}\,\mathbf{v}
   \end{aligned}$$

由於 $\mathbf{v} \ne \mathbf{0}$，故 $\left(\dfrac{\lambda - 4}{\lambda + 4},\ \mathbf{v}\right)$ 即為矩陣 $A$ 的一組特徵對。

## 答案

矩陣 $A$ 的一組特徵對為：
- 特徵值：$\mu = \dfrac{\lambda - 4}{\lambda + 4}$
- 對應特徵向量：$\mathbf{v}$

## 常見錯誤

- **未說明 $\lambda + 4 \ne 0$（即 $M^T M + 4I$ 可逆）**：一般實方陣 $B$ 未必保證 $B + 4I$ 可逆（若 $B$ 有特徵值 $-4$ 則奇異），本題關鍵在於 $M^T M$ 為半正定矩陣故 $\lambda \ge 0$，從而 $\lambda + 4 \ge 4 > 0$。
- **分子分母符號寫反**：因題目為 $(M^T M + 4I)\mathbf{x}_{n+1} = (M^T M - 4I)\mathbf{x}_n$，移項後 $M^T M + 4I$ 取反矩陣在分母，故特徵值為 $\frac{\lambda - 4}{\lambda + 4}$，切勿誤寫成 $\frac{\lambda + 4}{\lambda - 4}$。
- **誤以為取反矩陣或做矩陣有理函數會改變特徵向量**：若 $B\mathbf{v} = \lambda \mathbf{v}$，則對任意使分母可逆的有理函數 $f(B) = q(B)^{-1}p(B)$，相同的向量 $\mathbf{v}$ 仍是其特徵向量，僅特徵值變為 $f(\lambda)$。
