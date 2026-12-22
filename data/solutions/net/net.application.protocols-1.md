---
id: net.application.protocols-1
topic: net.application.protocols
source: 國立中央大學 112 學年度 碩士班考試入學試題 作業系統與計算機組織 第 13 題（5 分）
---

## 題目

關於現代電腦網路架構與相關標準技術，此處 Web 3.0 指主張去中心化的 Web3。下列哪些敘述正確？（複選題，選出所有正確選項）

- (A) Web 3.0 的核心目標在於建立一個更加去中心化（decentralized）的網際網路。
- (B) 軟體定義網路（Software-Defined Networking，SDN）採用去中心化（decentralized）架構。
- (C) 網域名稱系統（Domain Name System，DNS）是一個分散式（distributed）且具階層式（hierarchical）結構的資料庫。
- (D) 網際網路標準是由網際網路工程任務組（Internet Engineering Task Force，IETF）負責制訂。
- (E) 以上皆非。

## 解答

- **選項 (A) 正確**：
  - Web 3.0（亦常稱 Web3）相對於由大型平台集中掌控資料與服務的 Web 2.0，強調透過區塊鏈（blockchain）、點對點網路（peer-to-peer）與密碼學驗證等機制，減少對單一中心化中介機構的依賴，打造更去中心化的網際網路生態。

- **選項 (B) 錯誤**：
  - 傳統的每路由器控制（per-router control）架構才是由各台路由器獨立執行路由演算法、彼此交換訊息的去中心化控制平面；相對地，**軟體定義網路（SDN）將控制平面與資料平面分離，並以「邏輯上集中式（logically centralized）」的遠端控制器（remote controller）統一計算轉發表，再下發至各台封包交換器／路由器執行轉送**。因此稱 SDN 架構為去中心化並不正確。

- **選項 (C) 正確**：
  - 網域名稱系統（DNS）為了避免單點故障、流量瓶頸與管理擴展性問題，設計為**分散式且階層式的資料庫**，由上而下分為根名稱伺服器（root DNS servers）、頂級網域名稱伺服器（top-level domain servers，TLD servers）與權威名稱伺服器（authoritative DNS servers），分別管理不同層級的網域名稱與網際網路協定（IP）位址對應。

- **選項 (D) 正確**：
  - 網際網路協定標準（例如傳輸控制協定 TCP、網際網路協定 IP、超文本傳輸協定 HTTP、簡易郵件傳輸協定 SMTP 等）由**網際網路工程任務組（IETF）**負責制訂，其協定標準以 RFC（Request for Comments）發布。RFC 也包含資訊性、實驗性等類別。

- **選項 (E) 錯誤**：因 (A)、(C)、(D) 皆正確，故 (E) 錯誤。

## 答案

**(A)、(C)、(D)**

## 常見錯誤

- **誤將 SDN 的實體容錯部署與其架構特徵混淆**：雖然 SDN 的遠端控制器在實體層面為了效能與容錯可由多台伺服器組成叢集，但從網路架構觀點（Kurose & Ross 第 4、5 章），SDN 的核心特色是「**邏輯上集中式控制平面（logically centralized control plane）**」，與傳統路由器的去中心化（per-router）控制形成對比。
- **將 DNS 誤認為集中式資料庫**：因為所有網域名稱都從根網域 `.` 往下展開成樹狀階層，容易誤以為 DNS 是集中存放在單一主機；實際上 DNS 資料高度分散於全球成千上萬台伺服器中，同時具備「分散式」與「階層式」兩大特徵。
- **混淆 IETF 與其他標準組織**：網際網路核心協定（RFC）由 IETF 制訂；乙太網路（802.3）與無線區域網路（802.11）等底層區域網路標準則由電機電子工程師學會（Institute of Electrical and Electronics Engineers，IEEE）制訂；全球資訊網標準中，CSS 由全球資訊網協會（World Wide Web Consortium，W3C）制訂，HTML 現由 WHATWG 維護、W3C 參與合作。
