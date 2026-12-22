---
topic: dm.logic.prop
---

## 白話導讀

日常說「如果下雨，我就帶傘」，算不算說謊要看實際情況。命題邏輯把這種句子寫成符號，每一種情況都能查表判斷，不靠語感。

令 $p$ 是下雨、$q$ 是帶傘，$p\to q$ 只在「下雨卻沒帶傘」時為假。沒下雨時，帶不帶傘都不算違反約定，所以為真。兩個變數共有 $2\times2=4$ 種情況，逐列寫出就是真值表。句子裡若有「所有人」「有人」，再加上量詞，並先說清楚談的是哪一群人。

## 名詞解釋

- 命題（proposition）＝能判斷真或假的一句話，例如「3 是偶數」是假命題
- $\neg p$、$p\land q$、$p\lor q$＝依序是「非 p」「p 而且 q」「p 或 q」；「或」包含兩者都成立
- $p\to q$（implication）＝「若 p 則 q」，只有 p 真而 q 假時才是假
- $p\leftrightarrow q$（biconditional）＝兩邊真假相同時為真
- 真值表（truth table）＝列出變數每一種真假組合，再算出整個式子的真假
- $\equiv$（logically equivalent）＝兩個式子在每一種情況下真假都相同
- 述詞（predicate）＝帶有變數的句子，例如 $P(x)$ 是「x 及格」；代入某個人才有真假
- $\forall$、$\exists$（quantifiers）＝「對所有」和「至少有一個」；談的是哪個範圍，叫論域（domain）
- 合取範式（CNF）＝用「而且」把許多小括號接起來，括號裡只用「或」，例如 $(p\lor q)\land(\neg p\lor r)$

## 核心觀念

- 命題變數 $p,q$ 的值各為真或假。真值表枚舉所有賦值；若有 $n$ 個可自由取值的命題變數，共有 $2^n$ 列。
- **命題邏輯（propositional logic）**以基本邏輯連接詞（否定 $\neg$、合取 $\land$、析取 $\lor$、條件／蘊含 $\to$、雙條件 $\leftrightarrow$）組合命題變數；條件命題 $p \to q$ 僅在「前件 $p$ 為真且後件 $q$ 為假」時為假，邏輯等價於 $\neg p \lor q$ 及其**逆否命題（contrapositive）** $\neg q \to \neg p$。
- **恆真式（tautology）**在所有真值賦值下皆為真；**矛盾式（contradiction）**皆為假；**可滿足式（satisfiable）**至少存在一組賦值使其為真。欲證明論證有效（$P_1 \land \dots \land P_k \models Q$），等價於證明 $(P_1 \land \dots \land P_k) \land \neg Q$ 為不可滿足（矛盾），這正是**歸謬法（反證法）與消解法（resolution）**的理論基礎。
- **述詞邏輯（predicate logic）**引入全稱量詞 $\forall$（對所有）與存在量詞 $\exists$（存在至少一個），其真假嚴格取決於所指定的**論域（domain of discourse）**（如實數 $\mathbb{R}$、整數 $\mathbb{Z}$、正整數 $\mathbb{Z}^+$）；翻譯受限量詞常用下列形式：**全稱量詞 $\forall x$ 搭配蘊含 $\to$**（限制條件），**存在量詞 $\exists x$ 搭配合取 $\land$**（同時滿足兩性質）。
- **巢狀量詞（nested quantifiers）**中，同類量詞（$\forall x \forall y$ 或 $\exists x \exists y$）可互換順序且語意不變，但**異類量詞 $\forall x \exists y P(x, y)$ 與 $\exists y \forall x P(x, y)$ 不可任意互換**：後者要求存在「同一個固定 $y$」對所有 $x$ 都成立，強於前者（前者允許 $y$ 隨每個 $x$ 動態挑選），故 $\exists y \forall x P(x, y) \implies \forall x \exists y P(x, y)$ 恆成立，反之不成立。
- 量詞推論常用全稱例化（Universal Instantiation，UI）、全稱推廣（Universal Generalization，UG）、存在例化（Existential Instantiation，EI）與存在推廣（Existential Generalization，EG）。UI 可代入論域中的項，UG 要求對象任意且不受未解除假設限制。EI 引入新符號作暫時見證，結論不得依賴該符號。

## 必背公式與結論

- 必背命題邏輯等價律：
  - **條件轉寫**：$p \to q \equiv \neg p \lor q \equiv \neg q \to \neg p$；否定條件：$\neg(p \to q) \equiv p \land \neg q$。
  - **雙條件轉寫**：$p \leftrightarrow q \equiv (p \to q) \land (q \to p) \equiv (p \land q) \lor (\neg p \land \neg q)$。
  - **笛摩根定律（De Morgan's laws）**：$\neg(p \land q) \equiv \neg p \lor \neg q$；$\neg(p \lor q) \equiv \neg p \land \neg q$。
  - **量詞笛摩根定律**：
    $$\neg \forall x\, P(x) \equiv \exists x\, \neg P(x), \qquad \neg \exists x\, P(x) \equiv \forall x\, \neg P(x)$$
  - **常見陷阱等價式**：
    - $(p \to r) \land (q \to r) \equiv (p \lor q) \to r$（注意合取變析取！）
    - $(p \to q) \land (p \to r) \equiv p \to (q \land r)$
    - $(p \to q) \lor (p \to r) \equiv p \to (q \lor r)$
    - $p \to (q \to r) \equiv (p \land q) \to r$（輸出入律 exportation）
- 充分條件與必要條件對照：若 $p \to q$ 恆真，則稱「$p$ 是 $q$ 的**充分條件（sufficient condition）**」，且「$q$ 是 $p$ 的**必要條件（necessary condition）**」；若 $p\to q$ 恆真，但 $q\to p$ 存在反例，則 $p$ 是 $q$ 的「充分但非必要條件」。
- 常用推論規則與消解律（Resolution）：
  - 肯定前件（Modus Ponens）：$p,\; p \to q \vdash q$；否定後件（Modus Tollens）：$\neg q,\; p \to q \vdash \neg p$。
  - 假言三段論：$p \to q,\; q \to r \vdash p \to r$；析取三段論：$p \lor q,\; \neg p \vdash q$。
  - **消解律（Resolution）**：從子句 $(p \lor q)$ 與 $(\neg p \lor r)$ 推得 $(q \lor r)$；做命題消解反證時，先將所有前提與**否定結論 $\neg C$** 全數化為合取範式（Conjunctive Normal Form，CNF）子句集，反覆配對消去互補文字直到推導出**空子句（$\square$ / 矛盾）**即得證。
- **計算滿足賦值個數**　含 $n$ 個命題變數共有 $2^n$ 組賦值；若公式為析取 $C_1 \lor C_2 \lor \dots$ 或其否定較簡單，利用排容原理或「總數 $2^n$ 減去使公式為**假**的賦值數」最不易遺漏（例如求 $A \to B$ 的滿足賦值數，直接扣掉 $A$ 為真且 $B$ 為假的賦值數）。

### 完整例題

1. **辨認題型**　求 $\neg(p\to q)$ 的析取或合取表示。這是命題等價題，可先消去蘊含符號。
2. **列式與推導**　由 $p\to q\equiv\neg p\lor q$ 與德摩根律，$\neg(p\to q)\equiv\neg(\neg p\lor q)\equiv p\land\neg q$。
3. **答案檢查**　答案為 $p\land\neg q$。按 $(p,q)$ 為（真,真）、（真,假）、（假,真）、（假,假）的順序，兩個式子的真值都是假、真、假、假。

## 易混淆

- 翻譯全稱量詞時用「$\forall x (P(x) \to Q(x))$」和「$\forall x (P(x) \land Q(x))$」的差別在：「所有喜劇都沒得獎」令 $C(x)$ 表示 $x$ 是喜劇，$W(x)$ 表示 $x$ 得獎，則寫成 $\forall x(C(x)\to\neg W(x))$；若誤寫成 $\forall x (C(x) \land \neg W(x))$，意思是「宇宙中萬物全都是喜劇且都沒得獎」，語意完全錯誤。反之存在量詞「有人看過某部喜劇」令 $P(x)$ 表示 $x$ 是人、$Q(x)$ 表示 $x$ 看過該部喜劇，則寫成 $\exists x(P(x)\land Q(x))$，若誤寫成 $\exists x (P(x) \to Q(x))$，只要宇宙中存在任何一個不是人（$P(x)$ 為假）的物體，該蘊含就空洞為真！
- 逆命題（converse：$q \to p$）、否命題（inverse：$\neg p \to \neg q$）和逆否命題（contrapositive：$\neg q \to \neg p$）的差別在：只有**逆否命題**與原命題 $p \to q$ 邏輯等價；逆命題與否命題彼此等價，但與原命題皆不等價。
- 「$p \to (q \to r)$」和「$(p \to q) \to r$」的差別在：蘊含**不滿足結合律**！$p \to (q \to r) \equiv \neg p \lor \neg q \lor r \equiv (p \land q) \to r$（僅在 $p=T, q=T, r=F$ 時假，$T$、$F$ 分別表示真與假）；而 $(p \to q) \to r \equiv (p \land \neg q) \lor r$（當 $p=F, r=F$ 時就為假），兩者截然不同。
- 量詞分配律「$\forall$ 對 $\land$、$\exists$ 對 $\lor$」和反向分配的差別在：$\forall x (P(x) \land Q(x)) \equiv \forall x P(x) \land \forall x Q(x)$ 與 $\exists x (P(x) \lor Q(x)) \equiv \exists x P(x) \lor \exists x Q(x)$ 皆恆成立；但把 $\forall$ 分配到 $\lor$ 或將 $\exists$ 分配到 $\land$ 一般不等價（例如「所有整數都是偶數或奇數」為真，但「全為偶數或全為奇數」為假）。

## 考前速查

- **翻譯中文／英文句子為述詞邏輯（含多重否定與巢狀量詞）**　$X(x),Y(x)$ 分別表示 $x$ 屬於兩類。看到「沒有 X 是 Y」寫成 $\neg \exists x (X(x) \land Y(x))$ 或等價 $\forall x (X(x) \to \neg Y(x))$；令 $p$ 取遍人、$m$ 取遍電影，$W(p,m)$ 表示看過、$L(p,m)$ 表示喜歡。把「沒有人喜歡他看過的每部電影」先寫成正敘述「有人喜歡他看過的每部電影」$\exists p \forall m (W(p, m) \to L(p, m))$，再於最前面加 $\neg$ 並依量詞笛摩根把 $\neg$ 逐層往內推得 $\forall p \exists m (W(p, m) \land \neg L(p, m))$。
- **判斷實數 $\mathbb{R}$ 或整數 $\mathbb{Z}$ 論域下巢狀量詞敘述真假**　把 $\forall x \exists y$ 想成「對手先挑任意 $x$，我再針對該 $x$ 回應找一個 $y$（$y$ 可為 $x$ 的函數）」；把 $\exists x \forall y$ 想成「我先鎖定單一常數 $x$，再檢查是否對所有 $y$ 都成立」；特別注意論域中的邊界值（$0$ 不可作除數、負數無實數平方根、整數域解 $2y = 1$ 無解但實數域有解）。
- **做消解反證或量詞證明**　對命題式，把前提與否定結論轉成合取範式，逐次消解互補文字，導出空子句 $\square$ 即完成反證。對量詞論證，可從存在前提引入暫時見證，再把適用的全稱前提代到該見證，推導不含該符號的結論。若見證依賴先前選的全稱變數，須保留該依賴。例如 $\forall x\exists y\,P(x,y)$ 不能強制各 $x$ 都使用同一 $y$。
- **判斷兩命題是否等價或算滿足賦值數**　變數 $\le 3$ 個時直接把所有 $\to$ 轉成 $\neg p \lor q$ 做代數化簡，或迅速檢驗「使式子為假」的極少數賦值集合是否完全一致（算滿足賦值數時，先數使原式為假的組數再用 $2^n$ 扣除最省時不易錯）。
