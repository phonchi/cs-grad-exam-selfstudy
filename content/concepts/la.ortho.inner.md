---
topic: la.ortho.inner
---

## 白話導讀

要談長度和垂直，得先有一個把兩個向量變成一個數的算法，這就是內積。最常用的是對應分量相乘再加總：$(1,2)\cdot(2,-1)=2-2=0$，結果是 0，表示兩者垂直。自己和自己的內積開根號就是長度，$(1,2)$ 的長度是 $\sqrt5$。

垂直的好處是座標不用解方程式。例如 $(3,4)$ 在 $(1,2)$ 上的係數，直接算 $\frac{3+8}{5}=\frac{11}5$；在 $(2,-1)$ 上是 $\frac{6-4}5=\frac25$。兩個組回去正好是 $(3,4)$。

## 名詞解釋

- 內積（inner product）$\langle\mathbf u,\mathbf v\rangle$＝把兩向量變成一個數的規則；實數向量時，要對稱、對每個向量都是線性、自己和自己的內積不為負（零向量才是 0）；最常見的是分量相乘再加總
- 正定性＝自己和自己的內積不會是負的，而且只有零向量才會得到 0
- 範數（norm）$\|\mathbf u\|$＝向量的長度；由內積定義時等於 $\sqrt{\langle\mathbf u,\mathbf u\rangle}$
- 正交（orthogonal）＝內積是 0，也就是垂直
- 單範正交（orthonormal）＝兩兩垂直，而且每個長度都是 1
- 正交矩陣（orthogonal matrix）$Q$＝各行單範正交的方陣，$Q^TQ=I$，乘上它不改變長度
- Gram–Schmidt、QR 分解＝把獨立向量改成單範正交的步驟；記成 $A=QR$，$R$ 的對角線下方全是 0
- Gram 矩陣＝把基底兩兩的內積排成表，第 $i$ 列第 $j$ 行是 $\langle\mathbf b_i,\mathbf b_j\rangle$
- 正交補空間 $W^\perp$＝和 $W$ 裡每個向量都垂直的所有向量

## 核心觀念

- $\mathbb R^n$ 是由 $n$ 個實數組成的向量空間。在標準內積下，$\langle u,v\rangle=u^Tv=\sum_{i=1}^n u_i v_i$，其中 $u_i,v_i$ 是第 $i$ 個座標，$T$ 表轉置。
- 實向量空間 $V$ 上的**內積（inner product）** $\langle \mathbf{u}, \mathbf{v} \rangle$ 是滿足下列三項條件的雙變數實值函數：(1) **對稱性** $\langle \mathbf{u}, \mathbf{v} \rangle = \langle \mathbf{v}, \mathbf{u} \rangle$（在複內積空間中，內積取複值，並改用**共軛對稱** $\langle \mathbf{u}, \mathbf{v} \rangle = \overline{\langle \mathbf{v}, \mathbf{u} \rangle}$）；(2) **第一變數線性性** $\langle a\mathbf{u} + b\mathbf{w}, \mathbf{v} \rangle = a\langle \mathbf{u}, \mathbf{v} \rangle + b\langle \mathbf{w}, \mathbf{v} \rangle$；(3) **正定性（positive-definiteness）**：對所有 $\mathbf{u}$ 有 $\langle \mathbf{u}, \mathbf{u} \rangle \ge 0$，且 **$\langle \mathbf{u}, \mathbf{u} \rangle = 0 \iff \mathbf{u} = \mathbf{0}$**（常見非內積陷阱就是帶負號係數或只看導數導致非零常數多項式範數為 $0$！）。
- 由內積誘導的範數為 $\|\mathbf{u}\| = \sqrt{\langle \mathbf{u}, \mathbf{u} \rangle}$，滿足**柯西－舒瓦茨不等式（Cauchy–Schwarz）** $|\langle \mathbf{u}, \mathbf{v} \rangle| \le \|\mathbf{u}\|\|\mathbf{v}\|$ 與**畢氏定理（Pythagorean Theorem）**：在實內積空間中，$\mathbf{u} \perp \mathbf{v} \iff \|\mathbf{u} + \mathbf{v}\|^2 = \|\mathbf{u}\|^2 + \|\mathbf{v}\|^2$（且 $\|\mathbf{u} - \mathbf{v}\| = \|\mathbf{u} + \mathbf{v}\| \iff \mathbf{u} \perp \mathbf{v}$）。
- 任何**不含零向量**的正交集合（orthogonal set，任兩相異向量內積為 $0$）必為**線性獨立**；若進一步每個向量皆為單位長度（$\|\mathbf{q}_i\| = 1$），稱為**單範正交集合（orthonormal set）**。相對於單範正交基底 $\{\mathbf{q}_1, \dots, \mathbf{q}_n\}$，任意向量 $\mathbf{v}$ 的展開係數（**傅立葉係數，Fourier coefficients**）無須解聯立方程，直接由內積求得：$\mathbf{v} = \sum_{i=1}^{n} \langle \mathbf{v}, \mathbf{q}_i \rangle \mathbf{q}_i$。
- **Gram–Schmidt 正交化程序**可將任意線性獨立向量組 $\{\mathbf{v}_1, \dots, \mathbf{v}_k\}$ 逐步轉為張成相同前綴子空間的單範正交基底 $\{\mathbf{q}_1, \dots, \mathbf{q}_k\}$，矩陣形式即為 **單範正交因子與上三角因子分解（QR 分解）** $A = QR$（此處 $A$ 的各行（column）線性獨立，$Q$ 各行單範正交，$R$ 為對角元皆正的可逆上三角矩陣）。
- **正交矩陣（orthogonal matrix，$Q^T Q = Q Q^T = I$，複空間對應么正矩陣 unitary matrix $U^*U=I$，$U^*$ 表共軛轉置）**是維持內積、長度與夾角不變的等距線性算子：$\|Q\mathbf{x}\| = \|\mathbf{x}\|$、$\langle Q\mathbf{x}, Q\mathbf{y} \rangle = \langle \mathbf{x}, \mathbf{y} \rangle$，且 $Q^{-1} = Q^T$、$\det(Q) = \pm 1$（么正矩陣 $|\det U| = 1$）、所有特徵值模長恆為 $1$（$|\lambda| = 1$）；正交矩陣的乘積、反矩陣與轉置皆仍為正交矩陣（構成正交群 $O(n)$）。

## 必背公式與結論

- 常見標準內積與一般內積之 **Gram 矩陣**：
  - 歐幾里得內積：$\langle \mathbf{x}, \mathbf{y} \rangle = \mathbf{x}^T \mathbf{y}$；加權內積：$\langle \mathbf{x}, \mathbf{y} \rangle = \mathbf{x}^T W \mathbf{y}$（成為合法內積 $\iff W$ 為**對稱正定矩陣**；單位圓 $\|\mathbf{x}\|_W = 1$ 即橢圓 $\mathbf{x}^T W \mathbf{x} = 1$）。
  - 矩陣 Frobenius 內積：$\langle A, B \rangle = \operatorname{tr}(A^T B) = \sum_{i,j} a_{ij} b_{ij}$（複矩陣為 $\operatorname{tr}(B^* A)$）。
  - 實連續函數／實多項式在 $a<b$ 上的積分內積：$\langle f, g \rangle = \int_a^b f(x) g(x)\,dx$。
  - 實內積對有序基底 $\mathcal{B} = \{\mathbf{b}_1, \dots, \mathbf{b}_n\}$ 的 **Gram 矩陣** $G$：第 $(i, j)$ 元為 $G_{ij} = \langle \mathbf{b}_i, \mathbf{b}_j \rangle$，滿足 $\langle \mathbf{u}, \mathbf{v} \rangle = [\mathbf{u}]_{\mathcal{B}}^T G [\mathbf{v}]_{\mathcal{B}}$（實內積時 $G$ 必對稱正定）。
- **Gram–Schmidt 正交化公式**（輸入線性獨立向量 $\mathbf{v}_1, \dots, \mathbf{v}_k$）：
  $$\mathbf{u}_1 = \mathbf{v}_1, \qquad \mathbf{u}_j = \mathbf{v}_j - \sum_{i=1}^{j-1} \frac{\langle \mathbf{v}_j, \mathbf{u}_i \rangle}{\langle \mathbf{u}_i, \mathbf{u}_i \rangle}\,\mathbf{u}_i, \qquad \mathbf{q}_j = \frac{\mathbf{u}_j}{\|\mathbf{u}_j\|}$$
- **在實內積採標準內積時，構造把單位向量 $\mathbf{u}$ 映到另一單位向量 $\mathbf{v}$ 的正交算子（Householder 鏡射法）**：
  - 若 $\mathbf{u} = \mathbf{v}$，取 $H = I$；若 $\mathbf{u} \neq \mathbf{v}$，令鏡射法向量 $\mathbf{w} = \mathbf{u} - \mathbf{v} \neq \mathbf{0}$，定義 Householder 矩陣：
    $$H = I - 2\frac{\mathbf{w}\mathbf{w}^T}{\mathbf{w}^T \mathbf{w}}$$
    則 $H$ 對稱、正交（$H^T = H = H^{-1}$）、$\det(H) = -1$，且精確滿足 $H\mathbf{u} = \mathbf{v}$ 與 $H\mathbf{v} = \mathbf{u}$！
- 正交補空間 $W^\perp = \{\mathbf{x} \in V \mid \langle \mathbf{x}, \mathbf{w} \rangle = 0,\; \forall \mathbf{w} \in W\}$ 必為子空間，且當 $W$ 是有限維內積空間 $V$ 的子空間時，滿足：
  $$V = W \oplus W^\perp, \qquad \dim(W) + \dim(W^\perp) = \dim(V), \qquad (W^\perp)^\perp = W$$

## 易混淆

- 「正交集合（orthogonal set）」是否必線性獨立和「是否含零向量」的差別在：零向量 $\mathbf{0}$ 與任何向量都正交，若正交集合**包含零向量**則立刻線性相依！唯有「**由非零向量組成**的正交集合（或單範正交集合，因單位向量絕非零向量）」才必然線性獨立。
- 「各行向量單範正交的長方形矩陣 $Q$（$m \times n, m > n$）」和「正交方陣（$n \times n$）」的差別在：長方形矩陣 $Q$ 雖滿足 $Q^T Q = I_n$，但 $Q Q^T$ 是 $m \times m$ 的投影矩陣而非 $I_m$，且稱「正交矩陣（orthogonal matrix）」嚴格定義要求為**方陣**（才同時滿足 $Q^T Q = Q Q^T = I$ 與 $Q^{-1} = Q^T$）。
- 「在 $\mathbb{R}^3$ 補齊第三個單位正交向量」的選擇數差別：給定兩個單範正交向量 $\mathbf{q}_1, \mathbf{q}_2 \in \mathbb{R}^3$，與兩者同時正交的方向是唯一的一條法線（可由外積 $\mathbf{q}_1 \times \mathbf{q}_2$ 求得），單位化後有正負兩個相反方向（$+\mathbf{q}_1 \times \mathbf{q}_2$ 與 $-\mathbf{q}_1 \times \mathbf{q}_2$），故恰有 **$2$ 種選擇**（一個使 $\det Q = +1$ 右手系，另一個使 $\det Q = -1$ 左手系）。
- 檢查雙線性式是否為合法內積時的「對稱性」和「正定性」陷阱：例如 $\langle \mathbf{x}, \mathbf{y} \rangle = x_1 y_1 - x_2 y_2$ 滿足對稱與線性，但取 $\mathbf{x} = (0, 1)$ 得 $-1 < 0$ 違反正定性；又如 $\langle p, q \rangle = \int_0^1 p'(x) q'(x)\,dx$ 雖恆 $\ge 0$，但取非零常數多項式 $p(x) = 1$ 得 $0$，違反「$\langle p, p \rangle = 0 \iff p = 0$」，故兩者皆**不是**內積！

## 考前速查

- **檢驗給定公式是否為內積（向量、矩陣或積分式）**　依序檢驗三關——(1) 對稱性（換 $u, v$ 結果是否不變；注意 $\operatorname{tr}(A^T B) = \operatorname{tr}(B^T A)$ 對稱，但 $\operatorname{tr}(AB)$ 不正定！）；(2) 線性性（固定第二個向量，用加法與純量乘法的等式驗證第一變數）；(3) 正定性（嘗試找讓 $\langle u, u \rangle \le 0$ 的**非零**反例，如負號座標、常數多項式使導數為零、反對稱矩陣使 $\operatorname{tr}(A^2) < 0$）。
- **求多項式空間積分內積的 Gram 矩陣與傅立葉係數**　以標準基底 $\{1, x, x^2, \dots\}$ 逐格計算 $G_{ij} = \int_a^b x^{i-1} x^{j-1}\,dx$（注意對稱性 $G_{ij} = G_{ji}$ 可省一半計算量）；求 $f$ 沿正交多項式（未必單位化）$\{p_0, p_1, \dots\}$ 的展開係數（傅立葉係數），套用 $c_k = \frac{\langle f, p_k \rangle}{\langle p_k, p_k \rangle}$（若 $p_k$ 未單位化，**必須除以 $\|p_k\|^2 = \langle p_k, p_k \rangle$**！）。
- **求同時正交於兩三維向量的向量或構造單位正交基底**　對 $\mathbb{R}^3$ 中兩線性獨立向量 $\mathbf{u}, \mathbf{v}$，直接算外積 $\mathbf{u} \times \mathbf{v}$ 立刻得同時正交向量（或解 $2 \times 3$ 齊次系統找零空間），除以長度得 $\pm\mathbf q_3$ 兩個單位向量。若要組成單範正交基底，還須將前兩個向量正交化與單位化。
- **證明正交矩陣運算性質（如 $(Q_1 Q_2)^{-1}$ 仍正交）**　只需驗證 $M^T M = I$！設 $M = (Q_1 Q_2)^{-1} = Q_2^{-1} Q_1^{-1} = Q_2^T Q_1^T$，則 $M^T M = (Q_1 Q_2)(Q_2^T Q_1^T) = Q_1 (Q_2 Q_2^T) Q_1^T = Q_1 I Q_1^T = I$，簡潔一行得證。
