---
id: dm.count.recurrence-2
topic: dm.count.recurrence
source: 國立臺灣大學 109 學年度 碩士班招生考試 數學 第 4 題（10 分）
---

## 題目

已知數列 $\{a_n\}_{n \ge 0}$ 滿足一階線性非齊次遞迴關係（first-order linear nonhomogeneous recurrence relation）：

$$a_n = 3a_{n-1} + n \quad (n \ge 1), \qquad a_0 = 1$$

請推導 $a_n$ 的封閉公式（closed-form solution）。

## 解答

將遞迴式改寫為標準形式 $a_n - 3a_{n-1} = n$，其通解為齊次解（homogeneous solution）$a_n^{(h)}$ 與特解（particular solution）$a_n^{(p)}$ 之和：

1. **求齊次解 $a_n^{(h)}$**：
   對應的齊次遞迴式為 $a_n - 3a_{n-1} = 0$，特徵方程式為 $r - 3 = 0 \implies r = 3$。
   故齊次解為：
   $$a_n^{(h)} = c \cdot 3^n$$
   其中 $c$ 為待定常數。

2. **求特解 $a_n^{(p)}$**：
   非齊次項為一次多項式 $f(n) = n$，因 $1$ 不是特徵根（$r = 3 \ne 1$），故設特解為一次多項式：
   $$a_n^{(p)} = An + B$$
   代入原遞迴式 $a_n = 3a_{n-1} + n$：
   $$An + B = 3\big(A(n - 1) + B\big) + n = (3A + 1)n + (3B - 3A)$$
   比較等號兩邊 $n$ 與常數項的係數：
   $$\begin{cases} A = 3A + 1 \\ B = 3B - 3A \end{cases} \implies \begin{cases} 2A = -1 \implies A = -\dfrac{1}{2} \\ 2B = 3A = -\dfrac{3}{2} \implies B = -\dfrac{3}{4} \end{cases}$$
   因此特解為：
   $$a_n^{(p)} = -\frac{1}{2}n - \frac{3}{4}$$

3. **結合通解並代入初始條件 $a_0 = 1$**：
   $$a_n = a_n^{(h)} + a_n^{(p)} = c \cdot 3^n - \frac{1}{2}n - \frac{3}{4}$$
   代入 $n = 0$ 且 $a_0 = 1$：
   $$1 = c \cdot 3^0 - 0 - \frac{3}{4} \implies c = 1 + \frac{3}{4} = \frac{7}{4}$$

4. **整理與驗算**：
   $$a_n = \frac{7}{4} \cdot 3^n - \frac{1}{2}n - \frac{3}{4} = \frac{7 \cdot 3^n - 2n - 3}{4}$$
   檢驗前幾項：
   - $n = 0$：$\dfrac{7 - 0 - 3}{4} = 1 = a_0$；
   - $n = 1$：$\dfrac{21 - 2 - 3}{4} = 4$，與 $3a_0 + 1 = 4$ 相符；
   - $n = 2$：$\dfrac{63 - 4 - 3}{4} = 14$，與 $3a_1 + 2 = 14$ 相符。

## 答案

$$a_n = \frac{7}{4} \cdot 3^n - \frac{1}{2}n - \frac{3}{4} = \frac{7 \cdot 3^n - 2n - 3}{4} \quad (n \ge 0)$$

## 常見錯誤

- **特解漏設常數項 $B$**：看到非齊次項為 $n$ 就只設 $a_n^{(p)} = An$，代入後會導致常數項出現 $-3A = 0$ 的矛盾；次數為 $d$ 的多項式非齊次項必須設完整 $d$ 次多項式 $An + B$。
- **過早代入初始條件決定 $c$**：在尚未加上特解 $a_n^{(p)}$ 前就用 $a_0 = 1$ 解出 $c = 1$，導致忘記扣除特解在 $n = 0$ 的常數項 $-\frac{3}{4}$。
- **代入 $a_{n-1}$ 時忘記替換 $n$ 為 $n - 1$**：誤將 $3a_{n-1}^{(p)}$ 寫成 $3(An + B)$ 而非 $3(A(n-1) + B)$，導致常數項 $B$ 算錯。
