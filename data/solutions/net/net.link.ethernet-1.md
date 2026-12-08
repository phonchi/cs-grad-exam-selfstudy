---
id: net.link.ethernet-1
topic: net.link.ethernet
source: 國立中央大學 111 學年度 碩士班考試入學試題 作業系統與計算機組織 第 18 題（5 分）
---

## 題目

關於各種網路協定的運作機制與安全性，下列哪些敘述正確？（複選題，選出所有正確選項）

- (a) 邊界閘道協定（Border Gateway Protocol，BGP）是一種自治系統（Autonomous System，AS）內（intra-AS）路由協定。
- (b) 超文本傳輸協定（Hypertext Transfer Protocol，HTTP）本身採用傳輸層安全協定（Transport Layer Security，TLS）來加密訊息。
- (c) 位址解析協定（Address Resolution Protocol，ARP）的查詢請求（request）是以乙太網路廣播（broadcast）訊框傳送。
- (d) 位址解析協定欺騙攻擊（ARP spoofing attack）是藉由將網際網路協定（Internet Protocol，IP）位址對應到錯誤的媒體存取控制（Media Access Control，MAC）位址來發動攻擊。
- (e) 以上皆非。

## 解答

依 Kurose & Ross《Computer Networking: A Top-Down Approach》第 5、6、8 章逐一檢驗各選項：

- **選項 (a) 錯誤**：
  - **邊界閘道協定（BGP）**是網際網路上各個自治系統（Autonomous System，AS）之間交換可達性資訊的標準**自治系統間（inter-AS）**路由協定。自治系統內也可用內部 BGP（iBGP）散布 BGP 路由資訊，並以 OSPF 等內部閘道協定提供內部可達性。
  - 常見的自治系統內（intra-AS）路由協定則是開放最短路徑優先協定（Open Shortest Path First，OSPF）與路由資訊協定（Routing Information Protocol，RIP）。

- **選項 (b) 錯誤**：
  - 標準的 **HTTP** 協定本身以明文（plaintext）傳輸訊息，**不具備加密功能**；若要以傳輸層安全協定（TLS）保護網頁通訊的機密性與完整性，須使用將 HTTP 運行於 TLS 之上的安全協定 **HTTPS（HTTP over TLS）**（預設連接埠 443，而非明文 HTTP 的連接埠 80）。

- **選項 (c) 正確**：
  - 在乙太網路（Ethernet）區域網路中，當主機欲查詢同一子網路內某個目的 IP 位址所對應的 MAC 位址時，會發送一個 **ARP 請求（ARP request）**。由於發送端尚不知道目標主機的 MAC 位址，該 ARP 請求會封裝在目的 MAC 位址為全 `1`（`FF:FF:FF:FF:FF:FF`）的**廣播訊框（broadcast frame）**中送出，由同一廣播網域內所有介面卡接收；通常由擁有該 IPv4 位址的介面以單播（unicast）回覆。

- **選項 (d) 正確**：
  - ARP 訊息本身缺乏身分鑑別。若主機接受偽造的 ARP 訊息，ARP 快取表就可能記下錯誤的對應。
  - **ARP 欺騙（ARP spoofing，亦稱 ARP 快取污染，ARP cache poisoning）**正是攻擊者發送偽造的 ARP 訊息，使受害主機或閘道器將某個合法 IP 位址（通常是預設閘道或通訊對象）錯誤關聯到攻擊者的 MAC 位址，進而攔截、竄改流量（發動中間人攻擊）或造成阻斷服務。

- **選項 (e) 錯誤**：因 (c) 與 (d) 正確，故 (e) 錯誤。

## 答案

**(c)、(d)**

## 常見錯誤

- **把 BGP 與 OSPF／RIP 的適用範圍搞反**：記法是 **B**order Gateway Protocol 負責自治系統的「邊界（間）」路由（inter-AS）；OSPF、RIP 則在自治系統「內部」運作（intra-AS）。
- **混淆 HTTP 與 HTTPS**：雖然現代瀏覽器多數流量都走 HTTPS，但協定層次上明文 HTTP 本身不包含 TLS 加密，HTTPS 才是 HTTP 加上 TLS 的組合。
- **把 ARP 請求與 ARP 回覆的傳輸方式搞混**：首次解析通常以**廣播（broadcast）**傳送 ARP 請求（`FF:FF:FF:FF:FF:FF`），讓全區域網路主機都能收到；**ARP 回覆（reply）**通常採**單播（unicast）**，直接回傳給提問主機的 MAC 位址。
