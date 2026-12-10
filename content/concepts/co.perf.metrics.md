---
topic: co.perf.metrics
---

## 核心觀念

- 同一工作可用執行時間衡量效能。若比較中央處理器（Central Processing Unit，CPU）本身，採處理器執行時間。若比較使用者等待多久，採實際經過時間，效能（performance）定義為執行時間的倒數。僅比較時脈頻率（clock rate）、每指令時脈週期數（Cycles Per Instruction，CPI）或每秒百萬指令數（Million Instructions Per Second，MIPS）皆可能誤導，因為三者彼此牽制（例如不同編譯器或指令集架構會同時改變指令數與 CPI）。
- 效能經典鐵三角方程式連結了指令數（Instruction Count，IC）、平均 CPI 與時脈週期時間（clock cycle time）：編譯器與演算法影響 IC 與 CPI，指令集架構（Instruction Set Architecture，ISA）影響三者，硬體微架構與製程影響 CPI 與時脈頻率。
- **Amdahl 定律（Amdahl's Law）**刻畫局部改良（或平行化）的整體加速上限：若程式中僅有比例 $f$ 的執行時間可受惠於加速 $s$ 倍，其餘 $(1 - f)$ 的循序／不可加速部分永遠無法縮短，故即使 $s \to \infty$，若 $f<1$，整體最大加速比仍受限於 $\frac{1}{1 - f}$。此即「讓常見情況變快（make the common case fast）」原則的數學基礎。
- 現代處理器無法持續單純拉高時脈頻率，主要受制於兩大物理與架構瓶頸：**功耗牆（power wall，動態功耗隨電壓平方與頻率上升，散熱與漏電達極限）**以及**記憶體牆（memory wall，處理器速度成長遠快於動態隨機存取記憶體存取延遲縮短，且深管線造成控制與資料危障使 CPI 惡化）**；這促使架構轉向多核心平行、分支預測與多級快取階層設計。
- 評比多組基準程式（benchmark）的綜合效能時，算術平均適用於總執行時間，各次處理的工作量相同時，總工作量除以總時間等於各次速率的調和平均，**幾何平均（geometric mean）**則常用於正規化加速比，因其對基準機器選擇具有比例不變性。

## 必背公式與結論

- CPU 效能核心公式（$IC_i$ 是第 $i$ 類指令數，$\mathrm{CPI}_i$ 是該類平均週期數。令 $IC$ 為動態執行指令數，$T_c$ 為時脈週期時間（秒／週期），$f_{\text{clk}}=1/T_c$ 為時脈頻率（Hz，即週期／秒））：
  $$\text{CPU Time} = IC \times \text{CPI} \times T_c = \frac{IC \times \text{CPI}}{f_{\text{clk}}}$$
  $$\text{平均 CPI} = \sum_{i} \left(\frac{IC_i}{IC}\right) \times \text{CPI}_i = \frac{\text{總時脈週期數}}{IC}, \qquad \text{IPC} = \frac{1}{\text{CPI}}$$
  $$\text{MIPS} = \frac{IC}{\text{CPU Time} \times 10^6} = \frac{f_{\text{clk}}}{\text{CPI} \times 10^6}$$
- 每週期指令數（Instructions Per Cycle，IPC）與平均 CPI 互為倒數，須取同一區間的指令數與週期數。
- 加速比（Speedup）定義：
  $$\text{Speedup} = \frac{\text{Performance}_{\text{new}}}{\text{Performance}_{\text{old}}} = \frac{\text{Time}_{\text{old}}}{\text{Time}_{\text{new}}}$$
- **Amdahl 定律**（$f\in[0,1]$ 是原始時間中可改良的比例，$s>0$ 是該部分的加速倍數，$T_{\text{old}},T_{\text{new}}$ 是同一工作的原始與改善後總時間）：
  $$T_{\text{new}} = T_{\text{old}} \left[(1 - f) + \frac{f}{s}\right] \implies \text{Speedup} = \frac{1}{(1 - f) + \frac{f}{s}}$$
  若 $f<1$，整體加速比上限為 $1/(1-f)$。$f=1$ 時，整體加速比為 $s$。
  - 多核心平行化（$p$ 核心，可平行時間比例 $f$）：忽略平行化開銷且完美分攤時，理想加速比為 $\frac{1}{(1 - f) + f / p}$。
- 動態功耗（dynamic power）與異質大小核平均功耗：
  $$P_{\text{dynamic}} = \alpha C V^2 f_{\text{clk}}$$
  （其中 $\alpha$ 為活動因子、$C$ 為負載電容、$V$ 為供應電壓、$f_{\text{clk}}$ 為頻率）；大小核在各段以功率 $P_i$ 執行 $T_i$ 時間，耗能加總為 $\sum_i P_iT_i$。平均功耗分母是實際經過時間。各段串接且無空檔時，才等於 $\sum_i T_i$。

### 完整例題

某程式執行 $10^6$ 道指令，時脈為 $2$ GHz。其中 $60\%$ 的運算指令每道用 $1$ 週期，$40\%$ 的記憶體指令每道用 $3$ 週期。改良將後者平均週期減半，頻率和指令數都不變。求改善前後執行時間與整體加速比。

1. **先算原始週期數。** 平均每道指令週期為 $0.6(1)+0.4(3)=1.8$。總共 $1.8\times 10^6$ 週期，除以 $2\times10^9$ 週期／秒，得 $0.9$ 毫秒。
2. **更換改良部分的成本。** 記憶體類的平均週期降為 $1.5$，新平均為 $0.6(1)+0.4(1.5)=1.2$。同法求得 $0.6$ 毫秒，整體加速 **$0.9/0.6=1.5$ 倍**。
3. **以 Amdahl 定律檢查。** 改良前記憶體類占總週期的 $0.4(3)/1.8=2/3$。把這部分加速兩倍，總時間比例為 $(1-2/3)+(2/3)/2=2/3$，加速比仍是 $3/2$。

## 易混淆

- Amdahl 定律中的比例 $f$ 指的是「**原始執行時間占比**」和「**指令數占比**」的差別在：若不同指令類型的 CPI 不同，某類指令佔總指令數 $20\%$ 並不代表佔總執行時間 $20\%$！代入 Amdahl 定律的 $f$ 必須是該類指令消耗的**週期數（或執行時間）佔原總週期數的比例**，直接代指令數比例必算錯。
- 「MIPS 較高」和「執行時間較短」的差別在：MIPS 只看每秒跑幾百萬道指令，忽略了不同機器或編譯器完成同一個工作所需的總指令數 $IC$；若編譯器插入大量簡單的快速指令，雖可讓平均 CPI 下降、MIPS 飆高，卻因 $IC$ 暴增導致實際 CPU 執行時間變長。
- 「每週期指令數（IPC）」和「每指令週期數（CPI）」的差別在：兩者互為倒數（$\text{IPC} = 1/\text{CPI}$）；若時脈頻率與總指令數相同，較小的 CPI 意味著較短的執行時間。另外管線停頓與快取失誤會使 CPI 增加、IPC 下降。
- Amdahl 定律和 Gustafson 定律的差別在：Amdahl 定律假設**問題總規模固定**，循序時間不變，加速比隨核心數在 $f<1$ 時有上界 $\frac{1}{1-f}$；Gustafson 定律則假設**平行執行時間固定，隨核心數增加可平行部分的工作量**，此時放大後的可平行部分隨核心數線性成長，給出擴展加速比 $S(p)=1-\beta+\beta p$，其中 $\beta$ 是擴大規模後在 $p$ 核上量到的平行部分時間比例。

## 考前速查

- **由指令組合與各類 CPI 求平均 CPI、執行時間與改善後加速比**　先算出原平均 $\text{CPI}_{\text{old}} = \sum p_i \cdot \text{CPI}_i$（$p_i$ 為各類指令占比）；改善某類指令（如 Load）的 CPI 為新值後直接重算 $\text{CPI}_{\text{new}}$；若 IC 與時脈不變，整體加速比就是 $\text{CPI}_{\text{old}} / \text{CPI}_{\text{new}}$；若題目反問「要達目標加速比 $S$，Load 的 CPI 需降到多少」，令 $\text{CPI}_{\text{new}} = \text{CPI}_{\text{old}} / S$ 解線性方程式即可（若解出負數或低於硬體下限代表不可能達成）。
- **管線加深或更換編譯器後的時脈需求計算**　寫出 $\frac{IC_1 \cdot \text{CPI}_1}{f_1} = \frac{IC_2 \cdot \text{CPI}_2}{f_2}$（或加上目標加速比倍數），直接代數消去共同項求解所需新時脈頻率 $f_2$，切記核對 GHz 與 MHz 單位換算。
- **Amdahl 定律正算與反推（求最大核心效益或容許循序比例）**　正算直接代 $S = \frac{1}{(1-f) + f/s}$；反推「$p>1$ 核要達至少達到目標加速比 $S_{\text{target}}$ 最多容許多少循序比例 $x = 1 - f$」時，改寫公式為 $S_{\text{target}} = \frac{1}{x + (1-x)/p}$，移項得 $x\le \frac{1/S_{\text{target}}-1/p}{1-1/p}$。若 $S_{\text{target}}>p$，此模型下無法達成。
- **異質多核（大小核）平均功耗計算**　分別算出程式在大核執行時間 $T_{\text{big}}$ 與小核執行時間 $T_{\text{little}}$（注意兩者是否串行執行還是並行重疊），再算總能量 $E = P_{\text{big}} T_{\text{big}} + P_{\text{little}} T_{\text{little}}$（含待機功耗若有指定），除以總完工時間 $T_{\text{total}}$ 即得平均功耗。
