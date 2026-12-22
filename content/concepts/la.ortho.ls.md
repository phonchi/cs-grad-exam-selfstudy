---
topic: la.ortho.ls
---

## 白話導讀

資料有誤差時，方程組常常沒有解。既然到不了 $\mathbf b$，就找到得了的地方裡離它最近的一點。從 $\mathbf b$ 往下畫垂線，垂足就是答案，這個動作叫投影。

例如量同一個長度三次，得到 1、2、6，想用一個數 $x$ 代表。要讓 $(x-1)^2+(x-2)^2+(x-6)^2$ 最小，答案是平均 $x=3$。誤差是 $-2$、$-1$、$3$，加起來是 0。這就是誤差和全 1 的向量 $(1,1,1)$ 垂直。擬合直線只是把一個未知數換成兩個，道理相同。

## 名詞解釋

- 正交投影（orthogonal projection）$\mathbf p$＝子空間裡離 $\mathbf b$ 最近的點，差 $\mathbf b-\mathbf p$ 和子空間垂直
- 最小平方解（least-squares solution）$\hat{\mathbf x}$＝讓 $\|\mathbf b-A\mathbf x\|^2$ 最小的 $\mathbf x$
- 殘差（residual）$\mathbf e$＝$\mathbf b-A\hat{\mathbf x}$，也就是擬合後剩下的誤差
- 正規方程式（normal equations）＝$A^TA\hat{\mathbf x}=A^T\mathbf b$，意思是殘差和 $A$ 的每一行垂直
- 行空間 $\mathcal C(A)$＝$A$ 各行的線性組合，也就是 $A\mathbf x$ 到得了的地方
- 滿行秩（full column rank）＝各行線性獨立，沒有一行能由其他行組出來；這時最小平方解唯一
- 冪等（idempotent）＝$P^2=P$，投影過的點再投影一次不會動
- 最小範數解（minimum-norm solution）＝最小平方解有很多個時，長度最短的那個
- 超平面（hyperplane）＝和某個非零向量（法向量）垂直的所有向量，例如三維空間裡過原點的平面；整個平移後不過原點的，也叫超平面

## 核心觀念

- 上標 $T$ 表轉置，$I$ 是與投影矩陣同階的單位矩陣。把 $m\times n$ 矩陣 $A$ 的各行（column）依序寫成 $\mathbf a_1,\ldots,\mathbf a_n$，對係數向量 $\mathbf x=(x_1,\dots,x_n)^T$ 有 $A\mathbf x=\sum_{j=1}^n x_j\mathbf a_j$。所有可擬合的向量正好構成這些行向量張成的空間。
- 給定子空間 $W \subseteq \mathbb{R}^m$ 與向量 $\mathbf{b} \in \mathbb{R}^m$，向量 $\mathbf{b}$ 可**唯一正交分解**為 $\mathbf{b} = \mathbf{p} + \mathbf{e}$，其中 $\mathbf{p} \in W$ 是 $\mathbf{b}$ 在 $W$ 上的**正交投影（orthogonal projection）**（即 $W$ 中距離 $\mathbf{b}$ 最近的唯一向量），而誤差向量 $\mathbf{e} = \mathbf{b} - \mathbf{p} \in W^\perp$（$W$ 的正交補空間）與 $W$ 中每個向量正交。
- 對實矩陣 $A$（$m\times n$）及向量 $\mathbf b\in\mathbb R^m$，**最小平方法（least squares）**尋找 $\hat{\mathbf{x}}$ 最小化歐幾里得誤差平方 $\|\mathbf{b} - A\mathbf{x}\|^2$；幾何上等價於令 $A\hat{\mathbf{x}} = \mathbf{p}$ 為 $\mathbf{b}$ 在行空間（column space）$\mathcal C(A)$ 上的正交投影，故誤差向量 $\mathbf{e} = \mathbf{b} - A\hat{\mathbf{x}}$ 必落於左零空間 $\mathcal{C}(A)^\perp = \mathcal{N}(A^T)$，由此導出**正規方程式（normal equations）**：$A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$。
- 正規方程式 $A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$ **永遠至少有一組解**（相容）：當 $A$ 具有**滿行秩（full column rank，各行線性獨立）**時，$A^T A$ 為對稱正定且可逆，存在**唯一**最小平方解 $\hat{\mathbf{x}} = (A^T A)^{-1} A^T \mathbf{b}$；當 $A$ 不具滿行秩（各行線性相依）時有無窮多組最小平方解，其中唯一落在列空間 $\mathcal{C}(A^T)$（即與 $\mathcal{N}(A)$ 正交）者為**最小範數最小平方解（minimum-norm least-squares solution）** $\mathbf{x}^+ = A^+ \mathbf{b}$（$A^+$ 是 Moore–Penrose 偽反矩陣，$\mathcal N$ 表零空間）。
- 實方陣 $P$ 為投影至其值域 $\operatorname{im}(P)$ 的正交投影矩陣，充要條件是同時滿足**對稱（$P^T = P$）**與**冪等（$P^2 = P$）**。若指定投影目標為 $W$，還要確認 $\operatorname{im}(P)=W$；投影至正交補空間 $W^\perp$ 的投影矩陣恰為 $I - P$；對子空間 $W$ 作**鏡射（reflection）**的線性算子矩陣為 $H = 2P - I$（或對超平面法向單位向量 $\mathbf{u}$ 寫成 Householder 矩陣 $I - 2\mathbf{u}\mathbf{u}^T$）。

## 必背公式與結論

- 正交投影矩陣與投影向量公式（設子空間 $W = \mathcal{C}(A)$）：
  - **一般基底矩陣 $A$（行向量線性獨立）**：
    $$P = A (A^T A)^{-1} A^T, \qquad \mathbf{p} = P\mathbf{b} = A\hat{\mathbf{x}}, \qquad \mathbf{e} = (I - P)\mathbf{b} = \mathbf{b} - \mathbf{p}$$
  - **單一非零向量 $\mathbf{a}$ 張成的直線**：
    $$\mathbf{p} = \frac{\mathbf{a}^T \mathbf{b}}{\mathbf{a}^T \mathbf{a}} \mathbf{a}, \qquad P = \frac{\mathbf{a}\mathbf{a}^T}{\mathbf{a}^T \mathbf{a}}$$
  - **單範正交（orthonormal）基底矩陣 $Q$（$Q$ 的 $k$ 個基底行向量記為 $\mathbf q_1,\dots,\mathbf q_k$，且 $Q^TQ=I$）**：
    $$P = Q Q^T = \mathbf{q}_1\mathbf{q}_1^T + \cdots + \mathbf{q}_k\mathbf{q}_k^T, \qquad \mathbf{p} = \sum_{i=1}^{k} (\mathbf{q}_i^T \mathbf{b})\mathbf{q}_i$$
    若 $A$ 的各行線性獨立且 $A=QR$ 是精簡的單範正交因子與上三角因子分解（QR 分解），最小平方解化簡為上三角系統 $R\hat{\mathbf{x}} = Q^T \mathbf{b}$。
  - **利用正交補簡化超平面投影（重要速算！）**：若 $W$ 是 $\mathbb{R}^n$ 中由非零法向量 $\mathbf{n}$ 定義的超平面（$\mathbf{n}^T \mathbf{x} = 0$，維度 $n-1$），直接先算在法線方向 $W^\perp = \operatorname{span}\{\mathbf{n}\}$ 的投影矩陣 $P_{W^\perp} = \frac{\mathbf{n}\mathbf{n}^T}{\mathbf{n}^T \mathbf{n}}$，則
    $$P_W = I - \frac{\mathbf{n}\mathbf{n}^T}{\mathbf{n}^T \mathbf{n}}, \qquad \text{對平面 } W \text{ 的鏡射算子 } R_W = 2P_W - I = I - 2\frac{\mathbf{n}\mathbf{n}^T}{\mathbf{n}^T \mathbf{n}}$$
- 最小平方線性／多項式迴歸建模（資料點 $(t_1, y_1), \dots, (t_m, y_m)$）：
  - **擬合直線 $y = c + d t$**：構造設計矩陣 $A = \begin{bmatrix} 1 & t_1 \\ \vdots & \vdots \\ 1 & t_m \end{bmatrix}$、$\mathbf{x} = \begin{bmatrix} c \\ d \end{bmatrix}$、$\mathbf{b} = \begin{bmatrix} y_1 \\ \vdots \\ y_m \end{bmatrix}$，解 $A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$。
  - **擬合拋物線 $y = c_0 + c_1 t + c_2 t^2$**：$A$ 的第 $i$ 列改為 $[1,\; t_i,\; t_i^2]$，同解 $A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$。
- **秩虧系統求最小範數最小平方解 $\mathbf{x}^+$**　先解正規方程式 $A^T A \hat{\mathbf{x}} = A^T \mathbf{b}$ 得任一最小平方解 $\hat{\mathbf{x}}_0$，再將 $\hat{\mathbf{x}}_0$ 正交投影至列空間 $\mathcal{C}(A^T)$（或消去零空間分量：令 $\mathbf{x}^+ = \hat{\mathbf{x}}_0 + \mathbf{z}$ 其中 $\mathbf{z} \in \mathcal{N}(A)$，要求 $\mathbf{x}^+ \perp \mathcal{N}(A)$；若 $r=\operatorname{rank}(A)>0$，亦可用只保留 $r$ 個正奇異值的精簡奇異值分解 $A=U_r\Sigma_rV_r^T$ 寫為 $\mathbf{x}^+ = V_r \Sigma_r^{-1} U_r^T \mathbf{b}$）。

### 完整例題

1. **辨認題型**　給 $A=(1,1)^T$、$\mathbf b=(3,1)^T$，求使 $\Vert\mathbf b-Ax\Vert^2$ 最小的實數 $x$、投影及殘差。因 $Ax=(x,x)^T$，所有擬合值都在直線 $y=x$ 上。
2. **列式與推導**　正規方程為 $(A^TA)x=A^T\mathbf b$。左側係數是 $1^2+1^2=2$，右側是 $3+1=4$，故 $\hat x=2$。投影為 $A\hat x=(2,2)^T$，殘差為 $\mathbf b-A\hat x=(1,-1)^T$。
3. **答案檢查**　殘差和 $A$ 的內積為 $1-1=0$；另將目標式展開，$(3-x)^2+(1-x)^2=2(x-2)^2+2$，確在 $x=2$ 唯一取到最小值 2。

## 易混淆

- 正交投影矩陣 $P$ 的「$A(A^T A)^{-1} A^T$」和直接「拆開 $(A^T A)^{-1}$」的錯誤：$A$ 通常是長方形矩陣（$m \times n$，$m > n$），**$A$ 與 $A^T$ 本身不可逆**！絕不可將 $(A^T A)^{-1}$ 亂拆成 $A^{-1} (A^T)^{-1}$ 而把 $P$ 寫成單位矩陣 $I$（只有當 $A$ 為可逆方陣時 $P$ 才是 $I$）。
- 「最小平方解 $\hat{\mathbf{x}}$ 唯一」和「正交投影 $\mathbf{p} = A\hat{\mathbf{x}}$ 唯一」的差別在：不管 $A$ 是否滿行秩，**正交投影 $\mathbf{p}$ 與誤差 $\mathbf{e} = \mathbf{b} - \mathbf{p}$ 永遠唯一存在**；但最小平方解 $\hat{\mathbf{x}}$ 只有在 $A$ **滿行秩（$\mathcal{N}(A) = \{\mathbf{0}\}$）**時才唯一，若 $A$ 行線性相依則有無窮多組 $\hat{\mathbf{x}}$ 皆映到同一個投影 $\mathbf{p}$。
- 投影向量 $\mathbf{p}$ 與誤差向量 $\mathbf{e}$ 所屬基本子空間的差別在：對系統 $A\mathbf{x} = \mathbf{b}$，投影 $\mathbf{p} = A\hat{\mathbf{x}}$ 必屬於**行空間（column space）$\mathcal C(A)$**，誤差 $\mathbf{e} = \mathbf{b} - A\hat{\mathbf{x}}$ 必屬於**左零空間 $\mathcal{N}(A^T)$**（兩者皆在 $\mathbb{R}^m$ 中正交）；至於最小範數解 $\mathbf{x}^+$ 則位於**列空間 $\mathcal{C}(A^T) \subseteq \mathbb{R}^n$**。
- 鏡射算子公式「對超平面 $W$ 鏡射」和「對法線 $W^\perp$ 鏡射」的正負號差別：對平面 $W$（法向量 $\mathbf{n}$）作鏡射時，平面內的分量 $\mathbf{p}$ 保持不變、法線分量 $\mathbf{e}$ 反號，故 $R_W(\mathbf{b}) = \mathbf{p} - \mathbf{e} = 2\mathbf{p} - \mathbf{b} = (2P_W - I)\mathbf{b} = \mathbf{b} - 2\frac{\mathbf{n}^T \mathbf{b}}{\mathbf{n}^T \mathbf{n}}\mathbf{n}$；檢驗方式很簡單：代入 $\mathbf{b} = \mathbf{n}$ 應得到 $-\mathbf{n}$，代入平面內向量應保持不變。

## 考前速查

- **求子空間正交投影矩陣 $P$ 與最接近向量 $\mathbf{p}$**　若 $W$ 由單一非零向量 $\mathbf v$ 生成，先算 $P=\mathbf v\mathbf v^T/(\mathbf v^T\mathbf v)$。若已給兩個基底向量 $\mathbf v_1,\mathbf v_2$，先看 $\mathbf{v}_1 \cdot \mathbf{v}_2$ 是否為 $0$——若已正交直接用 $\frac{\mathbf{v}_1 \mathbf{v}_1^T}{\|\mathbf{v}_1\|^2} + \frac{\mathbf{v}_2 \mathbf{v}_2^T}{\|\mathbf{v}_2\|^2}$ 最快；若未正交可把 $[\mathbf{v}_1 \; \mathbf{v}_2]$ 當 $A$ 算 $A(A^TA)^{-1}A^T$；若 $W$ 是 $\mathbb{R}^3$ 中一個平面 $ax+by+cz=0$，用單一法向量 $\mathbf{n}=(a,b,c)^T$ 套 $P_W = I - \frac{\mathbf{n}\mathbf{n}^T}{\|\mathbf{n}\|^2}$ 即可。
- **求向量對 $W$ 與 $W^\perp$ 的正交分解**　先求出 $\mathbf{p} = P_W \mathbf{b}$，另一分量直接相減 $\mathbf{e} = \mathbf{b} - \mathbf{p}$，最後做一次內積驗算 $\mathbf{p}^T \mathbf{e} = 0$。
- **最小平方法擬合直線或拋物線**　先列出矩陣 $A$ 與 $\mathbf{b}$；計算對稱矩陣 $A^T A$（尺寸僅 $2 \times 2$ 或 $3 \times 3$）與右端 $A^T \mathbf{b}$；解出係數向量 $\hat{\mathbf{x}}$，最後驗算殘差 $\mathbf e=\mathbf b-A\hat{\mathbf x}$ 滿足 $A^T\mathbf e=\mathbf0$。含截距時，第一行（全 $1$ 向量）的檢查等價於殘差總和為 $0$。
- **求秩虧系統最小範數最小平方解 $\mathbf{x}^+$ 及其範數平方**　先找出 $A$ 的零空間 $\mathcal{N}(A)$ 基底並用正規方程式求出全體最小平方解通式 $\hat{\mathbf{x}} = \mathbf{x}_0 + \sum c_i \mathbf{z}_i$；令 $\hat{\mathbf{x}} \cdot \mathbf{z}_j = 0$ 解出係數 $c_i$（等價最小化 $\|\hat{\mathbf{x}}\|^2$，或直接套用 $A$ 的列空間基底做正交投影），即可得唯一的 $\mathbf{x}^+$ 與 $\|\mathbf{x}^+\|^2$。
