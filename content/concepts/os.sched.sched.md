---
topic: os.sched.sched
---

## 核心觀念

- 中央處理器（Central Processing Unit，CPU）排程決定就緒佇列（ready queue）中哪個行程取得 CPU；**分派器（dispatcher）**負責將控制權真正交給排程器選中的行程（包含切換上下文、切換至使用者模式並跳回該行程的程式計數器），此過程的耗時稱為**分派延遲（dispatch latency）**。
- 排程分為**非搶占式（non-preemptive）**與**搶占式（preemptive）**：非搶占式僅在行程從執行轉為等待（如發起輸入輸出（Input/Output，I/O））或終止時重排；搶占式額外可在行程由執行轉回就緒（如時間片到期中斷）或由等待轉為就緒（如 I/O 完成喚醒更高優先權行程）時立刻剝奪目前執行中行程的 CPU。
- 常見排程演算法包含：先來先服務（First-Come, First-Served，FCFS）、最短工作優先（Shortest-Job-First，SJF）、最短剩餘時間優先（Shortest-Remaining-Time-First，SRTF，即 SJF 的搶占版）、輪流排程（Round-Robin，RR）、優先權排程（Priority Scheduling）與多層回饋佇列（Multilevel Feedback Queue，MLFQ）。
- **互動式（interactive）系統**最重視低**回應時間（response time）**（故常採 RR 或優先給 I/O 密集型行程高優先權）；讓 I/O 密集型（I/O-bound）行程優先執行可使其迅速發起下一輪 I/O 裝置作業，維持 CPU 與 I/O 裝置高度重疊並行；MLFQ 可在行程用完該層配額後降級，再藉定期升級減少飢餓。採累計配額時，主動讓出也不會重置配額。
- **優先權反轉（priority inversion）**發生於高優先權行程等待低優先權行程持有的鎖，若低優先權行程又被中優先權行程搶占，可能使高優先權行程長期延遲；標準解法為**優先權繼承協定（priority inheritance protocol）**（持有鎖的低優先權行程暫時繼承等待者的最高優先權）。

## 必背公式與結論

- 三大時間評估指標定義（對每個行程 $P_i$）：
  - **周轉時間（turnaround time）**：行程從提交（到達）到完全結束的總時間
    $$\text{Turnaround}_i = \text{Completion}_i - \text{Arrival}_i$$
  - **等待時間（waiting time）**：行程在**就緒佇列**中等待 CPU 的累計總時間。若就緒等待、執行及阻塞三種時間完整涵蓋周轉時間，可用下式。I/O 時間含排隊及裝置服務時間
    $$\text{Waiting}_i = \text{Turnaround}_i - \text{Total CPU Burst}_i - \text{Total I/O Time}_i$$
  - **回應時間（response time）**：行程從提交到達至**第一次**取得 CPU 開始回應的時間
    $$\text{Response}_i = \text{First Start}_i - \text{Arrival}_i$$
- 下一次 CPU 爆發時間（CPU burst）預測的指數平均公式（$t_n$ 為第 $n$ 次實際長度，$\tau_n$ 為第 $n$ 次預測值，$\alpha \in [0, 1]$）：
  $$\tau_{n+1} = \alpha t_n + (1 - \alpha) \tau_n$$
- 經典 CPU 排程比較。最佳性欄以單核心、每個工作一段已知運算時間且忽略搶占開銷為前提：

| 演算法 | 搶占性 | 平均等待時間是否最佳 | 飢餓（Starvation） | 典型問題／備註 |
| :--- | :---: | :---: | :---: | :--- |
| FCFS | 非搶占 | 否 | 無 | **護航效應（convoy effect）**：短行程卡在長 CPU 行程後面 |
| SJF | 非搶占 | **是**（對給定的一組行程，平均等待時間最小；行程先後到達時，要搶占式的 SRTF 才保證最小） | **有**（長工作可能永被短工作插隊） | 需預知 CPU burst 長度 |
| SRTF | 搶占 | **是**（對任意到達時間皆最小化平均等待與平均周轉時間） | **有** | 切換開銷較 SJF 高 |
| RR（時間片 $q$） | 搶占 | 否（平均周轉通常較長） | 無 | 回應時間佳；$q \to \infty$ 退化為 FCFS，$q$ 過小上下文切換過重 |
| 優先權排程 | 皆可 | 否 | **有** | 以**老化（aging）**隨等待時間調升優先權解飢餓 |

## 易混淆

- 「等待時間（waiting time）」和「I/O 阻塞時間」在含 I/O 排程題中的差別在：排程的等待時間**只計算行程在就緒佇列等待 CPU 的時間**，行程在 I/O 裝置執行讀寫的期間處於等待（blocked）狀態而非就緒佇列，絕不可計入 CPU 排程等待時間。
- 非搶占式 SJF 和搶占式 SRTF 飢餓與最佳性的差別在：**兩者皆可能造成長行程飢餓**（只要不斷有短工作到達，非搶占 SJF 一樣可能永遠不選長工作）；此外當行程**不同時間到達**時，非搶占 SJF 並非最佳（已啟動的長工作會擋住稍晚到達的超短工作），在單核心、單一運算段且無搶占開銷的模型中，SRTF 對任意到達時刻皆可最小化平均等待時間。
- 時間片 $q$ 極大與極小時 RR 的退化差異：當時間片 $q$ 遠大於所有行程的 CPU burst 時，RR 完全退化為 FCFS；當 $q$ 過小時，上下文切換（context switch）開銷會佔去大部分 CPU 時間反而拖慢整體吞吐量（實務原則是讓約 $80\%$ 的 CPU burst 短於 $q$）。
- 「行程競爭範圍（process-contention scope，PCS）」和「系統競爭範圍（system-contention scope，SCS）」的差別在：PCS 是使用者層級執行緒庫在**同一行程內**競爭輕量級行程（Lightweight Process，LWP），多見於多對一與多對多模型；SCS 是作業系統核心在**全系統所有核心執行緒間**競爭實體 CPU，一對一模型（如 Linux、Windows）皆採 SCS。

## 考前速查

- **手算 FCFS／SJF／SRTF／RR 平均等待時間與平均周轉時間（含不同到達時間與多段 CPU+I/O）**　強烈建議先畫出精確的**甘特圖（Gantt chart）**並標上每次事件時間點；遇到 RR 務必特別注意「同一時間點，剛用完時間片被換下的行程」與「新到達（或剛完成 I/O）的行程」誰先入就緒佇列（通常依題目約定，若題目未指定，先寫明採用哪一種平手規則，作答時明確寫出平手規則）；畫完甘特圖後，對每個行程先累加就緒佇列中的等候區間，並用 $\text{Turnaround} = \text{Completion} - \text{Arrival}$ 與 $\text{Waiting} = \text{Turnaround} - \text{Total CPU} - \text{Total I/O}$ 驗算。第二式的 I/O 時間須含裝置排隊，且無其他狀態時間。
- **分析含 I/O 的兩段式 CPU burst（SRTF 或 RR）**　同時維護「就緒佇列」與「I/O 完成時間清單」；若 I/O 不用排隊，行程結束第一段 CPU burst 時，計算其 I/O 結束時刻 $t_{\text{now}} + t_{\text{IO}}$，並在該時刻將其第二段 CPU burst 視為新到達事件放回就緒佇列（若是 SRTF，此刻須立刻與正在執行行程的剩餘時間比較決定是否搶占）。
- **追蹤多層回饋佇列**　先寫出每層時間片、總配額與升級規則，維護各層就緒佇列。每次選最高非空層的隊首，記錄它已耗用的配額，依規則處理降級、阻塞喚醒和定期升級。最後由時序圖核對各行程首次取得處理器的時間。
- **比較含切換成本的候選排程**　從每個任務的到達時刻開始，逐一畫出可行順序，標出等待、執行與跨佇列切換。切換耗時為 $c$ 時，要把每次切換各加 $c$，取最後工作完成時刻最小的排法。若要證明全域最優，須涵蓋所有可能改善結果的候選順序。
