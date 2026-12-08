---
id: la.ortho.inner-1
topic: la.ortho.inner
source: 國立臺灣大學 114 學年度 碩士班招生考試 數學(A) 第 8(A) 題（10 分）
---

## 題目

設實內積空間 $V = P_3(\mathbb{R})$（次數不超過 $3$ 的實係數多項式空間）配備如下積分內積（inner product）：

$$\langle f, g \rangle = \int_{-1}^{1} f(x) g(x)\,dx$$

令 $\mathcal{B} = \{1, x, x^2, x^3\}$ 為 $V$ 的標準有序基底，且對任意 $f, g \in V$，以 $[f]$ 與 $[g]$ 分別表示它們相對於基底 $\mathcal{B}$ 的座標行向量。請找出 $4 \times 4$ 的格拉姆矩陣（Gram matrix）$A$，使得對所有 $f, g \in V$ 皆滿足：

$$\langle f, g \rangle = [f]^T A [g]$$

## 解答

1. **利用內積的雙線性與基底定義格拉姆矩陣元素**：
   令基底元素為 $e_k(x) = x^k$（$k = 0, 1, 2, 3$）。對任意 $f(x) = \sum_{i=0}^{3} c_i x^i$ 與 $g(x) = \sum_{j=0}^{3} d_j x^j$，由內積之雙線性：
   $$\langle f, g \rangle = \sum_{i=0}^{3} \sum_{j=0}^{3} c_i d_j \langle x^i, x^j \rangle = [f]^T A [g]$$
   因此矩陣 $A$（列與行以 $i, j \in \{0, 1, 2, 3\}$ 編號）的 $(i, j)$ 元素即為：
   $$A_{i, j} = \langle x^i, x^j \rangle = \int_{-1}^{1} x^{i+j}\,dx$$

2. **計算各次冪在對稱區間 $[-1, 1]$ 上的定積分**：
   對於非負整數 $m = i + j$：
   $$\int_{-1}^{1} x^m\,dx = \left[\frac{x^{m+1}}{m+1}\right]_{-1}^{1} = \frac{1 - (-1)^{m+1}}{m+1} = \begin{cases} \dfrac{2}{m + 1}, & \text{若 } m \text{ 為偶數} \\[8pt] 0, & \text{若 } m \text{ 為奇數} \end{cases}$$

   列出所有需要的積分值：
   - $m = 0$：$\int_{-1}^{1} 1\,dx = 2$
   - $m = 1$：$\int_{-1}^{1} x\,dx = 0$
   - $m = 2$：$\int_{-1}^{1} x^2\,dx = \dfrac{2}{3}$
   - $m = 3$：$\int_{-1}^{1} x^3\,dx = 0$
   - $m = 4$：$\int_{-1}^{1} x^4\,dx = \dfrac{2}{5}$
   - $m = 5$：$\int_{-1}^{1} x^5\,dx = 0$
   - $m = 6$：$\int_{-1}^{1} x^6\,dx = \dfrac{2}{7}$

3. **填入 $4 \times 4$ 格拉姆矩陣 $A$**：
   $$A = \begin{bmatrix}
   \langle 1, 1 \rangle & \langle 1, x \rangle & \langle 1, x^2 \rangle & \langle 1, x^3 \rangle \\
   \langle x, 1 \rangle & \langle x, x \rangle & \langle x, x^2 \rangle & \langle x, x^3 \rangle \\
   \langle x^2, 1 \rangle & \langle x^2, x \rangle & \langle x^2, x^2 \rangle & \langle x^2, x^3 \rangle \\
   \langle x^3, 1 \rangle & \langle x^3, x \rangle & \langle x^3, x^2 \rangle & \langle x^3, x^3 \rangle
   \end{bmatrix}
   = \begin{bmatrix}
   2 & 0 & \frac{2}{3} & 0 \\[4pt]
   0 & \frac{2}{3} & 0 & \frac{2}{5} \\[4pt]
   \frac{2}{3} & 0 & \frac{2}{5} & 0 \\[4pt]
   0 & \frac{2}{5} & 0 & \frac{2}{7}
   \end{bmatrix}$$

   （檢驗：$A$ 為實對稱正定漢克爾矩陣（Hankel matrix），符合內積的對稱性與正定性。）

## 答案

$$A = \begin{bmatrix}
2 & 0 & \dfrac{2}{3} & 0 \\[8pt]
0 & \dfrac{2}{3} & 0 & \dfrac{2}{5} \\[8pt]
\dfrac{2}{3} & 0 & \dfrac{2}{5} & 0 \\[8pt]
0 & \dfrac{2}{5} & 0 & \dfrac{2}{7}
\end{bmatrix}$$

## 常見錯誤

- **誤將積分區間算成 $[0, 1]$ 而得到希爾伯特矩陣（Hilbert matrix）**：在 $[0, 1]$ 上積分為 $\frac{1}{i+j+1}$，但本題區間為對稱區間 $[-1, 1]$，奇數次冪積分為 $0$、偶數次冪積分為 $\frac{2}{i+j+1}$。
- **漏寫下限 $-1$ 導致偶數次冪少乘 $2$**：計算 $\int_{-1}^{1} x^{2k}\,dx$ 時忘記減去下限 $\frac{(-1)^{2k+1}}{2k+1} = -\frac{1}{2k+1}$，誤寫成 $\frac{1}{2k+1}$ 而少了一倍。
- **把 $P_3(\mathbb{R})$ 維度誤算為 $3$**：次數不超過 $3$ 的多項式空間包含常數項 $1$ 到 $x^3$ 共 $4$ 個基底元素，因此格拉姆矩陣是 $4 \times 4$ 而非 $3 \times 3$。
