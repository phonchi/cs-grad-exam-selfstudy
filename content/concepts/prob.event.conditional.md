---
topic: prob.event.conditional
---

## 核心觀念

- 讀 $P(A\mid B)$ 時，先看豎線右側：$B$ 是已知發生的事件；左側的 $A$ 是在這個條件下要計算機率的事件。$A^c$ 表示「$A$ 沒有發生」。
- **條件機率（Conditional Probability）**：設 $A, B$ 為樣本空間 $\Omega$ 中的兩事件且 $P(B) > 0$，在已知事件 $B$ 發生的條件下，事件 $A$ 發生的機率定義為將樣本空間縮減至 $B$ 後 $A \cap B$ 所佔的比例：
  $$P(A \mid B) = \frac{P(A \cap B)}{P(B)}$$
- **乘法公式（Multiplication Rule）與鏈鎖法則（Chain Rule）**：由條件機率定義移項立得 $P(A \cap B) = P(A \mid B)P(B) = P(B \mid A)P(A)$，此等式直接連結「正向條件機率 $P(A \mid B)$」與「反向條件機率 $P(B \mid A)$」。雙向等式要求 $P(A),P(B)>0$。對多個事件，若各條件事件的機率皆為正，可推廣為 $P(A_1 \cap A_2 \cap \dots \cap A_n) = P(A_1)P(A_2 \mid A_1) \cdots P(A_n \mid A_1 \cap \dots \cap A_{n-1})$。
- **全機率公式（Law of Total Probability）**：若事件 $B_1, B_2, \dots, B_k$ 構成樣本空間 $\Omega$ 的一組**分割（partition）**——亦即兩兩互斥（$B_i \cap B_j = \varnothing,\ i \ne j$）、聯集涵蓋全空間（$\bigcup_{i=1}^k B_i = \Omega$）且 $P(B_i) > 0$——則任意事件 $A$ 的機率可按各原因加權展開。
- **貝氏定理（Bayes' Theorem）**：結合先驗機率（prior probability，$P(B_i)$）與觀察到證據 $A$ 的似然度（likelihood，$P(A \mid B_i)$），在觀察到 $A$ 後計算事件 $B_j$ 的**後驗機率（posterior probability，$P(B_j \mid A)$）**。在醫學篩檢、垃圾郵件過濾（單純貝氏分類器）與多箱抽球問題中為核心工具。
- **互斥事件（Mutually Exclusive）的條件機率**：若 $A$ 與 $B$ 互斥（$A \cap B = \varnothing$）且 $P(B) > 0$，則 $P(A \cap B) = 0$，故 $P(A \mid B) = 0$（已知 $B$ 發生後，$A$ 絕不可能同時發生）。

## 必背公式與結論

- **基本條件機率與雙事件貝氏反推公式**（$P(A) > 0,\ P(B) > 0$）：
  $$P(B \mid A) = \frac{P(A \cap B)}{P(A)} = \frac{P(A \mid B) P(B)}{P(A)}$$
- **全機率公式（Law of Total Probability）**（$\{B_1, \dots, B_k\}$ 為 $\Omega$ 之分割）：
  $$P(A) = \sum_{i=1}^{k} P(A \cap B_i) = \sum_{i=1}^{k} P(A \mid B_i) P(B_i)$$
- **一般貝氏定理（Bayes' Theorem）**（各 $P(B_i)>0$ 且 $P(A)>0$）：
  $$P(B_j \mid A) = \frac{P(A \mid B_j) P(B_j)}{\sum_{i=1}^{k} P(A \mid B_i) P(B_i)}$$
- **二元分類／醫學檢驗貝氏特例**（設患病事件 $I$、未患病 $I^c$、檢驗陽性 $T$，各條件事件的機率須為正）：
  - 真陽性率（敏感度 Sensitivity）：$P(T \mid I)$；偽陽性率（False Positive Rate）：$P(T \mid I^c)$。
  - 陽性者**確實患病**機率：$P(I \mid T) = \dfrac{P(T \mid I)P(I)}{P(T \mid I)P(I) + P(T \mid I^c)P(I^c)}$。
  - 陽性者**實際未患病**機率：$P(I^c \mid T) = 1 - P(I \mid T) = \dfrac{P(T \mid I^c)P(I^c)}{P(T \mid I)P(I) + P(T \mid I^c)P(I^c)}$。
- **條件機率下的補事件性質**：在固定條件 $B$ 下，條件機率仍滿足機率公理，故 $P(A^c \mid B) = 1 - P(A \mid B)$（但注意 $P(A \mid B^c)$ 與 $1 - P(A \mid B)$ 一般**不相等**！）。

### 完整例題

1. **辨認題型**　設 $A$ 表某類產品，$B$ 表檢測陽性。已知 $P(A)=0.20$、$P(B\mid A)=0.80$、$P(B\mid A^c)=0.10$，求一件陽性產品屬於 $A$ 的機率。題目給出正向條件機率，所求方向相反。
2. **列式與推導**　分兩條互斥途徑：$P(A\cap B)=0.20\cdot0.80=0.16$，$P(A^c\cap B)=0.80\cdot0.10=0.08$。因此 $P(B)=0.16+0.08=0.24$，貝氏公式給 $P(A\mid B)=0.16/0.24=2/3$。
3. **答案檢查**　按上述比例換成每 100 件的期望數，陽性共 24 件，其中 16 件屬於 $A$，比例同為 $16/24=2/3$。

## 易混淆

- **「$P(A \mid B)$」與「$P(B \mid A)$」的方向顛倒（檢察官謬誤）**：醫學檢驗中的偽陽性率 $P(\text{陽性} \mid \text{未感染}) = 3\%$，絕不等於陽性者未感染的機率 $P(\text{未感染} \mid \text{陽性})$；當疾病盛行率（先驗機率）很低時，大量健康人口產生的偽陽性人數可觀，後驗機率往往遠高於 $3\%$。
- **「$P(A^c \mid B) = 1 - P(A \mid B)$」與「$P(A \mid B^c) \ne 1 - P(A \mid B)$」的差別**：只有「前面（被求事件）」取補集才可用 $1$ 去減；「後面（條件事件）」取補集不可直接用 $1$ 去減。
- **「計算 $P(B \mid A)$ 時把 $P(A)$ 與 $P(B)$ 放反」**：記憶法是「寫在槓號右邊（已知條件）的機率永遠放分母」，求 $P(B \mid A)$ 時分母必為 $P(A)$、分子為 $P(A \mid B)P(B)$。
- **「誤假設兩事件獨立而跳過條件機率」**：只要 $P(A \mid B) \ne P(A)$，兩事件便不獨立，切忌套用 $P(A \cap B) = P(A)P(B)$；同樣地，若已知兩正機率事件互斥，它們必不獨立，且 $P(A \mid B) = 0$。

## 考前速查

- **代數反推題：已知 $P(A)$、$P(B)$、$P(A \mid B)$ 求 $P(B \mid A) = \frac{a}{b}$ 的分子 $a$ 或分母 $b$**　第一步算交集 $P(A \cap B) = P(A \mid B)P(B)$；第二步除以 $P(A)$ 得 $P(B \mid A)$；第三步約分至最簡正分數 $\gcd(a, b) = 1$（若有 $P(A \cup B)$ 或互斥條件，先用排容原理 $P(A \cap B) = P(A) + P(B) - P(A \cup B)$ 求交集）；最後核對 $0 \le P(A \cap B) \le \min(P(A), P(B))$。
- **情境貝氏題（醫學篩檢、垃圾郵件分類、多箱抽球）**　畫出兩層機率樹：第一層標上各原因的先驗機率 $P(B_i)$（確認總和為 $1$），第二層標上條件機率 $P(A \mid B_i)$；算出每條通往觀察結果 $A$ 的路徑乘積 $P(B_i)P(A \mid B_i)$；將「題目指定那條路徑的乘積」除以「所有通往 $A$ 的路徑乘積總和」，並反覆確認分子取的是「感染」還是「**未**感染」、「垃圾信」還是「正常信」。
- **互斥事件的條件機率速算**　若 $A, B$ 互斥且 $P(B)>0$，立即得 $P(A \cap B) = 0$、$P(A \mid B) = 0$、$P(A \cup B) = P(A) + P(B)$，以及 $P(A \mid A \cup B) = \dfrac{P(A)}{P(A) + P(B)}$。
