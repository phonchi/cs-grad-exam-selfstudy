---
topic: la.space.rank
---

## 白話導讀

矩陣把輸入變成輸出時，可能會丟掉一些資訊。秩說的是輸出還剩幾個獨立方向，零空間說的是哪些輸入被壓成零。

例如 $A=\begin{bmatrix}1&1\\2&2\end{bmatrix}$ 把 $(x,y)$ 變成 $(x+y,\ 2x+2y)$。輸出永遠落在 $(1,2)$ 這條線上，所以秩是 1。輸入 $(1,-1)$ 會變成 $(0,0)$，它的所有倍數也是，所以零空間也是一維。兩個加起來 $1+1=2$，剛好是輸入的維度。這就是秩—零度定理。

## 名詞解釋

- 秩（rank）$r$＝消去後主元的個數；主元是每個非零列的第一個非零數
- 行空間（column space）$\mathcal C(A)$＝各行的線性組合，也就是所有到得了的輸出 $A\mathbf x$
- 列空間（row space）$\mathcal C(A^T)$＝各列的線性組合所成的集合
- 零空間（null space）$\mathcal N(A)$＝所有滿足 $A\mathbf x=\mathbf 0$ 的輸入
- 左零空間（left null space）$\mathcal N(A^T)$＝所有滿足 $A^T\mathbf y=\mathbf 0$ 的 $\mathbf y$
- 零度（nullity）＝零空間的維度，等於自由變數（所在行沒有主元的未知數）的個數
- 特殊解（special solution）＝讓一個自由變數是 1、其他自由變數是 0，解出的齊次解
- RREF＝消去到底的階梯狀：零列在最下面，主元逐列往右移、都是 1，主元那一行的其他數都是 0
- 正交補空間（orthogonal complement）＝和某個子空間裡每個向量都垂直的所有向量

## 核心觀念

- 把 $m\times n$ 矩陣 $A$ 視為映射 $\mathbb R^n\to\mathbb R^m$：輸入有 $n$ 個座標，輸出有 $m$ 個座標。$\mathcal N(A)$ 收集映到零的輸入，$\mathcal C(A)$ 收集所有可能的輸出。
- 任意 $m\times n$ 實矩陣 $A$ 決定四個基本子空間（four fundamental subspaces）：**行空間（column space）** $\mathcal{C}(A) \subseteq \mathbb{R}^m$、**零空間（null space）** $\mathcal{N}(A) \subseteq \mathbb{R}^n$、**列空間（row space）** $\mathcal{C}(A^T) \subseteq \mathbb{R}^n$ 與**左零空間（left null space）** $\mathcal{N}(A^T) \subseteq \mathbb{R}^m$。
- **秩（rank）** $r = \operatorname{rank}(A)$ 等於 $A$ 化為列梯形式（Row Echelon Form，REF）後的主元（pivot）個數；矩陣的**行秩恆等於列秩**，即 $\dim \mathcal{C}(A) = \dim \mathcal{C}(A^T) = r$，且等於 $A$ 化簡後非零列的個數。
- **秩－零度定理（Rank-Nullity Theorem）**指出對任意 $m\times n$ 實矩陣 $A$（或有限維線性變換 $T: V \to W$），行空間維度（秩）與零空間維度（零度，nullity）之和恆等於行數 $n$（定義域維度）：$\operatorname{rank}(A) + \operatorname{nullity}(A) = n$，其中 $\operatorname{nullity}(A) = n - r$ 恰等於齊次系統 $A\mathbf{x} = \mathbf{0}$ 的**自由變數個數**。
- **線性代數基本定理（正交關係）**　在 $\mathbb{R}^n$ 中，列空間與零空間互為正交補空間（$\mathcal{C}(A^T) \perp \mathcal{N}(A)$，維度和為 $n$）；在 $\mathbb{R}^m$ 中，行空間與左零空間互為正交補空間（$\mathcal{C}(A) \perp \mathcal{N}(A^T)$，維度和為 $m$）。
- 基本列運算**保持列空間與零空間不變**，行空間與左零空間則可能改變；因此求列空間基底可直接取簡化列梯形式（Reduced Row Echelon Form，RREF）的非零列，但求行空間基底必須取**原矩陣 $A$** 中對應於主元行的行向量！

## 必背公式與結論

- $m \times n$ 矩陣 $A$（秩為 $r$）的四大基本子空間。令 $R$ 為 $A$ 的簡化列梯形式，$I$ 為相應尺寸的單位矩陣：

| 基本子空間 | 符號 | 所在空間 | 維度 | 求基底標準做法 |
| :--- | :---: | :---: | :---: | :--- |
| 行空間（Column Space） | $\mathcal{C}(A)$ | $\mathbb{R}^m$ | $r$ | **原矩陣 $A$** 中對應 RREF 主元（pivot）的行 |
| 列空間（Row Space） | $\mathcal{C}(A^T)$ | $\mathbb{R}^n$ | $r$ | RREF（或 REF）的所有非零列 |
| 零空間（Null Space） | $\mathcal{N}(A)$ | $\mathbb{R}^n$ | $n - r$ | 解 $R\mathbf{x} = \mathbf{0}$，令各自由變數輪流為 $1$（其餘為 $0$）得特殊解 |
| 左零空間（Left Null Space） | $\mathcal{N}(A^T)$ | $\mathbb{R}^m$ | $m - r$ | 解 $A^T \mathbf{y} = \mathbf{0}$，或對 $[A \mid I]$ 列化簡取底部零列右側的列向量 |

- 常用秩不等式與恆等式：
  - **外積矩陣（rank-1 matrix）**：若非零向量 $\mathbf{u} \in \mathbb{R}^m, \mathbf{v} \in \mathbb{R}^n$，則 $\operatorname{rank}(\mathbf{u}\mathbf{v}^T) = 1$（每一行皆為 $\mathbf{u}$ 的純量倍）。
  - **矩陣乘積與格拉姆矩陣**：$\operatorname{rank}(AB) \le \min(\operatorname{rank}(A), \operatorname{rank}(B))$；對任意實矩陣 $A$，恆有
    $$\mathcal{N}(A^T A) = \mathcal{N}(A), \qquad \operatorname{rank}(A^T A) = \operatorname{rank}(A A^T) = \operatorname{rank}(A)$$
  - **矩陣加法與分塊擴充**：$\operatorname{rank}(A + B) \le \operatorname{rank}(A) + \operatorname{rank}(B)$；並排矩陣 $\begin{bmatrix} A & B \end{bmatrix}$ 滿足 $\operatorname{rank}(A) \le \operatorname{rank}([A \mid B]) \le \operatorname{rank}(A) + \operatorname{rank}(B)$（若 $B$ 的行皆屬 $\mathcal{C}(A)$ 則秩不變，例如 $[A \mid cA]$ 與 $A$ 同秩）。
  - **寬矩陣（$m < n$，列少行多）**：必有 $r \le m < n$，因此 $\operatorname{nullity}(A) = n - r \ge n - m > 0$，齊次方程 $A\mathbf{x} = \mathbf{0}$ 必定存在**無窮多組非零解**。

### 完整例題

1. **辨認題型**　設 $A=\begin{bmatrix}1&2&3\\2&4&6\end{bmatrix}$，求秩與零空間基底。先消去相依的方程，再以自由變數描述齊次解。
2. **列式與推導**　第二列減第一列的兩倍得零列，僅有一個主元，所以秩為 1。設 $x_2=s,x_3=t$，由 $x_1+2s+3t=0$ 得 $\mathbf x=s(-2,1,0)^T+t(-3,0,1)^T$。
3. **答案檢查**　兩個係數向量乘上 $A$ 均得零，且第二、三座標證明它們線性獨立。因此它們是一組零空間基底，零度 $2$ 加秩 $1$ 等於未知數個數 $3$。

## 易混淆

- 求「列空間基底」和求「行空間基底」對 RREF 使用方式的差別在：列運算只是對原列做線性組合，不改變列空間，因此可以直接拿 RREF 的非零列當作 $\mathcal{C}(A^T)$ 的基底；但列運算會徹底改變行向量的分量值，**絕不可拿 RREF 的主元行（單位向量）當作 $\mathcal{C}(A)$ 的基底**，必須回頭挑選**原矩陣 $A$** 中對應位置的主元行！
- 「行空間維度」和「所在環境空間維度」的差別在：$m \times n$ 矩陣 $A$ 的行向量長度為 $m$（位於 $\mathbb{R}^m$），列向量長度為 $n$（位於 $\mathbb{R}^n$），但行空間與列空間的**維度皆等於秩 $r$**（而非分別為 $n$ 與 $m$）；零空間位於 $\mathbb{R}^n$（維度 $n-r$），左零空間位於 $\mathbb{R}^m$（維度 $m-r$）。
- 「列（row）」和「行（column）」對應的乘積方向差別：對 $m \times n$ 矩陣 $A$，$A\mathbf{x}$ 是 $A$ 的**各行向量**之線性組合（結果在 $\mathcal{C}(A) \subseteq \mathbb{R}^m$）；$\mathbf{y}^T A$ 是 $A$ 的**各列向量**之線性組合（結果在 $\mathcal{C}(A^T) \subseteq \mathbb{R}^n$）。
- 齊次解空間和一般非齊次解集合的差別在：齊次方程 $A\mathbf{x} = \mathbf{0}$ 的解集即零空間 $\mathcal{N}(A)$，必為 $\mathbb{R}^n$ 的子空間；非齊次方程 $A\mathbf{x}=\mathbf b$ 若相容且 $\mathbf b\ne\mathbf0$，令 $\mathbf x_p$ 是特解，則解集為 $\mathbf{x}_p + \mathcal{N}(A)$（不含零向量，故不是子空間），但其中齊次通解的自由參數個數仍精確等於 $\operatorname{nullity}(A) = n - r$。

## 考前速查

- **由通解的自由變數個數或零空間維度反推四大基本子空間維度**　先讀出矩陣尺寸 $m \times n$（列數 $m$＝方程式個數，行數 $n$＝未知數個數）；由已知的自由變數個數 $k = \dim \mathcal{N}(A)$ 立刻算出秩 $r = n - k$；隨即寫出全部四維度：$\dim \mathcal{C}(A) = r$、$\dim \mathcal{C}(A^T) = r$、$\dim \mathcal{N}(A) = n - r$、$\dim \mathcal{N}(A^T) = m - r$。
- **由齊次系統特殊解反推矩陣的 RREF（或原矩陣 $A$）**　每個特殊解向量 $\mathbf{s}_j$ 對應一個自由行（該自由變數位置為 $1$、其他自由變數為 $0$）；由於主元行與自由行滿足 $R\mathbf{s}_j = \mathbf{0}$，**自由行中對應各主元列的分量，恰等於該特殊解在主元位置的數值取負號**！若進一步給定特解 $\mathbf{x}_p$ 與右端向量 $\mathbf{b}$，以 $A\mathbf x_p=\mathbf b$ 和 $A\mathbf s_j=\mathbf0$ 列出對 $A$ 的限制。若這些限制未決定 $A$ 的全部元素，就還需額外資料。
- **只給足夠資訊求四大子空間其中兩個的基底**　若題目僅給出「$A$ 的 RREF（沒給原矩陣 $A$）」，則資訊只夠求**列空間 $\mathcal{C}(A^T)$**（RREF 非零列）與**零空間 $\mathcal{N}(A)$**（解 $R\mathbf{x}=\mathbf{0}$），一般無法唯一還原行空間與左零空間。若已知 $A$ 滿列秩，則後兩者分別為 $\mathbb R^m$ 與零空間 $\{\mathbf0\}$；反之若給出原矩陣 $A$ 則四個皆可求。
- **驗證向量是否屬於零空間或求線性變換值域生成集**　判斷 $\mathbf{v} \in \mathcal{N}(A)$ 最快法直接做矩陣乘法檢查是否 $A\mathbf{v} = \mathbf{0}$；求線性變換 $T(\mathbf{x}) = A\mathbf{x}$ 的值域生成集直接取 $A$ 的所有行向量（要基底則化 RREF 取原矩陣主元行）。
