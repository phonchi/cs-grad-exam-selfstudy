---
id: ds.sort.compare-2
topic: ds.sort.compare
source: 臺北科技大學 113 學年度 碩士班招生考試 計算機概論 第 4(3) 題（4 分）
---

## 題目

已知兩個集合 $A$ 與 $B$ 分別以遞增排序的序列儲存，其中元素皆互不重複。請設計一個高效率的演算法來計算兩集合的對稱差（symmetric difference）$A \oplus B$，也就是屬於 $A$ 或屬於 $B$、但不同時屬於兩者的所有元素所構成的集合。請寫出虛擬碼並分析其時間複雜度。

## 解答

由於集合 $A$ 與 $B$ 皆已由小到大排序，可採用類似合併排序（Merge Sort）中「合併（merge）」階段的雙指標（two-pointer）掃描法。設 $|A| = m$、$|B| = n$，並令索引 $i$ 與 $j$ 分別指向 $A$ 與 $B$ 的開頭，結果序列為 $R$：

1. 當 $i < m$ 且 $j < n$ 時，比較 $A[i]$ 與 $B[j]$：
   - 若 $A[i] < B[j]$：因 $B$ 已排序，$A[i]$ 不可能出現在 $B[j \dots n-1]$ 中，故 $A[i] \in A \setminus B$，將 $A[i]$ 加入 $R$，並令 $i \leftarrow i + 1$。
   - 若 $A[i] > B[j]$：同理，$B[j]$ 不可能出現在 $A[i \dots m-1]$ 中，故 $B[j] \in B \setminus A$，將 $B[j]$ 加入 $R$，並令 $j \leftarrow j + 1$。
   - 若 $A[i] = B[j]$：此元素同時屬於 $A$ 與 $B$，不應放入對稱差，直接同時令 $i \leftarrow i + 1$ 與 $j \leftarrow j + 1$。
2. 當其中一個序列掃描完畢後，另一序列剩餘的所有元素必定不會出現在已結束的序列中，因此全部依序加入 $R$。

**虛擬碼：**

```text
Algorithm SymmetricDifference(A[0..m-1], B[0..n-1])
    i <- 0
    j <- 0
    R <- empty list

    while i < m and j < n do
        if A[i] < B[j] then
            append A[i] to R
            i <- i + 1
        else if A[i] > B[j] then
            append B[j] to R
            j <- j + 1
        else
            i <- i + 1
            j <- j + 1
        end if
    end while

    while i < m do
        append A[i] to R
        i <- i + 1
    end while

    while j < n do
        append B[j] to R
        j <- j + 1
    end while

    return R
```

**複雜度分析：**

- 每次進入第一個 `while` 迴圈，索引 $i + j$ 至少增加 $1$（相等時增加 $2$）；後續兩個收尾 `while` 迴圈各自把尚未走完的索引推到終點。
- 每個元素最多被讀取與加入結果序列各一次，每次迭代花費 $O(1)$ 時間。
- 因此總時間複雜度為 $\Theta(m + n) = \Theta(|A| + |B|)$。若計算結果本身不計入額外輔助空間，額外空間複雜度為 $O(1)$（含輸出序列 $R$ 則為 $O(|A| + |B|)$）。

## 答案

採用雙指標線性掃描（如上虛擬碼），於遇到相等元素時同時略過並遞增兩指標，遇到不等時將較小者加入結果並遞增對應指標，最後補上未掃描完的剩餘元素。時間複雜度為 $\Theta(|A| + |B|)$。

## 常見錯誤

- **使用巢狀迴圈逐一比對**：對 $A$ 中每個元素掃描整個 $B$（再反向做一次）會導致 $O(|A|\cdot|B|)$ 時間，沒有善用「輸入已排序」的條件。
- **忘記處理剩餘元素**：當其中一個序列先到達尾端時，若未補上兩個收尾迴圈，會漏掉另一序列較大的元素。
- **兩元素相等時只遞增其中一個指標**：若 $A[i] = B[j]$ 時只將 $i$ 加 $1$ 而不將 $j$ 加 $1$，下一輪比較 $A[i+1]$ 與 $B[j]$ 時必有 $A[i+1] > B[j]$，反而會把重複元素 $B[j]$ 錯誤加入結果。
