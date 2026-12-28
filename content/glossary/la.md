## 線性方程組與矩陣運算
- row |  | 列 | 橫列; 陸：行 | 橫的一排。臺灣 row 是列、column 是行，對岸教材剛好相反 | la.system.elim
- column |  | 行 | 直行; 陸：列 | 直的一排。讀對岸教材時，行、列要對調著看 | la.system.elim
- system of linear equations | linear system | 線性方程組 | 線性系統; 聯立方程式 | 好幾條一次方程式同時成立，寫成 $A\mathbf x=\mathbf b$ | la.system.elim
- augmented matrix |  | 增廣矩陣 | 擴增矩陣 | 把係數矩陣和右邊常數並排成一個矩陣 | la.system.elim
- Gaussian elimination | Gauss elimination; row reduction | 高斯消去法 | 高斯消去 | 用列運算把主元下方消成 0，再往回代 | la.system.elim
- elementary row operation | row operation | 列運算 | 基本列運算 |  | la.system.elim
- row echelon form | REF; echelon form | 列梯形式 | 列階梯形 | 主元一列比一列靠右、全零列在最下面 | la.system.elim
- reduced row echelon form | RREF; reduced echelon form | 簡化列梯形式 | 最簡列梯形 | 列梯形式再把主元化成 1、主元上方也消成 0，結果唯一 | la.system.elim
- pivot | pivot position; leading entry; leading 1 | 主元 | 樞紐元; 軸元 | 列梯形中每個非零列的第一個非零元素；和快速排序的基準不同 | la.system.elim
- free variable |  | 自由變數 |  |  | la.system.elim
- consistent |  | 相容 | 有解 |  | la.system.elim
- homogeneous system | homogeneous | 齊次系統 | 齊次方程組 | 右邊全為 0 的 $A\mathbf x=\mathbf 0$，一定有零解 | la.system.elim
- trivial solution |  | 零解 | 顯然解; 平凡解 | 全部變數都是 0 的解；nontrivial 是不全為 0 的解 | la.system.elim
- square matrix |  | 方陣 |  | 列數和行數相同的矩陣 | la.system.matrix
- identity matrix |  | 單位矩陣 | 恆等矩陣 | 對角線全是 1、其他全是 0，乘上誰都不變 | la.system.matrix
- inverse | inverse matrix | 反矩陣 | 逆矩陣 | 滿足 $AA^{-1}=A^{-1}A=I$ 的矩陣 | la.system.matrix
- invertible | nonsingular; non-singular | 可逆 | 非奇異 |  | la.system.matrix
- singular |  | 奇異 | 不可逆 |  | la.system.matrix
- transpose |  | 轉置 |  | 列和行對調，$(AB)^T=B^TA^T$ 順序要反過來 | la.system.matrix
- elementary matrix |  | 基本矩陣 | 基本列矩陣 |  | la.system.matrix
- LU decomposition | LU factorization | LU 分解 |  |  | la.system.matrix
- triangular matrix | upper triangular; lower triangular | 三角矩陣 |  |  | la.system.matrix
- diagonal matrix |  | 對角矩陣 |  |  | la.system.matrix
- trace |  | 跡 | 對角和 |  | la.system.matrix

## 向量空間與秩
- vector space |  | 向量空間 | 陸：線性空間 | 能相加、能乘純量，而且符合那八條規則的集合 | la.space.space
- subspace |  | 子空間 |  |  | la.space.space
- linear combination |  | 線性組合 |  |  | la.space.space
- span | spanned by | 生成空間 | 張成; 展成 | 所有線性組合形成的空間；能生成它的那組向量叫 spanning set | la.space.space
- linearly independent | linear independence | 線性獨立 | 陸：線性無關 |  | la.space.space
- linearly dependent | linear dependence | 線性相依 | 陸：線性相關 | 其中有向量可以用其他向量組合出來 | la.space.space
- basis | bases | 基底 | 基 |  | la.space.space
- dimension |  | 維度 | 維數 |  | la.space.space
- coordinate vector | coordinates | 座標向量 | 座標 | 用某組基底表示一個向量時的那串係數 | la.space.space
- rank |  | 秩 |  | 主元的個數，也是行空間的維度；和排名無關 | la.space.rank
- nullity |  | 零度 | 零維數; 核維數 |  | la.space.rank
- rank-nullity theorem | dimension theorem; rank theorem | 秩－零度定理 | 維度定理 | 秩加零度等於行數 $n$ | la.space.rank
- column space |  | 行空間 | 陸：列空間 |  | la.space.rank
- row space |  | 列空間 | 陸：行空間 |  | la.space.rank
- null space | nullspace | 零空間 | 核空間 |  | la.space.rank
- left null space |  | 左零空間 |  |  | la.space.rank
- full rank | full column rank; full row rank | 滿秩 |  | 秩等於列數和行數中較小的那個 | la.space.rank

## 線性變換
- linear transformation | linear map; linear mapping | 線性變換 | 線性映射 |  | la.space.transform
- linear operator |  | 線性算子 | 線性運算子 |  | la.space.transform
- kernel |  | 核 | 核空間 | 被送到零向量的全部輸入；作業系統的 kernel 是核心 | la.space.transform
- range | image | 值域 | 像 | 所有輸出形成的子空間，就是行空間 | la.space.transform
- codomain |  | 對應域 | 陪域 | 宣告的輸出空間；值域只是其中真的被對到的部分 | la.space.transform
- one-to-one | injective | 單射 | 一對一 | 不同輸入對到不同輸出；等同核只有零向量 | la.space.transform
- onto | surjective | 滿射 | 映成 | 對應域每個向量都被對到；等同值域是整個對應域 | la.space.transform
- standard matrix |  | 標準矩陣 |  |  | la.space.transform
- matrix representation |  | 矩陣表示 | 表示矩陣 | 指定基底之後，代表線性變換的那個矩陣 | la.space.transform
- change-of-basis matrix | transition matrix; change of coordinates matrix | 轉移矩陣 | 基底變換矩陣 |  | la.space.transform
- similar | similar matrices; similarity | 相似 |  |  | la.space.transform
- cross product |  | 外積 | 叉積; 向量積 | 只在 $\mathbb R^3$，結果是和兩向量都垂直的向量 | la.space.geometry

## 行列式與特徵值
- determinant |  | 行列式 |  | 方陣算出的一個數，不為 0 就可逆 | la.det.det
- cofactor |  | 餘因子 | 餘因式 | 刪掉第 $i$ 列第 $j$ 行後的行列式，再乘 $(-1)^{i+j}$ | la.det.det
- cofactor expansion | Laplace expansion | 餘因子展開 | 降階法 |  | la.det.det
- adjugate | adjoint; classical adjoint | 伴隨矩陣 | 古典伴隨矩陣 | 餘因子矩陣的轉置；adjoint 有時指共軛轉置，看上下文 | la.det.det
- Cramer's rule |  | Cramer 法則 | 克拉瑪公式 |  | la.det.det
- eigenvalue |  | 特徵值 | 固有值; 本徵值 | $A$ 作用在特徵向量上時，伸縮的倍數 $\lambda$ | la.eigen.eigen
- eigenvector |  | 特徵向量 | 固有向量 |  | la.eigen.eigen
- eigenspace |  | 特徵空間 | 固有空間 | 同一個特徵值的全部特徵向量，再加上零向量 | la.eigen.eigen
- characteristic polynomial |  | 特徵多項式 |  | $\det(\lambda I-A)$；令它等於 0 才是特徵方程式 | la.eigen.eigen
- algebraic multiplicity |  | 代數重數 | 代數重根數 |  | la.eigen.eigen
- geometric multiplicity |  | 幾何重數 | 幾何重根數 |  | la.eigen.eigen
- diagonalizable | diagonalization; diagonalize | 可對角化 |  |  | la.eigen.diag
- minimal polynomial |  | 極小多項式 | 最小多項式 |  | la.eigen.diag
- Cayley-Hamilton theorem | Cayley–Hamilton | Cayley–Hamilton 定理 |  |  | la.eigen.diag
- Jordan form | Jordan canonical form; Jordan normal form | Jordan 形式 | 喬登標準式 | 不能對角化時最接近對角的樣子，對角線上方多幾個 1 | la.eigen.diag
- idempotent |  | 冪等 |  |  | la.eigen.diag
- matrix exponential |  | 矩陣指數 |  | 能對角化時 $e^A=Pe^DP^{-1}$，只對 $D$ 的對角線取指數 | la.eigen.power

## 內積、正交與最小平方
- inner product |  | 內積 | 點積 | 標準的例子是 dot product；題目可能另外定義 | la.ortho.inner
- norm |  | 範數 | 長度; 模 | 向量的長度；沒特別說時是 $\sqrt{\langle x,x\rangle}$ | la.ortho.inner
- orthogonal | perpendicular | 正交 | 垂直 |  | la.ortho.inner
- orthonormal | orthonormal set | 單範正交 | 正規正交; 陸：標準正交 |  | la.ortho.inner
- orthonormal basis |  | 單範正交基底 | 正規正交基底 | 兩兩正交、長度都是 1 的基底 | la.ortho.inner
- orthogonal matrix |  | 正交矩陣 |  | $Q^TQ=I$ 的方陣；各行要單範正交，只有正交不夠 | la.ortho.inner
- orthogonal complement |  | 正交補空間 | 正交補集 |  | la.ortho.inner
- Gram-Schmidt process | Gram-Schmidt; Gram–Schmidt orthogonalization | Gram-Schmidt 正交化 | 格拉姆－施密特正交化 | 逐一減掉在前面向量上的投影，做出正交基底 | la.ortho.gs
- QR decomposition | QR factorization | QR 分解 |  | $A=QR$：$Q$ 的行單範正交，$R$ 是上三角 | la.ortho.gs
- orthogonal projection |  | 正交投影 | 投影 | 子空間裡離 $\mathbf b$ 最近的那個向量 | la.ortho.ls
- projection matrix |  | 投影矩陣 |  | $P^2=P$；正交投影時是 $A(A^TA)^{-1}A^T$，$A$ 的行要獨立 | la.ortho.ls
- least squares | least-squares solution; least squares problem | 最小平方法 | 陸：最小二乘法 | $A\mathbf x=\mathbf b$ 無解時，找誤差平方和最小的解 | la.ortho.ls
- normal equation |  | 正規方程式 | 法方程式 |  | la.ortho.ls

## 對稱矩陣與矩陣分解
- symmetric matrix |  | 對稱矩陣 |  |  | la.sym.spectral
- skew-symmetric matrix | skew-symmetric; antisymmetric matrix | 反對稱矩陣 | 斜對稱矩陣 |  | la.sym.spectral
- conjugate transpose | Hermitian transpose | 共軛轉置 |  | 轉置後每個元素再取共軛，寫 $A^H$ 或 $A^*$ | la.sym.spectral
- Hermitian matrix | Hermitian; self-adjoint | Hermitian 矩陣 | 厄米特矩陣; 厄米矩陣 |  | la.sym.spectral
- unitary matrix |  | 么正矩陣 | 單式矩陣; 酉矩陣 | 滿足 $U^HU=I$ 的方陣，是正交矩陣的複數版 | la.sym.spectral
- normal matrix |  | 正規矩陣 |  |  | la.sym.spectral
- spectral theorem |  | 譜定理 | 光譜定理 |  | la.sym.spectral
- orthogonally diagonalizable | orthogonal diagonalization | 正交對角化 |  |  | la.sym.spectral
- positive definite | PD; positive-definite | 正定 |  |  | la.sym.definite
- positive semidefinite | PSD; positive semi-definite | 半正定 | 正半定 | 對稱矩陣對所有 $x$ 都有 $x^TAx\ge0$；特徵值都不是負的 | la.sym.definite
- quadratic form |  | 二次型 | 二次式 | $\mathbf x^TA\mathbf x$，每一項都是二次的多項式 | la.sym.definite
- Cholesky decomposition | Cholesky factorization | Cholesky 分解 |  | 正定矩陣拆成 $LL^T$，$L$ 是下三角 | la.sym.definite
- leading principal minor |  | 順序主子行列式 | 領導主子行列式 | 左上角方塊的行列式；對稱矩陣全為正就是正定 | la.sym.definite
- singular value |  | 奇異值 |  | $A^TA$ 特徵值的平方根，一定不是負的 | la.sym.svd
- singular value decomposition | SVD | 奇異值分解 |  | 實矩陣都能寫成 $U\Sigma V^T$ | la.sym.svd
- pseudoinverse | Moore-Penrose inverse; generalized inverse | 擬反矩陣 | 虛反矩陣; 廣義反矩陣 | 給出最小平方解中長度最短的那個 | la.sym.svd
