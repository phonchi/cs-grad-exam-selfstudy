---
id: la.ortho.inner-2
topic: la.ortho.inner
source: 國立臺灣師範大學 115 學年度 碩士班招生考試 數學基礎 第 4 題（12 分）
---

## 題目

在歐幾里得空間 $\mathbb{R}^3$ 中，給定兩個單位向量（unit vectors）：

$$\mathbf{v} = \frac{1}{\sqrt{10}}\begin{bmatrix} 3 \\ 1 \\ 0 \end{bmatrix}, \qquad \mathbf{w} = \frac{1}{\sqrt{5}}\begin{bmatrix} 0 \\ -2 \\ 1 \end{bmatrix}$$

請構造一個 $\mathbb{R}^3$ 上的正交線性算子（orthogonal linear operator）$T : \mathbb{R}^3 \to \mathbb{R}^3$，使得 $T(\mathbf{v}) = \mathbf{w}$，並寫出其標準矩陣 $Q$（滿足 $Q^T Q = I_3$ 且 $Q\mathbf{v} = \mathbf{w}$）。

## 解答

構造正交算子使 $T(\mathbf{v}) = \mathbf{w}$ 的最簡潔方法是將 $\mathbf{v}$ 與 $\mathbf{w}$ 分別擴充為 $\mathbb{R}^3$ 的兩組單範正交基底（orthonormal bases），再令 $T$ 將第一組基底逐一映至第二組基底。

### 步驟 1：將 $\mathbf{v}$ 擴充為 $\mathbb{R}^3$ 的單範正交基底 $\{\mathbf{v}_1, \mathbf{v}_2, \mathbf{v}_3\}$

1. 取 $\mathbf{v}_1 = \mathbf{v} = \dfrac{1}{\sqrt{10}}\begin{bmatrix} 3 \\ 1 \\ 0 \end{bmatrix}$（檢驗 $\|\mathbf{v}_1\| = \frac{\sqrt{9+1+0}}{\sqrt{10}} = 1$）。
2. 在 $xy$ 平面內取與 $\mathbf{v}_1$ 正交的單位向量：
   $$\mathbf{v}_2 = \frac{1}{\sqrt{10}}\begin{bmatrix} -1 \\ 3 \\ 0 \end{bmatrix}$$
3. 取同時垂直於 $\mathbf{v}_1$ 與 $\mathbf{v}_2$ 的單位向量（即 $z$ 軸方向）：
   $$\mathbf{v}_3 = \begin{bmatrix} 0 \\ 0 \\ 1 \end{bmatrix}$$

由此構成正交矩陣 $V = \begin{bmatrix} \mathbf{v}_1 & \mathbf{v}_2 & \mathbf{v}_3 \end{bmatrix} = \begin{bmatrix} \frac{3}{\sqrt{10}} & -\frac{1}{\sqrt{10}} & 0 \\ \frac{1}{\sqrt{10}} & \frac{3}{\sqrt{10}} & 0 \\ 0 & 0 & 1 \end{bmatrix}$，滿足 $V^T V = I_3$。

### 步驟 2：將 $\mathbf{w}$ 擴充為 $\mathbb{R}^3$ 的單範正交基底 $\{\mathbf{w}_1, \mathbf{w}_2, \mathbf{w}_3\}$

1. 取 $\mathbf{w}_1 = \mathbf{w} = \dfrac{1}{\sqrt{5}}\begin{bmatrix} 0 \\ -2 \\ 1 \end{bmatrix}$（檢驗 $\|\mathbf{w}_1\| = \frac{\sqrt{0+4+1}}{\sqrt{5}} = 1$）。
2. 在 $yz$ 平面內取與 $\mathbf{w}_1$ 正交的單位向量：
   $$\mathbf{w}_2 = \frac{1}{\sqrt{5}}\begin{bmatrix} 0 \\ 1 \\ 2 \end{bmatrix}$$
3. 取同時垂直於 $\mathbf{w}_1$ 與 $\mathbf{w}_2$ 的單位向量（即 $x$ 軸方向）：
   $$\mathbf{w}_3 = \begin{bmatrix} 1 \\ 0 \\ 0 \end{bmatrix}$$

由此構成正交矩陣 $W = \begin{bmatrix} \mathbf{w}_1 & \mathbf{w}_2 & \mathbf{w}_3 \end{bmatrix} = \begin{bmatrix} 0 & 0 & 1 \\ -\frac{2}{\sqrt{5}} & \frac{1}{\sqrt{5}} & 0 \\ \frac{1}{\sqrt{5}} & \frac{2}{\sqrt{5}} & 0 \end{bmatrix}$，滿足 $W^T W = I_3$。

### 步驟 3：計算正交矩陣 $Q = W V^T$

定義線性算子 $T(\mathbf{x}) = Q\mathbf{x}$，其中 $Q = W V^T$：
- 因為兩個正交矩陣之乘積仍為正交矩陣，故 $Q^T Q = (V W^T)(W V^T) = V I_3 V^T = I_3$，$T$ 為正交算子。
- 由於 $Q V = W V^T V = W$，比較第 $1$ 行即得 $Q \mathbf{v}_1 = \mathbf{w}_1$，即 $T(\mathbf{v}) = \mathbf{w}$。

展開矩陣乘法（注意 $\frac{1}{\sqrt{5}}\cdot\frac{1}{\sqrt{10}} = \frac{1}{5\sqrt{2}} = \frac{\sqrt{2}}{10}$）：
$$\begin{aligned}
Q = W V^T &= \begin{bmatrix}
0 & 0 & 1 \\
-\frac{2}{\sqrt{5}} & \frac{1}{\sqrt{5}} & 0 \\
\frac{1}{\sqrt{5}} & \frac{2}{\sqrt{5}} & 0
\end{bmatrix}
\begin{bmatrix}
\frac{3}{\sqrt{10}} & \frac{1}{\sqrt{10}} & 0 \\
-\frac{1}{\sqrt{10}} & \frac{3}{\sqrt{10}} & 0 \\
0 & 0 & 1
\end{bmatrix} \\
&= \begin{bmatrix}
0 & 0 & 1 \\
\frac{-6 - 1}{\sqrt{50}} & \frac{-2 + 3}{\sqrt{50}} & 0 \\
\frac{3 - 2}{\sqrt{50}} & \frac{1 + 6}{\sqrt{50}} & 0
\end{bmatrix}
= \begin{bmatrix}
0 & 0 & 1 \\
-\frac{7\sqrt{2}}{10} & \frac{\sqrt{2}}{10} & 0 \\
\frac{\sqrt{2}}{10} & \frac{7\sqrt{2}}{10} & 0
\end{bmatrix}
\end{aligned}$$

### 步驟 4：驗算

1. 正交性：$Q^T Q = I_3$（因 $(-\frac{7\sqrt{2}}{10})^2 + (\frac{\sqrt{2}}{10})^2 = \frac{98 + 2}{100} = 1$，且各行兩兩內積為 $0$）。
2. 映像驗證：
   $$Q\mathbf{v} = \begin{bmatrix} 0 & 0 & 1 \\ -\frac{7\sqrt{2}}{10} & \frac{\sqrt{2}}{10} & 0 \\ \frac{\sqrt{2}}{10} & \frac{7\sqrt{2}}{10} & 0 \end{bmatrix} \frac{1}{\sqrt{10}}\begin{bmatrix} 3 \\ 1 \\ 0 \end{bmatrix} = \frac{\sqrt{2}}{10\sqrt{10}}\begin{bmatrix} 0 \\ -21 + 1 \\ 3 + 7 \end{bmatrix} = \frac{1}{10\sqrt{5}}\begin{bmatrix} 0 \\ -20 \\ 10 \end{bmatrix} = \frac{1}{\sqrt{5}}\begin{bmatrix} 0 \\ -2 \\ 1 \end{bmatrix} = \mathbf{w}$$

（註：滿足題意的正交算子不唯一；亦可使用豪斯霍爾德鏡射矩陣 $H = I - 2\dfrac{(\mathbf{v}-\mathbf{w})(\mathbf{v}-\mathbf{w})^T}{\|\mathbf{v}-\mathbf{w}\|^2}$ 構造，同樣滿足 $H^T H = I$ 且 $H\mathbf{v} = \mathbf{w}$。）

## 答案

一個滿足 $T(\mathbf{v}) = \mathbf{w}$ 的正交算子為 $T(\mathbf{x}) = Q\mathbf{x}$，其中：

$$Q = \begin{bmatrix}
0 & 0 & 1 \\[4pt]
-\dfrac{7\sqrt{2}}{10} & \dfrac{\sqrt{2}}{10} & 0 \\[8pt]
\dfrac{\sqrt{2}}{10} & \dfrac{7\sqrt{2}}{10} & 0
\end{bmatrix}$$

（寫成顯式公式即 $T(x_1, x_2, x_3) = \left(x_3,\ -\dfrac{7\sqrt{2}}{10}x_1 + \dfrac{\sqrt{2}}{10}x_2,\ \dfrac{\sqrt{2}}{10}x_1 + \dfrac{7\sqrt{2}}{10}x_2\right)$；答案不唯一。）

## 常見錯誤

- **公式乘反寫成 $Q = V W^T$**：由 $Q V = W$ 解出的是 $Q = W V^{-1} = W V^T$；若誤算成 $V W^T$ 則是把 $\mathbf{w}$ 映到 $\mathbf{v}$（$Q^{-1}$）而非把 $\mathbf{v}$ 映到 $\mathbf{w}$。
- **擴充基底時忘記檢查正交性或忘記正規化**：只要 $V$ 或 $W$ 的任一行不是單位向量或兩行內積不為 $0$，乘積 $W V^T$ 就不具正交性（$Q^T Q \ne I_3$）。
- **只找滿足 $A\mathbf{v} = \mathbf{w}$ 的一般矩陣而未保證正交性**：例如直接取外積矩陣 $\mathbf{w}\mathbf{v}^T$ 雖滿足 $(\mathbf{w}\mathbf{v}^T)\mathbf{v} = \mathbf{w}$，但其秩僅為 $1$，絕非正交矩陣。
