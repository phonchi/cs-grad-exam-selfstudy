---
topic: net.transport.tcp_udp
---

## 核心觀念

- **傳輸層的角色（Kurose & Ross 第 3 章）**：傳輸層在運行於不同端系統的**應用程式行程（processes）之間**提供邏輯通訊，並以連接埠號（port number）實現**多工（multiplexing）與解多工（demultiplexing）**。
- **使用者資料報協定（User Datagram Protocol，UDP）**：極簡、無連線（connectionless）的傳輸層協定，提供多工／解多工，並支援以校驗和（checksum）偵測錯誤。UDP 標頭僅固定 $8$ 位元組，無連線建立延遲、無連線狀態、無流量與壅塞控制，適合對延遲敏感或可容忍少量遺失的應用（如 DNS、SNMP、即時影音）。未與遠端配對的 UDP 通訊端通常依**二元組** `(目的 IP, 目的連接埠)` 進行解多工。
- **傳輸控制協定（Transmission Control Protocol，TCP）**：連線導向（connection-oriented）、全雙工（full-duplex）、點對點（point-to-point）的**可靠位元組串流（reliable byte stream）**協定。TCP 透過序號（sequence number）、累計確認（cumulative acknowledgment，ACK，確認號代表下一個期望收到的位元組序號）、逾時重傳、快速重傳（經典 Reno 的快速重傳由三個重複 ACK 觸發）、接收視窗（`rwnd`）流量控制與壅塞視窗（`cwnd`）壅塞控制，提供可靠、依序且受控的資料傳輸。已建立的 TCP 連線以**四元組** `(來源 IP, 來源連接埠, 目的 IP, 目的連接埠)` 進行解多工。
- **TCP 與 UDP 皆「不」提供的服務**：因為底層網際網路協定（IP）是盡力而為（best-effort）模型，無論 TCP 或 UDP **皆無法提供頻寬（吞吐量）保證、延遲（時序）保證或內建加密安全性**。
- **連接埠號（Port Number）與分配範圍**：連接埠號為 $16$ 位元無號整數（$0 \sim 65{,}535$）。$0 \sim 1023$ 為**熟知連接埠（Well-Known Ports）**，保留給標準伺服器服務（如 FTP 21、SSH 22、Telnet 23、SMTP 25、DNS 53、HTTP 80、HTTPS 443）；依網際網路號碼分配局（IANA）分類，$1024 \sim 49{,}151$ 為使用者埠，$49{,}152 \sim 65{,}535$ 為動態／私有埠。暫時來源埠的實際候選範圍由作業系統設定。
- **TCP 三向交握（Three-Way Handshake）**。$x$ 和 $y$ 分別是用戶端與伺服器的初始序號。`seq` 是序號欄，`ack` 是確認號欄，`SYN` 表示同步序號，`ACK` 旗標表示確認號有效。`SYN` 消耗一個序號，純確認本身不消耗序號。
  1. 用戶端送出 `SYN=1, seq=x`；
  2. 伺服器配置緩衝區並回傳 `SYN=1, ACK=1, seq=y, ack=x+1`；
  3. 用戶端回傳 `ACK=1, seq=x+1, ack=y+1`（此段起可攜帶應用資料）。
  之所以需要「三向」而非兩向，是為了：(1) **確認雙向通訊能力與同步雙方初始序號（Initial Sequence Number，ISN）**；(2) **避免把延遲抵達的舊 SYN 誤認成新連線**（伺服器收到確認其初始序號的 ACK 才完成交握）。

## 必背公式與結論

- TCP 與 UDP 核心服務特性比較表（依 Kurose & Ross 第 2、3 章）：

| 服務項目／特性 | UDP | TCP |
| :--- | :---: | :---: |
| 連線導向（connection-oriented） | 否（無交握） | **是**（三向交握建立；正常關閉會分別關閉兩個方向，FIN 結束旗標與 ACK 確認旗標可合併） |
| 可靠資料傳輸（reliable data transfer） | 否 | **是**（序號、ACK、重傳） |
| 流量控制（flow control） | 否 | **是**（接收視窗 `rwnd`） |
| 壅塞控制（congestion control） | 否 | **是**（壅塞視窗 `cwnd`） |
| 頻寬保證（bandwidth guarantee） | **否** | **否** |
| 延遲保證（delay guarantee） | **否** | **否** |
| 解多工識別依據 | 未配對遠端的通訊端通常看目的 IP、目的埠 | 四元組（來源／目的 IP 與埠） |
| 標頭基本大小 | 固定 $8$ 位元組 | $20$ 位元組（不含選項） |

- **TCP 流量控制與壅塞控制核心限制**：
  - 簡化傳送模型中，令 `cwnd` 為傳送端的壅塞視窗，`rwnd` 為接收端通告的接收視窗，`FlightSize` 為已送出但尚未累計確認的位元組數，可再送的新資料量至多為 $\max(0,\min(\text{cwnd},\text{rwnd})-\text{FlightSize})$ 位元組。
  - 經典 TCP Reno 壅塞控制狀態轉換（設傳送端的最大區段資料大小（Sender Maximum Segment Size）為 $\text{MSS}$，慢啟動門檻為 $\text{ssthresh}$，往返時間（Round-Trip Time）為 $\text{RTT}$）：
    - **慢啟動（Slow Start）**：每個確認新資料的 ACK 可增加至多 $1\ \text{MSS}$；每段均確認且有資料可送的理想情況下，每個 RTT 約加倍。`cwnd` 大於 `ssthresh` 時採壅塞避免，兩者相等時可採任一模式。
    - **壅塞避免（Congestion Avoidance）**：每輪 RTT 約增加 $1\ \text{MSS}$（加法遞增、乘法遞減機制 Additive Increase, Multiplicative Decrease，AIMD 的加法遞增階段）。
    - **逾時（Timeout）**：以 `max(FlightSize / 2, 2 MSS)` 為新門檻的上限，`cwnd` 重置為 $1\ \text{MSS}$，重回慢啟動。
    - **收到 $3$ 個重複 ACK（3 duplicate ACKs）**：TCP Reno 以 `max(FlightSize / 2, 2 MSS)` 為新門檻的上限，`cwnd = ssthresh + 3 MSS` 並進入快速回復（Fast Recovery）；TCP Tahoe 則直接把 `cwnd` 歸 $1\ \text{MSS}$。
- **必背熟知連接埠號**：FTP `21`（主動資料來源預設 `20`）、SSH `22`、Telnet `23`、SMTP `25`、DNS `53`、HTTP `80`、POP3 `110`、IMAP `143`、SNMP `161/162`、HTTPS `443`。

## 易混淆

- **「TCP 提供可靠傳輸」與「TCP 提供頻寬／延遲保證」的差別**：TCP 提供依序、去重的可靠位元組串流，無法繼續傳輸時可回報連線錯誤，但**完全不保證**最低頻寬或最大延遲；遭遇封包遺失重傳與壅塞降速時，延遲反而拉長、速率反而下降。
- **「用戶端來源連接埠」與「伺服器監聽連接埠」的差別**：用戶端瀏覽網頁時，封包的**目的連接埠**是熟知埠 `80`（或 `443`），而本機自動選用的來源埠取決於系統設定及本機是否保留該埠。採用 `1024–65535` 規則且 `1625` 在本機可用時，才可分到該埠。
- **「流量控制（flow control）」與「壅塞控制（congestion control）」的差別**：流量控制是端對端速度匹配，透過接收端通告的 `rwnd` 避免接收緩衝區溢位；壅塞控制則是避免整個網路路由器佇列過載，由傳送端依壅塞訊號調整 `cwnd`。
- **「兩向交握為何不足以建立 TCP 連線」**：若只有兩向交握（`SYN` $\to$ `SYN-ACK`），當網路上延遲送達的舊 `SYN` 抵達伺服器時，伺服器可能將舊請求當成新連線；加上第三次 `ACK`（確認伺服器自己的 ISN），可確認用戶端已收到伺服器的序號，才算完成交握。

## 考前速查

- **UDP vs TCP 特性比較表（V / X 或簡答列舉差異）**　牢記口訣「可靠、連線、流控、壅塞控制：TCP 有、UDP 無；頻寬保證、延遲保證：兩者皆無」。列舉差異時可優先寫：連線導向（三向交握）、可靠傳輸（序號／確認／重傳）、流量與壅塞控制。
- **辨識熟知連接埠與合法用戶端來源連接埠**　背熟 SSH(22)、FTP(21；主動資料來源預設 20)、Telnet(23)、SMTP(25)、DNS(53)、HTTP(80)、HTTPS(443)；若問「用戶端發起連線可分配之埠號」，先依題目或作業系統設定判定暫時埠候選範圍，再排除本機占用或保留的埠。
- **簡答為何 TCP 需要三向交握**　答題務必寫齊三點：(1) 雙向確認彼此具備傳送與接收能力；(2) 協商並同步雙方的初始序號（ISN）；(3) 防止網路延遲的過期重複 `SYN` 造成誤建連線與資源浪費。
