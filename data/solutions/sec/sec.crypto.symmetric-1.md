---
id: sec.crypto.symmetric-1
topic: sec.crypto.symmetric
source: 國立臺灣師範大學 110 學年度 碩士班招生考試 數學基礎 第 9(2) 題（5 分）
---

## 題目

考慮使用分塊移位密碼（transposition cipher，亦稱置換密碼）對明文訊息 `RUNNING REINDEERS` 進行加密，每個區塊（block）固定包含 $5$ 個英文字母。若最後一個區塊不足 $5$ 個字母，則在尾端補上足夠數量的字母 `X` 使長度成為 $5$ 的倍數。

假設加密前先移除明文中的空白字元再分組，並採用集合 $\{1, 2, 3, 4, 5\}$ 上的置換（permutation）$\sigma$：
$$\sigma(1) = 3,\quad \sigma(2) = 5,\quad \sigma(3) = 1,\quad \sigma(4) = 2,\quad \sigma(5) = 4$$
假設採用以下加密規則：將每個明文區塊 $p_1 p_2 p_3 p_4 p_5$ 加密為密文區塊
$$c_1 c_2 c_3 c_4 c_5 = p_{\sigma(1)} p_{\sigma(2)} p_{\sigma(3)} p_{\sigma(4)} p_{\sigma(5)}$$
請問加密後的密文為何？

## 解答

### 1. 前處理：移除空白、分塊與補齊（Padding）

將明文 `RUNNING REINDEERS` 移除空白字元後，得到長度為 $16$ 的字母序列：

```text
R U N N I N G R E I N D E E R S
```

因為每個區塊長度為 $5$，而 $16 = 3 \times 5 + 1$，最後一個區塊僅有 $1$ 個字母 `S`，需於尾端補上 $4$ 個 `X`，使總長度成為 $20$（共 $4$ 個區塊）：

- 區塊 1：`R U N N I`
- 區塊 2：`N G R E I`
- 區塊 3：`N D E E R`
- 區塊 4：`S X X X X`

### 2. 套用置換規則加密各區塊

由題給置換 $\sigma(1) = 3,\ \sigma(2) = 5,\ \sigma(3) = 1,\ \sigma(4) = 2,\ \sigma(5) = 4$，每個區塊的密文位置取法為：

$$c_1 c_2 c_3 c_4 c_5 = p_3\, p_5\, p_1\, p_2\, p_4$$

逐區塊計算如下：

| 區塊編號 | 明文 $(p_1, p_2, p_3, p_4, p_5)$ | $c_1 = p_3$ | $c_2 = p_5$ | $c_3 = p_1$ | $c_4 = p_2$ | $c_5 = p_4$ | 密文區塊 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `R U N N I` | `N` | `I` | `R` | `U` | `N` | `NIRUN` |
| 2 | `N G R E I` | `R` | `I` | `N` | `G` | `E` | `RINGE` |
| 3 | `N D E E R` | `E` | `R` | `N` | `D` | `E` | `ERNDE` |
| 4 | `S X X X X` | `X` | `X` | `S` | `X` | `X` | `XXSXX` |

### 3. 反推解密驗算

反置換 $\sigma^{-1}$ 滿足 $\sigma^{-1}(3)=1,\ \sigma^{-1}(5)=2,\ \sigma^{-1}(1)=3,\ \sigma^{-1}(2)=4,\ \sigma^{-1}(4)=5$，即明文 $p_1 p_2 p_3 p_4 p_5 = c_3 c_4 c_1 c_5 c_2$：
- `NIRUN` $\to$ `R U N N I`
- `RINGE` $\to$ `N G R E I`
- `ERNDE` $\to$ `N D E E R`
- `XXSXX` $\to$ `S X X X X`

還原結果與補齊後的明文完全一致。將四個密文區塊依序串接，即得最終密文 `NIRUN RINGE ERNDE XXSXX`。

## 答案

`NIRUN RINGE ERNDE XXSXX`（連寫為 `NIRUNRINGEERNDEXXSXX`）。若將置換定義為將明文第 $i$ 格移至密文第 $\sigma(i)$ 格，則使用的是反方向，所得密文為 `NNRIU RENIG EENRD XXSXX`。

## 常見錯誤

- **忘記先移除空白字元就分塊**：本題規定只對字母分組，若將 `RUNNING` 與 `REINDEERS` 中間的空白也計入區塊，會使後續所有區塊錯位。
- **混淆 $c_i = p_{\sigma(i)}$ 與 $c_{\sigma(i)} = p_i$ 兩種置換方向**：前者將原第 $\sigma(i)$ 格的字元放到密文第 $i$ 格（`RUNNI` $\to$ `NIRUN`）；後者則是將原第 $i$ 格的字元搬到密文第 $\sigma(i)$ 格（以本題的取值方向來看，等同套用 $\sigma^{-1}$，第一塊會是 `NNRIU`）。做題前務必確認置換定義方向。
- **算錯字串長度或漏補 `X`**：`RUNNING` 有 $7$ 個字母、`REINDEERS` 有 $9$ 個字母，合計 $16$ 個字母，除以 $5$ 餘 $1$，因此最後一塊是 `SXXXX`（須補 $4$ 個 `X`），不可少補或遺漏 `S`。
