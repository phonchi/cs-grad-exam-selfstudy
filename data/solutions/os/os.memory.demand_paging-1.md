---
id: os.memory.demand_paging-1
topic: os.memory.demand_paging
source: 國立政治大學 107 學年度 碩士班招生考試 作業系統 第 6(3) 題（5 分）
---

## 題目

某電腦系統的虛擬記憶體採用需求分頁（demand paging）機制。已知在未發生分頁錯誤（page fault）的情況下，系統的有效記憶體存取時間（memory access time）假設為 $100\text{ ns}$。當發生分頁錯誤時，從觸發缺頁到完成該次存取的總時間假設為 $15\text{ ms}$。若分頁錯誤率（page-fault rate）為 $0.0000004$，請問在需求分頁機制下的有效存取時間（Effective Access Time，EAT）為多少奈秒？

## 解答

1. **統一時間單位（轉換為奈秒 $\text{ns}$）**：
   - 未發生分頁錯誤之記憶體存取時間：$t_{\text{mem}} = 100\text{ ns}$
   - 分頁錯誤服務時間：$t_{\text{pf}} = 15\text{ ms} = 15 \times 10^6\text{ ns}$
   - 分頁錯誤率：$p = 0.0000004 = 4 \times 10^{-7}$

2. **代入需求分頁有效存取時間公式**：
   $$\text{EAT} = (1 - p) \times t_{\text{mem}} + p \times t_{\text{pf}}$$
   代入數值計算：
   $$\begin{aligned}
   \text{EAT} &= (1 - 4 \times 10^{-7}) \times 100 + (4 \times 10^{-7}) \times (15 \times 10^6) \\
   &= (100 - 0.00004) + 6 \\
   &= 105.99996\text{ ns} \approx 106\text{ ns}
   \end{aligned}$$

## 答案

$105.99996\text{ ns}$（約 $106\text{ ns}$）。

若 $15\text{ ms}$ 定義為額外服務時間，還要加上重新執行存取的 $100\text{ ns}$，此時期望值為 $106\text{ ns}$。

## 常見錯誤

- **毫秒與奈秒換算錯誤**：誤把 $1\text{ ms}$ 當成 $10^3\text{ ns}$ 或 $10^9\text{ ns}$；正確關係為 $1\text{ ms} = 10^{-3}\text{ s}$、$1\text{ ns} = 10^{-9}\text{ s}$，故 $1\text{ ms} = 10^6\text{ ns}$。
- **漏乘 $(1 - p)$ 項**：直接寫成 $t_{\text{mem}} + p \cdot t_{\text{pf}} = 106\text{ ns}$；雖然本題因 $p$ 極小而近似相等，但在精確計算題中仍須保留 $(1 - p)$ 係數。
- **小數位數錯位**：將 $0.0000004$ 誤讀成 $4 \times 10^{-6}$ 或 $4 \times 10^{-8}$，建議先轉為科學記號 $4 \times 10^{-7}$ 再與 $15 \times 10^6$ 相乘。
