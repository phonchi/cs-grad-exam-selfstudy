---
topic: la.sym.spectral
---

## 白話導讀

一般矩陣的特徵向量（乘上去只變成自己倍數的向量）不一定互相垂直，特徵值還可能是複數。實對稱矩陣沒有這些麻煩：特徵值都是實數，而且一定能挑出互相垂直的特徵向量當座標軸。

例如 $A=\begin{bmatrix}2&1\\1&2\end{bmatrix}$，沿 $(1,1)$ 放大 3 倍，沿 $(1,-1)$ 不變，兩個方向垂直。所以 $A$ 等於 3 乘上「投影到 $(1,1)$」的矩陣，加上 1 乘上「投影到 $(1,-1)$」的矩陣：$3\cdot\frac12\begin{bmatrix}1&1\\1&1\end{bmatrix}+\frac12\begin{bmatrix}1&-1\\-1&1\end{bmatrix}$。加起來正好是 $A$。

## 名詞解釋

- 實對稱（real symmetric）＝實數矩陣且 $A^T=A$，沿對角線對折會重合
- Hermitian 矩陣＝複數版的對稱：列行對調並把每個數取共軛（$a+bi$ 換成 $a-bi$）後等於自己
- 正交對角化＝寫成 $A=Q\Lambda Q^T$，$\Lambda$ 的對角線是特徵值，$Q$ 的各行是互相垂直的單位特徵向量
- 么正矩陣（unitary matrix）$U$＝複數版的正交矩陣，$U^*U=I$，$U^*$ 是轉置再取共軛
- 正規矩陣（normal matrix）＝滿足 $A^*A=AA^*$ 的矩陣，剛好就是能么正對角化的那些
- 譜分解（spectral decomposition）＝把 $A$ 寫成各特徵值乘上對應投影矩陣的總和
- 正定（PD）、半正定（PSD）＝實對稱矩陣的特徵值全部大於 0；全部大於或等於 0
- 共變異數矩陣 $\Sigma$＝記錄各變數變動程度與一起變動程度的對稱矩陣
- 白化（whitening）＝找 $W$ 使 $W\Sigma W^T=I$，讓變換後的變數互不相關、變異數都是 1；$\Sigma$ 要正定才做得到

## 核心觀念

- $A^T$ 交換矩陣的列與行，$\overline A$ 將各元素取複共軛，$A^*=\overline A^T$ 合併這兩個運算。因此 Hermitian 矩陣的每個對角元素必為實數。
- 實方陣 $A$ 稱為**實對稱（real symmetric）**若 $A^T = A$；複矩陣 $A$ 稱為**埃爾米特（Hermitian / 自伴 self-adjoint）**若共軛轉置等於自身 $A^* = \overline{A}^T = A$（實對稱是 Hermitian 的特例）。任意實方陣皆可唯一拆為對稱部 $\frac{A+A^T}{2}$ 與反對稱部 $\frac{A-A^T}{2}$（故 $A - A^T$ 恆反對稱，而 $A + A^T$、$A^T A$ 與 $AA^T$ 恆對稱）。
- **實譜定理（Real Spectral Theorem）**指出 $n \times n$ 實矩陣 $A$ 可**正交對角化**（存在正交矩陣 $Q$ 使 $A = Q \Lambda Q^T$，其中 $Q^TQ=I$、$\Lambda$ 為實對角矩陣）若且唯若 **$A$ 為實對稱矩陣**；實對稱矩陣必然具備三大核心性質：(1) **所有特徵值皆為實數**；(2) **相異特徵值對應的特徵向量彼此正交**；(3) 對每個特徵值恆有 幾何重數等於代數重數，故一定存在一組由特徵向量組成的**單範正交基底（orthonormal basis）**。
- **複譜定理（Complex Spectral Theorem）**　$n \times n$ 複矩陣 $A$ 可**么正對角化（unitarily diagonalizable，$A = U \Lambda U^*$，$U^* U = I$）**若且唯若 $A$ 為**正規矩陣（normal matrix，滿足 $A^* A = A A^*$）**；特別地，Hermitian 矩陣（$A^* = A$）屬於正規矩陣，不僅可么正對角化，其所有特徵值皆必為**實數**且相異特徵空間正交。
- 譜分解把矩陣寫成各特徵空間的投影矩陣之加權和 $A=\sum_k\mu_k P_k$。$\mu_k$ 遍歷相異特徵值，$P_k$ 是相應的正交投影，滿足 $P_k^2=P_k$、$P_jP_k=0$（$j\ne k$）及 $\sum_kP_k=I$。按光譜定義 $f(A)$ 時，以 $f(\mu_k)$ 取代 $\mu_k$。若以單範特徵向量 $\mathbf q_i$ 展開，實對稱情況用 $\mathbf q_i\mathbf q_i^T$，複 Hermitian 情況用 $\mathbf q_i\mathbf q_i^*$。
- **正定矩陣（Positive Definite，PD）**　實對稱矩陣 $A$ 為正定（對所有非零 $\mathbf{x}$ 有 $\mathbf{x}^T A \mathbf{x} > 0$）等價於所有特徵值皆**嚴格大於 $0$**、等價於所有順序主子式（leading principal minors）皆 $> 0$、等價於存在可逆矩陣 $R$ 使 $A = R^T R$（Cholesky 分解）；若特徵值皆 $\ge 0$ 則稱半正定（Positive Semidefinite，PSD）。

## 必背公式與結論

- 實對稱矩陣正交對角化與譜分解公式（$\mathbf{q}_1, \dots, \mathbf{q}_n$ 為單範正交特徵向量，$Q = [\mathbf{q}_1 \; \cdots \; \mathbf{q}_n]$，$\Lambda = \operatorname{diag}(\lambda_1, \dots, \lambda_n)$）：
  $$A = Q \Lambda Q^T = \lambda_1 \mathbf{q}_1 \mathbf{q}_1^T + \lambda_2 \mathbf{q}_2 \mathbf{q}_2^T + \cdots + \lambda_n \mathbf{q}_n \mathbf{q}_n^T$$
  $$A^k = Q \Lambda^k Q^T = \sum_{i=1}^{n} \lambda_i^k \mathbf{q}_i \mathbf{q}_i^T, \qquad A^{-1/2} = Q \Lambda^{-1/2} Q^T \text{（當 } \lambda_i > 0\text{）}$$
- **白化變換（whitening transformation）**　若隨機向量 $\mathbf{x}$ 具有正定共變異數矩陣 $\Sigma = Q \Lambda Q^T$，令 $\mathbf{y} = W\mathbf{x}$，欲使 $\operatorname{Cov}(\mathbf{y}) = W \Sigma W^T = I$，可取**對稱白化（Zero-Phase Component Analysis，ZCA）** $W = \Sigma^{-1/2} = Q \Lambda^{-1/2} Q^T$ 或**主成分分析（Principal Component Analysis，PCA）白化** $W = \Lambda^{-1/2} Q^T$（任意正交矩陣 $R$ 左乘 $R \Lambda^{-1/2} Q^T$ 皆滿足 $W\Sigma W^T = I$）。
- 實對稱矩陣運算封閉性速查：
  - 若 $A, B$ 皆對稱：$A + B$、$cA$、$A^k$、$A^{-1}$（若可逆）皆**必對稱**。
  - **乘積 $AB$**：對稱矩陣乘積 $AB$ 為對稱 $\iff$ **$AB = BA$（兩者可交換）**！（否則 $(AB)^T = B^T A^T = BA \neq AB$。）
  - 對任意實矩陣 $M$：$M^T M$ 與 $M M^T$ 恆對稱且**半正定**（若 $M$ 滿行秩則 $M^T M$ 正定）。
- 設 $A$ 為 Hermitian 矩陣，$X$ 為同階 Hermitian 矩陣。核範數 $\|X\|_*$ 是奇異值總和。若 $\|X\|_*\le1$，則 $\operatorname{tr}(AX)$ 為實數。由 $|\operatorname{tr}(AX)|\le\max_i|\lambda_i(A)|\,\|X\|_*$，最小值為 $-\max_i|\lambda_i(A)|$。取絕對值最大特徵值 $\lambda_\star$ 的單範特徵向量 $\mathbf u$，令 $X=-\operatorname{sgn}(\lambda_\star)\mathbf u\mathbf u^*$ 即達下界。

## 易混淆

- 兩個對稱矩陣乘積「$AB$ 是否必為對稱」的差別在：即使 $A, B$ 都是可逆對稱矩陣，$(AB)^T = B^T A^T = BA$，唯有當 $A$ 與 $B$ **可交換（$AB = BA$）**時 $AB$ 才是對稱矩陣；一般情況下 $AB$ **不對稱**！
- 「重根特徵值的特徵向量」和「相異特徵值的特徵向量」正交性的差別在：實對稱矩陣保證**不同特徵值**的特徵空間自動互相正交；但**同一個重根特徵值**的特徵空間內部，隨意挑出的兩組線性獨立特徵向量**未必自動正交**，必須在該重根特徵空間內執行一次 **Gram-Schmidt 正交化**並單位化，才能組成真正的正交矩陣 $Q$！
- 「實對稱矩陣正交對角化 $Q \Lambda Q^T$」和「一般方陣可對角化 $P \Lambda P^{-1}$」的差別在：一般可對角化矩陣只需特徵向量線性獨立（$P$ 可逆，$P^{-1}$ 未必等於 $P^T$），特徵值可能是複數；實對稱矩陣則保證特徵值全實且 $Q$ 為正交矩陣（$Q^{-1} = Q^T$），求 $Q$ 的反矩陣只需轉置。
- Hermitian 矩陣（$A^* = A$）與實對稱矩陣（$A^T = A$）在複數條目上的差別在：複矩陣若僅滿足 $A^T = A$（複對稱，未取共軛），其特徵值**未必為實數**也未必可對角化；必須滿足**共軛轉置相等 $A^* = A$**（主對角線全為實數、對稱位置互為共軛複數 $a_{ji} = \overline{a_{ij}}$）才是 Hermitian 矩陣，才保證實特徵值與么正對角化。

## 考前速查

- **將實對稱（或 Hermitian）矩陣正交／么正對角化並寫出譜分解**　(1) 解 $\det(A - \lambda I) = 0$ 求全部實特徵值；(2) 對每個 $\lambda_i$ 求特徵空間基底；(3) 相異特徵值的向量必正交（可順手做內積驗算是否為 $0$，防算錯！），若有重根則於該特徵空間內做 Gram-Schmidt 正交化；(4) 將所有特徵向量除以各自範數單位化得 $\mathbf{q}_i$，排成 $Q = [\mathbf{q}_1 \; \cdots \; \mathbf{q}_n]$（複數則用標準內積 $\mathbf{u}^* \mathbf{v}$ 得么正矩陣 $U$）；(5) 實數情況寫 $A=\sum_i\lambda_i\mathbf q_i\mathbf q_i^T$，複數情況將轉置改為共軛轉置。求 $A^4$ 時直接把每個係數改為 $\lambda_i^4$。
- **由給定特徵值與特徵向量判斷實對稱矩陣是否存在或還原 $A$**　先檢驗所有特徵值是否為實數，且**不同特徵值對應的特徵向量內積是否為 $0$**——只要有一對相異特徵值的特徵向量不正交，這樣的實對稱矩陣就**絕不存在**；確認給定向量非零；對同一特徵值的向量先抽取基底並正交化。若未生成全空間，把這些向量補成單範正交基底，為補入向量指定實特徵值。若已有完整特徵資料，直接由 $A = \sum \lambda_i \mathbf{q}_i \mathbf{q}_i^T$ 還原原矩陣 $A$。
- **判定複矩陣是否為 Hermitian 矩陣**　逐一檢查兩條件——(1) 主對角線每個元素虛部必為 $0$（全實數）；(2) 所有非對角元素滿足 $a_{ji} = \overline{a_{ij}}$（實部相等、虛部異號）。
- **求白化矩陣 $W$**　先對對稱正定共變異數矩陣 $\Sigma$ 做正交對角化 $\Sigma = Q \Lambda Q^T$，將對角線各正特徵值取倒數平方根得 $\Lambda^{-1/2} = \operatorname{diag}(\lambda_1^{-1/2}, \dots, \lambda_n^{-1/2})$，寫出 $W = Q \Lambda^{-1/2} Q^T$（或 $\Lambda^{-1/2} Q^T$）並驗算 $W \Sigma W^T = I$。
