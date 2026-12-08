---
id: la.sym.spectral-1
topic: la.sym.spectral
source: 國立中興大學 115 學年度 碩士班招生考試 離散數學與線性代數 第 III-1(b) 題（8 分）
---

## 題目

設 $\mathbf{X} = (X_1, X_2, X_3)^T \in \mathbb{R}^3$ 為一個零均值（zero-mean）隨機向量，其共變異數矩陣（covariance matrix）為：

$$\boldsymbol{\Sigma} = \begin{pmatrix} 3 & 1 & 0 \\ 1 & 3 & 0 \\ 0 & 0 & 2 \end{pmatrix}$$

現欲透過線性變換 $\mathbf{Y} = \mathbf{W}\mathbf{X}$ 對資料進行白化（whitening），使轉換後的隨機向量 $\mathbf{Y}$ 具有單位共變異數矩陣 $\operatorname{Cov}(\mathbf{Y}) = \mathbf{I}_3$。請推導並求出一個滿足條件的白化矩陣（whitening matrix）$\mathbf{W}$。

## 解答

### 步驟 1：建立白化條件方程式

因 $\mathbb{E}[\mathbf{X}] = \mathbf{0}$，故 $\mathbb{E}[\mathbf{Y}] = \mathbf{W}\mathbb{E}[\mathbf{X}] = \mathbf{0}$，因此 $\mathbf{Y} = \mathbf{W}\mathbf{X}$ 的共變異數矩陣為：
$$\operatorname{Cov}(\mathbf{Y}) = \mathbb{E}[\mathbf{Y}\mathbf{Y}^T] = \mathbf{W}\,\mathbb{E}[\mathbf{X}\mathbf{X}^T]\,\mathbf{W}^T = \mathbf{W}\boldsymbol{\Sigma}\mathbf{W}^T$$
白化要求即為：
$$\mathbf{W}\boldsymbol{\Sigma}\mathbf{W}^T = \mathbf{I}_3$$

### 步驟 2：對實對稱矩陣 $\boldsymbol{\Sigma}$ 進行正交對角化（Spectral Decomposition）

計算 $\boldsymbol{\Sigma}$ 的特徵多項式：
$$\det(\lambda \mathbf{I} - \boldsymbol{\Sigma}) = \begin{vmatrix} \lambda - 3 & -1 & 0 \\ -1 & \lambda - 3 & 0 \\ 0 & 0 & \lambda - 2 \end{vmatrix} = (\lambda - 2)\big((\lambda - 3)^2 - 1\big) = (\lambda - 2)(\lambda - 4)(\lambda - 2) = (\lambda - 4)(\lambda - 2)^2$$
故特徵值為 $\lambda_1 = 4,\ \lambda_2 = 2,\ \lambda_3 = 2$（皆大於 $0$，確認 $\boldsymbol{\Sigma}$ 為正定矩陣）。

分別求單範正交特徵向量：
- **對應 $\lambda_1 = 4$**：解 $(4\mathbf{I} - \boldsymbol{\Sigma})\mathbf{v} = \mathbf{0}$，得 $v_1 - v_2 = 0,\ v_3 = 0$，取單位特徵向量：
  $$\mathbf{q}_1 = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 \\ 1 \\ 0 \end{pmatrix}$$
- **對應 $\lambda_2 = \lambda_3 = 2$**：解 $(2\mathbf{I} - \boldsymbol{\Sigma})\mathbf{v} = \mathbf{0}$，得 $-v_1 - v_2 = 0$（$v_3$ 自由），取兩兩正交之單位特徵向量：
  $$\mathbf{q}_2 = \frac{1}{\sqrt{2}}\begin{pmatrix} 1 \\ -1 \\ 0 \end{pmatrix}, \qquad \mathbf{q}_3 = \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix}$$

於是 $\boldsymbol{\Sigma} = \mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^T$，其中：
$$\mathbf{Q} = \begin{pmatrix} \frac{1}{\sqrt{2}} & \frac{1}{\sqrt{2}} & 0 \\ \frac{1}{\sqrt{2}} & -\frac{1}{\sqrt{2}} & 0 \\ 0 & 0 & 1 \end{pmatrix} \quad (\text{且 }\mathbf{Q}^T = \mathbf{Q}), \qquad \boldsymbol{\Lambda} = \begin{pmatrix} 4 & 0 & 0 \\ 0 & 2 & 0 \\ 0 & 0 & 2 \end{pmatrix}$$

### 步驟 3：建構白化矩陣 $\mathbf{W}$

先求對角矩陣的負二分之一次方：
$$\boldsymbol{\Lambda}^{-1/2} = \begin{pmatrix} \frac{1}{2} & 0 & 0 \\ 0 & \frac{1}{\sqrt{2}} & 0 \\ 0 & 0 & \frac{1}{\sqrt{2}} \end{pmatrix}$$

1. **主成分分析白化矩陣（Principal Component Analysis Whitening, PCA Whitening）**：取 $\mathbf{W}_{\text{PCA}} = \boldsymbol{\Lambda}^{-1/2} \mathbf{Q}^T$，則：
   $$\mathbf{W}_{\text{PCA}} \boldsymbol{\Sigma} \mathbf{W}_{\text{PCA}}^T = (\boldsymbol{\Lambda}^{-1/2}\mathbf{Q}^T)(\mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^T)(\mathbf{Q}\boldsymbol{\Lambda}^{-1/2}) = \boldsymbol{\Lambda}^{-1/2}\boldsymbol{\Lambda}\boldsymbol{\Lambda}^{-1/2} = \mathbf{I}_3$$
   計算乘積得：
   $$\mathbf{W}_{\text{PCA}} = \begin{pmatrix} \frac{1}{2} & 0 & 0 \\ 0 & \frac{1}{\sqrt{2}} & 0 \\ 0 & 0 & \frac{1}{\sqrt{2}} \end{pmatrix} \begin{pmatrix} \frac{1}{\sqrt{2}} & \frac{1}{\sqrt{2}} & 0 \\ \frac{1}{\sqrt{2}} & -\frac{1}{\sqrt{2}} & 0 \\ 0 & 0 & 1 \end{pmatrix} = \begin{pmatrix} \frac{1}{2\sqrt{2}} & \frac{1}{2\sqrt{2}} & 0 \\ \frac{1}{2} & -\frac{1}{2} & 0 \\ 0 & 0 & \frac{1}{\sqrt{2}} \end{pmatrix}$$

2. **對稱白化矩陣（Zero-phase Component Analysis Whitening, ZCA Whitening）（另一常見解）**：取 $\mathbf{W}_{\text{ZCA}} = \boldsymbol{\Sigma}^{-1/2} = \mathbf{Q}\boldsymbol{\Lambda}^{-1/2}\mathbf{Q}^T$，計算得：
   $$\mathbf{W}_{\text{ZCA}} = \begin{pmatrix} \frac{1 + \sqrt{2}}{4} & \frac{1 - \sqrt{2}}{4} & 0 \\ \frac{1 - \sqrt{2}}{4} & \frac{1 + \sqrt{2}}{4} & 0 \\ 0 & 0 & \frac{1}{\sqrt{2}} \end{pmatrix}$$

（一般而言，對任意 $3 \times 3$ 正交矩陣 $\mathbf{U}$，$\mathbf{W} = \mathbf{U}\boldsymbol{\Lambda}^{-1/2}\mathbf{Q}^T$ 皆為合法白化矩陣。）

## 答案

一個常見的白化矩陣（PCA 白化）為：
$$\mathbf{W} = \boldsymbol{\Lambda}^{-1/2}\mathbf{Q}^T = \begin{pmatrix} \dfrac{1}{2\sqrt{2}} & \dfrac{1}{2\sqrt{2}} & 0 \\[8pt] \dfrac{1}{2} & -\dfrac{1}{2} & 0 \\[8pt] 0 & 0 & \dfrac{1}{\sqrt{2}} \end{pmatrix}$$
（或取對稱 ZCA 白化矩陣 $\mathbf{W} = \boldsymbol{\Sigma}^{-1/2} = \begin{pmatrix} \frac{1+\sqrt{2}}{4} & \frac{1-\sqrt{2}}{4} & 0 \\ \frac{1-\sqrt{2}}{4} & \frac{1+\sqrt{2}}{4} & 0 \\ 0 & 0 & \frac{1}{\sqrt{2}} \end{pmatrix}$；左乘任意正交矩陣 $\mathbf{U}$ 後，亦有 $(\mathbf{U}\mathbf{W})\boldsymbol{\Sigma}(\mathbf{U}\mathbf{W})^T=\mathbf{I}_3$。）

## 常見錯誤

- **忘記將特徵向量正規化為單位向量**：若直接把未正規化的 $(1, 1, 0)^T$ 與 $(1, -1, 0)^T$ 放入 $\mathbf{Q}$，則 $\mathbf{Q}^T \mathbf{Q} \ne \mathbf{I}$，算出的 $\mathbf{W}\boldsymbol{\Sigma}\mathbf{W}^T$ 不會等於單位矩陣。
- **使用 $\boldsymbol{\Lambda}^{-1}$ 而非 $\boldsymbol{\Lambda}^{-1/2}$**：因為 $\operatorname{Cov}(\mathbf{W}\mathbf{X}) = \mathbf{W}\boldsymbol{\Sigma}\mathbf{W}^T$ 會將 $\mathbf{W}$ 乘上**兩次**，必須取平方根倒數 $\boldsymbol{\Lambda}^{-1/2}$ 才能使 $\boldsymbol{\Lambda}^{-1/2}\boldsymbol{\Lambda}\boldsymbol{\Lambda}^{-1/2} = \mathbf{I}$。
- **將 PCA 白化寫成 $\mathbf{Q}\boldsymbol{\Lambda}^{-1/2}$ 而未轉置**：驗證 $(\mathbf{Q}\boldsymbol{\Lambda}^{-1/2})(\mathbf{Q}\boldsymbol{\Lambda}\mathbf{Q}^T)(\boldsymbol{\Lambda}^{-1/2}\mathbf{Q}^T)$ 無法消去中間的 $\mathbf{Q}$；左邊須是 $\mathbf{Q}^T$ 才能與 $\mathbf{Q}$ 抵消（即 $\mathbf{W} = \boldsymbol{\Lambda}^{-1/2}\mathbf{Q}^T$ 或 $\mathbf{Q}\boldsymbol{\Lambda}^{-1/2}\mathbf{Q}^T$）。
