---
id: os.sync.cs-1
topic: os.sync.cs
source: 國立中正大學 115 學年度 碩士班招生考試 計算機系統 第 7 題（30 分）
---

## 題目

考慮下列以原子操作（atomic operation）實作的簡易讀寫自旋鎖（Simple Reader-Writer Spinlock）：

```c
#define MAXVAL 0x40000000

void init_spinlock(int* lock) {
    *lock = MAXVAL;
}

void writer_lock(int* lock) {
    while (1) {
        int oldVal = atomic_sub(lock, MAXVAL);
        if (oldVal == MAXVAL) return;   // 成功取得鎖
        else atomic_add(lock, MAXVAL);  // 失敗，回滾
    }
}

void reader_lock(int* lock) {
    while (1) {
        int oldVal = atomic_sub(lock, 1);
        if (oldVal > 0) return;         // 成功取得鎖
        else atomic_add(lock, 1);       // 失敗，回滾
    }
}

void reader_unlock(int* lock) { atomic_add(lock, 1); }
void writer_unlock(int* lock) { atomic_add(lock, MAXVAL); }
```

已知 `atomic_sub(addr, val)` 會以原子方式將 `*addr` 減去 `val` 並回傳減法**之前**的舊值；`atomic_add(addr, val)` 則以原子方式將 `*addr` 加上 `val`。假設原子操作依同一全序生效，鎖定與解鎖也提供臨界區所需的記憶體同步。所有執行緒皆正確配對呼叫加鎖與解鎖函式、同時參與的讀者數不超過 `MAXVAL`，且 `*lock` 的加減過程不發生整數溢位。請證明：
(a) 寫者（Writer）與讀者（Reader）之間滿足**互斥（Mutual Exclusion）**。
(b) 多個讀者可以**同時進入臨界區（Concurrency）**。

## 解答

```fig-swim
title: (a) 寫者在裡面時，讀者看到的**舊值不大於 0**，所以進不去
caption: 圖中的 M 是 MAXVAL。深色是進了臨界區，斜線是沒搶到。
terms: os/critical section, os/mutual exclusion, os/atomic operation, !*lock|鎖的計數=大家共用的一個整數，沒人用的時候是 M, !M|MAXVAL=寫者一次減掉的大數, !舊值|舊值 oldVal=原子減法回傳的、減之前的值
cols: 寫者, 讀者
shared: *lock
寫者 | 減 M，舊值 M | 0 | cs
讀者 | 減 1，舊值 0 | −1 | wait
讀者 | 加回 1，再試 | 0 | wait
寫者 | 解鎖，加 M | M
讀者 | 減 1，舊值 M | M−1 | cs
```

```fig-swim
title: (b) 讀者一個接一個都進得去，**寫者被擋**
caption: 讀者只要舊值大於 0 就能進，寫者一定要剛好等於 M。只要還有讀者在，舊值就到不了 M。
terms: os/readers-writers problem, os/atomic operation, !*lock|鎖的計數=大家共用的一個整數，沒人用的時候是 M, !舊值|舊值 oldVal=原子減法回傳的、減之前的值
cols: 讀者 1, 讀者 2, 寫者
shared: *lock
讀者 1 | 舊值 M | M−1 | cs
讀者 2 | 舊值 M−1 | M−2 | cs
寫者 | 舊值 M−2 | −2 | wait
寫者 | 加回 M | M−2 | wait
```

### 建立系統不變量（System Invariant）

因所有對 `*lock` 的存取皆為原子操作，可依實際執行順序將所有 `atomic_sub` 與 `atomic_add` 線性化（linearize）為一嚴格全序。在任一原子操作之間的時刻，定義四個非負整數狀態計數器：
- $W_{\text{cs}} \ge 0$：目前已成功取得鎖且尚未呼叫 `writer_unlock`（位於臨界區內）的寫者數。
- $R_{\text{cs}} \ge 0$：目前已成功取得鎖且尚未呼叫 `reader_unlock`（位於臨界區內）的讀者數。
- $W_{\text{try}} \ge 0$：已執行 `atomic_sub(lock, MAXVAL)` 且判定失敗（`oldVal != MAXVAL`），但尚未執行回滾 `atomic_add(lock, MAXVAL)` 的寫者數。
- $R_{\text{try}} \ge 0$：已執行 `atomic_sub(lock, 1)` 且判定失敗（`oldVal <= 0`），但尚未執行回滾 `atomic_add(lock, 1)` 的讀者數。

初始時 `*lock` $= \text{MAXVAL}$ 且 $W_{\text{cs}} = R_{\text{cs}} = W_{\text{try}} = R_{\text{try}} = 0$。每次減法皆使對應計數器加 $1$，每次回滾或解鎖加法皆使對應計數器減 $1$，因此由數學歸納法可得在任一時刻皆成立以下不變量：
$$*lock = \text{MAXVAL} - (W_{\text{cs}} + W_{\text{try}})\cdot \text{MAXVAL} - (R_{\text{cs}} + R_{\text{try}})$$

---

### (a) 證明寫者與讀者之間的互斥性

採反證法。假設存在某一時刻，同時有至少一位寫者 $W$ 與一位讀者 $R$ 位於臨界區中。比較 $W$ 與 $R$ 各自成功進入臨界區的那一次原子減法（分別記為 $e_W$ 與 $e_R$），因原子操作具嚴格全序，必屬下列兩種情況之一：

1. **情況一：$e_W$ 先於 $e_R$ 執行**
   由於在 $e_R$ 執行時寫者 $W$ 仍在臨界區內（尚未呼叫 `writer_unlock`），故此時 $W_{\text{cs}} \ge 1$。依不變量，$R$ 執行 `atomic_sub(lock, 1)` 所讀得的舊值為：
   $$\text{oldVal}_R = \text{MAXVAL} - (W_{\text{cs}} + W_{\text{try}})\cdot \text{MAXVAL} - (R_{\text{cs}} + R_{\text{try}}) \le \text{MAXVAL} - 1 \cdot \text{MAXVAL} - 0 = 0$$
   因此條件 `oldVal > 0` 必為**假**，$R$ 無法通過判斷而必須執行 `atomic_add(lock, 1)` 回滾並繼續自旋，不可能進入臨界區。矛盾。

2. **情況二：$e_R$ 先於 $e_W$ 執行**
   由於在 $e_W$ 執行時讀者 $R$ 仍在臨界區內（尚未呼叫 `reader_unlock`），故此時 $R_{\text{cs}} \ge 1$。依不變量，$W$ 執行 `atomic_sub(lock, MAXVAL)` 所讀得的舊值為：
   $$\text{oldVal}_W = \text{MAXVAL} - (W_{\text{cs}} + W_{\text{try}})\cdot \text{MAXVAL} - (R_{\text{cs}} + R_{\text{try}}) \le \text{MAXVAL} - 0 - 1 = \text{MAXVAL} - 1 < \text{MAXVAL}$$
   因此條件 `oldVal == MAXVAL` 必為**假**，$W$ 無法通過判斷而必須執行 `atomic_add(lock, MAXVAL)` 回滾並繼續自旋，不可能進入臨界區。矛盾。

兩種情況皆導出矛盾，故寫者與讀者不可能同時位於臨界區，得證兩者滿足互斥性。（同理，若 $W_1$ 在臨界區中則 $W_{\text{cs}} \ge 1 \implies *lock \le 0 < \text{MAXVAL}$，另一寫者 $W_2$ 亦無法進入，寫者彼此間亦互斥。）

---

### (b) 證明多個讀者可同時進入臨界區

考慮 $k$ 位讀者 $R_1, R_2, \dots, R_k$（其中 $2 \le k \le \text{MAXVAL} = 2^{30}$）在無寫者持有鎖亦無寫者暫扣鎖（$W_{\text{cs}} = W_{\text{try}} = 0$，且初始 $R_{\text{cs}} = R_{\text{try}} = 0$）時依序呼叫 `reader_lock(lock)`，且尚未呼叫 `reader_unlock`：

1. 當第 $i$ 位讀者 $R_i$（$1 \le i \le k$）執行 `atomic_sub(lock, 1)` 時，前 $i - 1$ 位讀者皆已成功進入臨界區，此時 $R_{\text{cs}} = i - 1$ 且 $W_{\text{cs}} = W_{\text{try}} = R_{\text{try}} = 0$。
2. 代入不變量，第 $i$ 位讀者取得的舊值為：
   $$\text{oldVal}_i = \text{MAXVAL} - (i - 1) = \text{MAXVAL} - i + 1$$
3. 由於 $i \le k \le \text{MAXVAL}$，必有：
   $$\text{oldVal}_i \ge \text{MAXVAL} - \text{MAXVAL} + 1 = 1 > 0$$
4. 因此對每一位 $R_i$（$i = 1, 2, \dots, k$），判斷式 `if (oldVal > 0)` 皆成立，每位讀者皆立即從 `reader_lock` 返回並進入臨界區，無須等待先前進入的讀者呼叫 `reader_unlock`。
5. （補充）即使某位寫者在途中短暫嘗試 `atomic_sub(lock, MAXVAL)` 使 $W_{\text{try}} = 1$，該寫者必然失敗，接著執行 `atomic_add(lock, MAXVAL)` 回滾使 $W_{\text{try}}$ 歸零；若沒有其他未回滾的嘗試，`*lock` 回復為 $\text{MAXVAL} - R_{\text{cs}} > 0$（當 $R_{\text{cs}} < \text{MAXVAL}$），回滾完成、又沒有其他人正在嘗試時，後續自旋中的讀者就能測得 `oldVal > 0`，與既有讀者同時進入臨界區。這裡只說明做得到，不保證等多久。

因此，至多可有 $\text{MAXVAL} = 2^{30}$ 位讀者同時進入臨界區，得證多讀者並行性。

## 答案

透過狀態不變量 $*lock = \text{MAXVAL} - (W_{\text{cs}} + W_{\text{try}})\cdot\text{MAXVAL} - (R_{\text{cs}} + R_{\text{try}})$ 可得：
- (a) 寫者在臨界區內時 $*lock \le 0$，使所有讀者的 `oldVal > 0` 失敗；讀者在臨界區內時 $*lock \le \text{MAXVAL} - 1$，使所有寫者的 `oldVal == MAXVAL` 失敗，故讀寫必互斥。
- (b) 無寫者持有或暫扣鎖時，第 $i$ 位讀者（$1 \le i \le \text{MAXVAL}$）執行原子減 $1$ 時讀得 $\text{oldVal}_i = \text{MAXVAL} - i + 1 \ge 1 > 0$，因此至多 $\text{MAXVAL} = 2^{30}$ 位讀者可不互相阻塞而同時進入臨界區。

## 常見錯誤

- **忽略失敗後尚未回滾的暫態執行緒（$W_{\text{try}}, R_{\text{try}}$）**：證明不變量時只寫 $*lock = \text{MAXVAL} - W_{\text{cs}}\cdot\text{MAXVAL} - R_{\text{cs}}$，未計入「已執行 `atomic_sub` 但尚未 `atomic_add` 回滾」的執行緒，會使不變量在併發交錯時不成立。
- **忘記 `atomic_sub` 回傳的是減法前的舊值**：誤把 `oldVal` 當作減法後的新值，會錯以為第 $\text{MAXVAL}$ 位讀者（`oldVal == 1`、減後為 $0$）會失敗，或誤判寫者的成功條件。
- **未點出整數溢位的邊界前提**：若未假設同時讀者數不超過 `MAXVAL` 且運算不溢位，在 $32$ 位元有號整數下多位寫者同時減去 `0x40000000` 可能發生有號溢位（wrap-around）而破壞符號判斷。
