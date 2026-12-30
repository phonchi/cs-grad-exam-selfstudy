---
id: os.storage.disk-1
topic: os.storage.disk
source: 國立政治大學 106 學年度 碩士班招生考試 作業系統 第 3(c) 題（10 分）
---

## 題目

在採用連續配置（contiguous allocation）的磁碟檔案系統中，為避免刪除檔案後留下外部碎裂空洞，一種做法是在檔案移除後執行磁碟緊縮（disk compaction），將檔案逐一搬移至新位置。由於每個檔案皆連續儲存，讀取一個檔案需要一次尋軌時間（seek time）、一次平均旋轉延遲（average rotational delay），再以全速傳輸資料；將該檔案寫回磁碟新位置時亦須花費相同步驟與時間。

已知磁碟參數如下：
- 尋軌時間：$5\text{ ms}$
- 磁碟轉速：$15{,}000\text{ rpm}$（每分鐘轉數）
- 資料傳輸速率：$4\text{ MB/s}$
- 平均檔案大小：$4\text{ KB}$

假設磁碟容量與傳輸速率皆採十進位制（$1\text{ KB} = 10^3\text{ 位元組}$、$1\text{ MB} = 10^6\text{ 位元組}$、$1\text{ GB} = 10^9\text{ 位元組}$），平均旋轉延遲為旋轉半圈的時間，且欲緊縮之半顆磁碟區域存滿平均大小為 $4\text{ KB}$ 的檔案。請問：
1. 將一個檔案自磁碟讀入主記憶體，再寫回磁碟新位置，共需耗時多少毫秒？
2. 依上述數值，緊縮一顆 $8\text{ GB}$ 磁碟的一半容量共需耗時多久？

## 解答

```fig-graph
title: 搬一個檔案要讀一次、寫一次，共 16 ms，**真正傳資料只有 2 ms**
caption: 讀、寫各傳輸 1 ms，其他時間都在等磁頭和碟片。斜線是等碟片轉過來。
terms: os/seek time, os/rotational latency, !傳|傳輸時間 transfer time=資料真的在讀出或寫入的時間, !ms|毫秒=千分之一秒
height: 140
t 4,28 | 讀出 | b start
n a | 44,6,180,38 | 尋軌 / 5 ms | own
n b | 224,6,72,38 | 等半圈 / 2 ms | ready
n c | 296,6,36,38 | 傳 / 1 ms | shared
t 44,60 | 0 | mute
t 224,60 | 5 | mute
t 296,60 | 7 | mute
t 332,60 | 8 | mute
t 4,102 | 寫回 | b start
n d | 44,80,180,38 | 尋軌 / 5 ms | own
n e | 224,80,72,38 | 等半圈 / 2 ms | ready
n f | 296,80,36,38 | 傳 / 1 ms | shared
t 44,134 | 8 | mute
t 224,134 | 13 | mute
t 296,134 | 15 | mute
t 330,134 | 16 | mute
```

1. **計算單次讀取（或寫入）一個 $4\text{ KB}$ 檔案的耗時**：
   - **尋軌時間**：$t_{\text{seek}} = 5\text{ ms}$。
   - **平均旋轉延遲**：
     轉速為 $15{,}000\text{ rpm} = \dfrac{15{,}000}{60} = 250\text{ 轉/秒}$，故旋轉一圈需時：
     $$t_{\text{rev}} = \frac{1}{250}\text{ s} = 4\text{ ms}$$
     平均旋轉延遲為半圈時間：
     $$t_{\text{rot}} = \frac{t_{\text{rev}}}{2} = 2\text{ ms}$$
   - **資料傳輸時間**：
     $$t_{\text{xfer}} = \frac{4\text{ KB}}{4\text{ MB/s}} = \frac{4 \times 10^3\text{ 位元組}}{4 \times 10^6\text{ 位元組/秒}} = 10^{-3}\text{ s} = 1\text{ ms}$$
   - 單次讀取（或寫入）一個檔案所需時間：
     $$t_{\text{io}} = t_{\text{seek}} + t_{\text{rot}} + t_{\text{xfer}} = 5 + 2 + 1 = 8\text{ ms}$$

2. **計算搬移（讀出再寫回）一個檔案的總時間**：
   讀取入主記憶體與寫回新位置各需 $8\text{ ms}$：
   $$t_{\text{move}} = 2 \times t_{\text{io}} = 2 \times 8\text{ ms} = 16\text{ ms}$$

3. **計算緊縮半顆 $8\text{ GB}$ 磁碟的總耗時**：
   - 需搬移的資料總量為 $\dfrac{8\text{ GB}}{2} = 4\text{ GB} = 4 \times 10^9\text{ 位元組}$。
   - 對應的平均檔案個數為：
     $$N = \frac{4 \times 10^9\text{ 位元組}}{4 \times 10^3\text{ 位元組/檔}} = 10^6\text{ 個檔案}$$
   - 總緊縮時間為：
     $$T_{\text{compact}} = N \times t_{\text{move}} = 10^6 \times 16\text{ ms} = 16{,}000\text{ s}$$
   - 換算為時分秒：$16{,}000\text{ s} = 4\text{ 小時 } 26\text{ 分 } 40\text{ 秒}$（約 $266.67$ 分鐘或 $4.44$ 小時）。

## 答案

1. 讀取並寫回一個檔案共需 **$16\text{ ms}$**。
2. 緊縮半顆 $8\text{ GB}$ 磁碟共需 **$16{,}000\text{ 秒}$**（即 $4$ 小時 $26$ 分 $40$ 秒，約 $4.44$ 小時）。

## 常見錯誤

- **平均旋轉延遲忘記除以 $2$**：直接以轉一圈的 $4\text{ ms}$ 當成平均旋轉延遲，導致單次存取錯算為 $10\text{ ms}$、搬移錯算為 $20\text{ ms}$。
- **忘記「讀出＋寫回」共兩次存取**：僅計算單次讀取的 $8\text{ ms}$ 而未乘以 $2$，忽略了寫回磁碟新位置同樣需要尋軌、旋轉延遲與傳輸時間。
- **誤對整顆 $8\text{ GB}$ 計算而非半顆 $4\text{ GB}$**：漏看題目要求「half of an 8-GB disk」，導致答案變成兩倍（$32{,}000$ 秒）。
