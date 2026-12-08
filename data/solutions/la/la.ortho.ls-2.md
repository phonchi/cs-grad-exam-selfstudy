---
id: la.ortho.ls-2
topic: la.ortho.ls
source: 國立臺灣大學 106 學年度 碩士班招生考試 數學 第 3 題（10 分）
---

## 題目

設 $(x, y)$ 為平面 $\mathbb{R}^2$ 中異於原點 $(0, 0)$ 的一點，並設 $L$ 為 $\mathbb{R}^2$ 中通過原點 $(0, 0)$ 與點 $(x, y)$ 的直線。請計算將 $\mathbb{R}^2$ 中任意向量正交投影（orthogonal projection）至直線 $L$ 的線性變換，相對於 $\mathbb{R}^2$ 標準基底的矩陣表示式。

## 解答

1. **以方向向量表示一維子空間 $L$**：
   令非零行向量 $\mathbf{u} = \begin{bmatrix} x \\ y \end{bmatrix} \in \mathbb{R}^2$，因 $(x, y) \ne (0, 0)$，故 $\|\mathbf{u}\|^2 = \mathbf{u}^T \mathbf{u} = x^2 + y^2 > 0$。直線 $L$ 即為由 $\mathbf{u}$ 生成的一維子空間：
   $$L = \operatorname{span}\{\mathbf{u}\}$$

2. **推導正交投影公式與投影矩陣 $P$**：
   對任意向量 $\mathbf{v} \in \mathbb{R}^2$，其在 $\mathbf{u}$ 方向上的正交投影為：
   $$\operatorname{proj}_L(\mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\mathbf{u} \cdot \mathbf{u}}\,\mathbf{u} = \mathbf{u}\left(\frac{\mathbf{u}^T \mathbf{v}}{\mathbf{u}^T \mathbf{u}}\right) = \left(\frac{\mathbf{u}\mathbf{u}^T}{\mathbf{u}^T \mathbf{u}}\right)\mathbf{v}$$
   （亦可直接套用子空間正交投影矩陣公式 $P = A(A^T A)^{-1} A^T$，其中 $A = \mathbf{u} \in \mathbb{R}^{2 \times 1}$。）

3. **展開矩陣元素**：
   $$\mathbf{u}\mathbf{u}^T = \begin{bmatrix} x \\ y \end{bmatrix} \begin{bmatrix} x & y \end{bmatrix} = \begin{bmatrix} x^2 & xy \\ xy & y^2 \end{bmatrix}, \qquad \mathbf{u}^T \mathbf{u} = x^2 + y^2$$
   因此正交投影之標準矩陣為：
   $$P = \frac{1}{x^2 + y^2}\begin{bmatrix} x^2 & xy \\ xy & y^2 \end{bmatrix} = \begin{bmatrix} \dfrac{x^2}{x^2 + y^2} & \dfrac{xy}{x^2 + y^2} \\[8pt] \dfrac{xy}{x^2 + y^2} & \dfrac{y^2}{x^2 + y^2} \end{bmatrix}$$

4. **性質驗證**：
   - 對稱性：$P^T = P$；
   - 冪等性：$P^2 = \frac{1}{(x^2+y^2)^2} \mathbf{u}(\mathbf{u}^T \mathbf{u})\mathbf{u}^T = \frac{1}{x^2+y^2}\mathbf{u}\mathbf{u}^T = P$；
   - $P\begin{bmatrix} x \\ y \end{bmatrix} = \begin{bmatrix} x \\ y \end{bmatrix}$ 且對正交向量 $\begin{bmatrix} -y \\ x \end{bmatrix}$ 有 $P\begin{bmatrix} -y \\ x \end{bmatrix} = \begin{bmatrix} 0 \\ 0 \end{bmatrix}$。

## 答案

$$\frac{1}{x^2 + y^2}\begin{bmatrix} x^2 & xy \\ xy & y^2 \end{bmatrix}$$

## 常見錯誤

- **忘記除以 $\|\mathbf{u}\|^2 = x^2 + y^2$**：誤寫成 $\begin{bmatrix} x^2 & xy \\ xy & y^2 \end{bmatrix}$，未將方向向量正規化（只有在 $\mathbf{u}$ 為單位向量時才不需除以 $x^2 + y^2$）。
- **分母多開根號寫成 $\sqrt{x^2 + y^2}$**：單位向量為 $\hat{\mathbf{u}} = \frac{\mathbf{u}}{\|\mathbf{u}\|}$，投影矩陣為 $\hat{\mathbf{u}}\hat{\mathbf{u}}^T = \frac{\mathbf{u}\mathbf{u}^T}{\|\mathbf{u}\|^2}$，分母是兩次 $\|\mathbf{u}\|$ 相乘即 $x^2 + y^2$，不可只除 $\sqrt{x^2 + y^2}$。
- **將 $\mathbf{u}\mathbf{u}^T$（$2 \times 2$ 外積矩陣）與 $\mathbf{u}^T \mathbf{u}$（純量內積）順序寫反**：分子必須是行向量乘列向量 $\mathbf{u}\mathbf{u}^T$ 才會得到 $2 \times 2$ 矩陣。
