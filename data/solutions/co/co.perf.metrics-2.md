---
id: co.perf.metrics-2
topic: co.perf.metrics
source: 中山大學 115 學年度 碩士班招生考試 計算機結構 第 Q2.2 題（10 分）
---

## 題目

一名處理器架構師對浮點運算單元（floating-point unit, FPU）進行效能改良，使浮點指令的執行速度提升為原來的 $5$ 倍。已知在改良前，浮點指令的執行時間佔整個程式總執行時間的 $30\%$，其餘部分的執行時間維持不變。請利用效能基本定律計算整個程式所能達到的最大整體加速比（overall speedup）。

## 解答

```fig-graph
title: 浮點快 5 倍，整體只從 100 縮到 76，因為**其他 70 沒變**
caption: 寬度照執行時間畫。左邊 70 一點都沒變，所以就算浮點變成 0，也還剩 70。
terms: co/Amdahl's law, co/speedup, co/floating point=帶小數的數；這題只加快它的運算, co/execution time
height: 144
t 8,16 | 改良前 | b start
n a | 8,24,189,38 | 其他 / 70 | soft
n b | 197,24,81,38 | 浮點 / 30 | warn
t 286,48 | 共 100 | b start
t 8,88 | 改良後 | b start
n c | 8,96,189,38 | 其他 / 70 | soft
n d | 197,96,16,38 | 6 | shared
t 221,120 | 共 76 | green start
```

依據**阿姆達爾定律（Amdahl's Law）**，若程式中佔原總執行時間比例為 $f$ 的部分獲得 $S_{\text{part}}$ 倍的加速，其餘 $(1 - f)$ 部分未加速，則改良後的總執行時間相對於原總執行時間的比例為：

$$\frac{T_{\text{new}}}{T_{\text{old}}} = (1 - f) + \frac{f}{S_{\text{part}}}$$

因此整體加速比為：

$$\text{Speedup}_{\text{overall}} = \frac{T_{\text{old}}}{T_{\text{new}}} = \frac{1}{(1 - f) + \dfrac{f}{S_{\text{part}}}}$$

將題目數據 $f = 0.30$ 與 $S_{\text{part}} = 5$ 代入：

$$\begin{aligned}
\text{Speedup}_{\text{overall}} &= \frac{1}{(1 - 0.30) + \dfrac{0.30}{5}} \\
&= \frac{1}{0.70 + 0.06} \\
&= \frac{1}{0.76} = \frac{25}{19} \approx 1.3158
\end{aligned}$$

（註：即使將浮點單元加速到無窮快 $S_{\text{part}} \to \infty$，整體加速比上限亦受限於未改良的 $70\%$ 部分，最多僅能達 $\frac{1}{0.70} \approx 1.4286$ 倍。）

## 答案

$$\frac{25}{19} \approx 1.316\text{ 倍（精確值約 } 1.3158\text{）}$$

## 常見錯誤

- **誤將改良比例與未改良比例對調**：若把公式錯寫成 $\frac{1}{0.30 + 0.70/5} = \frac{1}{0.44} \approx 2.27$，等同誤以為 $70\%$ 獲得加速；必須確認分子為 $1$、加速因子 $5$ 除在受影響的 $30\%$ 上。
- **直接取加權平均作為加速比**：誤算 $0.70 \times 1 + 0.30 \times 5 = 2.2$；加速比是**執行時間**的倒數比（調和平均關係），不能直接對加速倍率做算術加權平均。
- **把「快 $5$ 倍（five times faster）」誤解成「減少 $5\%$」或「增為 $6$ 倍」**：在計算機結構標準題型中，“run five times faster” 表示局部加速比 $S_{\text{part}} = 5$（時間變為原本的 $\frac{1}{5}$）。
