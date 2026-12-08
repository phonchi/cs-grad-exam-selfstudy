---
id: algo.analysis.asymp-1
topic: algo.analysis.asymp
source: 臺灣師範大學 115 學年度 碩士班招生考試 軟體基礎 第 1 題（10 分）
---

## 題目

下方虛擬碼實作一個一維卷積神經網路（1-D Convolutional Neural Network, 1-D CNN）層的前向傳播（forward pass），卷積核大小為 $k$、步幅（stride）為 $1$、膨脹率（dilation rate）為 $1$ 且無偏置項（bias）。輸入特徵張量為 $X \in \mathbb{R}^{C_{\text{in}} \times L}$，權重張量為 $W \in \mathbb{R}^{C_{\text{out}} \times C_{\text{in}} \times k}$，輸出特徵張量為 $Y \in \mathbb{R}^{C_{\text{out}} \times (L - k + 1)}$（其中 $C_{\text{in}}, C_{\text{out}}, k, L$ 皆為正整數）：

```text
Algorithm 1D-Convolution(X, W)
    for i = 0 to C_out - 1 do
        for j = 0 to L - k do
            sum_val <- 0
            for c = 0 to C_in - 1 do
                for m = 0 to k - 1 do
                    sum_val <- sum_val + X[c, j + m] * W[i, c, m]
                end for
            end for
            Y[i, j] <- sum_val
        end for
    end for
    return Y
```

假設 $k \ll L$，請以 $\Theta$ 符號（Big-$\Theta$ notation）表示此演算法的最壞執行時間，並以 $C_{\text{in}}, C_{\text{out}}, k, L$ 表示之。

## 解答

逐層計算四層巢狀迴圈的執行次數（各迴圈的起始與終止邊界皆為確定常數，且內部無條件跳出，故最好與最壞執行次數完全相同）：

1. **最外層 `for i = 0 to C_out - 1`**：共執行 $C_{\text{out}}$ 次。
2. **第二層 `for j = 0 to L - k`**：索引從 $0$ 到 $L - k$（含兩端），共執行 $(L - k) - 0 + 1 = L - k + 1$ 次。
   - 在此層中，`sum_val <- 0` 與 `Y[i, j] <- sum_val` 皆為 $O(1)$ 操作，各執行 $C_{\text{out}} \cdot (L - k + 1)$ 次。
3. **第三層 `for c = 0 to C_in - 1`**：共執行 $C_{\text{in}}$ 次。
4. **最內層 `for m = 0 to k - 1`**：共執行 $k$ 次。
   - 最內層迴圈主體為一次陣列索引讀取、乘法與加法累加，耗費 $\Theta(1)$ 時間。

將總執行時間寫為各項加總：

$$T(C_{\text{in}}, C_{\text{out}}, k, L) = \sum_{i=0}^{C_{\text{out}}-1} \sum_{j=0}^{L-k} \left( c_1 + \sum_{c=0}^{C_{\text{in}}-1} \sum_{m=0}^{k-1} c_2 \right)$$

其中 $c_1, c_2 > 0$ 為常數。直接化簡可得：

$$T(C_{\text{in}}, C_{\text{out}}, k, L) = C_{\text{out}} (L - k + 1) \bigl(c_1 + c_2 C_{\text{in}} k\bigr)$$

由於 $C_{\text{in}} \ge 1$ 且 $k \ge 1$，有 $c_2 C_{\text{in}} k \le c_1 + c_2 C_{\text{in}} k \le (c_1 + c_2) C_{\text{in}} k$，因此：

$$T(C_{\text{in}}, C_{\text{out}}, k, L) = \Theta\bigl(C_{\text{out}} \cdot C_{\text{in}} \cdot k \cdot (L - k + 1)\bigr)$$

最後套用題目條件 $k \ll L$：當 $k \le L/2$ 時，恆有 $\frac{1}{2} L < L - k + 1 \le L$，即 $L - k + 1 = \Theta(L)$。代入得最終結果：

$$T(C_{\text{in}}, C_{\text{out}}, k, L) = \Theta(C_{\text{out}} \cdot C_{\text{in}} \cdot k \cdot L)$$

## 答案

$$\Theta(C_{\text{in}} \cdot C_{\text{out}} \cdot k \cdot L)$$

## 常見錯誤

- **誤用條件 $k \ll L$ 把因子 $k$ 直接消掉**：條件 $k \ll L$ 僅用於將加項 $L - k + 1$ 簡化為 $\Theta(L)$；乘法因子 $k$（來自最內層迴圈次數）不可省去，否則會漏掉卷積核長度對運算量的線性影響。
- **漏算第二層迴圈的 $+1$ 或寫成 $L - k$**：`for j = 0 to L - k` 包含 $0$ 與 $L - k$ 兩端，精確次數為 $L - k + 1$（對應輸出長度）；雖在 $k \ll L$ 下同為 $\Theta(L)$，推導過程應寫出正確的 $L - k + 1$。
- **誤把二維卷積公式套進一維卷積**：一維卷積只有單一空間維度 $L$ 與單一卷積核維度 $k$，不會出現 $k^2$ 或 $L^2$。
