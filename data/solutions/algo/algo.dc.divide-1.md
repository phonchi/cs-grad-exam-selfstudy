---
id: algo.dc.divide-1
topic: algo.dc.divide
source: 中央大學 108 學年度 碩士班招生考試 資料結構與演算法 第 III-1(a) 題（9 分）
---

## 題目

已知一個輔助合併程序 `MERGE(A, p, q, r)`，其功能為：
- **輸入**：陣列 $A$ 與滿足 $p \le q < r$ 的索引 $p, q, r$，且已知子陣列 $A[p \dots q]$ 與 $A[q+1 \dots r]$ 各自皆已依由小到大排序。
- **輸出**：將兩個已排序子陣列合併並寫回 $A$（合併程序可使用輔助陣列），使子陣列 $A[p \dots r]$ 依由小到大排序。

請以此 `MERGE` 程序為基礎，設計完整的分治法（divide-and-conquer）合併排序演算法，須清楚寫出輸入（Input）、輸出（Output）與完整虛擬碼，並說明其分治步驟與正確性。

## 解答

**分治法三步驟：**

1. **分割（Divide）**：若子陣列長度超過 $1$（即 $p < r$），計算中點索引 $q = \lfloor (p + r) / 2 \rfloor$，將子陣列 $A[p \dots r]$ 切分為左右兩半 $A[p \dots q]$ 與 $A[q+1 \dots r]$。
2. **征服（Conquer）**：遞迴呼叫 `MERGE-SORT(A, p, q)` 與 `MERGE-SORT(A, q + 1, r)`，分別將左右兩個子陣列排序；當 $p \ge r$（子陣列長度為 $0$ 或 $1$）時已自然有序，直接返回作為遞迴基底條件。
3. **合併（Combine）**：呼叫 `MERGE(A, p, q, r)`，將已各自排序完成的 $A[p \dots q]$ 與 $A[q+1 \dots r]$ 合併為有序的 $A[p \dots r]$。

**完整演算法虛擬碼：**

```text
Algorithm MERGE-SORT(A, p, r)
Input:
    A: 存放待排序元素的陣列（索引自 1 起始）
    p, r: 陣列 A 的起點與終點索引（初始呼叫為 p = 1, r = n，其中 n 為陣列長度）
Output:
    陣列 A，其中子陣列 A[p .. r] 的元素已依由小到大排序

1.  if p < r then
2.      q <- floor((p + r) / 2)
3.      MERGE-SORT(A, p, q)
4.      MERGE-SORT(A, q + 1, r)
5.      MERGE(A, p, q, r)
6.  end if
```

對完整陣列 $A[1 \dots n]$ 排序時，由主程序呼叫 `MERGE-SORT(A, 1, n)`（若 $n = 0$，因 $1 < 0$ 為假直接結束）。

**正確性與終止性驗證：**

- **滿足 `MERGE` 前置條件與嚴格縮小規模**：只要進入 `if p < r` 分支，就有 $r \ge p + 1$，因此：
  $$p \le \left\lfloor \frac{p + r}{2} \right\rfloor = q < r$$
  由此可知：
  1. 左半部長度 $q - p + 1 < r - p + 1$、右半部長度 $r - q < r - p + 1$，兩者規模皆嚴格小於原區間長度，且兩者皆至少含 $1$ 個元素，故遞迴必定在有限步內觸及基底條件 $p = r$ 而終止。
  2. 呼叫 `MERGE(A, p, q, r)` 前必滿足 $p \le q < r$；由數學歸納法假設，第 3 行與第 4 行已將 $A[p \dots q]$ 與 $A[q+1 \dots r]$ 排序完成，故第 5 行 `MERGE` 必將整個 $A[p \dots r]$ 正確排序。

## 答案

```text
Algorithm MERGE-SORT(A, p, r)
Input:  陣列 A 與索引範圍 p, r（排序全陣列 A[1..n] 時呼叫 MERGE-SORT(A, 1, n)）
Output: 子陣列 A[p..r] 依由小到大排序後的陣列 A

1. if p < r then
2.     q <- floor((p + r) / 2)
3.     MERGE-SORT(A, p, q)
4.     MERGE-SORT(A, q + 1, r)
5.     MERGE(A, p, q, r)
6. end if
```

## 常見錯誤

- **終止條件誤寫為 `p <= r`**：當 `p == r` 時子陣列只剩 1 個元素，若仍進入遞迴會算出 `q = p`，導致 `MERGE-SORT(A, p, p)` 無窮遞迴。
- **計算中點時忘記向下取整（`floor`）或誤用向上取整（`ceil`）**：若在 `r = p + 1` 時向上取整得 `q = r`，會違反 `MERGE` 的條件 $q < r$，且左半呼叫 `MERGE-SORT(A, p, r)` 造成無窮遞迴。
- **左右子陣列邊界重疊或漏元素**：左半為 $A[p \dots q]$，右半必須從 $q + 1$ 開始（$A[q+1 \dots r]$）；若誤寫為 $A[q \dots r]$，兩個範圍會重疊。若 $r=p+1$，右半範圍與原範圍相同，遞迴無法終止。
