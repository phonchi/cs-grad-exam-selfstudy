---
id: algo.analysis.recurrence-1
topic: algo.analysis.recurrence
source: 中正大學 110 學年度 碩士班招生考試 軟體設計 第 7 題（4 分）
---

## 題目

設 $T(n)$ 為輸入規模 $n$ 的非負成本。假設 $n$ 為正整數，兩個分數規模皆向下取整，且 $1\le n<5$ 時為常數成本。對 $n\ge 5$，考慮下列遞迴式。

$$T(n) = T\!\left(\frac{n}{4}\right) + T\!\left(\frac{n}{5}\right) + 6n$$

請使用代換法（substitution method）推導並證明此遞迴式的緊漸近上界（tight asymptotic upper bound）。

## 解答

**步驟一：猜測漸近上界**

觀察遞迴樹（recursion tree）每一層的總工作量：
- 第 $0$ 層：$6n$
- 第 $1$ 層：$6\left(\frac{n}{4}\right) + 6\left(\frac{n}{5}\right) = \frac{9}{20} \cdot 6n$
- 第 $k$ 層至多為：$\left(\frac{9}{20}\right)^k \cdot 6n$

因公比 $\frac{9}{20} < 1$，等比級數收斂至 $\frac{6n}{1 - 9/20} = \frac{120}{11}n$，由此猜測緊上界為 $T(n) = O(n)$。

**步驟二：以代換法（數學歸納法）證明 $T(n) = O(n)$**

欲證存在正常數 $c$，使得對所有 $n \ge 1$ 皆滿足：

$$T(n) \le c n$$

1. **歸納假設**：假設對所有滿足 $1 \le m < n$ 的整數 $m$，皆有 $T(m) \le c m$ 成立。
2. **歸納步驟**：將歸納假設代入原遞迴式（子問題的整數規模至多為 $n/4$、$n/5$）：
   $$\begin{aligned}
   T(n) &= T\!\left(\left\lfloor\frac{n}{4}\right\rfloor\right) + T\!\left(\left\lfloor\frac{n}{5}\right\rfloor\right) + 6n \\
        &\le c\cdot\frac{n}{4} + c\cdot\frac{n}{5} + 6n \\
        &= \left(\frac{9}{20}c + 6\right)n
   \end{aligned}$$
   欲使上式不超過 $c n$，需滿足：
   $$\frac{9}{20}c + 6 \le c \iff 6 \le \frac{11}{20}c \iff c \ge \frac{120}{11}$$
3. **基底條件（Base Case）**：依題設，基底範圍為 $1\le n<5$。選取：
   $$c = \max\!\left\{\frac{120}{11},\; \max_{1 \le m < 5} \frac{T(m)}{m}\right\}$$
   則對所有 $1 \le m < 5$ 皆滿足 $T(m) \le c m$，且對所有 $n \ge 5$，子問題規模 $n/4$ 與 $n/5$ 皆至少為 $1$ 並嚴格小於 $n$，歸納步驟成立，從而 $T(n) \le c n$ 對所有 $n \ge 1$ 皆成立。

**步驟三：確認上界為「緊（tight）」上界**

由原遞迴式直接可得 $T(n) \ge 6n = \Omega(n)$（假設 $T \ge 0$）。結合已證明的 $T(n) = O(n)$，知 $T(n) = \Theta(n)$，故 $O(n)$ 確為此遞迴式的緊漸近上界。

## 答案

緊漸近上界為 $O(n)$（在代換法中取常數 $c \ge \frac{120}{11}$ 並覆蓋基底條件，即可由數學歸納法證得 $T(n) \le cn$）。

## 常見錯誤

- **誤套標準主定理（Master Theorem）**：標準主定理僅適用於所有子問題規模相同（形如 $aT(n/b) + f(n)$）的遞迴式；本題子問題規模分別為 $n/4$ 與 $n/5$，不可直接套用標準主定理。
- **在歸納步驟中用 $O(\cdot)$ 符號取代具體常數 $c$**：若直接寫「$T(n) = O(n/4) + O(n/5) + 6n = O(n)$」屬於無效證明，代換法必須引入明確的常數 $c$ 並驗證歸納假設中的常數與結論中的常數完全相同（即證出 $\frac{9}{20}c + 6 \le c$）。
- **忘記處理基底條件**：除了求出 $c \ge \frac{120}{11}$ 之外，仍須說明常數 $c$ 可取足夠大以同時滿足所有小規模基底條件，歸納證明才完整。
