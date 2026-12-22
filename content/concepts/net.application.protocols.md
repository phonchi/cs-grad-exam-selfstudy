---
topic: net.application.protocols
---

## 白話導讀

應用層規定兩個程式怎麼對話：誰先開口、訊息長什麼樣子。這種約定叫協定，查名稱、看網頁、寄信各用不同的協定。

以打開 `www.example.com` 為例。電腦先用 DNS 把名稱查成 IP 位址，像查電話簿；查到後，再用 HTTP 或 HTTPS 向那個位址要網頁。先假設哪裡都沒有存過結果，查詢時要依序問根、`.com`、`example.com` 三層伺服器，才拿得到位址。看到新協定，先問它負責哪一件事。

## 名詞解釋

- 協定（protocol）＝通訊雙方約好的規則：訊息格式、誰先說、怎麼回
- 連接埠（port）＝用號碼分辨同一台主機上的不同服務，例如網頁是 80
- TCP、UDP＝應用層底下的兩種送法；前者會確認並重送，後者送出去就不管
- DNS＝把網域名稱查成 IP 位址的系統，資料分層放在很多台伺服器
- HTTP、HTTPS＝傳網頁的協定；後者用 TLS 加密保護
- SMTP、POP3、IMAP＝第一個負責寄信和轉信，後兩個負責收信
- FTP＝傳檔案的協定，控制指令和檔案內容走不同連線
- SNMP、MIB＝管理網路設備的協定，和設備上可查詢的資料清單；清單裡每一項的編號叫 OID
- SDN（軟體定義網路）＝由邏輯上集中的控制器，統一決定各設備怎麼送封包

## 核心觀念

- **應用層協定與架構（Kurose & Ross 第 2 章）**：應用層協定定義執行於不同端系統（end systems）上之應用程式行程交換訊息的格式、語意與規則；許多網際網路協定標準由**網際網路工程任務組（Internet Engineering Task Force，IETF）**制訂，以 RFC（Request for Comments）發布。RFC 也涵蓋資訊性、實驗性等類別。
- **網域名稱系統（Domain Name System，DNS）**：DNS 是一個**分散式且階層式（distributed, hierarchical）的資料庫**（分為根伺服器 root、頂級網域（Top-Level Domain，TLD）伺服器、權威伺服器 authoritative，另搭配本地 DNS 伺服器與快取），核心功能是將人類易讀的主機名稱（hostname）解析對應為網際網路協定（Internet Protocol，IP）位址，同時亦支援主機別名記錄（Canonical Name，CNAME）、郵件交換記錄（Mail Exchange，MX）與負載分配。傳統 DNS 可透過使用者資料報協定（User Datagram Protocol，UDP）或傳輸控制協定（Transmission Control Protocol，TCP）的連接埠 53。一般查詢常用 UDP，也可直接用 TCP；若收到截斷回覆，可改用 TCP 重試。完整區域傳送使用 TCP。
- **全球資訊網與電子郵件協定**：
  - **超文本傳輸協定（Hypertext Transfer Protocol，HTTP）**為無狀態（stateless）的請求／回應協定，明文 HTTP 預設使用連接埠 80；經傳輸層安全協定（Transport Layer Security，TLS）保護的 HTTPS 預設使用 443。HTTP/1.1 與 HTTP/2 通常使用 TCP，HTTP/3 使用建構於 UDP 上的傳輸協定 QUIC。
  - 電子郵件採分工架構：**簡易郵件傳輸協定（Simple Mail Transfer Protocol，SMTP）**為推送（push）協定，負責將郵件由寄件端傳送至郵件伺服器及於伺服器間轉寄（伺服器間轉寄 TCP 25，郵件提交 TCP 587）；**郵局協定第三版（Post Office Protocol version 3，POP3，TCP 110）**與**網際網路訊息存取協定（Internet Message Access Protocol，IMAP，TCP 143）**則為拉取（pull）存取協定，供收件者從伺服器讀取信件（IMAP 支援伺服器端資料夾同步）。
- **檔案傳輸與網路管理協定**：
  - **檔案傳輸協定（File Transfer Protocol，FTP）**採用**頻外控制（out-of-band control）**，控制與資料分開使用 TCP 連線。控制連至伺服器埠 21。主動模式的資料連線通常由伺服器埠 20 發起，被動模式則由用戶端連至伺服器告知的資料埠，且 FTP 伺服器須維護用戶端狀態（stateful）。
  - **簡易網路管理協定（Simple Network Management Protocol，SNMP）**用於管理站（managing server）向受管裝置代理程式（agent）查詢與設定管理資訊庫（Management Information Base，MIB）物件（預設使用 UDP 161 查詢／設定、UDP 162 接收陷阱通知 trap）。其中 **`GetNextRequest`** 訊息用來取得在指定物件識別碼（Object Identifier，OID）之後，依字典序排序的下一個可存取物件實例及其值，特別適合在管理站事先不知道完整表格列數或索引時，循序走訪（walk）整個 MIB 表格。
- **現代網路架構觀念（SDN 與 Web 3.0）**：**軟體定義網路（Software-Defined Networking，SDN）**將控制平面與資料平面分離，採**邏輯上集中式（logically centralized）**的遠端控制器統一計算轉發表並下發至各交換器（相對於傳統每路由器的去中心化控制）；**Web 3.0（Web3）**若指區塊鏈語境下的 Web3，目標是讓網站服務與資料控制更去中心化。

## 必背公式與結論

- 網際網路常見應用層協定速查表（依 Kurose & Ross）：

| 應用服務 | 標準協定 | 傳輸層協定 | 熟知連接埠 | 關鍵特性 |
| :--- | :--- | :---: | :---: | :--- |
| 網頁服務 | HTTP / HTTPS | TCP（HTTP/3 用 UDP/QUIC） | 80 / 443 | 無狀態、拉取協定；HTTP 明文、HTTPS 經 TLS 加密 |
| 電子郵件（寄送） | SMTP | TCP | 25（提交 587） | 推送協定，伺服器間轉寄 |
| 電子郵件（收信） | POP3 / IMAP | TCP | 110 / 143 | 拉取／存取協定；IMAP 支援多裝置雲端同步 |
| 檔案傳輸 | FTP | TCP | 控制 21，主動資料來源預設 20 | 控制和資料使用不同連線 |
| 簡易檔案傳輸 | TFTP（Trivial File Transfer Protocol） | UDP | 初始請求 69 | 後續封包使用傳輸雙方選定的連接埠 |
| 網域名稱解析 | DNS | UDP 或 TCP | 53 | 分散式階層資料庫、主機名稱與位址解析 |
| 網路管理 | SNMP | UDP | 161（查詢）、162（Trap） | 讀寫 MIB；`GetNextRequest` 用於循序走訪表格 |
| 動態位址配置 | DHCP（Dynamic Host Configuration Protocol） | UDP | 67（伺服）、68（用戶） | 自動配發 IP、子網遮罩、預設閘道與 DNS 伺服器位址 |
| 遠端安全登入 | SSH（Secure Shell） | TCP | 22 | 加密遠端連線（取代明文 Telnet TCP 23） |

- DNS 查詢模式比較：**遞迴查詢（recursive query）**由被詢問伺服器負責一路查到底再回傳最終答案（通常用於主機向本地 DNS 查詢）；**迭代查詢（iterative query）**由被詢問伺服器直接回覆下一層參考伺服器位址，由查詢端逐層詢問（通常用於本地 DNS 依序向 Root $\to$ TLD $\to$ Authoritative 查詢）。

## 易混淆

- **「DNS（應用層）」與「位址解析協定（Address Resolution Protocol，ARP，鏈路層／網路層介面）」的功能差別**：DNS 將**主機網域名稱**解析為 **IP 位址**（跨越全球網際網路）；ARP 則是將同一區域網路內的 **IPv4 位址**解析為**媒體存取控制（MAC）位址**（僅限單一廣播網域）。
- **「SMTP」與「SNMP」的差別**：僅一字之差——**SMTP**（Simple **Mail** Transfer Protocol）負責電子郵件傳送；**SNMP**（Simple **Network Management** Protocol）負責網路設備管理與監控。
- **「SDN 控制平面」與「傳統路由／Web 3.0」的集中／去中心化差別**：SDN 的核心是**邏輯上集中式**控制平面，**不是**去中心化；傳統逐路由器控制（如開放式最短路徑優先協定 OSPF、邊界閘道協定 BGP）由各路由器各自交換資訊並計算路由。
- **「SNMP `GetRequest`」與「`GetNextRequest`」的差別**：`GetRequest` 須明確知道目標物件的精確 OID 才能讀取該值；`GetNextRequest` 會回傳指定 OID 在字典序中的**下一個**可存取的物件實例，因此無須預先知道資料表鍵值或大小即可逐筆遍歷整個 MIB 表格。

## 考前速查

- **對應四大應用服務（電郵、網頁、檔案傳輸、網路管理）的標準協定**　直接對應：電郵寫 **SMTP**（並補上收信 **POP3 / IMAP**）、網頁寫 **HTTP / HTTPS**、檔案傳輸寫 **FTP**（可補充簡易檔案傳輸協定 TFTP 或 SSH 檔案傳輸協定 SFTP）、網路管理寫 **SNMP**。
- **簡答 DNS 與 ARP 各自功能**　DNS 必寫「將網域名稱（hostname）對應至 IP 位址，為分散式階層資料庫」；ARP 必寫「將同一區域網路內已知之 IP 位址解析為對應的 MAC 硬體位址」。
- **複選判斷現代網路與標準組織敘述（Web 3.0、SDN、DNS、IETF）**　逐一檢查四個關鍵字：Web 3.0 $\to$ 去中心化（正確）；SDN $\to$ 邏輯集中式（稱去中心化即錯誤）；DNS $\to$ 分散式階層資料庫（正確）；IETF $\to$ 制訂網際網路協定標準（正確）。
- **解釋 SNMP `GetNextRequest` 意義與適用情境**　答題須涵蓋兩點：(1) 回傳指定物件識別碼（OID）之後依字典序排列的下一個可存取管理資訊庫（MIB）物件實例及其值；(2) 適用於遍歷未知列數或動態索引的 MIB 表格（例如路由器轉發表、介面統計表），讓管理站連續發出 `GetNextRequest` 完成整個表格掃描。
