---
topic: la.eigen.diag
---

## 白話導讀

要算 $A^{100}$，硬乘太慢。如果 $n$ 階矩陣能找到 $n$ 個線性獨立的特徵向量（乘上 $A$ 後只變成自己倍數的向量），改用它們當座標軸，矩陣就只剩對角線，次方可以逐個數字算。

例如 $A=\begin{bmatrix}2&1\\0&3\end{bmatrix}$，特徵值是 2 和 3，特徵向量是 $(1,0)$ 和 $(1,1)$。因為 $(0,1)=(1,1)-(1,0)$，所以 $A^n(0,1)^T=3^n(1,1)^T-2^n(1,0)^T$。取 $n=2$ 得到 $(5,9)^T$，和真的乘兩次一樣。向量不夠湊滿座標軸時，就不能這樣做。

## 名詞解釋

- 可對角化（diagonalizable）＝能寫成 $A=PDP^{-1}$，$D$ 只有對角線可以不是 0
- 特徵值、特徵向量＝$A\mathbf v=\lambda\mathbf v$ 裡的倍數 $\lambda$ 和非零向量 $\mathbf v$
- 代數重數（AM）、幾何重數（GM）＝$\lambda$ 是幾重根；$\lambda$ 最多有幾個線性獨立的特徵向量
- 特徵多項式 $p_A(x)$＝$\det(xI-A)$，根是所有特徵值
- Cayley–Hamilton 定理＝把 $A$ 代入自己的特徵多項式，結果是零矩陣
- 極小多項式（minimal polynomial）$m_A(x)$＝代入 $A$ 得零矩陣、次數最小、最高次係數為 1 的多項式
- Jordan 區塊 $J_k(\lambda)$＝對角線全是 $\lambda$、緊鄰的上方斜線全是 1、其他全是 0 的 $k$ 階方陣
- 冪等（idempotent）＝$A^2=A$，做兩次和做一次一樣，例如投影
- 相似（similar）＝$B=P^{-1}AP$，同一個動作換一組座標來寫

## 核心觀念

- 矩陣在什麼純量範圍內對角化要先約定。例如平面逆時針旋轉 $90^\circ$ 的實矩陣，特徵方程是 $\lambda^2+1=0$，在實數上沒有特徵值，擴到複數才有 $\pm i$ 兩個相異特徵值。
- $n \times n$ 矩陣 $A$ 稱為**可對角化（diagonalizable）**若存在可逆矩陣 $P$ 與對角矩陣 $D$ 使 $A = P D P^{-1}$（等價於 $A$ 與對角矩陣相似，且 $P$ 的各行為 $A$ 的 $n$ 個線性獨立特徵向量、$D$ 的對角元為對應特徵值）；可對角化的充要條件是**對每個特徵值，幾何重數（Geometric Multiplicity，GM）等於代數重數（Algebraic Multiplicity，AM）**，且所有特徵值之代數重數總和等於 $n$（在所考慮的體上完全分解）。
- 可對角化性與可逆性完全獨立：可對角化矩陣**可以**有 $0$ 特徵值（例如非零空間上的零矩陣，或投影到真子空間的投影矩陣，皆可對角化且不可逆），而可逆矩陣也未必可對角化（例如 $\begin{bmatrix} 1 & 1 \\ 0 & 1 \end{bmatrix}$ 可逆但不可對角化）；此外對角化分解**不唯一**（調換 $P$ 的行順序或對各特徵向量乘非零純量皆得不同 $P$ 與對應排列的 $D$）。
- 任何複數方陣 $A$ 皆相似於幾乎唯一的**喬丹標準形（Jordan canonical form）** $J = \bigoplus J_{k_i}(\lambda_i)$（不計 Jordan 區塊排列順序）：每個特徵值 $\lambda$ 的 **Jordan 區塊個數**等於其**幾何重數 $\dim\mathcal N(A-\lambda I)$，其中 $\mathcal N$ 是零空間**，該特徵值所有區塊大小總和等於其**代數重數**，最大區塊大小等於 $(x - \lambda)$ 在**極小多項式（minimal polynomial）** $m_A(x)$ 中的最高次方；矩陣可對角化若且唯若所有 Jordan 區塊大小皆為 $1$（等價於極小多項式無重根）。
- **凱萊－漢米爾頓定理（Cayley–Hamilton Theorem）**指出任何 $n \times n$ 方陣 $A$ 皆滿足其自身的特徵方程式：若 $p(\lambda) = \det(\lambda I - A) = \lambda^n + c_{n-1}\lambda^{n-1} + \dots + c_1 \lambda + c_0$，則 $p(A) = A^n + c_{n-1} A^{n-1} + \dots + c_1 A + c_0 I = \mathbf{0}$；該定理可用來將高次矩陣多項式降次為低於 $n$ 次的多項式，並於 $c_0 \neq 0$ 時直接表達 $A^{-1}$。
- **冪等矩陣（idempotent matrix，$A^2 = A$）**被多項式 $x(x-1)$ 消去（無重根！），因此任何冪等矩陣必**可對角化**，其特徵值僅能為 $0$ 或 $1$，在實數或複數域上，$\operatorname{rank}(A)=\operatorname{tr}(A)$；轉置 $A^T$ 必與 $A$ 保持相同可對角化性（且有相同 Jordan 區塊結構）。

## 必背公式與結論

- **可對角化充要條件與推論總表**：
  - $A$ 在體 $\mathbb{F}$ 上可對角化 $\iff$ $A$ 有 $n$ 個線性獨立特徵向量 $\iff$ 對所有特徵值 $\text{GM}(\lambda) = \text{AM}(\lambda)$ 且特徵多項式在 $\mathbb{F}$ 上完全分解為一次因式 $\iff$ 極小多項式 $m_A(x)$ 為相異一次因式乘積（所有根須在 $\mathbb F$ 內）。若特徵多項式已在 $\mathbb F$ 分裂，也等價於所有 Jordan 區塊皆為 $1\times1$。
  - 充分非必要條件：有 $n$ 個**相異特徵值**。實對稱矩陣可在實數域對角化，複正規矩陣（含 Hermitian 矩陣）可在複數域對角化。冪等矩陣及實、複對合矩陣（$A^2=I$）也必可對角化。
  - 利用對角化求高次冪：$A = P D P^{-1} \implies A^k = P D^k P^{-1}$（對角元直接取 $k$ 次方）。
- **Jordan 區塊 $J_k(\lambda)$ 關鍵性質**（$k \times k$ 矩陣，主對角全為 $\lambda$、緊鄰上對角線全為 $1$）：
  - $(J_k(\lambda) - \lambda I)$ 的秩為 $k - 1$，零度（特徵空間維度）為 **$1$**；每升高一次冪，$(J_k(\lambda) - \lambda I)^m$ 的零度增加 $1$ 直到 $m = k$ 時歸零矩陣。
  - **由 $\operatorname{rank}((A-\lambda I)^m)$ 反推 Jordan 區塊**：對任意特徵值 $\lambda$ 與 $m\ge1$，大小**至少為 $m$** 的 Jordan 區塊個數為
    $$\nu_m = \operatorname{nullity}((A - \lambda I)^m) - \operatorname{nullity}((A - \lambda I)^{m-1})$$
    因此大小**恰好為 $m$** 的區塊數為 $\nu_m - \nu_{m+1}$。
- **極小多項式 $m_A(x)$ 與 Cayley–Hamilton 應用**：
  - 極小多項式 $m_A(x)$ 是使 $m_A(A) = 0$ 的最低次首一（monic）多項式，必整除特徵多項式 $p_A(x)$，且與 $p_A(x)$ 擁有**完全相同的相異根集合**。
  - 若 $m_A(x) = x^k + a_{k-1} x^{k-1} + \dots + a_1 x + a_0$ 且 $a_0 \neq 0$（$A$ 可逆），則
    $$A^{-1} = -\frac{1}{a_0}\left(A^{k-1} + a_{k-1} A^{k-2} + \dots + a_1 I\right)$$
- **相似矩陣（$B = P^{-1} A P$）不變量**　相似矩陣必擁有相同的**行列式、跡、秩、特徵多項式、極小多項式、特徵值（含 AM 與 GM）、Jordan 標準形與可對角化性**；且對任意多項式 $f$，$f(B) = P^{-1} f(A) P$ 依然相似（若 $\mathbf v$ 是 $A$ 的特徵向量，則 $P^{-1}\mathbf v$ 是 $B$ 對應的特徵向量）。

## 易混淆

- 「可對角化」和「特徵值必須互異」的差別在：特徵值互異只是可對角化的**充分條件而非必要條件**！例如單位矩陣 $I_n$ 所有特徵值皆為 $1$（$n$ 重根），但 $\text{GM}(1) = n = \text{AM}(1)$，顯然已是對角矩陣故可對角化。
- 「兩可對角化矩陣 $A, B$ 之乘積 $AB$ 或和 $A + B$ 是否必可對角化」的差別在：一般情況下**不一定**！兩個可對角化矩陣的和或積可能變得不可對角化；若兩者可交換且都已能在同一個體上對角化，便可**同時對角化（simultaneously diagonalizable）**，此時 $A + B$ 與 $AB$ 皆必可對角化。平移 $A+cI$、非零倍數 $cA$ 與轉置 $A^T$ 都和 $A$ 有相同的可對角化性。$c=0$ 時則必可對角化。
- 「三角矩陣含重根」是否可對角化的判別差別：遇到對角線有重複特徵值 $\lambda_0$ 的三角矩陣，**絕不可直接斷定不可對角化**，也不可斷定可對角化；必須實際計算 $\operatorname{rank}(A - \lambda_0 I)$ 檢查 $\text{GM}(\lambda_0) = n - \operatorname{rank}(A - \lambda_0 I)$ 是否等於 $\text{AM}(\lambda_0)$（例如 $\begin{bmatrix} 2 & 0 & 1 \\ 0 & 2 & 0 \\ 0 & 0 & 3 \end{bmatrix}$ 雖有重根 $2$ 但 $\operatorname{rank}(A-2I) = 1 \implies \text{GM}(2) = 2 = \text{AM}(2)$，故**可對角化**！）。
- 「可對角化」和「可逆（非奇異）」的差別在：可逆只看「有無 $0$ 特徵值」；可對角化要求特徵多項式在指定體上分裂，且每個特徵值滿足 $\mathrm{GM}=\mathrm{AM}$。四種組合（可對角化可逆、可對角化不可逆、不可對角化可逆、不可對角化不可逆）全部都存在。

## 考前速查

- **求參數 $c$ 使矩陣或線性算子「不可對角化」（或「可對角化」）**　先求特徵多項式並找出所有讓特徵值出現**重根**的關鍵參數值。先排除特徵多項式無法在指定體上完全分裂的參數，再檢查重根；對每個使矩陣含重根 $\lambda_0$ 的參數 $c$，代入計算 $\operatorname{rank}(A - \lambda_0 I)$——若 $\text{GM}(\lambda_0) = n - \operatorname{rank}(A - \lambda_0 I) < \text{AM}(\lambda_0)$，該 $c$ 即令矩陣不可對角化（若是實空間 $\mathbb{R}^n$ 下討論，亦需留意使特徵值落為非實複數的 $c$ 範圍）。
- **由特徵多項式與 Cayley–Hamilton 求矩陣多項式 $q(A)$ 的行列式或秩**：
  - 求 $\det(q(A))$：完全不必真的算 $q(A)$！直接求出 $A$ 的全部特徵值 $\lambda_1, \dots, \lambda_n$，則 $q(A)$ 的特徵值即為 $q(\lambda_1), \dots, q(\lambda_n)$，故 $\det(q(A)) = \prod_{i=1}^{n} q(\lambda_i)$。
  - 求 $\operatorname{rank}(q(A))$：先將 $q(x)$ 除以 $p_A(x)$（或極小多項式）降次化簡 $q(A) = r(A)$；若 $A$ 可對角化，直接數出滿足 $q(\lambda_i) \neq 0$ 的特徵值個數（計重數）即為 $\operatorname{rank}(q(A))$；若不可對角化則依各 Jordan 區塊 $q(J_k(\lambda))$ 的秩相加（當 $q(\lambda) \neq 0$ 時滿秩 $k$，若 $q$ 在 $\lambda$ 有 $s$ 重根，秩為 $\max(k-s,0)$，因為其餘多項式因子給出可逆矩陣）。
- **將三階矩陣對角化並算高次冪 $A^k$**　求各相異特徵值 $\lambda$，再解 $(A-\lambda I)\mathbf v=\mathbf0$ 取各特徵空間基底。若能得到三個線性獨立特徵向量，排成 $P$ $\to$ 對應順序排 $D = \operatorname{diag}(\lambda_1, \lambda_2, \lambda_3)$（務必確認第 $i$ 行向量對應第 $i$ 個特徵值！）$\to$ 算 $P^{-1}$ 並驗證 $AP = PD$ $\to$ 寫出 $A^k = P D^k P^{-1}$。
- **直接分析含 Jordan 區塊矩陣 $J$ 的核與值域維度**　直接把每個 Jordan 區塊分開看——對角線 $\lambda \neq 0$ 的區塊全滿秩（對核貢獻 $0$、對秩貢獻區塊大小 $k$）；對角線 $\lambda = 0$ 的每個 $k \times k$ 區塊 $J_k(0)$ 對核空間貢獻 **$1$** 維、對值域（秩）貢獻 **$k - 1$** 維；全矩陣可對角化 $\iff$ 所有區塊皆無超對角線上的 `1`（即全為 $1 \times 1$）。
