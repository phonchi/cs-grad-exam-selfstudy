---
id: net.internet.addressing-2
topic: net.internet.addressing
source: 國立中央大學 109 學年度 碩士班考試入學試題 作業系統與計算機組織 第 12 題（5 分）
---

## 題目

關於網際網路協定第六版（Internet Protocol version 6，IPv6）的設計規範，假設依據現行網際網路工程任務組（Internet Engineering Task Force，IETF）IPv6 標準（RFC 8200 與 RFC 8504）判斷，下列哪些敘述正確？（複選題，選出所有正確選項）

- (A) IPv6 封包基本標頭（header）的長度是網際網路協定第四版（Internet Protocol version 4，IPv4）基本標頭長度的四倍。
- (B) IPv6 不支援廣播（broadcast）位址型別。
- (C) IPv6 協定規範強制要求支援網際網路協定安全性（Internet Protocol Security，IPsec）。
- (D) IPv6 不允許中間路由器（router）對封包進行分段（fragmentation）。
- (E) 以上皆非。

## 解答

依 Kurose & Ross《Computer Networking: A Top-Down Approach》與現行 IETF 標準（RFC 8200、RFC 8504），逐一檢驗各選項：

- **選項 (A) 錯誤**：
  - IPv4 不含選項欄位（options）的基本標頭長度為 $20$ 位元組（bytes），而 IPv6 採用固定長度的基本標頭，長度為 $40$ 位元組。
  - 因此 IPv6 基本標頭長度是 IPv4 基本標頭長度的 **兩倍**（$40 / 20 = 2$），而非四倍。
  - 呈現四倍關係的是「IP 位址長度」（IPv6 位址為 $128$ 位元，IPv4 位址為 $32$ 位元，$128 / 32 = 4$），兩者不可混淆。

- **選項 (B) 正確**：
  - IPv6 定義了三種位址型別：單播（unicast）、群播（multicast）與任播（anycast），沒有廣播（broadcast）位址型別。原本在 IPv4 中依賴廣播的功能（例如位址解析），在 IPv6 中皆改由特定範圍的群播位址（如全節點群播位址 `FF02::1` 或請求節點群播位址（solicited-node multicast address））實現。

- **選項 (C) 錯誤**：
  - 早期 IPv6 節點需求文件（RFC 4294，2006 年）曾要求節點必須實作 IPsec，然而後續修訂之標準（RFC 6434、RFC 8504）已將 IPsec 支援降級為「建議（SHOULD）」而非「強制（MUST）」；核心協定規範 RFC 8200 本身亦未強制要求 IPv6 封包必須啟用 IPsec（實務上許多資源受限裝置並不強制實作 IPsec）。

- **選項 (D) 正確**：
  - 為簡化路由器處理流程並提升轉送效能，IPv6 明確**禁止中間路由器執行封包分段與重組**。分段只能由**來源節點**進行，重組由**分段標頭所屬封包的目的節點**進行；若路由器收到大於輸出鏈路最大傳輸單元（Maximum Transmission Unit，MTU）的 IPv6 封包，路由器會直接丟棄該封包，並回傳「Packet Too Big」的網際網路控制訊息協定第六版（Internet Control Message Protocol version 6，ICMPv6）錯誤訊息，通知來源端改送較小的封包（即路徑 MTU 探索，Path MTU Discovery）。

- **選項 (E) 錯誤**：因 (B) 與 (D) 正確，故 (E) 錯誤。

## 答案

**(B)、(D)**

## 常見錯誤

- **將「IPv6 位址長度為 IPv4 的四倍」誤記成「標頭長度為四倍」**：位址確實是 $128\text{ bits} = 4 \times 32\text{ bits}$，但標頭因移除了校驗和（checksum）、分段欄位與可變選項，固定為 $40\text{ bytes} = 2 \times 20\text{ bytes}$。
- **沿用舊版教材誤以為 IPv6 強制要求 IPsec**：早期 RFC 4294 曾將 IPsec 列為強制實作項目，但自 RFC 6434（2011 年）與現行 RFC 8200／RFC 8504 起皆已改為非強制，且 IPsec 本身在 IPv4 與 IPv6 上均可選擇性部署。
- **誤以為 IPv6 完全不能分段**：IPv6 只是禁止**中間路由器**分段；**來源主機**仍可透過 IPv6 的分段擴充標頭（Fragment Extension Header）在發送前先行分段，由目的主機負責重組。
