---
id: net.transport.tcp_udp-2
topic: net.transport.tcp_udp
source: 國立臺北科技大學 109 學年度 碩士班招生考試 計算機概論 第 10(2) 題（4 分）
---

## 題目

請比較使用者資料報協定（User Datagram Protocol，UDP）與傳輸控制協定（Transmission Control Protocol，TCP）兩種傳輸層協定在下列四項服務特性上的支援情形（請以 **V** 表示「支援／有提供」，以 **X** 表示「不支援／未提供」）：

- (a) 可靠資料傳輸（reliable data transfer）
- (b) 流量控制與壅塞控制（flow and congestion control）
- (c) 頻寬保證（bandwidth guarantee）
- (d) 延遲保證（delay guarantee）

## 解答

依據 Kurose & Ross《Computer Networking: A Top-Down Approach》第 2 章與第 3 章對網際網路傳輸層服務模型的分析，網際網路底層的網際網路協定（Internet Protocol，IP）採用「盡力而為（best-effort）」交付模型，不對封包遺失、頻寬或延遲做任何承諾。建立在 IP 之上的 UDP 與 TCP 服務能力比較如下：

1. **(a) 可靠資料傳輸（reliable data transfer）**：
   - **UDP：X（不支援）**。UDP 為極簡無連線協定，不建立連線、無序號、無確認機制（Acknowledgment，ACK）亦無重傳機制，封包可能遺失、重複或亂序送達。
   - **TCP：V（支援）**。TCP 透過位元組序號（sequence numbers）、累計確認（cumulative acknowledgments）、逾時重傳（timeout retransmission）與快速重傳（fast retransmit）等機制，在連線正常運作時向應用層提供依序、去重的可靠位元組串流。若連線失敗，TCP 仍可向應用程式回報錯誤。

2. **(b) 流量控制與壅塞控制（flow and congestion control）**：
   - **UDP：X（不支援）**。UDP 協定本身沒有依據接收端緩衝區調整傳送量的流量控制，也沒有壅塞控制。使用 UDP 的應用程式或上層協定可以自行提供這些機制。
   - **TCP：V（支援）**。TCP 透過接收視窗（receive window，`rwnd`）實施端對端流量控制（避免淹沒接收端緩衝區），並透過壅塞視窗（congestion window，`cwnd`）與慢啟動（slow start）、壅塞避免（congestion avoidance）及快速回復（fast recovery）等機制實施壅塞控制。

3. **(c) 頻寬保證（bandwidth guarantee）**：
   - **UDP：X（不支援）**。底層網路不為 UDP 保留頻寬，實際可達吞吐量隨網路競爭狀況變動。
   - **TCP：X（不支援）**。雖然 TCP 具備壅塞控制以追求公平分享頻寬，但 TCP **無法向應用程式保證最低傳輸速率（吞吐量保證）**；當網路高度壅塞時，TCP 甚至會大幅縮減傳送速率。

4. **(d) 延遲保證（delay guarantee）**：
   - **UDP：X（不支援）**。封包在路由器排隊與路由過程中仍可能承受任意長度的延遲或抖動（jitter）。
   - **TCP：X（不支援）**。TCP 無法保證封包在固定時限內送達；相反地，TCP 的重傳機制與依序交付（head-of-line blocking）在封包遺失時反而會增加端對端延遲。

整理比較表如下：

| 服務項目 | UDP | TCP |
| :--- | :---: | :---: |
| (a) 可靠資料傳輸（reliable data transfer） | X | V |
| (b) 流量控制與壅塞控制（flow and congestion control） | X | V |
| (c) 頻寬保證（bandwidth guarantee） | X | X |
| (d) 延遲保證（delay guarantee） | X | X |

## 答案

| 項目 | (a) 可靠資料傳輸 | (b) 流量控制與壅塞控制 | (c) 頻寬保證 | (d) 延遲保證 |
| :---: | :---: | :---: | :---: | :---: |
| **UDP** | X | X | X | X |
| **TCP** | V | V | X | X |

## 常見錯誤

- **誤以為 TCP 提供頻寬保證或延遲保證**：因為 TCP 標榜「可靠傳輸」且具備流量／壅塞控制，考生常誤勾 TCP 在 (c) 或 (d) 為 V。事實上，Kurose & Ross 特別強調網際網路的 TCP 與 UDP **皆不提供**吞吐量（頻寬）保證、時序（延遲）保證與安全性（安全性須仰賴上層傳輸層安全協定（Transport Layer Security，TLS）等機制）。
- **誤以為即時影音愛用 UDP 是因為 UDP 提供延遲保證**：即時語音或串流應用常偏好 UDP，是因為 UDP 不會因壅塞控制降速或重傳卡住畫面，而非因為 UDP 能「保證」延遲上限。
- **混淆流量控制與壅塞控制**：流量控制保護的是**接收端緩衝區**不溢位（由 `rwnd` 控制），壅塞控制根據**網路壅塞的訊號**調節傳送量（由 `cwnd` 控制），兩者皆為 TCP 提供、UDP 不提供。
