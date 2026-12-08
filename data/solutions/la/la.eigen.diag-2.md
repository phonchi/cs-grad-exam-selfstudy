---
id: la.eigen.diag-2
topic: la.eigen.diag
source: 國立臺灣師範大學 115 學年度 碩士班招生考試 數學基礎 第 1(b) 題（8 分）
---

## 題目

設 $T : \mathbb{R}^3 \to \mathbb{R}^3$ 為一個線性算子（linear operator），定義如下：

$$T\left(\begin{bmatrix} x_1 \\ x_2 \\ x_3 \end{bmatrix}\right) = \begin{bmatrix} c x_1 \\ 2x_1 - 3x_2 + 2x_3 \\ -3x_1 - x_3 \end{bmatrix}$$

其中 $c \in \mathbb{R}$ 為實數參數。請找出所有使線性算子 $T$ **不可對角化（not diagonalizable）**的 $c$ 值。

## 解答

1. **寫出 $T$ 的標準矩陣 $A$ 並求特徵值**：
   $$A = \begin{bmatrix} c & 0 & 0 \\ 2 & -3 & 2 \\ -3 & 0 & -1 \end{bmatrix}$$
   沿第 $1$ 列展開計算特徵多項式 $p(\lambda) = \det(\lambda I - A)$：
   $$\det(\lambda I - A) = \begin{vmatrix} \lambda - c & 0 & 0 \\ -2 & \lambda + 3 & -2 \\ 3 & 0 & \lambda + 1 \end{vmatrix} = (\lambda - c)\begin{vmatrix} \lambda + 3 & -2 \\ 0 & \lambda + 1 \end{vmatrix} = (\lambda - c)(\lambda + 3)(\lambda + 1)$$
   因此 $A$ 的三個特徵值為 $\lambda = c,\ -3,\ -1$。

2. **依 $c$ 是否造成重根分類討論**：
   - **情形一：$c \ne -3$ 且 $c \ne -1$**
     矩陣 $A$ 具有 $3$ 個兩兩相異的實數特徵值 $c, -3, -1$，因此 $A$（亦即 $T$）**必定可對角化**。

   - **情形二：$c = -3$**
     此時特徵值為 $-3$（代數重數 $2$）與 $-1$（代數重數 $1$）。檢查重根 $\lambda = -3$ 的幾何重數 $\dim(N(A + 3I))$：
     $$A + 3I = \begin{bmatrix} 0 & 0 & 0 \\ 2 & 0 & 2 \\ -3 & 0 & 2 \end{bmatrix} \xrightarrow{\text{列運算}} \begin{bmatrix} 1 & 0 & 0 \\ 0 & 0 & 1 \\ 0 & 0 & 0 \end{bmatrix}$$
     因 $\operatorname{rank}(A + 3I) = 2$，故幾何重數為：
     $$\dim(N(A + 3I)) = 3 - 2 = 1 < 2$$
     幾何重數嚴格小於代數重數，因此當 **$c = -3$** 時 $T$ **不可對角化**。

   - **情形三：$c = -1$**
     此時特徵值為 $-1$（代數重數 $2$）與 $-3$（代數重數 $1$）。檢查重根 $\lambda = -1$ 的幾何重數 $\dim(N(A + I))$：
     $$A + I = \begin{bmatrix} 0 & 0 & 0 \\ 2 & -2 & 2 \\ -3 & 0 & 0 \end{bmatrix} \xrightarrow{\text{列運算}} \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & -1 \\ 0 & 0 & 0 \end{bmatrix}$$
     因 $\operatorname{rank}(A + I) = 2$，故幾何重數為：
     $$\dim(N(A + I)) = 3 - 2 = 1 < 2$$
     幾何重數嚴格小於代數重數，因此當 **$c = -1$** 時 $T$ **不可對角化**。

綜合以上三種情形，使 $T$ 不可對角化的所有參數值為 $c = -3$ 與 $c = -1$。

## 答案

$c = -3$ 或 $c = -1$。

## 常見錯誤

- **誤以為「有重根特徵值就必然不可對角化」而省略秩的檢查**：出現重根只是「可能」不可對角化，必須實際計算重根對應之 $\operatorname{nullity}(A - \lambda I) = 3 - \operatorname{rank}(A - \lambda I)$ 並確認其小於代數重數 $2$，才算完整證明。
- **將標準矩陣 $A$ 寫錯列或漏掉係數 $0$**：例如第 $3$ 分量 $-3x_1 - x_3$ 缺少 $x_2$ 項，其對應列為 $[-3,\ 0,\ -1]$，漏填 $0$ 會使特徵值與秩全部算錯。
- **漏檢其中一個重根值**：只檢查了 $c = -3$ 而忘記 $c = -1$ 也會造成重根，兩者皆須分別驗證。
