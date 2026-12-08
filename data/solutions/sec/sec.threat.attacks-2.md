---
id: sec.threat.attacks-2
topic: sec.threat.attacks
source: 國立臺灣大學 108 學年度 碩士班招生考試 計算機結構與作業系統(B) 第 8(e) 題（5 分）
---

## 題目

雙十一期間，電子商務平台須在極短時間內處理數百萬筆線上購物交易。商品庫存有限，每筆確認提交的交易都須有足夠庫存，並應盡快完成處理。面對這種高並發、高流量的交易場景，系統必須防範哪些主要的資訊安全攻擊？請針對各類威脅分別說明具體的防護措施。

## 解答

依 Stallings《Cryptography and Network Security》對主動／被動攻擊的分類，並結合高流量線上交易與限量搶購系統的特性，須重點防範以下五類威脅與對應防護機制：

### 1. 阻斷服務攻擊（Denial-of-Service，DoS）、分散式阻斷服務攻擊（Distributed Denial-of-Service，DDoS）與惡意搶購機器人（Bots）

- **威脅內容**：
  - 攻擊者操縱大量殭屍網路（botnet）發動分散式阻斷服務攻擊（DDoS），例如傳輸控制協定同步洪水（Transmission Control Protocol SYN flood，TCP SYN flood）或超文本傳輸協定請求洪水（Hypertext Transfer Protocol flood，HTTP flood），耗盡伺服器網路頻寬、連線佇列或中央處理器（Central Processing Unit，CPU）資源，破壞系統**可用性（Availability）**。
  - 惡意搶購腳本（scalping bots）以毫秒級高頻請求搶光限量商品，排擠正常消費者。
- **防護方式**：
  - 網路層與傳輸層：部署內容傳遞網路（Content Delivery Network，CDN）與流量清洗中心吸收大流量攻擊，於伺服器端啟用 SYN cookies 抵禦 SYN flood。
  - 應用層：設置網頁應用程式防火牆（Web Application Firewall，WAF）、依網際網路協定（IP）位址／帳號實施速率限制（rate limiting）、導入虛擬排隊室（waiting room）削峰填谷，並於結帳前加入人機驗證（CAPTCHA）或異常行為偵測阻擋搶購機器人。

### 2. 重送攻擊（Replay Attack）與重複扣款／下單

- **威脅內容**：
  - 攻擊者攔截合法使用者已簽章或已認證的交易封包（例如結帳或使用折價券請求），並在短時間內多次重新傳送，造成重複扣款、重複出貨或濫用限量優惠。
- **防護方式**：
  - 於傳輸層全面採用傳輸層安全協定（Transport Layer Security，TLS，正常的 TLS 1.3 紀錄有序號參與的驗證。可改變交易狀態的請求不接受 0-RTT 早期資料，並在應用層防止跨連線或合法重試造成重複執行）。
  - 於應用層交易協定中加入**一次性隨機數（nonce）**、**嚴格時間戳記（timestamp）有效視窗**，以及每筆交易唯一的**冪等鍵（idempotency key / transaction ID）**，在伺服器端將冪等鍵綁定帳號與請求內容，原子地保存交易狀態，讓同一筆請求的重試取得既有結果而不再扣款。

### 3. 中間人攻擊（Man-in-the-Middle，MitM）、竊聽與參數竄改

- **威脅內容**：
  - 攻擊者攔截網路傳輸以竊取使用者憑證與信用卡資料（破壞**機密性**），或竄改前端請求中的商品單價、數量與折扣金額（破壞**完整性**）。
- **防護方式**：
  - 全程強制使用 HTTPS（HTTP over TLS）與受信任憑證授權中心（Certificate Authority，CA）簽發之數位憑證，並啟用 HTTP 嚴格傳輸安全（HTTP Strict Transport Security，HSTS）防止降級攻擊。
  - 落實「零信任用戶端輸入」原則：伺服器依可信商品與折扣資料計算價格，並驗證帳號與交易授權。若需驗證支付服務商的通知，則依約定驗證其訊息鑑別碼（Message Authentication Code，MAC）或數位簽章，並比對訂單與金額。

### 4. 高並發競爭條件攻擊（Race Condition / TOCTOU）

- **威脅內容**：
  - 重疊的結帳或折價券核銷請求若遇到「檢查庫存／餘額」與「扣減庫存／餘額」之間的時間差（Time-of-Check to Time-of-Use，TOCTOU），可能導致**超賣（overselling）**或一券多用。合法流量也可能觸發同一問題。
- **防護方式**：
  - 在資料庫交易內執行附有庫存條件的原子扣減，只有更新成功才建立訂單。一次性優惠另設唯一性約束，避免重複核銷。

### 5. 網頁注入與身分劫持攻擊（SQL Injection、XSS、CSRF）

- **威脅內容**：
  - 利用高壓活動頁面的程式漏洞發動結構化查詢語言注入（SQL Injection）竄改訂單資料庫、跨站指令碼（Cross-Site Scripting，XSS）竊取登入工作階段（session cookie），或跨站請求偽造（Cross-Site Request Forgery，CSRF）冒名送出未經授權的訂單。
- **防護方式**：
  - 資料庫存取全面改用參數化查詢（prepared statements）；依輸出位置進行編碼以防 XSS；於 Cookie 設定 `HttpOnly`、`Secure`、`SameSite` 屬性並於交易表單加入 CSRF token 驗證。

## 答案

高流量限量線上交易須重點防範五大類攻擊與對應防護：

1. **DDoS 與惡意搶購機器人** $\to$ CDN 流量清洗、SYN cookies、WAF、速率限制、排隊緩衝與人機／行為驗證。
2. **重送攻擊（Replay Attack）** $\to$ 使用 TLS，對會改變狀態的請求停用 0-RTT，並用應用層交易冪等鍵防止重複執行。
3. **中間人攻擊（MitM）、竊聽與金額竄改** $\to$ 全站 HTTPS 並驗證伺服器憑證，搭配 HSTS 避免瀏覽器降級至 HTTP。伺服器重算價格並驗證支付通知。
4. **高並發競爭條件攻擊（Race Condition / TOCTOU）** $\to$ 交易內原子扣減庫存，並以唯一性約束防止重複核銷。
5. **注入與身分劫持攻擊（SQL Injection、XSS、CSRF）** $\to$ 參數化查詢、輸出編碼、`HttpOnly`/`Secure`/`SameSite` Cookie 與 CSRF token。

## 常見錯誤

- **只答「加裝防火牆或加密」而缺乏針對高並發交易情境的具體威脅**：高流量搶購最核心的特殊威脅是 **DDoS／機器人搶購**、**重送攻擊**與**並發競爭條件（超賣／重複扣款）**，單靠靜態加密無法解決重送與競爭條件問題。
- **忽略「攻擊」與「防護」必須一一對應**：作答時若只列攻擊名詞卻未說明具體防禦技術（或兩者對不上，例如用加密來防 DDoS），容易失分；每個威脅都應精準對應其技術防護手段。
- **誤以為前端驗證（JavaScript）即可防範竄改與重複下單**：攻擊者可直接繞過瀏覽器透過工具重送或偽造 HTTP 請求，價格計算、冪等檢查與庫存鎖定皆必須在**伺服器端**強制執行。
