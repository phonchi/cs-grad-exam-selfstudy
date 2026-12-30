---
id: co.datapath.ilp-1
topic: co.datapath.ilp
source: 中興大學 115 學年度 碩士班招生考試 計算機組織與作業系統（甲組） 第四大題第 2 題（10 分）
---

## 題目

一部四發射超純量（4-issue superscalar）中央處理器執行一支包含 $300$ 條指令的程式。指令組成與對應的額外停頓（stall）週期如下（假設各類指令互斥，所有指令的理想發射吞吐率皆達滿寬度 $4$ 條／週期，即理想平均每指令週期數（Cycles Per Instruction, CPI）為 $0.25$，各類停頓週期直接累加，並忽略管線填滿與排空週期）：
- **(a)** $30\%$ 的指令與前序指令有資料相依性，每條造成 $1$ 個停頓週期；
- **(b)** $10\%$ 的指令為載入（load）指令，每條造成 $2$ 個記憶體停頓週期；
- **(c)** $20\%$ 的指令為分支（branch）指令，每條造成 $3$ 個懲罰週期；
- 其餘 $40\%$ 的指令彼此獨立，無額外停頓週期。

請計算此程式的平均每週期執行指令數（Instructions Per Cycle, IPC）。

## 解答

```fig-graph
title: 405 個週期裡，**330 個都在停頓**，真正在發射的只有 75
caption: 寬度照週期數畫。左邊綠框是發射，斜線和粗橘框都是停頓；四發射只會縮短綠框那一段。
terms: co/superscalar, co/stall, co/RAW=後面的指令要讀前面剛寫的值，也就是圖上的資料相依, co/branch, co/IPC
height: 88
n a | 8,24,60,38 | 發射 / 75 | shared
n b | 68,24,72,38 | 資料相依 / 90 | ready
n c | 140,24,48,38 | 載入 / 60 | ready
n d | 188,24,144,38 | 分支 / 180 | warn
t 8,15 | 300 條指令 | b start
t 200,80 | 停頓共 330 | red
```

**步驟一：計算理想執行週期數**

四發射超純量處理器在無任何停頓時每週期可執行 $4$ 條指令，因此 $300$ 條指令的理想執行週期數為：

$$\text{Ideal Cycles} = \frac{300}{4} = 75\text{ cycles}$$

**步驟二：計算各類指令產生的停頓週期數**

- **(a) 資料相依指令**：$300 \times 30\% = 90$ 條，每條停頓 $1$ 週期 $\implies 90 \times 1 = 90$ 週期。
- **(b) 載入指令**：$300 \times 10\% = 30$ 條，每條停頓 $2$ 週期 $\implies 30 \times 2 = 60$ 週期。
- **(c) 分支指令**：$300 \times 20\% = 60$ 條，每條懲罰 $3$ 週期 $\implies 60 \times 3 = 180$ 週期。
- **其餘獨立指令**：$300 \times 40\% = 120$ 條，額外停頓 $0$ 週期。

總停頓週期數為：

$$\text{Total Stall Cycles} = 90 + 60 + 180 = 330\text{ cycles}$$

**步驟三：計算總週期數與平均 IPC**

$$\text{Total Cycles} = \text{Ideal Cycles} + \text{Total Stall Cycles} = 75 + 330 = 405\text{ cycles}$$

$$\text{Average IPC} = \frac{\text{Total Instructions}}{\text{Total Cycles}} = \frac{300}{405} = \frac{20}{27} \approx 0.7407$$

**另解（由每指令週期數 CPI 直接推算）：**

$$\begin{aligned}
\text{CPI}_{\text{total}} &= \text{CPI}_{\text{ideal}} + \text{CPI}_{\text{stall}} \\
&= \frac{1}{4} + \bigl(0.30 \times 1 + 0.10 \times 2 + 0.20 \times 3\bigr) \\
&= 0.25 + (0.30 + 0.20 + 0.60) = 1.35
\end{aligned}$$

$$\text{IPC} = \frac{1}{\text{CPI}_{\text{total}}} = \frac{1}{1.35} = \frac{20}{27} \approx 0.7407$$

兩種方法結果完全一致。

## 答案

$$\text{Average IPC} = \frac{20}{27} \approx 0.741\quad\text{（精確值約 } 0.7407\text{）}$$

若改用較窄的發射模型，假設前三類各自只能單發射，只有獨立的 120 條指令可以四發射，則基礎週期數為 $180+120/4=210$，加上 330 個停頓週期，平均每週期執行 $300/540=5/9$ 條指令。

## 常見錯誤

- **將理想 CPI 誤當成 $1$ 而非 $0.25$**：單發射管線的理想 CPI 才是 $1$；四發射超純量處理器每週期最多可同時發射 $4$ 條指令，故理想 CPI 為 $\frac{1}{4} = 0.25$（$300$ 條指令僅需 $75$ 個理想週期而非 $300$ 週期）。
- **把 IPC 與 CPI 顛倒**：本題要求的是 **IPC（Instructions Per Cycle）** $= \frac{300}{405} \approx 0.741$，而不是 CPI $= \frac{405}{300} = 1.35$。
- **漏算其中一類指令的理想發射週期**：計算理想週期時必須包含全部 $300$ 條指令（$300 / 4 = 75$ 週期），不可只除以剩下的 $40\%$ 獨立指令（$120 / 4 = 30$ 週期）。
