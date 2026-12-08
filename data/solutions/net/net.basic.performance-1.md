---
id: net.basic.performance-1
topic: net.basic.performance
source: 國立臺北科技大學 106 學年度 碩士班招生考試 計算機概論 第 二-5 題（4 分）
---

## 題目

主機 A 與主機 B 之間以一條傳輸速率為 $R\ \text{bps}$（bits per second，每秒位元數）的單一通訊鏈路相連。已知兩部主機相距 $d$ 公尺（meters），訊號沿該鏈路的傳播速度（propagation speed）為 $p$ 公尺／秒（meters/sec）。今主機 A 欲傳送一個大小為 $L$ 位元（bits）的封包至主機 B，請以 $d$、$p$、$L$、$R$ 表示下列兩項時間（並註明單位）：

- (1) 此鏈路的傳播延遲（propagation delay）。
- (2) 此封包的傳輸時間（transmission time，亦稱傳輸延遲 transmission delay）。

## 解答

依據 Kurose & Ross《Computer Networking: A Top-Down Approach》第 1 章對封包交換延遲的定義，節點間傳遞一個封包的兩種基本物理時間分量分別推導如下：

### (1) 傳播延遲（Propagation Delay，$d_{\text{prop}}$）

傳播延遲是指**單一位元（訊號電磁波或光脈衝）進入物理傳輸媒介後，從鏈路起點（主機 A）傳播至鏈路終點（主機 B）所需的時間**。它僅取決於兩端之間的物理距離 $d$（公尺）以及訊號在該媒介中的傳播速度 $p$（公尺／秒），與封包大小 $L$ 及鏈路傳輸速率 $R$ 無關：

$$d_{\text{prop}} = \frac{d}{p}\ \text{（秒）}$$

因次檢查：$\dfrac{\text{meters}}{\text{meters/sec}} = \text{sec}$。

### (2) 傳輸時間（Transmission Time，$d_{\text{trans}}$）

傳輸時間（亦稱傳輸延遲）是指**主機 A 將整個封包的全部 $L$ 個位元依序推上（發射至）傳輸鏈路所需的時間**。它僅取決於封包長度 $L$（位元）以及鏈路的傳輸速率（頻寬）$R$（位元／秒），與兩主機之間的距離 $d$ 及傳播速度 $p$ 無關：

$$d_{\text{trans}} = \frac{L}{R}\ \text{（秒）}$$

因次檢查：$\dfrac{\text{bits}}{\text{bits/sec}} = \text{sec}$。

（補充：若忽略處理延遲與排隊延遲，整個封包從主機 A 開始送出第一位元到主機 B 收到最後一位元的端對端總時間為 $d_{\text{total}} = d_{\text{trans}} + d_{\text{prop}} = \dfrac{L}{R} + \dfrac{d}{p}$。）

## 答案

- (1) 傳播延遲：$d_{\text{prop}} = \dfrac{d}{p}$ 秒
- (2) 傳輸時間：$d_{\text{trans}} = \dfrac{L}{R}$ 秒

## 常見錯誤

- **把「傳播延遲」與「傳輸延遲」兩者公式對調**：記法是「傳播（propagation）看距離與波速（$d / p$），傳輸（transmission）看資料量與頻寬（$L / R$）」。
- **沿用教科書預設符號 $s$ 而未依題意改寫為 $p$**：Kurose & Ross 課本常以 $s$ 表示傳播速度（$d/s$），但此處明確指定傳播速度符號為 $p$，作答必須寫成 $d/p$。
- **忽略封包大小單位與速率單位的一致性**：實際代值計算時，若封包大小以位元組（Bytes，B）給出而速率以位元／秒（bps）給出，必須先乘以 $8$ 將位元組換算為位元（$1\ \text{Byte} = 8\ \text{bits}$）後再代入 $L / R$。
