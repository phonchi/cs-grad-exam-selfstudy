---
topic: algo.analysis.recurrence
---

## 核心觀念

- $T(n)$ 記規模為 $n$ 的一次呼叫所需的總成本。若每次分成 $a$ 個規模縮為原來 $1/b$ 的子問題，且 $f$ 表示該次呼叫的非遞迴成本，則展開遞迴樹時，根為第 $0$ 層，第 $i$ 層有 $a^i$ 個規模 $n/b^i$ 的子問題；整層的非遞迴成本為 $a^i f(n/b^i)$。
- 分治演算法的執行時間通常表為遞迴式 $T(n) = a T(n/b) + f(n)$（$a \ge 1, b > 1$），代表將規模 $n$ 的問題切分為 $a$ 個規模 $n/b$ 的子問題，並花費 $f(n)$ 時間進行分割與合併；求解遞迴式常見四大方法為主定理（Master Theorem）、遞迴樹法（recursion tree）、代換法（substitution method）與 Akra-Bazzi 定理。
- 主定理的核心直覺是比較「葉節點總數造成的成本 $n^{\log_b a}$」與「根節點合併成本 $f(n)$」誰呈**多項式等級**主導：葉節點主導時由葉層決定，兩者同階（或相差對數次方）時各層貢獻累積乘上 $\log n$，根節點主導（且滿足規律性條件）時由根層決定。
- 當遞迴式不符主定理格式（例如不等分子問題 $T(n) = T(n/3) + T(2n/3) + n$、根號縮減 $T(n) = 2T(\sqrt{n}) + \log n$、減法遞迴 $T(n) = T(n-1) + T(n-2) + c$，或落入主定理的空隙），應改用遞迴樹猜測漸近界、變數代換轉化，或在符合假設的不等分遞迴式中套用 Akra–Bazzi 定理。
- 使用代換法做歸納證明時，歸納假設必須嚴格維持相同的常數 $c$，不可在展開後留下未消去的低階正項（如證明 $T(n) \le cn$ 卻推得 $T(n) \le cn + 1$）；常見修正技巧是從猜測上界**減去一個低階項**（例如改證 $T(n) \le cn - d$）。

## 必背公式與結論

- 主定理（Master Theorem，含對數延伸版）：針對 $T(n) = aT(n/b) + f(n)$（$a\ge1,b>1$ 為常數，$f(n)\ge0$，基底成本為 $\Theta(1)$，臨界指數為 $\log_b a$）：
  1. **Case 1（葉層主導）**：若存在常數 $\varepsilon > 0$ 使 $f(n) = O(n^{\log_b a - \varepsilon})$，則
     $$T(n) = \Theta(n^{\log_b a})$$
  2. **Case 2（各層平衡，延伸版）**：若存在常數 $k > -1$ 使 $f(n) = \Theta(n^{\log_b a} \log^k n)$，則
     $$T(n) = \Theta(n^{\log_b a} \log^{k+1} n)$$
     （若 $k = -1$ 即 $f(n) = \Theta(n^{\log_b a} / \log n)$，以遞迴樹求和可得 $\Theta(n^{\log_b a} \log\log n)$；若 $k < -1$ 則收斂為 $\Theta(n^{\log_b a})$。）
  3. **Case 3（根層主導）**：若存在常數 $\varepsilon > 0$ 使 $f(n) = \Omega(n^{\log_b a + \varepsilon})$，且滿足**規律性條件（regularity condition）**——存在常數 $0<c<1$，對所有足夠大的 $n$ 皆有 $a f(n/b) \le c f(n)$，則
     $$T(n) = \Theta(f(n))$$
- Akra-Bazzi 定理（處理不等分遞迴式）：針對 $T(x) = g(x) + \sum_{i=1}^{k} a_i T(b_i x + h_i(x))$（其中 $a_i > 0$，$0 < b_i < 1$，$|h_i(x)| = O(x / \log^2 x)$，且基底成本為正有界，$g$ 非負、可微且導數成長至多為多項式），先找出唯一實數 $p$ 滿足 $\sum_{i=1}^{k} a_i b_i^p = 1$，則：
  $$T(x) = \Theta\left(x^p \left(1 + \int_1^x \frac{g(u)}{u^{p+1}}\,du\right)\right)$$
- 常見經典遞迴式速查表：

| 遞迴式 | 緊漸近解 | 求解技巧 |
| :--- | :--- | :--- |
| $T(n) = 2T(n/2) + \Theta(n)$ | $\Theta(n \log n)$ | 主定理 Case 2（$k=0$） |
| $T(n) = 2T(n/2) + \Theta(n \log n)$ | $\Theta(n \log^2 n)$ | 主定理 Case 2（$k=1$） |
| $T(n) = 2T(n/2) + \Theta(n / \log n)$ | $\Theta(n \log\log n)$ | 遞迴樹求和（調和級數） |
| $T(n) = T(n/3) + T(2n/3) + \Theta(n)$ | $\Theta(n \log n)$ | 遞迴樹（每層和 $n$）或 Akra-Bazzi（$p=1$） |
| $T(n) = 2T(\sqrt{n}) + \Theta(\log n)$ | $\Theta(\log n \log\log n)$ | 令 $m = \log_2 n$，化為 $S(m) = 2S(m/2) + \Theta(m)$ |
| $T(n) = T(n-1) + T(n-2) + \Theta(1)$ | $\Theta(\phi^n)$，$\phi=\frac{1+\sqrt{5}}{2}$ | 費氏特徵方程式 |

### 完整例題

1. **辨認題型**　設 $n=2^m$，$m$ 為非負整數，$T(1)=1$。求 $T(n)=2T(n/2)+n/\sqrt{\log_2 n}$（$n\ge2$）的緊界。根成本比 $n$ 少一個對數因子，可直接展開遞迴樹。
2. **列式與推導**　規模為 $2^j$ 的一層有 $n/2^j$ 個節點（$1\le j\le m$），每個節點花 $2^j/\sqrt{j}$，整層合計 $n/\sqrt j$。另加 $n$ 個葉節點，得 $T(n)=n+n\sum_{j=1}^m j^{-1/2}$。
3. **答案檢查**　和式至少為 $m/\sqrt m$，至多為 $1+\int_1^m x^{-1/2}dx=2\sqrt m-1$。代回 $m=\log_2 n$ 得 $\Theta(n\sqrt{\log_2 n})$。

## 易混淆

- 主定理「多項式倍差距」和「對數倍差距」的差別在：Case 1 與 Case 3 要求 $f(n)$ 與 $n^{\log_b a}$ 之間必須差一個**多項式因子** $n^\varepsilon$（$\varepsilon > 0$）；例如 $T(n) = 2T(n/2) + n/\log n$ 雖滿足 $n/\log n = o(n)$，但兩者只差 $\log n$ 而非 $n^\varepsilon$，因此**不能**套用 Case 1，其解為 $\Theta(n \log\log n)$ 而非 $\Theta(n)$。
- 主定理 Case 3 的「漸近比較」和「規律性條件」的差別在：僅滿足 $f(n) = \Omega(n^{\log_b a + \varepsilon})$ 不足以套用 Case 3，還必須檢查 $a f(n/b) \le c f(n)$（$c < 1$）；例如 $f(n)$ 若含振盪項或特殊構造可能違反規律性條件而無法套用標準主定理。
- 減法型遞迴和除法型遞迴的差別在：$T(n) = 2T(n-1) + c$ 每次規模只減 $1$，遞迴樹高為 $n$，解為指數級 $\Theta(2^n)$；$T(n) = 2T(n/2) + c$ 每次規模減半，樹高為 $\log_2 n$，解為線性 $\Theta(n)$，兩者切勿混淆。
- 遞迴樹「每層總和」和「葉層截斷」的差別在：不等分遞迴（如 $T(n/3) + T(2n/3) + n$）的遞迴樹左右深度不同，最淺葉深度約 $\log_3 n$，最深葉深度約 $\log_{3/2} n$；前 $\Theta(\log n)$ 層尚未抵達任何葉子，每層總成本為 $\Theta(n)$ 給出下界 $\Omega(n \log n)$，每層和不超過 $n$ 且最多 $\log_{3/2} n$ 層給出上界 $O(n \log n)$，合起來即得 $\Theta(n \log n)$。

## 考前速查

- **判斷可否套用主定理並求解**　先讀出 $a, b, f(n)$ 並計算 $n^{\log_b a}$；將 $f(n)$ 與 $n^{\log_b a}$ 相除看比值——若比值為 $O(n^{-\varepsilon})$ 用 Case 1；若比值為 $\Theta(\log^k n)$（$k>-1$，負次方可用遞迴樹驗算）用延伸 Case 2 得 $\Theta(n^{\log_b a}\log^{k+1} n)$；若比值為 $\Omega(n^{\varepsilon})$ 則驗證 $af(n/b)\le cf(n)$ 後用第三種情況。其餘情形可改用遞迴樹逐層求和。
- **處理含 $\sqrt{n}$ 或 $\log n$ 的遞迴式（變數代換法）**　看到 $T(\sqrt{n})$ 立刻令 $n = 2^m$（即 $m = \log_2 n$）並定義 $S(m) = T(2^m)$，此時 $T(\sqrt{n}) = T(2^{m/2}) = S(m/2)$，將原式轉為標準分治遞迴後解出 $S(m)$，最後再把 $m = \log_2 n$ 代回。
- **以代換法證明緊漸近上界（如不等分遞迴）**　先以遞迴樹或 Akra-Bazzi 估出正確界線（例如 $T(n) \le c n \log n$ 或 $T(n) \le c n$）；假設對所有小於 $n$ 的輸入成立並代入遞迴式，合併同類項並檢查餘項是否 $\le 0$；若出現 $+d$ 無法消去，改設 $T(n) \le c n - b$ 重新歸納並補上基底條件。
- **反推子程序複雜度使總體達指定上界（如線性 $O(n)$）**　寫出整體遞迴式 $T(n) = aT(n/b) + g(n)$，利用主定理要求 $n^{\log_b a}$ 與 $g(n)$ 皆不可超過目標階數（例如欲使 $T(n)=O(n)$，若 $a<b$，則 $g(n)=O(n)$ 已足夠，因為各層成本的線性上界形成遞減等比級數。若 $a=b$ 且 $g(n)=\Theta(n)$，總時間是 $\Theta(n\log n)$）。
