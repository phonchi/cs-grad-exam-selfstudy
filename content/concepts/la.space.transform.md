---
topic: la.space.transform
---

## 白話導讀

繞原點旋轉、從原點放大、投影到過原點的直線，都會保持加法和倍數，這種函數叫線性變換。好處是不必記住每個點去哪裡，只要記基底去哪裡。

例如 $T(1,0)=(2,1)$、$T(0,1)=(0,3)$。那麼 $T(4,5)=4(2,1)+5(0,3)=(8,19)$。把兩個輸出直著排，就得到矩陣 $\begin{bmatrix}2&0\\1&3\end{bmatrix}$。換一組基底，等於換一套座標來描述同一個動作，矩陣的數字會變，動作本身沒變。

## 名詞解釋

- 線性變換（linear transformation）＝滿足 $T(\mathbf u+\mathbf v)=T(\mathbf u)+T(\mathbf v)$、$T(c\mathbf u)=cT(\mathbf u)$ 的函數
- 定義域、陪域、值域＝輸入所在的空間、輸出所在的空間、真正輸出得到的那些向量
- 核（kernel）$\ker(T)$＝被 $T$ 送到零向量的所有輸入
- 座標 $[\mathbf x]_{\mathcal B}$＝用基底 $\mathcal B$ 組出 $\mathbf x$ 時的係數；基底是剛好夠用、沒有多餘的一組方向
- 矩陣表示 $[T]_{\mathcal B}^{\mathcal C}$＝輸入用 $\mathcal B$ 的座標、輸出用 $\mathcal C$ 的座標時，代表 $T$ 的矩陣
- 轉移矩陣 $P_{\mathcal C\leftarrow\mathcal B}$＝把 $\mathcal B$ 座標換成 $\mathcal C$ 座標的矩陣
- 單射（injective）、滿射（surjective）＝不同輸入必有不同輸出；陪域裡每個向量都到得了
- 相似（similar）＝存在可逆的 $P$ 使 $B=P^{-1}AP$，代表同一個動作換基底來寫
- 線性算子（linear operator）＝輸入和輸出在同一個空間的線性變換

## 核心觀念

- 在 $T:V\to W$ 中，$V$ 是定義域，$W$ 是陪域；值域是所有實際可寫為 $T(v)$ 的向量所成的集合，可能只是 $W$ 的一部分。
- 函數 $T: V \to W$ 稱為**線性變換（linear transformation）**若且唯若對所有向量 $\mathbf{u}, \mathbf{v} \in V$ 與純量 $c$ 皆保持加法與純量乘法：$T(\mathbf{u} + \mathbf{v}) = T(\mathbf{u}) + T(\mathbf{v})$ 且 $T(c\mathbf{u}) = cT(\mathbf{u})$（等價於 $T(c\mathbf{u} + \mathbf{v}) = cT(\mathbf{u}) + T(\mathbf{v})$，且必然滿足 $T(\mathbf{0}_V) = \mathbf{0}_W$）。
- 線性變換完全由一組基底的像唯一決定：給定 $V$ 的有序基底 $\mathcal{B} = \{\mathbf{v}_1, \dots, \mathbf{v}_n\}$ 與 $W$ 的有序基底 $\mathcal{C} = \{\mathbf{w}_1, \dots, \mathbf{w}_m\}$，$T$ 相對於 $\mathcal{B}, \mathcal{C}$ 的**矩陣表示（matrix representation）** $[T]_{\mathcal{B}}^{\mathcal{C}}$ 是一個 $m \times n$ 矩陣，其第 $j$ **行（column）**為 $T(\mathbf{v}_j)$ 在基底 $\mathcal{C}$ 下的座標向量 $[T(\mathbf{v}_j)]_{\mathcal{C}}$，滿足 $[T(\mathbf{v})]_{\mathcal{C}} = [T]_{\mathcal{B}}^{\mathcal{C}} [\mathbf{v}]_{\mathcal{B}}$。
- **核空間（kernel）** $\ker(T) = \{\mathbf{v} \in V \mid T(\mathbf{v}) = \mathbf{0}_W\}$ 與**值域（range）** $R(T) = \{T(\mathbf{v}) \mid \mathbf{v} \in V\}$ 分別對應矩陣表示的零空間與行空間。以下取有限維空間，兩者滿足維度定理 $\dim \ker(T) + \dim R(T) = \dim V$；線性變換 $T$ 為**一對一（單射）**若且唯若 **$\ker(T) = \{\mathbf{0}_V\}$**；$T$ 為**映成（滿射）**若且唯若 $\dim R(T) = \dim W$；當 $\dim V = \dim W < \infty$ 時，單射、滿射與可逆（雙射）三者互為充要條件，且可逆線性變換必為雙射，因而不會把兩個不相交集合（如兩不相交球體）映成重疊。
- **基底變換（change of basis）**透過**轉移矩陣（transition / change-of-basis matrix）**連結同一向量在兩組基底 $\mathcal{B}, \mathcal{B}'$ 下的座標：從 $\mathcal{B}$ 轉到 $\mathcal{B}'$ 的轉移矩陣 $P_{\mathcal{B}' \leftarrow \mathcal{B}}$ 的第 $j$ 行是舊基底向量 $[\mathbf{v}_j]_{\mathcal{B}'}$，滿足 $[\mathbf{x}]_{\mathcal{B}'} = P_{\mathcal{B}' \leftarrow \mathcal{B}} [\mathbf{x}]_{\mathcal{B}}$；若 $T: V \to V$ 為線性算子，其在新舊兩組基底下的矩陣表示滿足**相似關係（similarity）**：$[T]_{\mathcal{B}'} = P^{-1} [T]_{\mathcal{B}} P$（其中 $P = P_{\mathcal{B} \leftarrow \mathcal{B}'}$ 的各行是新基底在舊基底下的座標）。
- 幾何線性變換的合成對應矩陣**由右至左相乘**：先套用變換 $A$ 再套用變換 $B$ 的複合矩陣為 $BA$（注意三維旋轉偏航 yaw／俯仰 pitch／滾轉 roll 等一般旋轉不可交換，順序絕不能寫反）。

## 必背公式與結論

- 座標轉換與線性算子基底變換核心公式（記 $P_{\mathcal{C} \leftarrow \mathcal{B}}$ 為把 $\mathcal{B}$-座標轉為 $\mathcal{C}$-座標的矩陣）：
  - 若 $\mathcal{E}$ 為 $\mathbb{R}^n$ 標準基底，將基底 $\mathcal{B} = \{\mathbf{b}_1, \dots, \mathbf{b}_n\}$ 向量直接排成行得矩陣 $B = [\mathbf{b}_1 \; \cdots \; \mathbf{b}_n] = P_{\mathcal{E} \leftarrow \mathcal{B}}$，則：
    $$\mathbf{x} = B [\mathbf{x}]_{\mathcal{B}} \iff [\mathbf{x}]_{\mathcal{B}} = B^{-1} \mathbf{x}$$
  - 兩組非標準基底的轉移矩陣，令 $C$ 為 $\mathcal C$ 的基底向量排成的矩陣：
    $$P_{\mathcal{C} \leftarrow \mathcal{B}} = C^{-1} B, \qquad [\mathbf{x}]_{\mathcal{C}} = C^{-1} B [\mathbf{x}]_{\mathcal{B}}$$
    （實作速算法：把增廣矩陣化為簡化列梯形式（Reduced Row Echelon Form，RREF） $[C \mid B] \xrightarrow{\text{RREF}} [I \mid C^{-1} B]$，右側直接讀出 $P_{\mathcal{C} \leftarrow \mathcal{B}}$！）
  - **線性變換一般換底公式**（$T: V \to W$）：$[T]_{\mathcal{B}'}^{\mathcal{C}'} = P_{\mathcal{C}' \leftarrow \mathcal{C}} \cdot [T]_{\mathcal{B}}^{\mathcal{C}} \cdot P_{\mathcal{B} \leftarrow \mathcal{B}'}$。
  - **線性算子換底公式**（$T: V \to V$，標準矩陣為 $A = [T]_{\mathcal{E}}$，新基底矩陣 $B = [\mathbf{b}_1 \; \cdots \; \mathbf{b}_n]$）：
    $$[T]_{\mathcal{B}} = B^{-1} A B$$
- 常見二維／三維幾何變換矩陣：
  - 二維逆時針旋轉角 $\theta$：$R(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{bmatrix}$（連轉 $k$ 次為 $R(k\theta)$，保持長度不變）。
  - 二維對過原點、傾角 $\alpha$ 直線鏡射：$H(\alpha) = \begin{bmatrix} \cos 2\alpha & \sin 2\alpha \\ \sin 2\alpha & -\cos 2\alpha \end{bmatrix}$（$H^2 = I$，$\det = -1$）。
  - 三維繞 $z$ 軸（偏航 yaw $\psi$）、$y$ 軸（俯仰 pitch $\theta$）、$x$ 軸（滾轉 roll $\phi$）右手旋轉矩陣：
    $$R_z(\psi) = \begin{bmatrix}\cos\psi & -\sin\psi & 0 \\ \sin\psi & \cos\psi & 0 \\ 0 & 0 & 1\end{bmatrix},\; R_y(\theta) = \begin{bmatrix}\cos\theta & 0 & \sin\theta \\ 0 & 1 & 0 \\ -\sin\theta & 0 & \cos\theta\end{bmatrix},\; R_x(\phi) = \begin{bmatrix}1 & 0 & 0 \\ 0 & \cos\phi & -\sin\phi \\ 0 & \sin\phi & \cos\phi\end{bmatrix}$$
    （特別留意 $R_y(\theta)$ 的 $\sin\theta$ 符號在右上角為正、左下角為負，由右手定則 $\mathbf{e}_y\times\mathbf{e}_x=-\mathbf{e}_z$ 決定，$\mathbf{e}_x,\mathbf{e}_y,\mathbf{e}_z$ 為三條座標軸的正向單位向量！）
- 單射與滿射的維度限制（$T: V \to W$）：$T$ 單射 $\implies \dim V \le \dim W$；$T$ 滿射 $\implies \dim V \ge \dim W$。

### 完整例題

1. **辨認題型**　令 $T:\mathbb R^3\to\mathbb R^2$，$T(x,y,z)=(x+z,y)$，判斷單射與滿射。這是線性變換，先找映到零的向量，再檢查每個目標向量有沒有原像。
2. **列式與推導**　令 $T(x,y,z)=(0,0)$ 得 $x=-z,y=0$，所以零空間為 $\operatorname{span}\{(-1,0,1)\}$。對任意 $(a,b)\in\mathbb R^2$，取 $(x,y,z)=(a,b,0)$ 即映到 $(a,b)$。
3. **答案檢查**　因此是滿射，但非單射：$(0,0,0)$ 與 $(-1,0,1)$ 映到相同輸出。秩 2 加零度 1 等於定義域維度 3。

## 易混淆

- 轉移矩陣方向「從 $\mathcal{B}$ 到 $\mathcal{C}$」和「基底向量寫法」的差別在：欲求滿足 $[\mathbf{x}]_{\mathcal{C}} = P [\mathbf{x}]_{\mathcal{B}}$ 的矩陣 $P = P_{\mathcal{C} \leftarrow \mathcal{B}}$，必須把**來源基底 $\mathcal{B}$ 的每個向量**寫成**目標基底 $\mathcal{C}$ 的線性組合**，並將係數排成**行向量**（不是列向量！）；驗證最簡方法：代入 $\mathbf{x} = \mathbf{b}_1$（此時 $[\mathbf{b}_1]_{\mathcal{B}} = \mathbf{e}_1$），$P \mathbf{e}_1$ 即為 $P$ 的第一行，必等於 $[\mathbf{b}_1]_{\mathcal{C}}$。
- 變換合成順序「先做 $T_1$ 再做 $T_2$」和矩陣左右乘法順序的差別在：由於向量寫在矩陣**右側**，$(T_2 \circ T_1)(\mathbf{x}) = T_2(T_1(\mathbf{x})) = A_2 (A_1 \mathbf{x}) = (A_2 A_1)\mathbf{x}$；因此**先執行的變換矩陣放右邊，後執行的放左邊**！
- 「線性變換」和「仿射變換（如平移 $T(\mathbf{x}) = A\mathbf{x} + \mathbf{c}$，$\mathbf{c} \neq \mathbf{0}$）」的差別在：任何線性變換必將零向量映至零向量（$T(\mathbf{0}) = \mathbf{0}$）；若 $\mathbf c\ne\mathbf0$，則 $T(\mathbf0)=\mathbf c$，所以不線性。遇到絕對值或平方等形式，仍應在題目給定的定義域內測試加法與齊次性。
- 多項式空間 $P_n$ 維度「$n + 1$」和「$n$」的差別在：次數不超過 $n$ 的多項式空間 $P_n$ 標準基底為 $\{1, x, x^2, \dots, x^n\}$，維度為 **$n + 1$**；例如 $P_2$ 是 $3$ 維空間，其上的微分算子 $D(p) = p'$ 在標準基底下為 $3 \times 3$ 嚴格上三角矩陣（不可逆，核為常數多項式）。

## 考前速查

- **由已知數個向量的像求線性變換標準矩陣 $A$ 或一般公式**　設已知 $T(\mathbf{u}_1) = \mathbf{w}_1, \dots, T(\mathbf{u}_n) = \mathbf{w}_n$（其中 $\{\mathbf{u}_i\}$ 為基底），記 $U = [\mathbf{u}_1 \; \cdots \; \mathbf{u}_n]$、$W = [\mathbf{w}_1 \; \cdots \; \mathbf{w}_n]$，則 $A U = W \implies A = W U^{-1}$；手算可直接對 $[U^T \mid W^T]$ 做列化簡成 $[I \mid A^T]$，或算 $U^{-1}$ 後，由 $W$ 從左乘上它（欲求單一向量 $T(\mathbf{v})$ 時，直接解 $U\mathbf{c} = \mathbf{v}$ 得座標再算 $W\mathbf{c}$ 更快）。
- **求新基底（如舊基底的後綴和／相鄰和）下的座標向量**　設新基底關係為 $\mathbf{v}'_j = \sum a_{ij} \mathbf{v}_i$，立刻寫出 $P_{\mathcal{B} \leftarrow \mathcal{B}'} = [a_{ij}]$，對任意向量 $\mathbf{x} = \sum c_i \mathbf{v}_i$，解三角系統 $P_{\mathcal{B} \leftarrow \mathcal{B}'} [\mathbf{x}]_{\mathcal{B}'} = [\mathbf{x}]_{\mathcal{B}}$ 若矩陣為三角形，用前代或回代求新座標。
- **求線性變換在兩組非標準基底 $\mathcal{B}, \mathcal{C}$ 下的矩陣表示**　依定義逐一算出 $T(\mathbf{b}_1), \dots, T(\mathbf{b}_n)$，把這些像及目標基底的向量先寫成同一參考基底的座標，組成增廣矩陣再做列化簡 $\big[C \;\big|\; T(\mathbf{b}_1) \;\cdots\; T(\mathbf{b}_n)\big] \xrightarrow{\text{RREF}} \big[I \;\big|\; [T]_{\mathcal{B}}^{\mathcal{C}}\big]$ 一次求出所有行向量，精準又省時。
- **判斷線性變換是否單射／滿射**　寫出矩陣表示 $A$（$m \times n$），求秩 $r = \operatorname{rank}(A)$——單射 $\iff r = n$（無自由變數、$\ker(T)=\{\mathbf{0}\}$）；滿射 $\iff r = m$（每列皆有主元）。
