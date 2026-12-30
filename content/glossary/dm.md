## 邏輯與證明
- proposition |  | 命題 | 敘述 |  | dm.logic.prop
- negation |  | 否定 | 否定句 | 真假顛倒；否定時 $\forall$、$\exists$ 要互換 | dm.logic.prop
- implication | conditional statement | 蘊涵 | 條件句; 蘊含 | 「若 $p$ 則 $q$」；只有 $p$ 真 $q$ 假時為假 | dm.logic.prop
- biconditional | if and only if; iff | 雙條件 | 若且唯若 | $p$、$q$ 同真或同假時為真 | dm.logic.prop
- converse |  | 逆命題 |  | 把 $p\to q$ 換成 $q\to p$；和原命題不一定同真假 | dm.logic.prop
- contrapositive |  | 逆否命題 | 對位命題; 質位互換句 | 把 $p\to q$ 換成 $\neg q\to\neg p$，和原命題同真假 | dm.logic.prop
- inverse |  | 否命題 | 反命題 | $\neg p\to\neg q$；數論題的 inverse 是反元素 | dm.logic.prop
- truth table |  | 真值表 |  |  | dm.logic.prop
- tautology |  | 恆真式 | 套套邏輯; 重言式 | 不管變數真假，結果永遠為真的式子 | dm.logic.prop
- logically equivalent | logical equivalence | 邏輯等價 | 邏輯相等 | 兩個式子的真值表完全一樣 | dm.logic.prop
- predicate | propositional function | 述詞 | 陸：謂詞 |  | dm.logic.prop
- quantifier | universal quantifier; existential quantifier | 量詞 | 量化詞 | 對所有、存在；∀ 和 ∃ 混用時，順序一換意思就變 | dm.logic.prop
- universe of discourse | domain of discourse | 論域 | 討論範圍 |  | dm.logic.prop
- direct proof |  | 直接證法 | 直接證明 |  | dm.logic.proof
- proof by contraposition | contrapositive proof | 對位證法 | 逆否證法 |  | dm.logic.proof
- proof by contradiction | by contradiction | 反證法 | 歸謬法 |  | dm.logic.proof
- mathematical induction | induction; PMI; principle of mathematical induction | 數學歸納法 |  |  | dm.logic.proof
- strong induction | complete induction | 強歸納法 | 完全歸納法 |  | dm.logic.proof
- counterexample |  | 反例 |  | 讓一句「對所有」的敘述不成立的一個例子，一個就夠 | dm.logic.proof
- universal instantiation | UI | 全稱例化 |  | 從「所有都成立」推出任何一個指定的對象也成立；和使用者介面的 UI 無關 | dm.logic.prop
- universal generalization | UG | 全稱推廣 |  | 對任意選的一個都證成立，就推出全部成立；這個元素不能有特別的條件 | dm.logic.prop
- existential instantiation | EI | 存在例化 |  | 從「有一個成立」取出那一個並取新名字，不能沿用已出現過的名字 | dm.logic.prop
- existential generalization | EG | 存在推廣 |  | 找到某一個成立，就推出「有一個成立」 | dm.logic.prop
- conjunctive normal form | CNF | 合取範式 |  | 用「且」把許多括號接起來，括號裡用「或」接變數或它的否定；形式語言的 CNF 是 Chomsky 範式 | dm.logic.prop
- well-ordering principle | WOP; well-ordering property | 良序原理 |  | 任何一個不是空的正整數集合，一定有最小的元素；和數學歸納法等價 | dm.logic.proof

## 集合與函數
- subset |  | 子集 | 子集合 | $A$ 的每個元素都在 $B$ 裡，寫 $A\subseteq B$ | dm.set.set
- power set |  | 冪集合 | 冪集 |  | dm.set.set
- empty set | null set | 空集合 | 空集 | 沒有元素的集合；$\{\emptyset\}$ 有一個元素，不是空集合 | dm.set.set
- cardinality |  | 基數 | 元素個數; 勢 | 集合有幾個元素 | dm.set.set
- complement |  | 補集 | 餘集 | 不在集合裡的元素；線代的 orthogonal complement 是正交補空間 | dm.set.set
- domain |  | 定義域 |  | 函數輸入的集合 | dm.set.set
- codomain |  | 對應域 | 陪域 | 函數宣告的輸出範圍，不一定每個都被對到 | dm.set.set
- range | image | 值域 | 像 | 真的被對到的輸出值；是對應域的子集 | dm.set.set
- injective | one-to-one; injection; 1-1 | 單射 | 一對一 |  | dm.set.set
- surjective | onto; surjection | 滿射 | 映成 |  | dm.set.set
- bijective | bijection; one-to-one correspondence | 雙射 | 一對一且映成; 一一對應 |  | dm.set.set
- countable |  | 可數 | 可列 | 元素能一個一個編號；多數課本把有限集合也算進去 | dm.set.set
- Cartesian product | | 笛卡兒積 | 卡氏積 | 各取一個元素排成有順序的組合；總數是兩邊個數相乘 | dm.set.set
## 關係與偏序
- relation | binary relation | 關係 | 二元關係 |  | dm.set.relation
- reflexive |  | 反身 | 反身性; 陸：自反 | 每個元素都和自己有關係，$(a,a)$ 全都在 | dm.set.relation
- symmetric |  | 對稱 | 對稱性 | 有 $(a,b)$ 就一定有 $(b,a)$ | dm.set.relation
- antisymmetric |  | 反對稱 | 反對稱性 | $aRb$ 且 $bRa$ 就一定 $a=b$；和「不對稱」是兩回事 | dm.set.relation
- transitive |  | 遞移 | 傳遞性 |  | dm.set.relation
- equivalence relation |  | 等價關係 |  |  | dm.set.relation
- equivalence class |  | 等價類 | 同值類 | 和某元素等價的全部元素；所有等價類把集合切開 | dm.set.relation
- partition |  | 分割 | 劃分 | 切成互不重疊、都不是空的子集，合起來是全部 | dm.set.relation
- closure | transitive closure; reflexive closure; symmetric closure | 閉包 |  |  | dm.set.relation
- partial order | partial ordering | 偏序 | 部分序 | 反身、反對稱、遞移的關係；配上集合叫 poset | dm.set.relation
- Hasse diagram |  | Hasse 圖 | 哈斯圖 |  | dm.set.relation
- maximal element |  | 極大元素 | 極大元 | 沒有比它更大的；greatest 是比所有都大，兩者不同 | dm.set.relation
- least upper bound | LUB; supremum | 最小上界 | 上確界 | 所有上界裡最小的那個 | dm.set.relation
- greatest lower bound | GLB; infimum | 最大下界 | 下確界 | 所有下界裡最大的那個 | dm.set.relation
- lattice |  | 格 | 晶格 | 任兩個元素都有最小上界和最大下界的偏序集 | dm.set.relation

## 計數
- permutation |  | 排列 |  | 挑出來還要排順序，$P(n,r)=n!/(n-r)!$ | dm.count.basic
- combination |  | 組合 |  | 只挑不排順序，$\binom nr$ | dm.count.basic
- product rule | multiplication principle | 乘法原理 | 乘法法則 |  | dm.count.basic
- sum rule | addition principle | 加法原理 | 加法法則 |  | dm.count.basic
- pigeonhole principle |  | 鴿籠原理 | 陸：抽屜原理 |  | dm.count.basic
- stars and bars |  | 星條法 | 隔板法 |  | dm.count.basic
- inclusion-exclusion principle | inclusion–exclusion; principle of inclusion and exclusion | 排容原理 | 取捨原理; 陸：容斥原理 |  | dm.count.ie
- derangement |  | 錯排 | 亂序 |  | dm.count.ie
- Catalan number |  | 卡塔蘭數 | 卡特蘭數 | $\frac{1}{n+1}\binom{2n}{n}$，算合法括號、二元樹個數 | dm.count.special
- integer partition | partition of an integer | 整數分割 | 整數拆分 |  | dm.count.special

## 遞迴關係與生成函數
- recurrence relation | recurrence; recurrence equation | 遞迴關係 | 遞迴關係式 |  | dm.count.recurrence
- initial condition | initial conditions | 初始條件 | 起始條件 |  | dm.count.recurrence
- closed form | closed formula; explicit formula | 閉式 | 封閉形式; 一般式 |  | dm.count.recurrence
- order |  | 階數 | 階 | 遞迴最遠回看幾項；群的 order 是元素個數 | dm.count.recurrence
- homogeneous |  | 齊次 |  | 遞迴關係裡沒有單獨的 $f(n)$ 項；線代指右邊全為 0 | dm.count.recurrence
- characteristic equation |  | 特徵方程式 |  |  | dm.count.recurrence
- particular solution |  | 特解 |  |  | dm.count.recurrence
- generating function | ordinary generating function; OGF | 生成函數 | 母函數 | 把數列當成冪級數的係數，$\sum a_nx^n$ | dm.count.genfunc
- partial fraction | partial fraction decomposition | 部分分式 |  |  | dm.count.genfunc
- exponential generating function | EGF | 指數生成函數 |  | 第 $n$ 項先除以 $n!$ 再當係數的生成函數，用在計順序的排列 | dm.count.genfunc

## 數論
- divides | divisible; divisor | 整除 |  | $a\mid b$ 是「$a$ 整除 $b$」，方向別看反 | dm.number.number
- greatest common divisor | GCD; gcd | 最大公因數 | 陸：最大公約數 | 同時整除兩數的最大正整數 | dm.number.number
- relatively prime | coprime | 互質 | 陸：互素 | 最大公因數是 1 | dm.number.number
- congruence | congruent; modulo; mod | 同餘 |  | 除以 $n$ 的餘數相同，$a\equiv b\pmod n$ | dm.number.number
- Euclidean algorithm |  | 輾轉相除法 | 歐幾里得演算法 |  | dm.number.number
- modular inverse | multiplicative inverse; inverse modulo | 模反元素 | 模逆元 |  | dm.number.number
- Chinese remainder theorem | CRT | 中國餘數定理 | 中國剩餘定理 |  | dm.number.number
- Fermat's little theorem |  | 費馬小定理 |  |  | dm.number.number
- Euler's totient function | Euler phi function; Euler's phi function | 歐拉函數 | 尤拉函數 | $\phi(n)$：1 到 $n$ 之中和 $n$ 互質的數有幾個 | dm.number.number

## 圖論
- simple graph |  | 簡單圖 |  |  | dm.graph.basic
- degree | valence | 度數 | 分支度 | 接了幾條邊，自環算兩次；全部加起來是邊數的兩倍 | dm.graph.basic
- handshaking theorem | handshaking lemma | 握手定理 | 握手引理 | 所有頂點度數總和等於邊數的兩倍 | dm.graph.basic
- complete graph |  | 完全圖 | 完全圖形 | 任兩個頂點之間都有邊，$K_n$ 有 $\binom n2$ 條邊 | dm.graph.basic
- incidence matrix |  | 關聯矩陣 | 接合矩陣 | 列是頂點、行是邊，記頂點是不是這條邊的端點 | dm.graph.basic
- isomorphic | isomorphism; graph isomorphism | 同構 | 同構圖 |  | dm.graph.isomorphism
- complement graph | complementary graph | 補圖 |  | 原圖有的邊拿掉、沒有的邊補上 | dm.graph.isomorphism
- connected | connected graph | 連通 | 連通圖 |  | dm.graph.connectivity
- cut vertex | articulation point; cut point | 割點 | 關節點; 切點 |  | dm.graph.connectivity
- bridge | cut edge | 橋 | 割邊 |  | dm.graph.connectivity
- bipartite graph |  | 二分圖 | 二部圖 |  | dm.graph.bipartite
- cycle | circuit | 環 | 迴路; 圈 | 繞回起點、中間頂點不重複的路徑 | dm.graph.path
- Euler circuit | Eulerian circuit; Euler tour | 歐拉迴路 | 尤拉迴路 |  | dm.graph.path
- Euler path | Eulerian path; Euler trail | 歐拉路徑 | 尤拉路徑 | 每條「邊」剛好走一次，不必回到起點，就是一筆畫 | dm.graph.path
- Hamiltonian cycle | Hamilton circuit; Hamiltonian circuit; Hamilton cycle | 漢米爾頓迴路 | 哈密頓迴路 |  | dm.graph.path
- Hamiltonian path | Hamilton path | 漢米爾頓路徑 | 哈密頓路徑 |  | dm.graph.path
- planar graph | planar | 平面圖 | 可平面圖 |  | dm.graph.planar
- face | region | 面 | 區域 |  | dm.graph.planar
- Euler's formula |  | 歐拉公式 | 尤拉公式 |  | dm.graph.planar
- chromatic number |  | 著色數 | 色數 | 相鄰頂點不同色，最少需要幾種顏色 | dm.graph.planar
- subgraph | | 子圖 | | 從原圖取一部分頂點和邊；induced 的要保留選中頂點間所有的邊 | dm.graph.basic
## 代數與自動機
- group |  | 群 |  | 滿足封閉性、結合律、單位元素、反元素的運算系統 | dm.algebra.algebra
- ring |  | 環 |  | 有加法和乘法、符合分配律的代數結構 | dm.algebra.algebra
- Boolean algebra |  | 布林代數 | 陸：布爾代數 | 有且、或、補三種運算的系統；最小的例子只有 0 和 1 | dm.algebra.algebra
- finite automaton | finite-state machine; finite automata | 有限自動機 | 有限狀態機 | 只有有限個狀態的機器；分 DFA 和 NFA，能力相同 | dm.lang.automata
- regular expression |  | 正規表示式 | 正規運算式; 陸：正則表達式 | 用連接、聯集、星號描述字串樣式的寫法 | dm.lang.automata
