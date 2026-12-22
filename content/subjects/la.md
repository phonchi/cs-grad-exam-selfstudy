## 總覽
定位：線性代數在回答一個問題：一個矩陣會把向量變成什麼？哪些輸出到得了，哪些輸入會被壓成零，哪些方向只是伸縮？
主線：先把消去法練熟，用它看懂解、基底和秩。接著把矩陣當成一個動作，找出它只做伸縮的方向（特徵向量）。最後加上長度與垂直，處理投影和對稱矩陣。
先備：分數與負數的四則運算、解兩個未知數的聯立方程式、因式分解二次式。第 8 步有一題會用到多項式的定積分。
- 行和列老是弄反 | 這裡照台灣教科書：列（row）是橫的，行（column）是直的。$m\times n$ 就是 $m$ 列 $n$ 行。中國的書剛好相反，查資料時先看英文。
- 定義很抽象，讀了沒感覺 | 每個定義都先換成一個 2 階或 3 階的數字例子。算過一次，再回頭讀定義。
- 觀念都懂，答案卻錯一個負號 | 每題都有便宜的驗算：解代回去、反矩陣乘回去、特徵向量乘一次 $A$、殘差和各行做內積。養成習慣比多寫十題有用。
- 定理太多，不知道用哪個 | 很多定理是同一件事的不同說法。方陣可逆、主元全滿、$A\mathbf x=\mathbf 0$ 只有零解、行列式不為零、0 不是特徵值，這五句互相等價。

## 步驟
### 用消去法解方程組
代號：elim
站名：消去法
考點：la.system.elim
說明：這是整科最常用的工具。後面求反矩陣、秩、基底、特徵向量，最後都回到同一套列運算。
名詞：列（row）、行（column）＝列是橫的，行是直的 | 增廣矩陣 $[A\mid\mathbf b]$＝把方程組的係數和等號右邊的數抄成一張表 | 列運算（row operation）＝兩列互換、一列乘非零數、一列加上另一列的倍數；解不會變 | 主元（pivot）＝消去後，每個不全是零的列，從左邊數來第一個不是零的數 | RREF＝消到底的樣子：主元都是 1，同一行的其他數都是 0 | 自由變數（free variable）＝那一行沒有主元的未知數，可以任意取值
讀到：三種列運算、怎麼消到 RREF、無解／唯一解／無窮多解怎麼判斷、通解寫成「一組特解加上齊次解」。齊次解是把等號右邊全換成 0 的解。再看懂一件事：列運算不會改變各行之間的組合關係（例如「第 4 行＝第 1 行的 $-2$ 倍加第 3 行的 3 倍」），師大那題就靠它還原矩陣。
先跳過：模 $p$ 的有限體、插值多項式。
過關：解 $x+2y+z=4$、$2x+4y+3z=9$、$3x+6y+4z=13$，得到 $(x,y,z)=(3,0,1)+t(-2,1,0)$，$t$ 是任意實數。再把第三式右邊的 13 改成 14，說明為什麼變成無解。（會消出 $0=1$ 這種列。）
練習：concept:la.system.elim | q:la.system.elim-1 | q:la.system.elim-2

### 矩陣運算、反矩陣與 LU
代號：matrix
站名：矩陣運算
考點：la.system.matrix
先備：第 1 步的列運算。
說明：矩陣相乘可以看成「先做一個動作，再做另一個」，所以順序不能換。反矩陣是把動作倒回來，LU 則是把消去的過程記下來。
名詞：單位矩陣 $I$＝對角線是 1、其他是 0 的方陣，乘了等於沒乘 | 反矩陣 $A^{-1}$＝和 $A$ 相乘得到 $I$ 的矩陣，不是每個方陣都有 | 可逆（invertible）＝有反矩陣；另一個說法是非奇異（nonsingular） | 轉置 $A^T$＝把列和行對調 | 基本矩陣（elementary matrix）＝對 $I$ 做一次列運算得到的矩陣，左乘它等於做那次列運算 | LU 分解＝把 $A$ 拆成下三角 $L$ 乘上三角 $U$；三角是指對角線某一側全是 0 | 跡（trace）＝對角線上的數加起來
讀到：矩陣乘法的手算、$(AB)^{-1}=B^{-1}A^{-1}$（$A$、$B$ 是同階可逆方陣）與 $(AB)^T=B^TA^T$ 為什麼要反過來、二階反矩陣公式、把 $[A\mid I]$ 消成 $[I\mid A^{-1}]$、LU 的乘數怎麼填。判斷可逆就數主元，$n$ 階方陣要有 $n$ 個。政大那題的解答用行列式，這時只要看它消去後的主元，行列式等第 6 步再回來對。
先跳過：LDU 分解、分塊反矩陣、LU 存在條件的證明。
過關：把 $A=\begin{bmatrix}2&1&1\\4&5&3\\6&9&8\end{bmatrix}$ 做 LU 分解，$L$ 的對角線取 1，不換列。答案是 $L=\begin{bmatrix}1&0&0\\2&1&0\\3&2&1\end{bmatrix}$、$U=\begin{bmatrix}2&1&1\\0&3&1\\0&0&3\end{bmatrix}$，乘回去要等於 $A$。再求 $\begin{bmatrix}2&1\\6&8\end{bmatrix}$ 的反矩陣，得到 $\frac1{10}\begin{bmatrix}8&-1\\-6&2\end{bmatrix}$。
練習：concept:la.system.matrix | q:la.system.matrix-1 | q:la.system.matrix-2

### 向量空間、獨立與基底
代號：basis
站名：基底維度
考點：la.space.space
先備：第 1 步，會判斷方程組有沒有解、主元在哪幾行。
說明：這一步名詞最多，算法卻只有一招：把向量直著排成矩陣，消去，數主元。多項式和矩陣也先抄成一直行數字再算。
名詞：線性組合＝各向量乘上係數再加起來，例如 $2\mathbf u-3\mathbf v$ | 生成空間（span）＝這些向量的線性組合能到的所有地方 | 子空間（subspace）＝含零向量，而且相加、乘倍數都不會跑出去的集合 | 線性獨立（linearly independent）＝沒有任何一個向量能由其他向量組合出來 | 基底（basis）＝線性獨立，又能組出整個空間的一組向量 | 維度（dimension）＝基底裡有幾個向量 | 座標（coordinates）＝用基底組出某個向量時所用的係數 | $P_n$＝次數不超過 $n$ 的多項式，維度是 $n+1$
讀到：怎麼檢查子空間、怎麼判斷獨立與生成、從一堆向量挑出基底、多項式怎麼換成座標。主元的個數叫做秩（rank），中興那題會用到這個詞，第 4 步再細講。
先跳過：Wronskian、兩個子空間交集的維度公式。
過關：在 $P_2$ 裡，$1+x$、$x+x^2$、$1-x^2$ 是否線性獨立？（不是，第一個減第二個就是第三個，只能生成二維。）把第三個換成 $1+x^2$，說明它們為什麼是基底，再求 $3+x+2x^2$ 的座標。（主元有 3 個；座標依序是 1、0、2。）
練習：concept:la.space.space | q:la.space.space-2 | q:la.space.space-1

### 秩與四個子空間
代號：rank
站名：四個空間
考點：la.space.rank
先備：第 3 步的基底與維度。
說明：一次消去就能讀出矩陣的四個空間。先分清楚兩件事：這個空間裡的向量有幾個分量，和這個空間的維度是多少。
名詞：秩（rank）＝消去後主元的個數，也是最多能挑出幾個線性獨立的列 | 行空間（column space）＝所有 $A\mathbf x$ 組成的集合，也就是到得了的輸出 | 列空間（row space）＝各列的線性組合所成的集合 | 零空間（null space）＝被 $A$ 變成零的所有輸入；放在線性變換上叫核（kernel） | 左零空間（left null space）＝滿足 $A^T\mathbf y=\mathbf 0$ 的所有 $\mathbf y$ | 零度（nullity）＝零空間的維度，等於自由變數的個數
讀到：四個空間各住在哪裡、維度是多少，基底怎麼從 RREF 讀出來；行空間的基底要回原矩陣拿；秩加零度等於行數。政大那題給的是 $T(x,y,z)$ 的式子，把 $x$、$y$、$z$ 的係數照列抄成矩陣就能做。
先跳過：由特殊解反推矩陣、各種秩不等式的證明。
過關：$A=\begin{bmatrix}1&2&0&1\\2&4&1&4\\3&6&1&5\end{bmatrix}$ 的秩是 2。行空間、列空間、零空間、左零空間的維度依序是 2、2、2、1。零空間取自由變數輪流為 1，基底是 $(-2,1,0,0)$ 與 $(-1,0,-2,1)$；行空間的基底取原矩陣第 1、3 行；左零空間由 $(-1,-1,1)$ 生成。四個都要自己算出來，再乘回去檢查。
練習：concept:la.space.rank | q:la.space.rank-2

### 線性變換與換基底
代號：map
站名：線性變換
考點：la.space.transform
先備：第 2 步的反矩陣、第 3 步的座標、第 4 步的秩與零空間。
說明：線性變換是一個會保持加法和倍數的函數。只要知道基底各被送到哪裡，整個函數就決定了，把結果直著排好就是它的矩陣。
名詞：線性變換（linear transformation）＝滿足 $T(\mathbf u+\mathbf v)=T(\mathbf u)+T(\mathbf v)$、$T(c\mathbf u)=cT(\mathbf u)$ 的函數 | 標準矩陣（standard matrix）＝用平常座標寫出的矩陣，第 $j$ 行是第 $j$ 個座標軸單位向量的輸出 | $[\mathbf x]_{\mathcal B}$＝$\mathbf x$ 用基底 $\mathcal B$ 表示時的座標 | 轉移矩陣（change-of-basis matrix）＝把一組基底的座標換成另一組的矩陣 | 值域（range）＝所有真的輸出得到的向量 | 單射（one-to-one）、滿射（onto）＝不同輸入不會撞到同一輸出；每個目標都到得了 | 相似（similar）＝找得到可逆的 $P$ 使 $B=P^{-1}AP$，同一個動作換一組座標來寫
讀到：由幾個已知輸出求標準矩陣、矩陣表示的每一行怎麼來、換座標的方向、$[T]_{\mathcal B}=B^{-1}AB$（$B$ 的各行是新基底）、用秩判斷單射與滿射。台大那題把對稱矩陣當輸入：$A^T=A$ 的二階矩陣只有三個自由的數，先寫成三個座標。
先跳過：三維的偏航、俯仰、滾轉矩陣，以及鏡射矩陣的公式。
過關：$T(x,y)=(2x+y,\ x+2y)$，基底依序取 $\mathbf b_1=(1,1)$、$\mathbf b_2=(1,0)$。求出 $[T]_{\mathcal B}=\begin{bmatrix}3&1\\0&1\end{bmatrix}$，用「逐一算 $T(\mathbf b_j)$ 的座標」和 $B^{-1}AB$ 兩種做法都要得到它。再說明 $T$ 為什麼既單射又滿射。（標準矩陣的秩是 2，等於輸入和輸出的維度。）
練習：concept:la.space.transform | q:la.space.transform-1 | q:la.space.rank-1 | q:la.space.transform-2

### 行列式與特徵值
代號：eigen
站名：特徵值
考點：la.det.det, la.eigen.eigen
先備：第 2 步的可逆、第 4 步的零空間，還有二次式的因式分解。
說明：行列式把一個方陣變成一個數，等於零就代表不可逆。找特徵值時要讓 $A-\lambda I$ 不可逆，剛好用得上，所以兩個一起讀。
名詞：行列式（determinant）$\det(A)$＝方陣算出的一個數；二階是 $ad-bc$，絕對值是面積或體積的放大倍率 | 餘因子展開（cofactor expansion）＝沿一列或一行，把大的行列式拆成小的來算 | 分塊三角矩陣＝切成小方塊後，對角線某一側的方塊全是 0 | 特徵向量（eigenvector）＝不是零，而且乘上 $A$ 後只變成自己倍數的向量 | 特徵值 $\lambda$（eigenvalue）＝那個倍數 | 特徵多項式（characteristic polynomial）＝$\det(\lambda I-A)$，它的根就是特徵值 | 代數重數、幾何重數＝這個根重複幾次；這個特徵值最多能找到幾個線性獨立的特徵向量
讀到：列運算對行列式的影響、$\det(cA)=c^n\det(A)$（$A$ 是 $n$ 階）、分塊三角矩陣只乘對角方塊；求特徵值再解零空間、特徵值的和是跡而積是行列式（重根要重複算，複數根也要算進去）、幾何重數介於 1 和代數重數之間。政大那題還要會兩件事：$M^TM$ 的特徵值不會是負的，因為 $\mathbf v^TM^TM\mathbf v$ 是 $M\mathbf v$ 長度的平方；$A\mathbf v=\lambda\mathbf v$ 且 $A$ 可逆時，$A^{-1}\mathbf v=\frac1\lambda\mathbf v$。
先跳過：范德蒙行列式、Schur 補、三對角遞迴、Cramer 法則。師大那題解答舉的 Jordan 例子也先看過就好。
過關：算出 $B=\begin{bmatrix}1&2&1\\2&5&3\\1&4&6\end{bmatrix}$ 的行列式是 3，並推得 $\det(2B)=24$、$\det(B^{-1})=\frac13$。再求 $A=\begin{bmatrix}4&1\\2&3\end{bmatrix}$ 的特徵值 5 和 2，特徵向量分別是 $(1,1)$ 和 $(1,-2)$ 的非零倍數，用跡 7 與行列式 10 檢查。最後說出 $\begin{bmatrix}2&1\\0&2\end{bmatrix}$ 的特徵值 2，代數重數是 2、幾何重數是 1。
練習：concept:la.det.det | q:la.det.det-2 | q:la.det.det-1 | concept:la.eigen.eigen | q:la.eigen.eigen-2 | q:la.eigen.eigen-1

### 對角化與矩陣的次方
代號：diag
站名：對角化
考點：la.eigen.diag, la.eigen.power
先備：第 6 步，能自己求出特徵值和特徵向量；第 5 步的 $P^{-1}AP$。
說明：改用特徵向量當座標軸，矩陣就只剩對角線上的伸縮倍數。乘一百次也只是把那幾個數各自乘一百次。
名詞：對角矩陣（diagonal matrix）＝只有對角線可以不是 0 的方陣 | 可對角化（diagonalizable）＝寫得成 $A=PDP^{-1}$，$P$ 的各行是特徵向量，$D$ 放對應的特徵值 | Cayley–Hamilton 定理＝把 $A$ 代進自己的特徵多項式，會得到零矩陣 | 極小多項式（minimal polynomial）＝代入 $A$ 會變零矩陣的多項式裡，次數最小、最高次係數是 1 的那個 | 線性算子（linear operator）＝輸入和輸出在同一個空間的線性變換 | $e^A$＝矩陣指數，定義是 $I+A+\frac{A^2}{2!}+\frac{A^3}{3!}+\cdots$
讀到：可對角化的條件是線性獨立的特徵向量湊滿 $n$ 個，重根要逐一檢查。極小多項式和特徵多項式的根相同；$A$ 可逆時常數項不是零，移項就得到 $A^{-1}$。次方的最低限度是三件事：$A^n=PD^nP^{-1}$，$D^n$ 只要把對角線各自取 $n$ 次方；代入多項式或 $e^A$ 也一樣，只對對角線的數做；二階矩陣若有重根 $\lambda$ 又不能對角化，令 $N=A-\lambda I$，則 $N^2=0$，所以 $n\ge2$ 時 $A^n=\lambda^nI+n\lambda^{n-1}N$。
先跳過：用秩反推 Jordan 區塊大小、同時對角化。
過關：令 $A=\begin{bmatrix}4&1\\2&3\end{bmatrix}$，推出 $A^n=\frac13\begin{bmatrix}2\cdot5^n+2^n&5^n-2^n\\2\cdot5^n-2\cdot2^n&5^n+2\cdot2^n\end{bmatrix}$，代 $n=1$ 要變回 $A$，代 $n=3$ 得 $\begin{bmatrix}86&39\\78&47\end{bmatrix}$。再由 $A^2-7A+10I=0$ 求出 $A^{-1}=\frac1{10}(7I-A)$。最後用 $N$ 的做法算 $\begin{bmatrix}2&1\\0&2\end{bmatrix}^5=\begin{bmatrix}32&80\\0&32\end{bmatrix}$。
練習：concept:la.eigen.diag | q:la.eigen.diag-2 | q:la.eigen.diag-1 | topic:la.eigen.power

### 垂直、投影與最小平方
代號：ortho
站名：投影擬合
考點：la.ortho.inner, la.ortho.gs, la.ortho.ls
先備：第 2 步到第 5 步。台大的多項式內積題要會算 $\int_{-1}^{1}x^m\,dx$。卡在特徵值的話，可以先讀這一步。
說明：方程組無解時，退一步找最接近的答案，這就是最小平方法。最接近的點在垂足上，所以先學垂直，再學投影。
名詞：內積（inner product）＝最常用的是兩向量對應分量相乘再加總；是 0 就叫正交，也就是垂直 | 範數 $\|\mathbf v\|$（norm）＝向量的長度，自己和自己的內積開根號 | 單範正交（orthonormal）＝兩兩垂直，而且長度都是 1 | 正交矩陣（orthogonal matrix）$Q$＝各行單範正交的方陣，$Q^{-1}=Q^T$，不改變長度 | 格拉姆矩陣（Gram matrix）＝把基底兩兩的內積排成表 | Gram-Schmidt＝把一組線性獨立的向量改成互相垂直的做法 | 投影（projection）＝子空間裡離 $\mathbf b$ 最近的點 | 殘差（residual）＝$\mathbf b-A\hat{\mathbf x}$，投影後剩下的誤差
讀到：內積的三個條件；函數也能有內積，例如多項式可以用 $\int_{-1}^{1}f(x)g(x)\,dx$。Gram-Schmidt 的最低限度：第一個向量留著，後面每個都減掉它在前面各個垂直向量上的投影，也就是減 $\frac{\mathbf v\cdot\mathbf u}{\mathbf u\cdot\mathbf u}\mathbf u$，最後各除以長度。結果排成 $Q$，再算 $R=Q^TA$，就有 $A=QR$，$R$ 是上三角。最小平方解 $A^TA\hat{\mathbf x}=A^T\mathbf b$；各行線性獨立時解唯一。$A$ 列少行多且各列線性獨立時，本來就有無限多解，長度最小的是 $A^T(AA^T)^{-1}\mathbf b$。要把一個單位向量轉成另一個，就各補成單範正交基底排成 $V$、$W$，取 $Q=WV^T$。
先跳過：Householder 鏡射、各行線性相依時的最小範數解。
過關：把 $\mathbf a_1=(1,1,0)$、$\mathbf a_2=(1,0,1)$ 依序做 Gram-Schmidt，得到 $\frac1{\sqrt2}(1,1,0)$ 與 $\frac1{\sqrt6}(1,-1,2)$，並算出 $R=\begin{bmatrix}\sqrt2&\frac{\sqrt2}2\\0&\frac{\sqrt6}2\end{bmatrix}$。再用直線 $y=c+dt$ 擬合 $(0,1)$、$(1,1)$、$(2,4)$，得到 $c=\frac12$、$d=\frac32$；殘差是 $(\frac12,-1,\frac12)$，和 $A$ 的兩行內積都是 0。
練習：concept:la.ortho.inner | q:la.ortho.inner-1 | topic:la.ortho.gs | concept:la.ortho.ls | q:la.ortho.ls-2 | q:la.ortho.ls-1 | q:la.ortho.inner-2

### 收尾：對稱矩陣
代號：sym
站名：對稱矩陣
考點：la.sym.spectral
先備：第 7 步的對角化、第 8 步的 Gram-Schmidt。
說明：實對稱矩陣是最好處理的一種：特徵值都是實數，特徵向量還能挑成互相垂直。前面學的在這裡合在一起用。
名詞：對稱矩陣（symmetric matrix）＝$A^T=A$，沿對角線對折會重合 | 正交對角化＝寫成 $A=Q\Lambda Q^T$，$Q$ 是正交矩陣，$\Lambda$ 的對角線放特徵值 | 譜定理（spectral theorem）＝實矩陣能正交對角化，剛好就是它對稱的時候 | 譜分解＝把 $A$ 拆成「特徵值 × 投影矩陣」的總和 | 正定（positive definite）＝對稱，而且特徵值全部大於 0 | 共變異數矩陣（covariance matrix）＝記錄各變數一起變動程度的對稱矩陣 | 白化（whitening）＝乘上 $W$，讓變換後的共變異數矩陣變成 $I$
讀到：正交對角化的完整流程、不同特徵值的特徵向量自動垂直、重根的特徵空間要自己做 Gram-Schmidt、譜分解與 $A^k=Q\Lambda^kQ^T$。白化那題只要多記一條：$\mathbf Y=W\mathbf X$ 的共變異數矩陣是 $W\Sigma W^T$，$\Sigma$ 的特徵值全部大於 0 時取 $W=\Lambda^{-1/2}Q^T$ 就行，$\Lambda^{-1/2}$ 是把每個特徵值換成平方根的倒數。
先跳過：複數的 Hermitian 與正規矩陣、核範數、奇異值分解。前面都穩了，再從歷年題補奇異值分解。
過關：把 $\begin{bmatrix}5&2\\2&2\end{bmatrix}$ 寫成 $6\mathbf q_1\mathbf q_1^T+1\mathbf q_2\mathbf q_2^T$，其中 $\mathbf q_1=\frac1{\sqrt5}(2,1)$、$\mathbf q_2=\frac1{\sqrt5}(1,-2)$，展開後要等於原矩陣。再看三階全 1 矩陣：特徵值是 3、0、0，而 $(1,-1,0)$ 和 $(1,0,-1)$ 都屬於 0，卻不互相垂直。把它們依序改成 $\frac1{\sqrt2}(1,-1,0)$ 和 $\frac1{\sqrt6}(1,1,-2)$。
練習：concept:la.sym.spectral | q:la.sym.spectral-2 | q:la.sym.spectral-1

## 讀法
- 把消去法當成國中題目，看過就算 | 這科多數計算失分都在消去的正負號。每次寫出用了哪個列運算，最後代回去檢查。
- 行空間的基底直接抄 RREF | 列運算會改掉行空間。RREF 只告訴你是第幾行，數字要回原矩陣拿；列空間才可以直接抄。
- 看到重根就寫不能對角化 | 單位矩陣全是重根，本身就是對角矩陣。重根要去算特徵向量夠不夠。
- 最小平方只背公式 $(A^TA)^{-1}A^T\mathbf b$ | 先畫垂足，再寫出「殘差和每一行都垂直」，公式自己會跑出來，也順便有了驗算方法。
- 是非題靠印象選 | 找 2 階的反例最快。先試零矩陣、單位矩陣，再試 $\begin{bmatrix}0&1\\0&0\end{bmatrix}$。
