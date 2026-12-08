---
id: algo.np.npc-1
topic: algo.np.npc
source: 臺灣大學 109 學年度 碩士班招生考試 資料結構與演算法(A) 第 15(b) 題（10 分）
---

## 題目

考慮集合覆蓋問題（問題 $W$）：給定一個有限宇集 $U = \{u_1, u_2, \dots, u_n\}$ 與一組 $U$ 的子集合族 $\mathcal{F} = \{F_1, F_2, \dots, F_m\}$（滿足 $\bigcup_{j=1}^{m} F_j = U$），目標是找出一個元素個數最少的子族 $C \subseteq \mathcal{F}$，使得 $U$ 中的每個元素至少屬於 $C$ 中的一個子集合（即 $\bigcup_{F \in C} F = U$）。

請證明或反駁：「問題 $W$ 是 NP 完全（NP-complete）問題」。NP 指非確定性多項式時間（nondeterministic polynomial time）。

## 解答

本題須區分複雜度理論中「最佳化問題」與「判定問題」的嚴格定義，並完整給出對應判定版本的 NP 完全性證明。

### 一、嚴格定義下的判定（反駁最佳化版本為 NP 完全）

在計算複雜度理論中，複雜度類別 $\text{NP}$ 與 $\text{NP-complete}$ 僅定義於**判定問題（decision problems）**（輸出僅為「是」或「否」的語言集合）。題目敘述中的問題 $W$ 要求「找出最少個數的子族 $C$」，屬於**最佳化問題（optimization problem）**而非判定問題，因此 $W$ 不屬於只包含判定問題的 NP。其 NP 困難性由下方的歸約證明。

### 二、對應判定版本 $W_{\text{dec}}$ 的 NP 完全性證明

將問題 $W$ 改寫為標準判定問題（Set Cover 判定問題）$W_{\text{dec}}$：
> **輸入**：有限宇集 $U = \{u_1, \dots, u_n\}$、子集合族 $\mathcal{F} = \{F_1, \dots, F_m\}$（各 $F_j \subseteq U$），以及正整數上限 $k$。  
> **問題**：是否存在子族 $C \subseteq \mathcal{F}$ 滿足 $|C| \le k$ 且 $\bigcup_{F \in C} F = U$？

欲證明 $W_{\text{dec}}$ 為 NP 完全，須完成兩項證明：(1) $W_{\text{dec}} \in \text{NP}$，以及 (2) $W_{\text{dec}}$ 為 NP 困難。

**1. 證明 $W_{\text{dec}} \in \text{NP}$：**

- **憑證（Certificate）**：一份候選子族的索引清單 $C \subseteq \mathcal{F}$。
- **多項式時間驗證演算法**：
  1. 檢查 $C$ 中的每個集合皆屬於 $\mathcal{F}$，且 $|C| \le k$，耗時 $O(m)$。
  2. 維護一個長度為 $n$ 的布林陣列記錄 $U$ 中各元素是否被覆蓋，掃描 $C$ 中每個集合的所有元素並將對應位置標記為已覆蓋，最後檢查 $U$ 中全部 $n$ 個元素是否皆已標記。此步驟至多耗時 $O(|C| \cdot n) = O(mn)$。
- 總驗證時間為輸入規模的多項式，故 $W_{\text{dec}} \in \text{NP}$。

**2. 證明 $W_{\text{dec}}$ 為 NP 困難（由已知 NP 完全問題「頂點覆蓋（Vertex Cover, VC）」多項式時間歸約至 $W_{\text{dec}}$，即 $\text{VC} \le_p W_{\text{dec}}$）：**

回顧頂點覆蓋判定問題（VC）：給定無向圖 $G = (V, E)$ 與正整數 $k'$，問是否存在頂點子集 $V' \subseteq V$ 滿足 $|V'| \le k'$，且 $E$ 中的每一條邊至少有一個端點屬於 $V'$。

- **多項式時間歸約構造 $f(\langle G, k' \rangle) = \langle U, \mathcal{F}, k \rangle$**：
  1. 令宇集 $U = E$（圖中所有邊構成宇集）。
  2. 對圖中每個頂點 $v \in V$，定義一個子集合 $F_v = \{e \in E \mid v \text{ 為邊 } e \text{ 的端點}\}$。
  3. 令子集合族 $\mathcal{F} = \{F_v \mid v \in V\}$，並令目標上限 $k = k'$。
- **構造時間**：掃描圖中所有頂點與邊即可建立 $U$ 與所有 $F_v$，總耗時 $O(|V| + |E|)$，屬於多項式時間。
- **正確性證明（$\langle G, k' \rangle \in \text{VC} \iff \langle U, \mathcal{F}, k \rangle \in W_{\text{dec}}$）**：
  - **（$\Rightarrow$）** 假設 $G$ 存在大小不超過 $k'$ 的頂點覆蓋 $V' \subseteq V$。令 $C = \{F_v \mid v \in V'\} \subseteq \mathcal{F}$。不同頂點可能對應同一個集合（例如只有一條邊相連的兩個端點），所以 $|C| \le |V'| \le k' = k$。對任意邊 $e \in U = E$，因 $V'$ 為頂點覆蓋，必存在至少一個端點 $v \in V'$ 連接邊 $e$，故 $e \in F_v \in C$，因此 $\bigcup_{F \in C} F = U$，即 $\langle U, \mathcal{F}, k \rangle \in W_{\text{dec}}$。
  - **（$\Leftarrow$）** 假設存在大小不超過 $k$ 的集合覆蓋 $C \subseteq \mathcal{F}$。對 $C$ 中每個相異集合 $F$ 任選一個滿足 $F_v=F$ 的代表頂點 $v$，以這些代表組成 $V'$，故 $|V'| \le |C| \le k = k'$。對任意邊 $e \in E = U$，至少有一個 $F_v \in C$ 含有 $e$，且可取 $v$ 為該集合的代表。由 $F_v$ 的定義知 $v$ 為 $e$ 的端點且 $v \in V'$，故每條邊皆被 $V'$ 覆蓋，即 $\langle G, k' \rangle \in \text{VC}$。

由 (1) 與 (2) 可得，集合覆蓋的判定版本 $W_{\text{dec}}$ 為 NP 完全問題；而原最佳化版本 $W$ 若能在多項式時間求解，亦可在多項式時間判定 $W_{\text{dec}}$（只需檢查最小覆蓋大小是否 $\le k$），故原最佳化版本 $W$ 確為 NP 困難問題。

## 答案

- **嚴格就最佳化版本而言**：反駁成立——問題 $W$ 是最佳化問題而非判定問題，依定義 $W \notin \text{NP}$，所以不是 NP 完全；由判定版本的歸約可知 $W$ 是 **NP 困難（NP-hard）**。
- **就其標準判定版本 $W_{\text{dec}}$ 而言**：證明成立——$W_{\text{dec}} \in \text{NP}$ 且 $\text{Vertex Cover} \le_p W_{\text{dec}}$，故集合覆蓋判定問題 $W_{\text{dec}}$ 為 **NP 完全（NP-complete）**。

## 常見錯誤

- **歸約方向寫反**：證明 $W_{\text{dec}}$ 為 NP 困難時，必須將「已知 NP 完全問題」歸約至「目標問題」（即 $\text{VC} \le_p W_{\text{dec}}$）；若反過來寫成 $W_{\text{dec}} \le_p \text{VC}$，只能證明 $W_{\text{dec}}$ 不比 VC 更難，完全無法推得 NP 困難性。
- **漏掉證明 $W_{\text{dec}} \in \text{NP}$**：NP 完全需要同時滿足「屬於 NP」與「NP 困難」兩個條件，只做歸約而沒有寫出驗證器，證明並不完整。
- **忽略最佳化問題與判定問題的差別**：NP 只包含判定問題，直接聲稱求最小值的問題「屬於 NP」並不正確。應指出最佳化版本為 NP 困難，並證明其判定版本為 NP 完全。
