---
id: co.datapath.pipeline-1
topic: co.datapath.pipeline
source: 中正大學 110 學年度 碩士班招生考試 計算機系統 第 8 題（8 分）
---

## 題目

考慮兩部採用相同指令集與標準五階管線（指令擷取（IF）、指令解碼（ID）、執行（EX）、記憶體存取（MEM）、暫存器寫回（WB））的處理器 $A$ 與 $B$：
- 處理器 $A$ 配備雙埠記憶體（dual-port memory），可在同一時脈週期同時進行指令擷取（IF）與資料存取（MEM），不會產生記憶體結構危障（structural hazard）。
- 處理器 $B$ 配備單埠記憶體（single-port memory），同一時脈週期僅能服務一次記憶體存取；因此每執行一筆會存取資料記憶體的載入（load）指令，皆會與後續指令的 IF 階段衝突並造成 $1$ 個時脈週期的結構危障停頓（stall）。
- 兩部機器的理想每指令週期數（ideal Cycles Per Instruction, ideal CPI）皆為 $1$，且處理器 $B$ 的時脈頻率為處理器 $A$ 的 $1.05$ 倍（假設無其他危障，且僅有佔總執行指令數 $40\%$ 的載入指令會存取資料記憶體）。

請問哪一部處理器執行效能較快？快了幾倍？請說明理由。

## 解答

```fig-pipe
title: 單埠記憶體被 load 佔住，**第 4 條只好晚一拍取指令**
caption: 單埠記憶體在第 4 拍只能服務一條指令，斜線那格就是停頓。這是處理器 B；處理器 A 是雙埠，第 4 條在第 4 拍就能開始。
terms: co/structural hazard, co/stall, co/IF, co/MEM, !單埠|single-port=記憶體同一拍只能服務一次存取；雙埠可以兩次
load | 1 | IF ID EX MEM WB
第 2 條 | 2 | IF ID EX MEM WB
第 3 條 | 3 | IF ID EX MEM WB
第 4 條 | 4 | - IF ID EX MEM WB
```

依據中央處理器效能公式：

$$\text{CPU Time} = \frac{\text{Instruction Count} \times \text{CPI}}{\text{Clock Rate}}$$

兩部處理器執行相同程式，故指令數 $\text{IC}$ 相同。設處理器 $A$ 的時脈頻率為 $f_A$，則處理器 $B$ 的時脈頻率為 $f_B = 1.05 f_A$。

1. **計算處理器 $A$ 的實際 CPI 與執行時間**：
   - 因雙埠記憶體無結構危障，故 $\text{CPI}_A = \text{CPI}_{\text{ideal}} = 1.0$。
   - 執行時間為：
     $$T_A = \frac{\text{IC} \times 1.0}{f_A} = \frac{\text{IC}}{f_A}$$

2. **計算處理器 $B$ 的實際 CPI 與執行時間**：
   - 佔比 $40\%$ 的載入指令每次造成 $1$ 個停頓週期，故平均每條指令的結構危障停頓週期為 $0.40 \times 1 = 0.4$：
     $$\text{CPI}_B = \text{CPI}_{\text{ideal}} + 0.40 \times 1 = 1 + 0.4 = 1.4$$
   - 執行時間為：
     $$T_B = \frac{\text{IC} \times 1.4}{1.05 f_A} = \frac{1.4}{1.05} \cdot \frac{\text{IC}}{f_A} = \frac{4}{3} \cdot T_A \approx 1.3333\, T_A$$

3. **比較效能（加速比）**：
   $$\frac{\text{Performance}_A}{\text{Performance}_B} = \frac{T_B}{T_A} = \frac{1.4}{1.05} = \frac{4}{3} \approx 1.3333$$

雖然處理器 $B$ 的時脈頻率快了 $5\%$，但單埠記憶體帶來的結構危障使其 CPI 大幅惡化了 $40\%$（由 $1.0$ 升至 $1.4$），頻率優勢遠不足以彌補停頓損失，因此**處理器 $A$ 較快**，速度為處理器 $B$ 的 $\frac{4}{3}$ 倍（約 $1.33$ 倍）。

## 答案

**處理器 $A$ 較快**，其效能為處理器 $B$ 的 $\dfrac{4}{3}$ 倍（約 $1.333$ 倍）。

## 常見錯誤

- **誤將時脈頻率 $1.05$ 乘在分子（把頻率當成週期時間）**：時脈頻率較高代表時脈週期較短（$t_B = t_A / 1.05$），因此在 $\text{CPU Time}$ 公式中頻率應放在分母；若錯放分子會得到 $1.4 \times 1.05 = 1.47$ 倍的錯誤比值。
- **只看時脈頻率高低就斷定處理器 $B$ 較快**：忽略結構危障對 CPI 的衝擊，未綜合比較 $\text{CPI} / \text{Clock Rate}$。
- **忘記加上理想 CPI 的基底 $1$**：若誤將 $\text{CPI}_B$ 算成 $0.4$ 而非 $1 + 0.4 = 1.4$，會得出違反常識的錯誤結果。
