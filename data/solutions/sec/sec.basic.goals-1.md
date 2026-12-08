---
id: sec.basic.goals-1
topic: sec.basic.goals
source: 國立中央大學 115 學年度 碩士班考試入學試題 作業系統與計算機組織 第 17 題（5 分）
---

## 題目

關於資訊安全核心目標、公開金鑰密碼學與網路安全攻擊，下列哪些敘述正確？（複選）在 (B) 中，「用私密金鑰加密」指用私密金鑰產生可由對應公開金鑰驗證的簽章。

- (A) 破壞資料機密性（confidentiality）的攻擊，未必會影響資料的完整性（integrity）。
- (B) 在非對稱式密碼系統中，若 Alice 使用自己的私密金鑰（private key）加密一份文件，此操作主要提供的是鑑別性（authentication），而非機密性（confidentiality）。
- (C) 傳輸層加密（transport-layer encryption）不僅可保護資料免受竊聽（eavesdropping），亦能防止流量分析（traffic analysis）。
- (D) 旁通道攻擊（side-channel attacks）在本質上是設計來利用密碼演算法設計本身的數學弱點或邏輯漏洞。
- (E) 以上皆非。

## 解答

依 Stallings《Cryptography and Network Security》對安全目標、被動攻擊、公開金鑰用途與攻擊分類的標準定義，逐一檢驗各選項：

- **選項 (A) 正確**：
  - 機密性防止未授權揭露，完整性防止未授權竄改。
  - 例如**被動竊聽（passive eavesdropping / release of message contents）**僅複製並讀取傳輸中的明文資料，完全不改動原始資料內容；此攻擊嚴重破壞機密性，但資料本身未遭修改，其完整性並未受損。

- **選項 (B) 正確（依題設的簽章用語）**
  - 簽章者用自己的私密金鑰簽署文件。接收者用已確認屬於 Alice 的公開金鑰驗證簽章，以確認來源及檢查文件完整性。簽章本身不提供機密性。
  - RSA 簽章方案須使用規定的編碼與驗證程序。單純對原始文件執行私密指數運算，或用公開金鑰還原出看似有意義的內容，都不足以驗證來源（參見 RFC 8017 §8）。

- **選項 (C) 錯誤**：
  - 傳輸層加密（如傳輸層安全協定 Transport Layer Security，TLS）會加密應用層酬載（payload），可有效防止攻擊者竊聽資料內容；但網路層的網際網路協定（Internet Protocol，IP）標頭與傳輸層的傳輸控制協定（Transmission Control Protocol，TCP）標頭仍以明文傳送，且封包大小、傳送時間間隔、連線頻率與雙向流量模式皆會暴露於網路上。
  - 因此傳輸層加密**無法防止流量分析（traffic analysis）**（Stallings 第 1 章即明確指出，即使訊息已加密，攻擊者仍可透過觀察封包長度、頻率與通訊對象推敲敏感資訊）。

- **選項 (D) 錯誤**：
  - 分析密碼演算法的數學弱點是一種密碼分析方法。
  - **旁通道攻擊（side-channel attacks）**並不試圖從數學上攻破演算法，而是利用密碼演算法在實體軟硬體**實作與執行過程中**所洩漏的物理或系統副作用資訊——例如執行時間差異（timing attack）、耗電量變化（power analysis）、電磁輻射（electromagnetic leakage）、快取命中延遲（cache-timing attack）或聲音訊號——來反推私密金鑰。

- **選項 (E) 錯誤**：因 (A) 與 (B) 正確，故 (E) 錯誤。

## 答案

**(A)、(B)**。選項 (B) 指經正確驗證的數位簽章。

## 常見錯誤

- **誤以為只要加上 TLS 加密就能杜絕所有被動攻擊**：Stallings 將被動攻擊分為「訊息內容洩漏（release of message contents）」與「流量分析（traffic analysis）」兩種；一般傳輸層加密能防前者，卻防不了後者。流量填充等方法可依威脅模型降低部分中繼資料洩漏。
- **混淆「旁通道攻擊（side-channel attack）」與「密碼分析（cryptanalysis）」**：旁通道攻擊利用實作洩漏出的時間、電力或快取等資訊；針對演算法數學結構的分析使用的是另一類資訊來源。
- **將非對稱加密中的「用自己私鑰加密」誤認為提供機密性**：產生數位簽章時使用自己的私密金鑰，接收者使用經驗證的公開金鑰驗章。若要用公開金鑰加密保護機密性，應使用**接收者的公開金鑰**。
