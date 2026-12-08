---
id: net.application.protocols-2
topic: net.application.protocols
source: 國立臺北科技大學 107 學年度 碩士班招生考試 計算機概論 第 5(3) 題（5 分）
---

## 題目

請分別寫出下列四種常見網際網路應用層服務所採用的標準協定名稱（可列出該服務使用的多種標準協定）：

- (a) 電子郵件服務（Email service）
- (b) 網頁服務（Web service）
- (c) 檔案傳輸（File transfer）
- (d) 網路管理（Network management）

## 解答

依據 Kurose & Ross《Computer Networking: A Top-Down Approach》對網際網路應用層協定的分類，各項服務對應的標準協定如下：

- **(a) 電子郵件服務（Email service）**：
  - **簡易郵件傳輸協定（Simple Mail Transfer Protocol，SMTP）**：核心郵件推送（push）協定，負責將郵件從寄件者端送至郵件伺服器，以及在郵件伺服器之間轉寄（伺服器間轉寄使用傳輸控制協定（Transmission Control Protocol，TCP）連接埠 25，寄信提交常用 587）。
  - **郵局協定第三版（Post Office Protocol version 3，POP3）** 與 **網際網路訊息存取協定（Internet Message Access Protocol，IMAP）**：郵件存取（pull）協定，供收件者從郵件伺服器讀取或下載信件（預設分別使用 TCP 連接埠 110 與 143；此外網頁信箱介面則透過 HTTP／HTTPS 存取）。

- **(b) 網頁服務（Web service）**：
  - **超文本傳輸協定（Hypertext Transfer Protocol，HTTP）** 及其加密安全版本 **HTTPS（HTTP over Transport Layer Security，簡稱 HTTP over TLS）**：用於瀏覽器（用戶端）與網頁伺服器之間請求與回傳網頁資源（HTTP 與 HTTPS 的預設連接埠分別為 80 與 443。HTTP/1.1、HTTP/2 通常使用 TCP，HTTP/3 則使用建構在使用者資料報協定（User Datagram Protocol，UDP）上的 QUIC）。

- **(c) 檔案傳輸（File transfer）**：
  - **檔案傳輸協定（File Transfer Protocol，FTP）**：標準檔案傳輸協定，以獨立的 TCP 連線傳送控制指令及檔案資料。伺服器的控制埠預設為 21。主動模式下，伺服器通常由 TCP 20 發起資料連線。被動模式下，則由用戶端連至伺服器告知的資料埠。
  - 其他檔案傳輸協定包括 **TFTP**（初始請求送往 UDP 69）、**SFTP**（透過安全殼層協定 SSH）與 **FTPS**（以 TLS 保護的 FTP）。

- **(d) 網路管理（Network management）**：
  - **簡易網路管理協定（Simple Network Management Protocol，SNMP）**：用於管理站（managing server）監控、查詢與設定網路設備（如路由器、交換器）的狀態與管理資訊庫（Management Information Base，MIB），預設透過 UDP 連接埠 161（查詢／設定）與 162（陷阱通知，trap）傳輸。
  - （註：現代軟體定義與自動化網路組態管理亦常採用 **NETCONF（Network Configuration Protocol）**。）

## 答案

- **(a) 電子郵件服務**：SMTP（寄送／伺服器間傳輸），以及 POP3、IMAP（收信／存取）
- **(b) 網頁服務**：HTTP（與加密版本 HTTPS）
- **(c) 檔案傳輸**：FTP（其他方式包括 TFTP、SFTP、FTPS）
- **(d) 網路管理**：SNMP（現代網路組態管理另含 NETCONF）

## 常見錯誤

- **電子郵件只寫 SMTP 卻忽略收信協定，或誤以為 SMTP 負責收信**：SMTP 是推送（push）協定，只負責將信件送到收件者伺服器；收件者從伺服器取信必須仰賴 POP3 或 IMAP（或透過 Webmail 的 HTTP／HTTPS）。
- **混淆 SNMP 與 SMTP**：兩者縮寫僅差一個字母，**SMTP**（Simple **Mail** Transfer Protocol）用於電子郵件，**SNMP**（Simple **Network Management** Protocol）才用於網路管理。
- **把底層協定誤寫為應用層協定**：例如把網頁服務寫成 TCP/IP，或把網路管理寫成網際網路控制訊息協定（Internet Control Message Protocol，ICMP）；詢問的是應用層服務的標準協定，應填 HTTP／HTTPS 與 SNMP。
