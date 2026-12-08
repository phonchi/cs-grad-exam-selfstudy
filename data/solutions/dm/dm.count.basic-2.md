---
id: dm.count.basic-2
topic: dm.count.basic
source: 國立臺灣大學 109 學年度 碩士班招生考試 數學 第 6 題（10 分）
---

## 題目

對任意整數 $n \ge 2$，證明下列中央二項係數（central binomial coefficient）的不等式：

$$\binom{n}{\lfloor n/2 \rfloor} \ge \frac{2^n}{n}$$

## 解答

### 步驟 1：證明 $\binom{n}{\lfloor n/2 \rfloor}$ 是所有 $\binom{n}{k}$（$0 \le k \le n$）中的最大值

對於 $0 \le k \le n - 1$，計算相鄰兩項二項係數的比值：
$$\frac{\binom{n}{k+1}}{\binom{n}{k}} = \frac{\frac{n!}{(k+1)!(n-k-1)!}}{\frac{n!}{k!(n-k)!}} = \frac{n - k}{k + 1}$$
比較分子與分母：
$$\frac{n - k}{k + 1} \ge 1 \iff n - k \ge k + 1 \iff k \le \frac{n - 1}{2}$$
由此可知序列 $\binom{n}{0}, \binom{n}{1}, \dots, \binom{n}{n}$ 在 $k = 0$ 至 $k = \lfloor n/2 \rfloor$ 之間單調遞增，在 $k = \lfloor n/2 \rfloor$ 至 $k = n$ 之間單調遞減。故對所有 $0 \le k \le n$ 皆有：
$$\binom{n}{k} \le \binom{n}{\lfloor n/2 \rfloor}$$

### 步驟 2：比較兩端項之和與中央二項係數

由於 $n \ge 2$，可得 $1 \le \lfloor n/2 \rfloor \le n - 1$，因此由步驟 1 之最大性：
$$\binom{n}{\lfloor n/2 \rfloor} \ge \binom{n}{1} = n \ge 2$$
另一方面，二項式展開的頭尾兩項之和為：
$$\binom{n}{0} + \binom{n}{n} = 1 + 1 = 2$$
合併兩式得：
$$\binom{n}{0} + \binom{n}{n} = 2 \le \binom{n}{\lfloor n/2 \rfloor}$$

### 步驟 3：由二項式定理分組放縮

由二項式定理（Binomial Theorem），將 $2^n = (1 + 1)^n = \sum_{k=0}^{n} \binom{n}{k}$ 中的 $n + 1$ 項改寫為頭尾合併的 $1$ 組加上中間 $n - 1$ 項（共 $n$ 組）：
$$\begin{aligned}
2^n &= \left(\binom{n}{0} + \binom{n}{n}\right) + \sum_{k=1}^{n-1} \binom{n}{k} \\
&\le \binom{n}{\lfloor n/2 \rfloor} + \sum_{k=1}^{n-1} \binom{n}{\lfloor n/2 \rfloor} \\
&= \binom{n}{\lfloor n/2 \rfloor} + (n - 1)\binom{n}{\lfloor n/2 \rfloor} \\
&= n \binom{n}{\lfloor n/2 \rfloor}
\end{aligned}$$
因為 $n \ge 2 > 0$，將不等式兩邊同除以 $n$，即得：
$$\binom{n}{\lfloor n/2 \rfloor} \ge \frac{2^n}{n}$$
證畢。

## 答案

利用 $\binom{n}{\lfloor n/2 \rfloor}$ 為所有 $\binom{n}{k}$ 的最大值，且對 $n \ge 2$ 有 $\binom{n}{0} + \binom{n}{n} = 2 \le \binom{n}{1} \le \binom{n}{\lfloor n/2 \rfloor}$，將 $2^n = \sum_{k=0}^{n}\binom{n}{k}$ 的頭尾兩項合併為一組與其餘 $n-1$ 項分別以 $\binom{n}{\lfloor n/2 \rfloor}$ 估上界，即可得 $2^n \le n \binom{n}{\lfloor n/2 \rfloor}$，進而證得 $\binom{n}{\lfloor n/2 \rfloor} \ge \dfrac{2^n}{n}$。

## 常見錯誤

- **直接對全部 $n+1$ 項取上界**：寫出 $2^n = \sum_{k=0}^{n}\binom{n}{k} \le (n+1)\binom{n}{\lfloor n/2 \rfloor}$，只能得到較弱的 $\dfrac{2^n}{n+1}$，無法證出 $\dfrac{2^n}{n}$；關鍵在於將 $\binom{n}{0}+\binom{n}{n}=2$ 合併成一組。
- **未驗證 $n \ge 2$ 的條件用途**：當 $n = 1$ 時 $\binom{1}{0} = 1 < \frac{2^1}{1} = 2$，不等式不成立；證明中必須明確使用 $n \ge 2$ 來保證 $2 \le \binom{n}{\lfloor n/2 \rfloor}$。
- **未說明中央二項係數為何最大**：直接宣稱 $\binom{n}{\lfloor n/2 \rfloor} \ge \binom{n}{k}$ 而缺乏單調性推導，容易被扣步驟分，應以相鄰比值 $\frac{n-k}{k+1}$ 簡潔論證。
