---
topic: la.eigen.eigen
---

## 白話導讀

矩陣乘上向量，通常會同時改變方向和長度。但有些特別的向量還留在原來那條直線上，只變成自己的倍數。這種向量叫特徵向量，倍數叫特徵值。

例如 $A=\begin{bmatrix}2&1\\1&2\end{bmatrix}$。$A(1,1)^T=(3,3)^T$，是 3 倍；$A(1,-1)^T=(1,-1)^T$，是 1 倍。換成 $(1,0)^T$ 會變 $(2,1)^T$，不在原來的直線上，所以不是。這樣的方向若夠多，能湊滿整個空間，複雜的矩陣就能拆成幾個單純的伸縮。倍數也可以是負的或 0。

## 名詞解釋

- 特徵向量（eigenvector）＝不是零向量，而且 $A\mathbf v$ 剛好是 $\mathbf v$ 的倍數
- 特徵值（eigenvalue）$\lambda$＝$A\mathbf v=\lambda\mathbf v$ 裡的那個倍數，可以是 0 或負數
- 特徵多項式（characteristic polynomial）＝$\det(A-\lambda I)$ 或 $\det(\lambda I-A)$，根就是特徵值
- 特徵空間（eigenspace）$E_\lambda$＝同一個 $\lambda$ 的所有特徵向量，再加上零向量
- 代數重數（AM）＝$\lambda$ 是特徵多項式的幾重根
- 幾何重數（GM）＝特徵空間的維度，也就是 $\lambda$ 最多有幾個線性獨立的特徵向量
- 跡（trace）＝對角線上的數加起來，等於所有特徵值的和，重根要重複算
- 譜半徑（spectral radius）＝所有特徵值取絕對值後最大的那個
- 相似（similar）＝$B=P^{-1}AP$，兩個矩陣的特徵值完全相同

## 核心觀念

- $I$ 表示與方陣 $A$ 同階的單位矩陣。等式 $A\mathbf v=\lambda\mathbf v$ 可移項為 $(A-\lambda I)\mathbf v=\mathbf 0$；尋找非零解時，左邊的矩陣必須不可逆。
- 對 $n \times n$ 方陣 $A$，若存在**非零向量** $\mathbf{v} \neq \mathbf{0}$ 與純量 $\lambda$ 滿足 $A\mathbf{v} = \lambda \mathbf{v}$，則稱 $\lambda$ 為 $A$ 的**特徵值（eigenvalue）**、$\mathbf{v}$ 為對應於 $\lambda$ 的**特徵向量（eigenvector）**；求特徵值即解**特徵方程式** $\det(A - \lambda I) = 0$，對應的特徵空間（eigenspace）為 $E_\lambda=\mathcal N(A-\lambda I)$，$\mathcal N$ 表零空間，$I$ 是單位矩陣。
- 每個特徵值 $\lambda$ 具有兩個重數：**代數重數（Algebraic Multiplicity，AM）**是 $\lambda$ 在特徵多項式中的重根次數；**幾何重數（Geometric Multiplicity，GM）**是特徵空間維度 $\dim \mathcal{N}(A - \lambda I) = n - \operatorname{rank}(A - \lambda I)$；兩者恆滿足 **$1 \le \text{GM}(\lambda) \le \text{AM}(\lambda)$**。
- **相異特徵值對應的特徵向量必線性獨立**　若 $\lambda_1, \dots, \lambda_k$ 兩兩相異，從各自特徵空間任取的非零特徵向量集合必為線性獨立（故 $n \times n$ 矩陣至多有 $n$ 個相異特徵值）；特別地，若 $A$ 有 $n$ 個相異特徵值，則 $A$ 必可對角化（但反之不成立，重根矩陣如 $I$ 仍可對角化）。
- **跡（trace）與行列式之特徵值恆等式**　包含重根在內（在複數體 $\mathbb{C}$ 下共計 $n$ 個特徵值 $\lambda_1, \dots, \lambda_n$），所有特徵值之和恆等於矩陣的跡 $\operatorname{tr}(A)$，所有特徵值之積恆等於行列式 $\det(A)$；由此推知 **$A$ 可逆（非奇異）若且唯若 $0$ 不是 $A$ 的特徵值**。
- 實矩陣 $A$ 的非實複數特徵值必定**成共軛對出現**（$a \pm bi$），因此任何**奇數階實方陣**至少必有 $1$ 個實特徵值；偶數階實方陣（如二維旋轉矩陣）可能完全沒有實特徵值。對 $2\times2$ 實矩陣，沒有實特徵值的充要條件是 $(\operatorname{tr} A)^2-4\det A<0$。

## 必背公式與結論

- 跡與行列式公式（$\lambda_1, \dots, \lambda_n$ 為計重數的全部特徵值）：
  $$\sum_{i=1}^{n} \lambda_i = \operatorname{tr}(A) = \sum_{i=1}^{n} a_{ii}, \qquad \prod_{i=1}^{n} \lambda_i = \det(A)$$
- **特徵值與特徵向量的矩陣運算變換總表**（設 $A\mathbf{v} = \lambda \mathbf{v}$）：

| 變換後矩陣 | 特徵值 | 對應特徵向量是否保持同一向量 $\mathbf{v}$ |
| :--- | :--- | :--- |
| $c A$（純量倍） | $c \lambda$ | **是** |
| $A + c I$（平移） | $\lambda + c$ | **是** |
| $A^k$（$k \in \mathbb{Z}^+$） | $\lambda^k$ | **是**（注意 $A^k$ 可能產生額外新特徵向量） |
| 多項式 $p(A)$ | $p(\lambda)$ | **是** |
| $A^{-1}$（若 $A$ 可逆） | $\lambda^{-1}$ | **是** |
| $A^T$（轉置） | 相同的 $\lambda$ | **否**（一般不同！） |
| 相似矩陣 $B = P^{-1} A P$ | 相同的 $\lambda$（特徵多項式完全相同） | **變為 $P^{-1}\mathbf{v}$**（非原 $\mathbf{v}$） |
| $AB$ 與 $BA$（方陣） | **非零特徵值完全相同**（若 $A, B$ 皆 $n \times n$ 則全部特徵值連 $0$ 重數皆完全相同） | 若 $AB\mathbf{v} = \lambda\mathbf{v}$（$\lambda \neq 0$），則 $BA(B\mathbf{v}) = \lambda(B\mathbf{v})$ |

- **三角與分塊三角矩陣特徵值定理**：
  - 上三角、下三角與對角矩陣的特徵值即為**主對角線元素**。
  - **分塊上／下三角矩陣** $M = \begin{bmatrix} A & B \\ 0 & D \end{bmatrix}$ 的特徵多項式為 $\det(M - \lambda I) = \det(A - \lambda I)\det(D - \lambda I)$，故其特徵值集合即為對角分塊 $A$ 與 $D$ 各自特徵值的**聯集（重數相加）**！
- **秩與非零特徵值個數的關係**　一般方陣僅保證「非零特徵值個數（計重數）$\le \operatorname{rank}(A)$」（因為冪零矩陣如 $\begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}$ 秩為 $1$ 卻所有特徵值皆為 $0$！）；若 $A$ 可對角化，則有「$\operatorname{rank}(A) =$ 非零特徵值個數（計重數）」。更一般地，只要 $0$ 的代數重數等於其幾何重數，等式即成立（若 $0$ 並非特徵值，兩種重數都視為 $0$）。
- 零列或兩列相同矩陣：$A$ 含全零列（或任兩列成比例）$\implies \det(A) = 0 \implies \lambda = 0$ 必為特徵值。

### 完整例題

1. **辨認題型**　求 $A=\begin{bmatrix}2&1\\0&3\end{bmatrix}$ 的特徵值及各自的一個特徵向量。先解特徵方程，再對每個根解齊次方程。
2. **列式與推導**　$\det(A-\lambda I)=(2-\lambda)(3-\lambda)$，故根為 2 與 3。當 $\lambda=2$，$(A-2I)(x,y)^T=0$ 給 $y=0$，可取 $(1,0)^T$；當 $\lambda=3$ 時給 $y=x$，可取 $(1,1)^T$。
3. **答案檢查**　直接乘回：$A(1,0)^T=(2,0)^T$，$A(1,1)^T=(3,3)^T$。特徵向量都非零，各自對應的倍率為 2 與 3。

## 易混淆

- 「$A$ 與 $A^T$ 有相同特徵值」和「有相同特徵向量」的差別在：由於 $\det(A^T - \lambda I) = \det((A - \lambda I)^T) = \det(A - \lambda I)$，$A$ 與 $A^T$ 的特徵多項式與特徵值完全相同；但它們的**特徵向量一般並不相同**。例如 $A=\begin{bmatrix}1&1\\0&2\end{bmatrix}$ 的特徵值 $1$ 對應向量 $(1,0)^T$，但此向量不是 $A^T$ 的特徵向量。
- 「兩個方陣相加 $A + B$ 或相乘 $AB$ 的特徵值」和「單一矩陣多項式 $p(A)$」的差別在：若 $A$ 有特徵值 $\lambda$、$B$ 有特徵值 $\mu$，一般情況下 $A + B$ 的特徵值**不是** $\lambda + \mu$，$AB$ 的特徵值也**不是** $\lambda\mu$（除非兩者擁有共同特徵向量，例如可同時對角化的可交換矩陣）；唯有 $p(A)$ 才保證特徵值為 $p(\lambda)$。
- 「零向量 $\mathbf{0}$ 屬不屬於特徵空間 $E_\lambda$」和「$\mathbf{0}$ 是不是特徵向量」的差別在：依定義**特徵向量必須是非零向量**（否則任意 $\lambda$ 皆滿足 $A\mathbf{0} = \lambda\mathbf{0}$）；但**特徵空間 $E_\lambda = \mathcal{N}(A - \lambda I)$ 是一個向量子空間**，因此 $E_\lambda$ 包含所有對應 $\lambda$ 的特徵向量**再加上零向量 $\mathbf{0}$**！
- 「主元（pivot）正負」和「特徵值正負」的差別在：對一般非對稱矩陣，高斯消去法主元的正負號與特徵值正負號無關；實對稱矩陣若可寫成 $A=LDL^T$（$L$ 可逆、$D$ 為對角矩陣）時，由 Sylvester 慣性定理，$D$ 的正、負、零對角元個數分別等於正／負／零特徵值的個數。

## 考前速查

- **由特徵空間維度列出所有可能的特徵多項式**　設 $n \times n$ 矩陣已知部分特徵值 $\lambda_i$ 及其特徵空間維度 $g_i = \dim E_{\lambda_i}$；利用「$g_i \le \text{AM}(\lambda_i)$」與「所有特徵值的代數重數總和必等於 $n$」，列出所有滿足 $\sum \text{AM}_i = n$ 且 $\text{AM}_i \ge g_i$ 的非負整數分配，即可寫出全部可能特徵多項式 $\pm \prod (\lambda - \lambda_i)^{\text{AM}_i}$（上述分配假設已知全部相異特徵值。若只知其中一部分，還須保留未知因式的次數）。
- **求分塊三角矩陣多項式 $p(M)$ 或高次冪 $M^k$ 的最大特徵值**　完全不需把矩陣展開乘方！先將分塊三角矩陣拆成對角線上各小方塊（常為 $1 \times 1$ 或 $2 \times 2$），快速算出所有小方塊的特徵值 $\lambda_1, \dots, \lambda_n$，再代入 $p(\lambda_i)$ 或 $\lambda_i^k$。若皆是實數，按數值取最大。若問譜半徑，按絕對值取最大（別忘記負數特徵值取偶數次冪會變正且可能成為最大！）。
- **快速求 $2 \times 2$ 矩陣與特殊秩 $1$ 矩陣的特徵值**　$2 \times 2$ 矩陣特徵方程式直接背 $\lambda^2 - (\operatorname{tr} A)\lambda + \det(A) = 0$（對實矩陣，無實特徵值 $\iff (\operatorname{tr} A)^2 - 4\det A < 0$）；秩 $1$ 矩陣 $A = \mathbf{u}\mathbf{v}^T$ 必有 $n - 1$ 個特徵值為 $0$、以及唯一可能非零的特徵值 $\lambda = \mathbf{v}^T \mathbf{u} = \operatorname{tr}(A)$；每列元素和皆為常數 $c$ 的矩陣必有特徵值 $\lambda = c$（對應全 $1$ 特徵向量 $\mathbf{1}$）。
- **由 $M^T M$ 的特徵對求相關矩陣特徵對**　若 $M^T M \mathbf{v} = \lambda \mathbf{v}$（$\lambda \neq 0$），兩側左乘 $M$ 立刻得 $(M M^T)(M\mathbf{v}) = \lambda (M\mathbf{v})$，故 $M M^T$ 有相同非零特徵值 $\lambda$ 與對應特徵向量 $M\mathbf{v}$；若題目問「三階矩陣特徵值總和」，直接加主對角線元素 $\operatorname{tr}(A)$ 即可得到總和！
