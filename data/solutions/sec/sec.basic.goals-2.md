---
id: sec.basic.goals-2
topic: sec.basic.goals
source: 國立臺北科技大學 111 學年度 碩士班招生考試 計算機概論 第 9 題（5 分）
---

## 題目

電腦安全（computer security）有三大核心目標——機密性（Confidentiality）、完整性（Integrity）與可用性（Availability），合稱為資訊安全鐵三角（CIA Triad）。請分別詳細說明這三項目標的意義。

## 解答

依據 Stallings《Cryptography and Network Security》第 1 章對資訊安全三大基本目標（CIA Triad）的定義，分別說明如下：

### 1. 機密性（Confidentiality）

- **定義**：確保敏感或機密資訊僅能被經過授權的個人、實體或行程存取，不得洩漏給任何未經授權的對象。
- **兩個核心面向（Stallings 細分）**：
  1. **資料機密性（Data Confidentiality）**：保證私密或機密資訊在儲存（at rest）與傳輸（in transit）過程中，不會被未授權者讀取或揭露。
  2. **隱私性（Privacy）**：確保個人能控制與自己相關的資訊如何被蒐集、儲存，以及由誰在何種目的下取得與揭露。
- **典型威脅**：被動竊聽（eavesdropping）、網路封包嗅探（packet sniffing）、資料外洩、未授權存取檔案。
- **常見防護機制**：對稱式加密（如進階加密標準 Advanced Encryption Standard，AES）、非對稱式加密（如 Rivest–Shamir–Adleman，RSA）、傳輸層安全協定（Transport Layer Security，TLS）與嚴格的存取控制（access control）。

### 2. 完整性（Integrity）

- **定義**：確保資料與系統僅能依授權方式被建立、修改或刪除，避免在儲存、處理或傳輸過程中遭到未授權的竄改、偽造或損毀。
- **兩個核心面向（Stallings 細分）**：
  1. **資料完整性（Data Integrity）**：保證資訊與程式只能經由明確且獲授權的方式變更，且能偵測任何未授權的修改、插入、刪除或重排。
  2. **系統完整性（System Integrity）**：保證資訊系統能以未受干擾的方式正確執行其預期功能，免受蓄意或無意的未授權操控（例如惡意程式植入或核心篡改）。
- **典型威脅**：主動竄改封包、中間人攻擊（Man-in-the-Middle，MitM）、資料損毀、惡意程式碼篡改系統檔案。
- **常見防護機制**：以可信摘要作基準的密碼雜湊檢查（例如 SHA-256）、訊息鑑別碼（Message Authentication Code，MAC，如雜湊訊息鑑別碼 Hash-based Message Authentication Code，HMAC）、數位簽章（digital signature）與檔案完整性監控。

### 3. 可用性（Availability）

- **定義**：確保資訊系統與服務能及時且可靠地運作，當經授權的使用者需要存取資料或服務時，不會遭到不當的拒絕、中斷或過度延遲。
- **涵蓋面向**：不僅防禦惡意癱瘓攻擊，也涵蓋硬體故障、軟體錯誤、網路中斷與自然災害下的服務持續性（business continuity）與災難復原能力。
- **典型威脅**：阻斷服務攻擊（Denial-of-Service，DoS）與分散式阻斷服務攻擊（Distributed Denial-of-Service，DDoS）、勒索軟體（ransomware）加密系統檔案導致停擺、單點故障（single point of failure）。
- **常見防護機制**：硬體與網路備援（redundancy／failover）、負載平衡（load balancing）、異地備份與復原（backup and recovery）、DDoS 流量清洗與速率限制（rate limiting）。

三者統整比較如下：

| 安全目標 | 核心意義 | 破壞方式舉例 | 主要防護技術 |
| :--- | :--- | :--- | :--- |
| **機密性（Confidentiality）** | 防止未授權**揭露／讀取** | 竊聽、封包嗅探、資料外洩 | 加密（AES、RSA、TLS）、存取控制 |
| **完整性（Integrity）** | 防止未授權**竄改／破壞** | 封包竄改、MitM 改包、植入木馬 | 可信摘要比對、MAC／HMAC、數位簽章 |
| **可用性（Availability）** | 防止授權者**無法及時存取** | DoS／DDoS、勒索軟體癱瘓、斷電 | 備援容錯、備份復原、負載平衡、DDoS 防護 |

## 答案

- **機密性（Confidentiality）**：保護敏感資料與隱私不被未經授權的個人或實體取得與揭露（包含資料機密性與隱私性），常以加密與存取控制防護。
- **完整性（Integrity）**：確保資料與系統僅能經授權方式修改並正確運作，不被未授權竄改或破壞（包含資料完整性與系統完整性），常用訊息鑑別碼（MAC）或數位簽章驗證。若採雜湊值比對，必須能信任作為比對基準的摘要。
- **可用性（Availability）**：確保系統與資料能及時且穩定地提供給經授權的使用者存取而不中斷，常以備援容錯、備份復原、負載平衡與防 DDoS 機制防護。

## 常見錯誤

- **把「防止資料被修改」誤歸為機密性**：防止偷看是機密性，防止偷改才是完整性；單純使用未帶驗證機制的加密（例如未經認證的串流密碼）雖能保護機密性，卻無法保證密文不被竄改。
- **將「可用性（Availability）」誤解為「系統操作介面好用（Usability）」**：資訊安全的 Availability 指的是服務持續在線、對授權者可及時存取（對抗 DoS 與當機），而非使用者體驗的易用性。
- **忽略 Stallings 的延伸概念而混淆鑑別性與完整性**：實務上常在 CIA 之外補充真實性（Authenticity）、歸責性（Accountability）與不可否認性（Non-repudiation），作答三大目標時應緊扣 Confidentiality、Integrity、Availability 三者核心定義並清楚區分其涵義。
