---
id: la.space.transform-2
topic: la.space.transform
source: 國立臺灣師範大學 114 學年度 碩士班招生考試 數學基礎 第 3 題（10 分）
---

## 題目

設 $\mathcal{A} = \{\mathbf{u}_1, \mathbf{u}_2, \dots, \mathbf{u}_n\}$ 為 $\mathbb{R}^n$ 的一組有序基底，並定義另一組有序基底 $\mathcal{B} = \{\mathbf{v}_1, \mathbf{v}_2, \dots, \mathbf{v}_n\}$，其中每個新基底向量皆為舊基底向量的後綴和（suffix sum）：

$$\mathbf{v}_i = \mathbf{u}_i + \mathbf{u}_{i+1} + \cdots + \mathbf{u}_n \qquad (i = 1, 2, \dots, n)$$

若向量 $\mathbf{w} \in \mathbb{R}^n$ 相對於基底 $\mathcal{A}$ 的座標向量為 $[\mathbf{w}]_{\mathcal{A}} = \begin{bmatrix} a_1 \\ a_2 \\ \vdots \\ a_n \end{bmatrix}$，請計算 $\mathbf{w}$ 相對於基底 $\mathcal{B}$ 的座標向量 $[\mathbf{w}]_{\mathcal{B}}$。

## 解答

### 方法一：直接展開基底並比較係數

設 $[\mathbf{w}]_{\mathcal{B}} = \begin{bmatrix} b_1 \\ b_2 \\ \vdots \\ b_n \end{bmatrix}$，亦即 $\mathbf{w} = \sum_{i=1}^{n} b_i \mathbf{v}_i$。將 $\mathbf{v}_i = \sum_{j=i}^{n} \mathbf{u}_j$ 代入並交換求和順序：
$$\mathbf{w} = \sum_{i=1}^{n} b_i \left(\sum_{j=i}^{n} \mathbf{u}_j\right) = \sum_{j=1}^{n} \left(\sum_{i=1}^{j} b_i\right) \mathbf{u}_j$$

另一方面，依已知條件 $\mathbf{w} = \sum_{j=1}^{n} a_j \mathbf{u}_j$。因為 $\mathcal{A} = \{\mathbf{u}_1, \dots, \mathbf{u}_n\}$ 為基底，座標表示唯一，逐項比較 $\mathbf{u}_j$ 的係數得：
$$\begin{cases}
b_1 = a_1 \\
b_1 + b_2 = a_2 \\
b_1 + b_2 + b_3 = a_3 \\
\quad \vdots \\
b_1 + b_2 + \cdots + b_n = a_n
\end{cases}$$

將相鄰兩式相減（第 $j$ 式減去第 $j - 1$ 式），立即解得：
$$b_1 = a_1, \qquad b_j = a_j - a_{j-1} \quad (j = 2, 3, \dots, n)$$

### 方法二：以基底變換矩陣（Change-of-Basis Matrix）驗證

由 $\mathcal{B}$ 至 $\mathcal{A}$ 的轉移矩陣 $P_{\mathcal{A} \leftarrow \mathcal{B}} = \begin{bmatrix} [\mathbf{v}_1]_{\mathcal{A}} & [\mathbf{v}_2]_{\mathcal{A}} & \cdots & [\mathbf{v}_n]_{\mathcal{A}} \end{bmatrix}$ 為下三角全 $1$ 矩陣：
$$P_{\mathcal{A} \leftarrow \mathcal{B}} = \begin{bmatrix} 1 & 0 & 0 & \cdots & 0 \\ 1 & 1 & 0 & \cdots & 0 \\ 1 & 1 & 1 & \cdots & 0 \\ \vdots & \vdots & \vdots & \ddots & \vdots \\ 1 & 1 & 1 & \cdots & 1 \end{bmatrix}$$
對增廣矩陣 $[P_{\mathcal{A} \leftarrow \mathcal{B}} \mid I]$ 依序執行列運算 $R_n \leftarrow R_n - R_{n-1},\ R_{n-1} \leftarrow R_{n-1} - R_{n-2},\ \dots,\ R_2 \leftarrow R_2 - R_1$，求得其反矩陣為雙對角矩陣：
$$P_{\mathcal{B} \leftarrow \mathcal{A}} = (P_{\mathcal{A} \leftarrow \mathcal{B}})^{-1} = \begin{bmatrix} 1 & 0 & 0 & \cdots & 0 \\ -1 & 1 & 0 & \cdots & 0 \\ 0 & -1 & 1 & \cdots & 0 \\ \vdots & \ddots & \ddots & \ddots & \vdots \\ 0 & \cdots & 0 & -1 & 1 \end{bmatrix}$$
故：
$$[\mathbf{w}]_{\mathcal{B}} = P_{\mathcal{B} \leftarrow \mathcal{A}} [\mathbf{w}]_{\mathcal{A}} = \begin{bmatrix} a_1 \\ a_2 - a_1 \\ a_3 - a_2 \\ \vdots \\ a_n - a_{n-1} \end{bmatrix}$$

## 答案

$$[\mathbf{w}]_{\mathcal{B}} = \begin{bmatrix} a_1 \\ a_2 - a_1 \\ a_3 - a_2 \\ \vdots \\ a_n - a_{n-1} \end{bmatrix}$$

## 常見錯誤

- **弄反轉移矩陣方向，直接乘上 $P_{\mathcal{A} \leftarrow \mathcal{B}}$**：誤把 $P_{\mathcal{A} \leftarrow \mathcal{B}} [\mathbf{w}]_{\mathcal{A}}$ 當作答案，算出前綴和 $[a_1, a_1+a_2, \dots, a_1+\cdots+a_n]^T$；實際上已知 $[\mathbf{v}_i]_{\mathcal{A}}$ 排成的是把 $\mathcal{B}$-座標轉成 $\mathcal{A}$-座標的矩陣，要從 $\mathcal{A}$ 轉到 $\mathcal{B}$ 必須取其反矩陣。
- **把差分方向寫反成 $a_{j-1} - a_j$**：應回代 $n = 2$ 快速檢查：$a_1 \mathbf{v}_1 + (a_2 - a_1)\mathbf{v}_2 = a_1(\mathbf{u}_1 + \mathbf{u}_2) + (a_2 - a_1)\mathbf{u}_2 = a_1\mathbf{u}_1 + a_2\mathbf{u}_2$，立刻確認符號正確。
- **將 $\mathbf{u}_i = \mathbf{v}_i - \mathbf{v}_{i+1}$ 誤直接當成座標關係**：$\mathbf{u}_i = \mathbf{v}_i - \mathbf{v}_{i+1}$（對 $i < n$）是**基底向量**的關係，代入 $\sum a_i \mathbf{u}_i = \sum_{i=1}^{n-1} a_i(\mathbf{v}_i - \mathbf{v}_{i+1}) + a_n \mathbf{v}_n$ 重新整理 $\mathbf{v}_j$ 的係數後，得到的是 $b_j = a_j - a_{j-1}$，而非 $a_j - a_{j+1}$。
