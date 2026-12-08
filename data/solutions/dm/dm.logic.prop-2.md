---
id: dm.logic.prop-2
topic: dm.logic.prop
source: 國立中正大學 115 學年度 碩士班招生考試 數學 第 8(2) 題（10 分）
---

## 題目

設定論域（domain）為所有人，並定義三個謂詞（predicate）：
- $C(x)$：$x$ 修習本課程（$x$ 在本班級中）
- $B(x)$：$x$ 讀過課本
- $P(x)$：$x$ 通過第一次考試

已知兩條前提：
1. 「本班有一位學生尚未讀過課本」：$\exists x\,\big(C(x) \land \neg B(x)\big)$
2. 「本班所有學生皆通過第一次考試」：$\forall x\,\big(C(x) \to P(x)\big)$

請使用謂詞邏輯與命題邏輯的推論規則（rules of inference），逐步建構有效論證以推導出結論「有一位通過第一次考試的人尚未讀過課本」：$\exists x\,\big(P(x) \land \neg B(x)\big)$，並在每一步註明所使用的推論規則或理由。

## 解答

以下逐步列出形式推導過程：

| 步驟 | 命題式 | 推論規則與理由 |
| :---: | :--- | :--- |
| 1 | $\exists x\,\big(C(x) \land \neg B(x)\big)$ | 前提（Premise） |
| 2 | $C(a) \land \neg B(a)$ | 由步驟 1 套用**存在特化（Existential Instantiation，EI）**，在子推導中引入全新的見證常數 $a$ |
| 3 | $C(a)$ | 由步驟 2 套用**化簡律（Simplification）** |
| 4 | $\forall x\,\big(C(x) \to P(x)\big)$ | 前提（Premise） |
| 5 | $C(a) \to P(a)$ | 由步驟 4 套用**全稱特化（Universal Instantiation，UI）**，代入個體常數 $a$ |
| 6 | $P(a)$ | 由步驟 3 與步驟 5 套用**肯定前件律（Modus Ponens）** |
| 7 | $\neg B(a)$ | 由步驟 2 套用**化簡律（Simplification）** |
| 8 | $P(a) \land \neg B(a)$ | 由步驟 6 與步驟 7 套用**合取律（Conjunction）** |
| 9 | $\exists x\,\big(P(x) \land \neg B(x)\big)$ | 由步驟 8 套用**存在推廣（Existential Generalization，EG）** |

步驟 9 已不含 $a$，因此可關閉步驟 2 開始的子推導，依存在消去規則得出同一結論。

## 答案

完整 9 步形式推導見上表：先對 $\exists x\,(C(x) \land \neg B(x))$ 施行**存在特化（EI）**引入個體 $a$ 得 $C(a) \land \neg B(a)$，化簡得 $C(a)$ 與 $\neg B(a)$；再對 $\forall x\,(C(x) \to P(x))$ 施行**全稱特化（UI）**套用於同一常數 $a$ 得 $C(a) \to P(a)$；以**肯定前件律（Modus Ponens）**得 $P(a)$，經**合取律（Conjunction）**得 $P(a) \land \neg B(a)$，最後以**存在推廣（EG）**得出 $\exists x\,(P(x) \land \neg B(x))$。

## 常見錯誤

- **特化順序顛倒（先做 UI 再對同一常數做 EI）**：存在特化（EI）必須引入一個「尚未出現過的全新常數」；若先對全稱命題做 UI 選出 $a$，就不能在之後對存在命題也特化成同一個 $a$。正確做法是先執行 EI 引入 $a$，再執行 UI 套用到該 $a$。
- **將存在前提誤譯為蘊含 $\exists x\,(C(x) \to \neg B(x))$**：全稱限定詞「所有 $C$ 皆 $P$」配蘊含（$\to$），存在限定詞「存在某個 $C$ 且 $\neg B$」必須配**合取（$\land$）**，否則只要論域中有任一非本班學生便會使蘊含式平凡為真。
- **漏寫化簡律或合取律步驟**：從 $C(a) \land \neg B(a)$ 與 $C(a) \to P(a)$ 直接跳寫 $P(a) \land \neg B(a)$ 會缺少標準命題推論步驟（Simplification、Modus Ponens、Conjunction），考試時應逐條補齊。
