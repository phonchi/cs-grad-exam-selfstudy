---
id: la.ortho.ls-1
topic: la.ortho.ls
source: 國立政治大學 111 學年度 碩士暨碩士在職專班招生考試 計算機數學 第 11(a) 題（4 分）
---

## 題目

設實矩陣 $A \in \mathbb{R}^{m \times n}$ 具有滿秩（full rank，即 $\operatorname{rank}(A)=\min(m,n)$），且 $\mathbf{b} \in \mathbb{R}^m$。對於線性系統 $A\mathbf{x} = \mathbf{b}$，請逐步推導其最小平方解（least-squares solution）。

## 解答

最小平方解 $\hat{\mathbf{x}}\in\mathbb R^n$ 是使殘差向量（residual vector）的歐幾里得範數平方 $\|A\mathbf x-\mathbf b\|_2^2$ 最小的任一向量。

題目只說 $A$ 滿秩，所以要分 $m\ge n$（解唯一）與 $m<n$（解不唯一）兩種情況。以下以正交投影幾何觀點逐步推導（並附上微積分驗證）：

### 步驟 1：轉化為行空間上的正交投影條件

對所有 $\mathbf{x} \in \mathbb{R}^n$，向量 $A\mathbf{x}$ 構成 $A$ 的行空間（column space）$\operatorname{Col}(A) \subseteq \mathbb{R}^m$。欲使 $\mathbf{b}$ 與 $\operatorname{Col}(A)$ 中一點 $A\hat{\mathbf{x}}$ 的距離 $\|A\hat{\mathbf{x}} - \mathbf{b}\|_2$ 最小，依據最佳逼近定理（Best Approximation Theorem），$A\hat{\mathbf{x}}$ 必為 $\mathbf{b}$ 在 $\operatorname{Col}(A)$ 上的正交投影，亦即誤差向量 $\mathbf{e} = \mathbf{b} - A\hat{\mathbf{x}}$ 必須正交於 $\operatorname{Col}(A)$ 中的所有向量：
$$\mathbf{b} - A\hat{\mathbf{x}} \in \operatorname{Col}(A)^{\perp}$$

### 步驟 2：建立正規方程式（Normal Equations）

由基本子空間的正交補集關係 $\operatorname{Col}(A)^{\perp} = N(A^T)$（$A^T$ 的核空間），上述正交條件等價於 $A$ 的每一行都與 $\mathbf{b} - A\hat{\mathbf{x}}$ 內積為零：
$$A^T(\mathbf{b} - A\hat{\mathbf{x}}) = \mathbf{0}$$
展開移項即得正規方程式（normal equations）：
$$A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$$

（亦可由微積分推導：展開目標函數 $f(\mathbf{x}) = \|A\mathbf{x} - \mathbf{b}\|_2^2 = \mathbf{x}^T A^T A \mathbf{x} - 2\mathbf{b}^T A \mathbf{x} + \mathbf{b}^T \mathbf{b}$，對 $\mathbf{x}$ 取梯度並令其為零向量：$\nabla f(\mathbf{x}) = 2A^T A\mathbf{x} - 2A^T \mathbf{b} = \mathbf{0} \implies A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$。）

### 步驟 3：當 $m\ge n$，證明 $A^T A$ 可逆並解出 $\hat{\mathbf{x}}$

為將 $A^T A$ 移項求逆，必須先確認 $n \times n$ 方陣 $A^T A$ 為非奇異矩陣（可逆）。設 $\mathbf{z} \in \mathbb{R}^n$ 滿足 $A^T A \mathbf{z} = \mathbf{0}$，兩邊左乘 $\mathbf{z}^T$：
$$\mathbf{z}^T A^T A \mathbf{z} = 0 \implies (A\mathbf{z})^T (A\mathbf{z}) = \|A\mathbf{z}\|_2^2 = 0 \implies A\mathbf{z} = \mathbf{0}$$
在 $m\ge n$ 的情況下，$A$ 具滿行秩（$\operatorname{rank}(A) = n$），$A$ 的各行線性獨立，故 $A\mathbf{z} = \mathbf{0}$ 僅有唯一零解 $\mathbf{z} = \mathbf{0}$。因此 $N(A^T A) = \{\mathbf{0}\}$，$A^T A$ 必為可逆矩陣（且為對稱正定矩陣）。

將正規方程式兩邊同時左乘 $(A^T A)^{-1}$，即得唯一的最小平方解：
$$\hat{\mathbf{x}} = (A^T A)^{-1} A^T \mathbf{b}$$

### 步驟 4：當 $m<n$，求所有解及最小範數解

此時 $A$ 滿列秩，故 $A^T\mathbf y=\mathbf 0$ 只在 $\mathbf y=\mathbf 0$ 成立。由 $\mathbf y^TAA^T\mathbf y=\|A^T\mathbf y\|_2^2$，矩陣 $AA^T$ 可逆。令 $\mathbf x_* = A^T(AA^T)^{-1}\mathbf b$，則 $A\mathbf x_*=\mathbf b$，使殘差為零。全部最小平方解為 $\mathbf x_*+\mathbf z$，其中 $\mathbf z\in N(A)$。因 $\mathbf x_*$ 位於 $A^T$ 的行空間（也就是 $A$ 的列空間），它與 $N(A)$ 正交，由畢氏定理可知 $\mathbf x_*$ 是其中唯一的最小範數解。

## 答案

- 若 $m\ge n$，唯一最小平方解為 $\hat{\mathbf x}=(A^TA)^{-1}A^T\mathbf b$。
- 若 $m<n$，全部最小平方解為 $A^T(AA^T)^{-1}\mathbf b+\mathbf z$，其中 $\mathbf z\in N(A)$。取 $\mathbf z=0$ 得到唯一的最小範數解。

## 常見錯誤

- **誤將 $(A^T A)^{-1}$ 拆成 $A^{-1} (A^T)^{-1}$**：$A$ 若為非方陣，並不存在反矩陣 $A^{-1}$，不能把 $(A^T A)^{-1} A^T$ 錯誤化簡為 $A^{-1}$。
- **漏證 $A^T A$ 為可逆矩陣**：直接由 $A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$ 寫出 $\hat{\mathbf{x}} = (A^T A)^{-1} A^T \mathbf{b}$ 而未利用「$A$ 具滿行秩」說明 $A^T A$ 可逆，屬於推導缺漏；若 $A$ 非滿行秩則 $A^T A$ 不可逆且最小平方解不唯一。
- **正規方程式兩邊乘錯方向**：寫成 $A A^T \hat{\mathbf{x}} = A \mathbf{b}$ 時維度不合（$A^T$ 為 $n \times m$、$A$ 為 $m \times n$，故正確是兩邊左乘 $A^T$ 得 $n \times n$ 矩陣 $A^T A$）。
