---
id: dm.logic.prop-1
topic: dm.logic.prop
source: 國立中山大學 115 學年度 碩士班考試入學招生考試 離散數學 第 B2 題（10 分）
---

## 題目

設 $p, q, r$ 為基本命題變數（primitive statements）。請建構下列複合命題的完整真值表（truth table）：

$$p \leftrightarrow \big[(q \land r) \to \neg(p \lor r)\big]$$

## 解答

依運算子優先權由內而外逐步計算各子式之真值（以 $\text{T}$ 表示真、$\text{F}$ 表示假）：
1. 計算合取 $q \land r$（僅當 $q, r$ 皆為 $\text{T}$ 時為 $\text{T}$）。
2. 計算析取 $p \lor r$，再取否定得 $\neg(p \lor r)$。
3. 計算蘊含 $A \equiv (q \land r) \to \neg(p \lor r)$：僅當前提 $q \land r$ 為 $\text{T}$ 且結論 $\neg(p \lor r)$ 為 $\text{F}$ 時為 $\text{F}$，其餘皆為 $\text{T}$。
   （觀察：只要 $q \land r$ 為 $\text{T}$，則 $r$ 必為 $\text{T}$，進而 $p \lor r$ 必為 $\text{T}$、$\neg(p \lor r)$ 必為 $\text{F}$，因此 $(q \land r) \to \neg(p \lor r)$ 恆等價於 $\neg(q \land r)$。）
4. 最後計算雙條件 $p \leftrightarrow A$：當 $p$ 與 $A$ 真值相同時為 $\text{T}$，相異時為 $\text{F}$。

完整真值表如下（共 $2^3 = 8$ 列）：

| $p$ | $q$ | $r$ | $q \land r$ | $p \lor r$ | $\neg(p \lor r)$ | $(q \land r) \to \neg(p \lor r)$ | $p \leftrightarrow [(q \land r) \to \neg(p \lor r)]$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| T | T | T | T | T | F | F | **F** |
| T | T | F | F | T | F | T | **T** |
| T | F | T | F | T | F | T | **T** |
| T | F | F | F | T | F | T | **T** |
| F | T | T | T | T | F | F | **T** |
| F | T | F | F | F | T | T | **F** |
| F | F | T | F | T | F | T | **F** |
| F | F | F | F | F | T | T | **F** |

## 答案

依 $(p, q, r)$ 由 $(\text{T},\text{T},\text{T})$ 至 $(\text{F},\text{F},\text{F})$ 的標準順序，命題 $p \leftrightarrow [(q \land r) \to \neg(p \lor r)]$ 的真值依序為：

| $(p, q, r)$ | $(\text{T,T,T})$ | $(\text{T,T,F})$ | $(\text{T,F,T})$ | $(\text{T,F,F})$ | $(\text{F,T,T})$ | $(\text{F,T,F})$ | $(\text{F,F,T})$ | $(\text{F,F,F})$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 真值 | F | T | T | T | T | F | F | F |

## 常見錯誤

- **誤判「假蘊含假」的真值**：在列 $(\text{T,T,F}), (\text{T,F,T}), (\text{T,F,F}), (\text{F,F,T})$ 中，蘊含式 $(q \land r) \to \neg(p \lor r)$ 呈現 $\text{F} \to \text{F}$，依實質蘊含定義，前提為假時整個蘊含式為 **$\text{T}$**，而非 $\text{F}$。
- **忽略雙條件 $(\leftrightarrow)$ 的「$\text{F} \leftrightarrow \text{F} = \text{T}$」**：在列 $(\text{F,T,T})$ 中，$p = \text{F}$ 且右側蘊含式為 $\text{F}$，兩側真值相同，故雙條件結果為 **$\text{T}$**。
- **省略中間欄位直接心算**：跳步心算容易在否定 $\neg(p \lor r)$ 與蘊含交錯時出錯，列出各子式欄位可有效避免失誤。
