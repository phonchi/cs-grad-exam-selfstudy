---
id: co.datapath.single-2
topic: co.datapath.single
source: 中山大學 106 學年度 碩士班招生考試 計算機結構 第 3.1 題（10 分）
---

## 題目

考慮一部多週期（multicycle）中央處理器的兩種實作版本：
- **五週期設計（5-cycle design）**：包含 指令擷取（IF）、指令解碼（ID）、執行（EX）、記憶體存取（MEM）、暫存器寫回（WB） 五個階段，時脈頻率為 $4.8\text{ GHz}$。各類指令所需週期數為：載入（load）$5$ 週期、儲存（store）$4$ 週期、暫存器格式（R-type）指令 $4$ 週期、分支／跳躍（branch/jump）$3$ 週期。
- **六週期設計（6-cycle design）**：將 MEM 階段拆分為 MEM1 與 MEM2 兩階段以縮短關鍵路徑，使時脈頻率提升至 $5.6\text{ GHz}$；因此所有會經過 MEM 階段的指令（load 與 store）各增加 $1$ 個週期，其餘指令週期數不變。

令 CPI 表示平均每指令週期數（Cycles Per Instruction），IC 表示指令數（Instruction Count）。假設目標程式的指令組成比例為：load 佔 $26\%$、store 佔 $10\%$、R-type 佔 $49\%$、branch/jump 佔 $15\%$（指令總數相同）。請透過計算比較兩種設計的執行時間與加速比，評估改採六週期設計是否值得。

## 解答

```fig-pipe
title: MEM 拆成兩段，**只有 load 和 store 多一拍**
caption: M1、M2 是拆開的兩段。每一拍變短了，但要看這兩類指令多出來的拍數會不會吃掉好處。
terms: co/pipeline stage=一道指令拆成的步驟，每一拍做一段, co/MEM, co/WB, co/LW=load：從記憶體讀一個字組到暫存器, co/SW=store：把暫存器的字組寫進記憶體, co/clock cycle
load 舊 | 1 | IF ID EX MEM WB
load 新 | 1 | IF ID EX M1 M2 WB
store 舊 | 1 | IF ID EX MEM
store 新 | 1 | IF ID EX M1 M2
R 型 | 1 | IF ID EX WB
分支 | 1 | IF ID EX
```

依據效能公式，執行相同指令數 $\text{IC}$ 的程式時，中央處理器執行時間為：

$$\text{CPU Time} = \frac{\text{IC} \times \text{CPI}}{\text{Clock Rate}}$$

**步驟一：計算五週期設計的平均 CPI**

$$\begin{aligned}
\text{CPI}_5 &= 0.26 \times 5 + 0.10 \times 4 + 0.49 \times 4 + 0.15 \times 3 \\
             &= 1.30 + 0.40 + 1.96 + 0.45 \\
             &= 4.11
\end{aligned}$$

**步驟二：計算六週期設計的平均 CPI**

將 MEM 拆分為 MEM1 與 MEM2 後，僅經過 MEM 階段的 load（$5 \to 6$ 週期）與 store（$4 \to 5$ 週期）各增 $1$ 週期；R-type（$4$ 週期）與 branch/jump（$3$ 週期）皆不使用 MEM 階段，週期數不變：

$$\begin{aligned}
\text{CPI}_6 &= 0.26 \times 6 + 0.10 \times 5 + 0.49 \times 4 + 0.15 \times 3 \\
             &= 1.56 + 0.50 + 1.96 + 0.45 \\
             &= 4.47
\end{aligned}$$

（驗算：$\text{CPI}_6 = \text{CPI}_5 + (0.26 + 0.10) \times 1 = 4.11 + 0.36 = 4.47$。）

**步驟三：比較每指令平均執行時間與加速比**

- 五週期設計每指令平均執行時間：
  $$\frac{T_5}{\text{IC}} = \frac{4.11}{4.8\text{ GHz}} = 0.85625\text{ ns}$$
- 六週期設計每指令平均執行時間：
  $$\frac{T_6}{\text{IC}} = \frac{4.47}{5.6\text{ GHz}} \approx 0.79821\text{ ns}$$
- 六週期設計相對於五週期設計的加速比（Speedup）：
  $$\text{Speedup} = \frac{T_5}{T_6} = \frac{4.11 / 4.8}{4.47 / 5.6} = \frac{4.11 \times 5.6}{4.47 \times 4.8} = \frac{4.11 \times 7}{4.47 \times 6} = \frac{959}{894} \approx 1.0727$$

**結論評估：**

時脈頻率提升了 $\frac{5.6 - 4.8}{4.8} = \frac{1}{6} \approx 16.67\%$，而平均 CPI 僅增加 $\frac{4.47 - 4.11}{4.11} \approx 8.76\%$，使整體執行效能提升約 **$7.27\%$**（加速比約 $1.073$ 倍）。因此就執行效能而言，**改採六週期設計是值得的**。

## 答案

**值得**。五週期設計的 $\text{CPI}_5 = 4.11$（$T_5/\text{IC} = 0.85625\text{ ns}$），六週期設計的 $\text{CPI}_6 = 4.47$（$T_6/\text{IC} \approx 0.79821\text{ ns}$），六週期設計的整體加速比為 $\dfrac{959}{894} \approx 1.073$ 倍（效能提升約 $7.27\%$）。

## 常見錯誤

- **誤把所有指令（含 R-type 與 branch/jump）都加 $1$ 個週期**：在多週期處理器中，只有需要存取資料記憶體的 `load` 與 `store` 會經過 MEM 階段；R-type 指令是 `IF -> ID -> EX -> WB`（$4$ 週期），branch/jump 是 `IF -> ID -> EX`（$3$ 週期），拆開 MEM 不影響它們的週期數。若誤把全部指令都加 $1$，會錯算 $\text{CPI}_6 = 5.11$ 而得出「不值得」的反結論。
- **漏掉 `store` 指令也會經過 MEM 階段**：若只把 `load` 從 $5$ 改為 $6$ 而忘記把 `store` 從 $4$ 改為 $5$，會錯算 $\text{CPI}_6 = 4.37$。
- **把時脈頻率當成週期時間乘在 CPI 上**：頻率越高代表單一週期越短，計算執行時間應除以頻率（$\text{CPI} / f$），不可相乘。
