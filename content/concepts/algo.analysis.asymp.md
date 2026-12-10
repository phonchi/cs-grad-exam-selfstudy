---
topic: algo.analysis.asymp
---

## 核心觀念

- $n$ 是輸入規模，例如陣列元素個數。若 $f(n)$ 表示步數、$g(n)$ 表示用來比較的成長函數，兩者要使用同一個 $n$。要判定最壞時間的緊界，須同時證明最壞時間的上界與下界。
- 漸近符號（asymptotic notation）用來刻畫非負函數 $f(n)$ 在輸入規模 $n \to \infty$ 時的成長率，忽略低階項與常數係數：$O$ 表示漸近上界（$\le$）、$\Omega$ 表示漸近下界（$\ge$）、$\Theta$ 表示漸近緊界（$=$）、$o$ 表示嚴格上界（$<$）、$\omega$ 表示嚴格下界（$>$）。
- 嚴謹形式定義（對正函數 $f(n), g(n)$）：$f(n) = O(g(n))$ 指存在正常數 $c > 0$ 與 $n_0 > 0$ 使所有 $n \ge n_0$ 皆滿足 $0 \le f(n) \le c g(n)$；$f(n) = \Theta(g(n))$ 等價於同時滿足 $f(n) = O(g(n))$ 與 $f(n) = \Omega(g(n))$，後者表示 $f(n)\ge cg(n)$ 對所有足夠大的 $n$ 成立。$f=o(g)$ 表示 $f(n)/g(n)\to0$，$f=\omega(g)$ 表示比值趨近 $+\infty$。
- 比較兩函數成長率時，常用極限判別法（搭配羅必達法則或取對數）觀察 $\lim_{n \to \infty} \frac{f(n)}{g(n)}$；但需注意極限不存在時（如振盪函數 $2 + \sin n$），仍可用定義判斷 $O, \Omega, \Theta$。
- 分析一般程式或巢狀迴圈時間複雜度時，須逐層列出控制變數的迭代範圍與遞增方式（線性遞增 $i \leftarrow i+1$、倍增 $i \leftarrow 2i$ 對應 $\log n$、從固定 $i\ge2$ 開始平方遞增 $i \leftarrow i^2$ 對應 $\log\log n$），再以求和公式收斂主導項。
- 漸近符號不具備任意函數複合的保序性：雖然 $f = O(g)$ 蘊含 $f + h = O(g + h)$（$h$ 最終非負） 與 $\log f = O(\log g)$（在 $g(n) \ge 2$ 且 $f(n) \ge 1$ 條件下），但**取指數不保證成立**（例如 $2n = O(n)$，然而 $2^{2n} = 4^n \neq O(2^n)$）。

## 必背公式與結論

- 下式中 $0<\varepsilon<1$、$k>1$、$q>2$、$c>1$ 皆為常數，$f\prec g$ 表示 $f=o(g)$。
  $$1 \prec \log\log n \prec \log n \prec (\log n)^k \prec n^\varepsilon \prec n \prec n \log n \prec n^2 \prec n^q \prec c^n \prec n! \prec n^n$$
- 必背核心數學近似與級數漸近界：
  - **史特林近似（Stirling's approximation）**：$n! = \Theta\left(\sqrt{n}\left(\frac{n}{e}\right)^n\right)$，取對數得 $\log(n!) = \Theta(n \log n)$。
  - **調和級數（Harmonic series）**：$H_n = \sum_{k=1}^{n} \frac{1}{k} = \ln n + O(1) = \Theta(\log n)$。
  - **等比級數**：對固定 $r > 0$，$\sum_{k=0}^{n} r^k$ 在 $r < 1$ 時為 $\Theta(1)$、$r = 1$ 時為 $\Theta(n)$、$r > 1$ 時為 $\Theta(r^n)$（取最大項）。
  - **冪次和**：$\sum_{k=1}^{n} k^d = \Theta(n^{d+1})$（$d > -1$）。
  - **對數換底與指數恆等式**：對任意常數 $a, b > 1$，$\log_a n = \Theta(\log_b n)$；且 $a^{\log_b n} = n^{\log_b a}$（例如 $2^{\log_2 n} = n$，$n^{\log_2 3}$ 為多項式，$2^{\sqrt{2\log_2 n}}$ 介於 $(\log n)^k$ 與 $n^\varepsilon$ 之間）。
  - **二項式係數**：固定 $k$ 時 $\binom{n}{k} = \Theta(n^k)$；中央二項式係數 $\binom{2n}{n} = \Theta\left(\frac{4^n}{\sqrt{n}}\right)$。
- 漸近符號基本性質：
  - $O, \Omega, \Theta$ 皆具遞移性（transitivity）與反身性（reflexivity）；$o, \omega$ 具遞移性但不具反身性。
  - 對稱性：$f = \Theta(g) \iff g = \Theta(f)$；轉置對稱性：$f = O(g) \iff g = \Omega(f)$，且 $f = o(g) \iff g = \omega(f)$。
  - 加法與乘法最大規則：$O(f) + O(g) = O(\max(f, g))$；若 $f_1 = O(g_1)$ 且 $f_2 = O(g_2)$，則 $f_1 f_2 = O(g_1 g_2)$。

## 易混淆

- 「$f(n) = O(g(n))$」和「$2^{f(n)} = O(2^{g(n)})$」的差別在：常數倍在線性尺度的 $O$ 中可吸收，但放到指數上就會變成次方（乘方倍）；取反例 $f(n) = 2n, g(n) = n$，顯然 $f = O(g)$，但 $2^{2n}/2^n = 2^n \to \infty$，故 $2^{f(n)} \neq O(2^{g(n)})$。
- 「$f(n) = O(f(n)^2)$」是否恆成立和輸入值範圍的差別在：若 $f(n)$ 為漸近有正下界（如演算法步數 $f(n) \ge 1$），則 $f(n) \le f(n)^2$ 成立；但對一般正實函數（例如 $f(n) = 1/n \to 0$），$f(n)^2 = 1/n^2$ 反而遠小於 $f(n)$，此時 $f(n) \neq O(f(n)^2)$。
- 「$f = O(h)$ 且 $g = O(h)$」和「$f = \Theta(g)$」的差別在：$O$ 只是上界而非等號；取 $f(n)=n^2$、$g(n)=n$、$h(n)=n^2$，兩者都屬於 $O(h)$，但 $f(n)/g(n)=n\to\infty$，所以無法推出 $f=O(g)$ 或 $f=\Theta(g)$。
- 「任意兩函數必可比較（三分律）」和實際漸近關係的差別在：實數具全序，但漸近符號不具三分律；例如 $f(n) = n$ 與 $g(n)$ 在偶數 $n$ 時取 $n^2$、奇數 $n$ 時取 $1$，既非 $f = O(g)$ 也非 $f = \Omega(g)$。

## 考前速查

- **比較多個複雜函數成長率（含對數、指數、階乘、二項式）**　第一步遇到階乘先用 Stirling 取對數（$\log(n!) = \Theta(n\log n)$），遇到 $a^{\log_b n}$ 立刻轉成 $n^{\log_b a}$；若仍看不出大小，對兩函數**同時取 $\log_2$** 比較指數層（兩者的對數同階仍不能斷定原函數同階。若兩個對數的差趨於正無窮，原函數的比值便趨於正無窮，例如 $\log(4^n) = 2n$ 雖與 $\log(2^n) = n$ 同階，但 $4^n = \omega(2^n)$）。
- **判斷漸近符號推論是非題**　針對每條敘述先嘗試代三組萬用反例測試——(1) 常數倍反例 $f=2n, g=n$（專殺取指數題）；(2) 衰減反例 $f=1/n$（專殺 $f=O(f^2)$ 與 $f+\text{const}$ 題）；(3) 振盪反例 $f(n)=n^{1+\sin n}$ 或 $2+\sin n$（專殺三分律與極限存在題）。
- **分析多層巢狀迴圈或改寫控制變數的虛擬碼**　從最內層往外寫出精確求和式 $\sum$；注意內層邊界是否相依於外層變數（例如 `for i=1..n` 內層 `for j=1..n` 步長 `j += i` 對應 $\sum_{i=1}^n \lceil n/i\rceil=\Theta(nH_n)=\Theta(n\log n)$）；若是規則固定邊界（如一維卷積四層迴圈），直接把四層各自精確次數相乘即得精確最壞時間。
- **反駁「所有合法演算法都滿足某上界」**　只需構造一個合法（對所有輸入必定終止且輸出正確）但故意浪費時間的反例演算法（例如在正常排序前先做 $n^3$ 次與輸出無關的操作），即可直接反駁。
