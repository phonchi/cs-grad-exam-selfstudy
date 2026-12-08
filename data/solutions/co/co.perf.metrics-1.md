---
id: co.perf.metrics-1
topic: co.perf.metrics
source: 中興大學 106 學年度 碩士班招生考試 資訊概論 Part 3 第 3 題（5 分）
---

## 題目

某處理器在沒有記憶體停頓（memory stall）時的基礎每指令週期數（base Cycles Per Instruction, base CPI）為 $3$，而每次快取未命中造成的記憶體停頓懲罰（memory stall penalty）為 $150$ 個時脈週期。若某程式中有 $8\%$ 的指令需要存取記憶體（假設每條此類指令存取一次記憶體，且僅此類記憶體存取會造成快取未命中），且快取未命中率（miss rate）為 $0.5$，請問計入記憶體停頓後的實際 CPI 為何？

## 解答

計入記憶體停頓後的實際 CPI 公式為：

$$\text{CPI}_{\text{actual}} = \text{CPI}_{\text{base}} + \text{Memory Stall Cycles per Instruction}$$

其中每條指令平均分攤的記憶體停頓週期為：

$$\begin{aligned}
\text{Memory Stall Cycles per Instruction}
&= (\text{每條指令的記憶體存取次數}) \times (\text{快取未命中率}) \times (\text{未命中懲罰}) \\
&= 0.08 \times 0.5 \times 150 \\
&= 0.04 \times 150 \\
&= 6\text{ cycles}
\end{aligned}$$

將基礎 CPI 與記憶體停頓週期相加：

$$\text{CPI}_{\text{actual}} = 3 + 6 = 9$$

## 答案

$$\text{實際 CPI} = 9$$

## 常見錯誤

- **誤把未命中率 $0.5$ 當成 $0.5\%$（$0.005$）**：題目給定未命中率為數值 $0.5$（即 $50\%$），不帶百分號；若誤當成 $0.5\%$ 會算成 $3 + 0.06 = 3.06$。
- **忘記加上基礎 CPI**：只算出每指令停頓週期 $6$ 就當成答案，遺漏原本的基礎 CPI $= 3$。
- **漏乘記憶體存取指令比例 $8\%$**：若忽略僅有 $8\%$ 指令存取記憶體，會誤算停頓週期為 $0.5 \times 150 = 75$，得到嚴重偏大的 CPI $= 78$。
