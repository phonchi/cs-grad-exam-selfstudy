---
topic: net.link.ethernet
---

## 核心觀念

- **媒體存取控制（Media Access Control，MAC）位址與乙太網路（Ethernet）**：乙太網路介面使用 **$48$ 位元（$6$ 位元組）**實體 MAC 位址（例如 `1A:2F:BB:76:09:AD`），可為全球管理或本地管理，屬於平面（flat）結構、不隨主機搬遷至不同子網路而改變（相對於由子網路前綴決定位置的網際網路協定（Internet Protocol，IP）位址）。乙太網路廣播位址為全 `1` 的 `FF:FF:FF:FF:FF:FF`。
- **位址解析協定（Address Resolution Protocol，ARP，Kurose & Ross 第 6 章）**：ARP 負責將**同一子網路（廣播網域）內**的 $32$ 位元 IPv4 位址解析為對應的 $48$ 位元 MAC 位址。
  - 使用 ARP 的主機與路由器通常維護一張暫存的 **ARP 表（ARP table）**，記錄 `<IP 位址, MAC 位址, 快取存活時間（Time to Live，TTL）>`，快取期限依實作及設定而異。
  - 當找不到目的 IP 對應的 MAC 位址時，發送端送出一個**ARP 請求（ARP query/request）**，封裝在目的 MAC 為 `FF:FF:FF:FF:FF:FF` 的**廣播訊框**中；區域網路內所有節點皆會收到，通常由擁有目標位址的介面以**單播（unicast）**回傳 **ARP 回覆（ARP reply）**。
- **跨網路（跨子網路）封包傳送規則**：當主機 A 要傳送封包給**不同子網路**的主機 B 時，假設沿途沒有網路位址轉換且使用乙太網路，封包內**網路層的來源／目的 IP 位址全程維持不變（始終是 A 與 B 的 IP）**，但**資料鏈路層的來源／目的 MAC 位址每一跳都會替換**：
  1. 主機 A 透過 ARP 取得**路由表選出的下一跳介面的 MAC 位址**，將訊框目的 MAC 設為路由器介面 MAC（而非遠端主機 B 的 MAC！）。
  2. 路由器收到後拆開鏈路層訊框，查轉發表決定下一跳，並重新封裝新的鏈路層訊框（來源 MAC 改為路由器輸出介面 MAC、目的 MAC 改為下一跳路由器或最終主機 B 的 MAC）。
- **乙太網路交換器（Ethernet Switch）**：運作於資料鏈路層（Layer 2），具**自學習（self-learning）**功能——依據進來訊框的**來源 MAC 位址**自動建立與更新交換表（switch table），並依據**目的 MAC 位址**選擇性轉送（若查無目的 MAC 則向同一虛擬區域網路（Virtual Local Area Network，VLAN）中除進入埠外具轉送資格的埠泛洪（flooding））；交換器隔離碰撞網域（collision domain），每個 VLAN 對應一個廣播網域（broadcast domain）。
- **ARP 欺騙攻擊（ARP Spoofing / ARP Cache Poisoning）**：ARP 訊息缺乏身分鑑別。若快取內的 IP 與 MAC 綁定遭竄改，後續訊框可能被導向錯誤介面，造成流量遭攔截或連線中斷。

## 必背公式與結論

- 鏈路層與網路層定址對照表：

| 比較項目 | MAC 位址（鏈路層） | IPv4 位址（網路層） |
| :--- | :--- | :--- |
| 長度 | **$48$ 位元（$6$ 位元組）** | **$32$ 位元（$4$ 位元組）** |
| 結構 | 平面（flat），可攜式（隨網卡走） | 階層式（hierarchical），隨所屬子網路改變 |
| 廣播位址 | `FF:FF:FF:FF:FF:FF` | 該子網路主機部全 `1`（或受限廣播 `255.255.255.255`） |
| 跨路由器轉送時 | 路由器於下一段乙太網路重新封裝 | 來源與目的 IP **維持不變**（假設未經網路位址轉換，Network Address Translation，NAT） |

- ARP 請求與回覆封包特徵對照：

| 欄位／屬性 | ARP 請求（Request / Query） | ARP 回覆（Reply） |
| :--- | :---: | :---: |
| 訊框傳輸模式 | 首次解析通常用廣播 | 通常用單播 |
| 訊框目的 MAC 位址 | `FF:FF:FF:FF:FF:FF` | 發起請求主機之 MAC 位址 |
| 是否能跨越路由器 | **否**（僅限單一區域網路／廣播網域） | **否** |

- 相關易同時入題之核心協定辨識：
  - **邊界閘道協定（Border Gateway Protocol，BGP）**：**自治系統（Autonomous System，AS）間**路由協定。內部 BGP（internal BGP，iBGP）在同一自治系統內散布 BGP 路由。
  - **網際網路控制訊息協定（Internet Control Message Protocol，ICMP）**：網路層錯誤回報與診斷協定（如 `ping`、`traceroute`）。
  - **網際網路協定安全性（Internet Protocol Security，IPsec）**：網路層加密與鑑別協定套件。

## 易混淆

- **「ARP 請求」與「ARP 回覆」的傳輸方式**：典型的首次解析以廣播訊框傳送請求，並以單播訊框回覆。已知候選 MAC 位址時，實作也可用單播請求驗證。
- **「跨子網路傳送時，目的 MAC 填入誰的位址」**：跨子網路傳送時，訊框的**目的 MAC 位址填的是路由表選出的下一跳路由器的 MAC 位址**，而非遠端目的主機的 MAC 位址（主機根本無法透過 ARP 跨路由器查到遠端子網主機的 MAC）。
- **「交換器自學習看來源 MAC，轉送看目的 MAC」**：交換器收到訊框時，是將**來源 MAC** 與進入埠號寫入交換表，再拿**目的 MAC** 去查表決定從哪個埠送出；切忌把來源與目的搞反。
- **「HTTP」與「HTTPS」的加密歸屬**：明文超文本傳輸協定（HTTP）本身不加密；將 HTTP 運行於傳輸層安全協定（Transport Layer Security，TLS）之上進行加密的是 **HTTPS**。

## 考前速查

- **簡答乙太網路 MAC 位址位元長度與 ARP 功能**　MAC 位址長度固定為 **$48$ 位元（$6$ 位元組）**；位址解析協定（ARP）在同一鏈路上將下一跳的已知 IPv4 位址解析為目標介面的 MAC 位址。
- **複選判斷混合網路協定敘述（BGP、HTTP/TLS、ARP、ARP 欺騙）**　逐項快篩：BGP 是自治系統間路由協定，iBGP 在自治系統內散布 BGP 路由；明文 HTTP 本身未採用 TLS（HTTPS 才採 TLS）；ARP 首次解析通常廣播請求；ARP 欺騙即把合法 IP 對應至錯誤／攻擊者的 MAC 位址（正確）。
- **辨識跨子網路封包封裝變化與協定配對（ARP、DNS、IPsec、ICMP）**　牢記口訣「**一般 IP 轉送保留來源與目的 IP 位址，下一段乙太網路使用該鏈路的 MAC 位址**」；配對協定用途時區分：DNS（網域 $\to$ IP）、ARP（IP $\to$ MAC）、ICMP（錯誤回報與診斷）、IPsec（網路層安全加密與鑑別）。
