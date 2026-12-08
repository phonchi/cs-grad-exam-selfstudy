---
id: dm.set.set-1
topic: dm.set.set
source: 國立中正大學 115 學年度 碩士班招生考試 數學 第 10 題（10 分）
---

## 題目

在含選擇公理的標準集合論下，請證明下列敘述。每一個無限集合（infinite set）都必然包含一個可數無限子集（countably infinite subset）。

## 解答

設 $S$ 為任意一個無限集合。我們的目標是構造一個集合 $A \subseteq S$ 以及一個由正整數集合 $\mathbb{Z}^+ = \{1, 2, 3, \dots\}$ 映至 $A$ 的雙射（bijection，一對一且映成函數），從而證明 $A$ 為可數無限子集。

### 步驟 1：依良序遞迴選出相異元素

由選擇公理的等價形式「良序定理」，可先在 $S$ 上固定一個良序。此後每次選剩餘集合中的最小元素，遞迴就有明確的選取規則。

1. **起始步驟（$n = 1$）**：
   因為 $S$ 是無限集合，特別地 $S \ne \emptyset$。取 $S$ 的最小元素，記為 $a_1 \in S$。

2. **遞迴步驟（由 $k$ 至 $k + 1$）**：
   假設已從 $S$ 中選出 $k$ 個兩兩相異的元素 $a_1, a_2, \dots, a_k \in S$，令此有限子集為 $F_k = \{a_1, a_2, \dots, a_k\}$。
   考慮差集 $S \setminus F_k$：
   - 若 $S \setminus F_k = \emptyset$，則 $S \subseteq F_k$，意即 $S$ 的元素個數至多為 $k$，與「$S$ 是無限集合」矛盾。
   - 因此必有 $S \setminus F_k \ne \emptyset$，取 $S \setminus F_k$ 的最小元素，記為 $a_{k+1}$。

   由於 $a_{k+1} \in S \setminus F_k$，故 $a_{k+1} \in S$ 且對所有 $1 \le i \le k$ 皆有 $a_{k+1} \ne a_i$。

依此遞迴程序，對每一個正整數 $n \in \mathbb{Z}^+$ 皆可定義出一個元素 $a_n \in S$。

### 步驟 2：驗證 $A = \{a_n \mid n \in \mathbb{Z}^+\}$ 為 $S$ 的可數無限子集

定義子集 $A = \{a_1, a_2, a_3, \dots\} \subseteq S$，並定義函數 $f : \mathbb{Z}^+ \to A$ 為：
$$f(n) = a_n \quad (\forall n \in \mathbb{Z}^+)$$

驗證 $f$ 為雙射函數：
- **一對一（Injective）**：任取相異正整數 $i, j \in \mathbb{Z}^+$，不失一般性設 $i < j$。由步驟 1 之構造方式，$a_j$ 是從 $S \setminus \{a_1, \dots, a_{j-1}\}$ 中選出，而 $i \le j - 1$ 故 $a_i \in \{a_1, \dots, a_{j-1}\}$。因此 $a_j \ne a_i$，即 $f(j) \ne f(i)$。故 $f$ 是一對一函數。
- **映成（Surjective）**：依集合 $A$ 的定義，對任意 $y \in A$，必存在某個 $n \in \mathbb{Z}^+$ 使得 $y = a_n = f(n)$。故 $f$ 是映成函數。

既然存在雙射 $f : \mathbb{Z}^+ \to A$，則 $|A| = |\mathbb{Z}^+| = \aleph_0$，意即 $A$ 是 $S$ 的一個可數無限子集。證畢。

## 答案

對任意無限集合 $S$，先固定良序，再依序取剩餘集合的最小元素 $a_1 \in S$ 與 $a_{k+1} \in S \setminus \{a_1, \dots, a_k\}$（因 $S$ 無限而有限差集恆非空），可構造出子集 $A = \{a_1, a_2, \dots\} \subseteq S$ 及雙射 $f(n) = a_n : \mathbb{Z}^+ \to A$，從而證得 $S$ 必含可數無限子集。

## 常見錯誤

- **誤把「無限集合」直接當成可數集合並寫成 $S = \{s_1, s_2, \dots\}$**：若一開始就將整個 $S$ 編號列出，便隱含假設了 $S$ 本身可數，對不可數無限集（如 $\mathbb{R}$）並不成立；正確做法是逐一從剩餘集合中「挑選」元素構造出可數子集 $A$。
- **未論證 $S \setminus \{a_1, \dots, a_k\}$ 為何非空**：必須明確指出「有限集無法包含無限集」，否則遞迴選取步驟在邏輯上無法保證永不中斷。
- **漏掉驗證函數 $f(n) = a_n$ 的一對一性**：僅列出 $\{a_1, a_2, \dots\}$ 不足以證明其為可數無限（若選到重複元素可能退化為有限集），必須明證 $i < j \implies a_i \ne a_j$。
