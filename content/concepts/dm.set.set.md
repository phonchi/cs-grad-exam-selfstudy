---
topic: dm.set.set
---

## 白話導讀

集合是一堆不計順序、不重複的東西；函數是一種分配規則，左邊每個元素都恰好分到右邊一個元素。這兩樣是後面計數、關係和圖論共用的語言。

例如三個人分到兩間房，每人恰住一間，這就是函數，共有 $2^3=8$ 種分法。三人兩房一定有人同住，所以不可能是單射。若兩間房都有人住，就是滿射：扣掉全住第一間、全住第二間這 2 種，剩 6 種。先看清楚左邊是誰、右邊是誰，再判斷性質。

## 名詞解釋

- $x\in A$（element of）＝x 是集合 A 裡的一個元素，例如 $1\in\{1,2\}$
- $A\subseteq B$（subset）＝A 的每個元素都在 B 裡，例如 $\{1\}\subseteq\{1,2\}$
- $\emptyset$（empty set）＝沒有任何元素的集合；它是每個集合的子集
- 冪集合 $\mathcal{P}(A)$（power set）＝把 A 的所有子集當成元素收在一起；A 有 2 個元素時共有 4 個
- 定義域、對應域（domain、codomain）＝函數左邊的輸入集合，和右邊允許的輸出集合
- 單射（injective）＝不同輸入得到不同輸出，沒有兩個輸入撞在一起
- 滿射（surjective）＝對應域裡每個元素都有人對到
- 雙射（bijective）＝同時是單射和滿射，左右剛好一一配對
- 可數（countable）＝元素有限，或能排成第 1 個、第 2 個……而且每個都排得到

## 核心觀念

- $|A|$ 表示集合 $A$ 的元素個數。列舉元素時忽略排列順序與重複出現，例如 $\{1,1,2\}=\{2,1\}$，其元素個數為 $2$。
- 集合基本關係嚴格區分**屬於（$\in$，元素對集合）**與**包含／子集（$\subseteq$，集合對集合）**：對任意集合 $A$，空集合 $\emptyset$ 恆滿足 $\emptyset \subseteq A$（也是任意集合的子集），但 $\emptyset \in A$ 僅當 $\emptyset$ 明確作為元素列於 $A$ 之中；集合 $A$ 的**冪集合（power set）** $\mathcal{P}(A)$ 是 $A$ 的所有子集合構成的集合，基數為 $|\mathcal{P}(A)| = 2^{|A|}$，故恆有 $\emptyset \in \mathcal{P}(A)$、$\emptyset \subseteq \mathcal{P}(A)$ 與 $A \in \mathcal{P}(A)$。
- 函數 $f: A \to B$（定義域 domain $A$、對應域 codomain $B$）要求定義域中**每個元素**都恰對應到唯一的輸出（若非每個元素皆有定義則僅為部分函數 partial function，非全函數 total function）；函數分類為：**單射／一對一（injective / one-to-one）**（$f(x_1)=f(x_2) \implies x_1=x_2$）、**滿射／映成（surjective / onto）**（值域等於整個對應域 $B$）、**雙射（bijective）**（同時單射且滿射，存在反函數 $f^{-1}$）。
- 合成函數 $g \circ f: A \to C$（先做 $f: A \to B$ 再做 $g: B \to C$）的結構推論極為常考：若 $g \circ f$ 為**單射**，則內層 $f$ **必為單射**（$g$ 未必）；若 $g \circ f$ 為**滿射**，則外層 $g$ **必為滿射**（$f$ 未必，若集合有限，必得 $|A| \ge |C|$ 與 $|B| \ge |C|$）。
- 兩集合 $A, B$ 具相同基數（等勢，$|A| = |B|$）若且唯若存在雙射 $f: A \to B$；集合稱為**可數（countable）**是指其為有限集，或與自然數集合 $\mathbb{N}$ 等勢（**可數無限，countably infinite**，基數 $\aleph_0$）；否則為**不可數（uncountable）**。在通常採用選擇公理的集合論中，任何無限集合都包含至少一個可數無限子集（透過逐次取出不重複元素建構序列）。
- 可數性核心結論：$\mathbb{N}, \mathbb{Z}, \mathbb{Q}$（含正有理數 $\mathbb{Q}^+$，可用對角線蛇形枚舉或配對函數證明）、可數個可數集的聯集、有限字母表上所有**有限長度**字串集合 $\Sigma^*$、有理係數多項式與有限字母表上的電腦程式（有限長原始碼）皆**可數**；實數 $\mathbb{R}$、任意非退化實數區間 $(0, 1)$、無窮二進位序列集合 $\{0, 1\}^\mathbb{N}$、自然數冪集 $\mathcal{P}(\mathbb{N})$ 與所有從 $\mathbb{N}$ 到 $\mathbb{N}$ 的函數集合皆**不可數**（康托爾對角線論證 Cantor's diagonalization argument）。

## 必背公式與結論

- 有限集合運算計數與消去律：
  - $|A \times B| = |A| \cdot |B|$；$|\mathcal{P}(A)| = 2^{|A|}$；$|A \cup B| = |A| + |B| - |A \cap B|$。
  - 差集：$|A \setminus B| = |A| - |A \cap B|$；對稱差（symmetric difference）：$A \triangle B = (A \setminus B) \cup (B \setminus A) = (A \cup B) \setminus (A \cap B)$，基數 $|A \triangle B| = |A| + |B| - 2|A \cap B|$。
  - **集合運算消去律（cancellation）**：
    - 聯集 $A \cup C = B \cup C$ **不能**消去 $C$（無法推得 $A = B$）；交集 $A \cap C = B \cap C$ **不能**消去 $C$；差集 $A \setminus C = B \setminus C$ **不能**消去 $C$。
    - **對稱差可以消去**！因 $(A \triangle C) \triangle C = A$，故 $A \triangle C = B \triangle C \implies A = B$。
    - **非空笛卡兒積可以消去**：當 $C \neq \emptyset$ 時，$A \times C = B \times C \implies A = B$。
    - **同時滿足聯集與交集相等可以消去**：若 $A \cup C = B \cup C$ **且** $A \cap C = B \cap C$，則必有 $A = B$。
- 有限集合函數之單射／滿射基數必要條件（設 $|A| = m, |B| = n$）：
  - 存在單射 $f: A \to B \iff m \le n$；存在滿射 $f: A \to B \iff m \ge n$（限 $n>0$。若 $n=0$，僅 $m=0$ 時有滿射）；存在雙射 $\iff m = n$。
  - **滿射函數個數公式**（排容原理，將 $m$ 個相異元素映成至 $n$ 個相異元素，亦等於 $n! \cdot S(m, n)$，其中 $S(m,n)$ 為第二類 Stirling 數，$0^0$ 在計數式中取 $1$）：
    $$\sum_{k=0}^{n} (-1)^k \binom{n}{k} (n - k)^m$$
- **Cantor 定理**　對任意集合 $A$（不論有限或無限），皆有 $|A| < |\mathcal{P}(A)|$（不存在從 $A$ 到 $\mathcal{P}(A)$ 的滿射函數）。

## 易混淆

- 「$\emptyset$」和「$\{\emptyset\}$」的差別在：$\emptyset$ 是空集合，基數 $|\emptyset| = 0$，沒有任何元素；$\{\emptyset\}$ 是**包含一個元素（即空集合本身）的單元素集合**，基數 $|\{\emptyset\}| = 1$！因此 $\emptyset \in \{\emptyset\}$ 為真、$\emptyset \subseteq \{\emptyset\}$ 亦為真，但 $\emptyset = \{\emptyset\}$ 為假；且 $|\mathcal{P}(\emptyset)| = 2^0 = 1$（即 $\{\emptyset\}$），$|\mathcal{P}(\{\emptyset\})| = 2^1 = 2$（即 $\{\emptyset, \{\emptyset\}\}$）。
- 「屬於（$\in$）」和「子集（$\subseteq$）」在冪集合 $\mathcal{P}(A)$ 中的差別在：判斷 $X \in \mathcal{P}(A)$ 只需把 $\in \mathcal{P}(A)$ 翻譯成 **$X \subseteq A$**；判斷 $X \subseteq \mathcal{P}(A)$ 則代表 $X$ 裡面的**每一個元素**都必須是 $A$ 的子集合。例如若 $A = \{1, 2\}$，則 $\{1\} \in \mathcal{P}(A)$ 為真、$\{\{1\}\} \subseteq \mathcal{P}(A)$ 為真，但 $1 \in \mathcal{P}(A)$ 為假、$\{1\} \subseteq \mathcal{P}(A)$ 亦為假！
- 函數定義域／對應域改變對單射與滿射的差別在：同一個對應公式 $f(x) = x^2$，在 $\mathbb{R} \to \mathbb{R}$ 既不單射也不滿射；在 $\mathbb{R}_{\ge 0} \to \mathbb{R}_{\ge 0}$ 則是雙射；在 $\mathbb{Z} \to \mathbb{Z}$ 既不單射也不滿射；判斷單射／滿射時**務必先緊盯題目給的定義域與對應域**（例如 $f(x) = 2x$ 在 $\mathbb{R} \to \mathbb{R}$ 是滿射，但在 $\mathbb{Z} \to \mathbb{Z}$ **不是**滿射，因為奇數沒有整數前像）。
- 「有限長字串集合 $\Sigma^*$」和「無限長序列集合 $\Sigma^\omega$」可數性的差別在：字母表 $\Sigma$ 有限且非空（如 $\{0, 1\}$）時，所有**有限長**二進位字串可按長度 $0, 1, 2, \dots$ 逐一列舉，故 $\Sigma^*$ 為**可數無限**；但所有**無限長**二進位序列 $\{0, 1\}^\mathbb{N}$ 等勢於 $\mathcal{P}(\mathbb{N})$ 與 $[0, 1]$，為**不可數**。

## 考前速查

- **判斷巢狀集合的元素與子集關係**　對任何選項用兩條轉換規則拆解——(1) $X \in S$：直接把 $S$ 最外層大括號剝掉一層，看 $X$ 是否等於清單裏的某個元素。若元素也是集合，依成員判等；(2) $X \subseteq S$：把 $X$ 最外層大括號剝掉，檢查裡面**每一個元素**是否都在 $S$ 的元素清單中（若是空集合 $\emptyset \subseteq S$ 永遠為真；若遇 $\mathcal{P}(A)$，把 $X \in \mathcal{P}(A)$ 轉為 $X \subseteq A$）。
- **證明正有理數集合 $\mathbb{Q}^+$ 可數**　將所有正分數 $p/q$（$p, q \in \mathbb{Z}^+$）排成無限二維表格（第 $p$ 列第 $q$ 行放 $p/q$），沿反對角線 $p + q = 2, 3, 4, \dots$ 依序遍歷並跳過已出現過的等值約分分數，即可建立 $\mathbb{N} \to \mathbb{Q}^+$ 的雙射（或先將 $p/q$ 約成最簡分數且 $q>0$，再建單射 $p/q\mapsto2^p3^q$ 說明 $|\mathbb{Q}^+| \le |\mathbb{N}|$ 且顯然 $|\mathbb{N}| \le |\mathbb{Q}^+|$，由 Cantor–Bernstein 定理得等勢）。
- **判斷單射、滿射、雙射與合成函數基數**　驗單射設 $f(x_1) = f(x_2)$ 推是否必得 $x_1 = x_2$（找反例即非單射）；驗滿射對任意 $y \in B$ 解 $f(x) = y$ 看解 $x$ 是否一定落在定義域 $A$ 內（尤其注意整數域與自然數域！）；遇合成函數 $g \circ f$ 滿射，可推出 $g$ 滿射。若各集合有限，再推出 $|A|\ge|C|$、$|B|\ge|C|$。
- **驗證集合恆等式或找反例**　用文氏圖（Venn diagram）將 3 集合劃成 8 區編號快速比對左右兩側涵蓋區域，或直接代小反例集合 $A = \{1\}, B = \{2\}, C = \{1, 2\}$ 測試消去律與分配律是否成立。
