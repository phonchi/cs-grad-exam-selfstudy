---
id: la.sym.spectral-2
topic: la.sym.spectral
source: 國立中正大學 109 學年度 碩士班招生考試 數學 第 3 題（10 分）
---

## 題目

已知實對稱矩陣：

$$A = \begin{bmatrix} -1 & 1 & -1 \\ 1 & -1 & -1 \\ -1 & -1 & -1 \end{bmatrix}$$

的特徵值為 $1, -2, -2$。請找出一個正交矩陣（orthogonal matrix）$P$ 與一個對角矩陣（diagonal matrix）$D$，使得 $A = P D P^T$。

## 解答

因 $A$ 為實對稱矩陣，對應於相異特徵值的特徵向量必自動正交；對於重根特徵值 $\lambda = -2$，則須於其二維特徵空間內以格拉姆—施密特正交化（Gram-Schmidt process）求出一組單範正交基底。

### 步驟 1：求特徵值 $\lambda_1 = 1$ 的單位特徵向量

解 $(A - I)\mathbf{x} = \mathbf{0}$：
$$A - I = \begin{bmatrix} -2 & 1 & -1 \\ 1 & -2 & -1 \\ -1 & -1 & -2 \end{bmatrix} \xrightarrow{\text{列運算}} \begin{bmatrix} 1 & 0 & 1 \\ 0 & 1 & 1 \\ 0 & 0 & 0 \end{bmatrix}$$
得 $x_1 = -x_3,\ x_2 = -x_3$。取 $x_3 = -1$ 得特徵向量 $\mathbf{v}_1 = \begin{bmatrix} 1 \\ 1 \\ -1 \end{bmatrix}$，正規化（$\|\mathbf{v}_1\| = \sqrt{3}$）：
$$\mathbf{q}_1 = \frac{1}{\sqrt{3}}\begin{bmatrix} 1 \\ 1 \\ -1 \end{bmatrix}$$

### 步驟 2：求重根特徵值 $\lambda_2 = \lambda_3 = -2$ 的單範正交特徵向量

解 $(A + 2I)\mathbf{x} = \mathbf{0}$：
$$A + 2I = \begin{bmatrix} 1 & 1 & -1 \\ 1 & 1 & -1 \\ -1 & -1 & 1 \end{bmatrix} \xrightarrow{\text{列運算}} \begin{bmatrix} 1 & 1 & -1 \\ 0 & 0 & 0 \\ 0 & 0 & 0 \end{bmatrix}$$
得 $x_1 + x_2 - x_3 = 0 \implies x_3 = x_1 + x_2$。取一組基底：
$$\mathbf{u}_1 = \begin{bmatrix} 1 \\ -1 \\ 0 \end{bmatrix}, \qquad \mathbf{u}_2 = \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix}$$

對 $\{\mathbf{u}_1, \mathbf{u}_2\}$ 進行格拉姆—施密特正交化：
1. 令 $\mathbf{w}_1 = \mathbf{u}_1 = \begin{bmatrix} 1 \\ -1 \\ 0 \end{bmatrix}$，正規化（$\|\mathbf{w}_1\| = \sqrt{2}$）：
   $$\mathbf{q}_2 = \frac{1}{\sqrt{2}}\begin{bmatrix} 1 \\ -1 \\ 0 \end{bmatrix}$$
2. 計算正交分量 $\mathbf{w}_2$：
   $$\mathbf{w}_2 = \mathbf{u}_2 - \frac{\mathbf{u}_2 \cdot \mathbf{w}_1}{\mathbf{w}_1 \cdot \mathbf{w}_1}\mathbf{w}_1 = \begin{bmatrix} 1 \\ 0 \\ 1 \end{bmatrix} - \frac{1}{2}\begin{bmatrix} 1 \\ -1 \\ 0 \end{bmatrix} = \begin{bmatrix} \frac{1}{2} \\ \frac{1}{2} \\ 1 \end{bmatrix} = \frac{1}{2}\begin{bmatrix} 1 \\ 1 \\ 2 \end{bmatrix}$$
   將方向向量 $\begin{bmatrix} 1 \\ 1 \\ 2 \end{bmatrix}$ 正規化（長度為 $\sqrt{1 + 1 + 4} = \sqrt{6}$）：
   $$\mathbf{q}_3 = \frac{1}{\sqrt{6}}\begin{bmatrix} 1 \\ 1 \\ 2 \end{bmatrix}$$

### 步驟 3：組合 $P$ 與 $D$ 並驗證

檢查三行兩兩內積：$\mathbf{q}_1 \cdot \mathbf{q}_2 = 0$、$\mathbf{q}_1 \cdot \mathbf{q}_3 = 0$、$\mathbf{q}_2 \cdot \mathbf{q}_3 = 0$，且每行長度皆為 $1$，故 $P = \begin{bmatrix} \mathbf{q}_1 & \mathbf{q}_2 & \mathbf{q}_3 \end{bmatrix}$ 為正交矩陣（$P^T P = I$），並與對角矩陣 $D = \operatorname{diag}(1, -2, -2)$ 滿足 $A = P D P^T$。

## 答案

$$P = \begin{bmatrix} \dfrac{1}{\sqrt{3}} & \dfrac{1}{\sqrt{2}} & \dfrac{1}{\sqrt{6}} \\[8pt] \dfrac{1}{\sqrt{3}} & -\dfrac{1}{\sqrt{2}} & \dfrac{1}{\sqrt{6}} \\[8pt] -\dfrac{1}{\sqrt{3}} & 0 & \dfrac{2}{\sqrt{6}} \end{bmatrix}, \qquad D = \begin{bmatrix} 1 & 0 & 0 \\ 0 & -2 & 0 \\ 0 & 0 & -2 \end{bmatrix}$$

（$P$ 的各行可依特徵值排列順序對應重排，或各自乘上 $-1$，於 $\lambda = -2$ 之特徵空間內亦可改選其他單範正交基底。）

## 常見錯誤

- **重根特徵空間的兩個基底向量忘記做正交化**：直接將 $\mathbf{u}_1 = (1, -1, 0)^T$ 與 $\mathbf{u}_2 = (1, 0, 1)^T$ 分別除以長度後放入 $P$；由於 $\mathbf{u}_1 \cdot \mathbf{u}_2 = 1 \ne 0$，所得矩陣不是正交矩陣（$P^T P \ne I$），因此 $P D P^T \ne A$。
- **忘記將特徵向量正規化為單位向量**：僅正交但長度不為 $1$ 時，$P^T \ne P^{-1}$，必須將每個行向量除以其歐幾里得範數。
- **$P$ 的行順序與 $D$ 的對角特徵值順序不一致**：$P$ 的第 $i$ 行必須對應 $D$ 的第 $(i, i)$ 個特徵值，否則 $P D P^T$ 不會還原為 $A$。
