---
id: algo.analysis.recurrence-2
topic: algo.analysis.recurrence
source: 中央大學 108 學年度 碩士班招生考試 資料結構與演算法 第 III-1(b) 題（8 分）
---

## 題目

考慮經典的分治法合併排序（Merge Sort）演算法：對長度為 $n$ 的陣列，若 $n \le 1$ 直接返回；否則將陣列對半切分為長度分別為 $\lceil n/2 \rceil$ 與 $\lfloor n/2 \rfloor$ 的兩個子陣列，各自遞迴排序後，再呼叫線性時間的合併程序 `MERGE` 將兩條已排序子陣列合併為一條長度為 $n$ 的已排序陣列。請建立其時間複雜度遞迴式，並推導合併排序在 Big-O 表示法下的時間複雜度。

## 解答

設 $T(n)$ 為合併排序處理長度為 $n$ 的陣列所需之執行時間。

**步驟一：建立遞迴式**

1. **基底情況（$n = 1$）**：不需切分與合併，花費常數時間 $T(1) = \Theta(1)$。
2. **遞迴情況（$n > 1$）**：
   - **分割（Divide）**：計算中點索引 $q = \lfloor (p + r)/2 \rfloor$，耗時 $\Theta(1)$。
   - **征服（Conquer）**：遞迴對左右兩半各執行一次合併排序，耗時 $T(\lceil n/2 \rceil) + T(\lfloor n/2 \rfloor)$。為便於分析，設 $n = 2^k$（一般 $n$ 可由單調性夾擠得相同漸近階），則為 $2T(n/2)$。
   - **合併（Combine）**：`MERGE` 程序將左右兩半複製至暫存陣列後，以雙指標線性掃描寫回原陣列，共執行 $n$ 次比較與寫回，耗時 $\Theta(n)$。

綜合上述，遞迴式為：

$$T(n) = \begin{cases} c_1, & n = 1, \\ 2T\!\left(\dfrac{n}{2}\right) + c_2 n, & n > 1 \end{cases}$$

其中 $c_1, c_2 > 0$ 為常數。

**步驟二：求解遞迴式**

**方法一：反覆展開（遞迴樹法）**

設 $n = 2^k$（即 $k = \log_2 n$），逐層展開：

$$\begin{aligned}
T(n) &= 2T\!\left(\frac{n}{2}\right) + c_2 n \\
     &= 2\left[2T\!\left(\frac{n}{4}\right) + c_2\frac{n}{2}\right] + c_2 n = 4T\!\left(\frac{n}{4}\right) + 2c_2 n \\
     &= 2^i T\!\left(\frac{n}{2^i}\right) + i \cdot c_2 n \\
     &\;\;\vdots \\
     &= 2^k T(1) + k \cdot c_2 n \\
     &= c_1 n + c_2 n \log_2 n
\end{aligned}$$

當 $n$ 不是 $2$ 的次方時，因 $T(n)$ 單調遞增且存在 $2^k \le n < 2^{k+1}$，故 $T(n) \le T(2^{k+1}) = O(2^{k+1}\log 2^{k+1}) = O(n \log n)$，同理下界亦為 $\Omega(n \log n)$。

**方法二：主定理（Master Theorem）**

對 $T(n) = aT(n/b) + f(n)$，本題 $a = 2$、$b = 2$、$f(n) = \Theta(n)$：
- 臨界函數為 $n^{\log_b a} = n^{\log_2 2} = n^1 = n$。
- 因 $f(n) = \Theta(n^{\log_b a})$，符合主定理第 2 種情況（Case 2），直接得：
  $$T(n) = \Theta(n \log n)$$

無論最好、平均或最壞情況，`MERGE` 都必須走訪全部 $n$ 筆元素，遞迴結構完全不依賴輸入資料分布，故時間複雜度恆為 $\Theta(n \log n)$，以 Big-O 表示即為 $O(n \log n)$。

## 答案

合併排序的時間複雜度為 $O(n \log n)$（緊界為 $\Theta(n \log n)$，最好、平均與最壞情況皆同）。

## 常見錯誤

- **誤認合併排序的最壞時間複雜度是 $O(n^2)$**：那是快速排序（Quicksort）因樞軸切分不均才可能發生的最壞情況；合併排序每次都固定對半切分，最壞情況仍維持 $O(n \log n)$。
- **忘記計入 `MERGE` 階段的 $\Theta(n)$ 成本**：若將遞迴式誤寫為 $T(n) = 2T(n/2) + O(1)$，會錯算成 $O(n)$；必須將線性時間的合併成本寫入非遞迴項。
- **分析時未假設或處理 $n$ 非 $2$ 的次方**：直接展開 $n/2^k = 1$ 時應註明設 $n = 2^k$，並說明對一般正整數 $n$ 可透過夾擠於相鄰兩個 $2$ 的次方之間推廣至相同的 $\Theta(n \log n)$。
