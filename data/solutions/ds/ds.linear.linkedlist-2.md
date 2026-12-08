---
id: ds.linear.linkedlist-2
topic: ds.linear.linkedlist
source: 臺灣師範大學 114 學年度 碩士班招生考試 軟體基礎 第一(三) 題（10 分）
---

## 題目

下方 C 語言函式 `mergeSortedLists` 將兩條已依遞增順序排列的單向鏈結串列（singly linked list）`list1` 與 `list2`（兩者皆可能為空指標 `NULL`，且假設兩條串列無共用節點）合併為單一遞增鏈結串列並回傳其首節點指標。程式使用一個虛擬頭節點（dummy node）簡化邊界處理，請補齊程式碼中的五個空格 `(8)` 至 `(12)`：

```c
struct Node {
    int data;
    struct Node* next;
};

struct Node* mergeSortedLists(struct Node* list1, struct Node* list2) {
    struct Node dummy;
    struct Node* tail = &dummy;
    dummy.next = NULL;

    while (list1 != NULL && list2 != NULL) {
        if (list1->data < list2->data) {
            tail->next = list1;
            list1 = __(8)__;
        } else {
            tail->next = list2;
            list2 = __(9)__;
        }
        tail = __(10)__;
    }

    if (list1 != NULL) {
        tail->next = __(11)__;
    } else {
        tail->next = __(12)__;
    }

    return dummy.next;
}
```

## 解答

函式維護一個指向已合併串列尾端的指標 `tail`，初始指向虛擬節點 `dummy`。

1. **主迴圈比較並串接較小節點（空格 `(8)`、`(9)`、`(10)`）**：
   - 當 `list1` 與 `list2` 皆非 `NULL` 時，比較兩條串列目前最前端的節點值：
   - 若 `list1->data < list2->data`：先將 `tail->next` 指向 `list1`（把該節點接到合併串列尾端），接著 `list1` 必須前進至下一個待處理節點，故 `(8)` 應填入 `list1->next`。
   - 否則（`list1->data >= list2->data`）：先將 `tail->next` 指向 `list2`，接著 `list2` 前進至下一個節點，故 `(9)` 應填入 `list2->next`。
   - 完成上述任一分支後，已合併串列多了一個新尾節點（位於 `tail->next`），因此必須將尾指標往前推一格：`tail = tail->next`，故 `(10)` 應填入 `tail->next`。

2. **串接剩餘串列（空格 `(11)`、`(12)`）**：
   - 跳出 `while` 迴圈時，`list1` 與 `list2` 至少有一條已為 `NULL`。
   - 若 `list1 != NULL`，代表 `list1` 尚有剩餘且已排序的節點，直接整條掛到 `tail->next` 即可，故 `(11)` 應填入 `list1`。
   - 否則 `list1 == NULL`，無論 `list2` 仍有剩餘節點或同樣為 `NULL`，將 `tail->next` 指向 `list2` 皆正確（若 `list2 == NULL` 則恰好為串列結尾），故 `(12)` 應填入 `list2`。

3. **範例追蹤驗證**：
   - 設 `list1: 1 -> 3 -> 5`、`list2: 2 -> 4 -> 6`。
   - 依序串接 `1`（`list1` 移至 `3`）、`2`（`list2` 移至 `4`）、`3`、`4`、`5`（`list1` 變 `NULL`，結束 `while`）。
   - 進入 `else` 分支執行 `tail->next = list2`，將剩餘節點 `6` 接上，最後回傳 `dummy.next` 即為 `1 -> 2 -> 3 -> 4 -> 5 -> 6`。

## 答案

- `(8)`：`list1->next`
- `(9)`：`list2->next`
- `(10)`：`tail->next`
- `(11)`：`list1`
- `(12)`：`list2`

## 常見錯誤

- **在 `(10)` 誤填 `tail++`**：鏈結串列節點在記憶體中並非連續排列，指標遞增 `tail++` 會指到無效記憶體位址；移動至下一個節點必須寫 `tail = tail->next`。
- **將 `(11)` 與 `(12)` 寫成 `list1->next` 或 `list2->next`**：跳出迴圈時，`list1`（或 `list2`）目前所指的節點本身尚未加入合併串列，若寫成 `->next` 會漏掉該剩餘串列的第一個節點，甚至在 `list2 == NULL` 時造成空指標解參照（null pointer dereference）。
- **忘記虛擬節點 `dummy` 的用途而誤改回傳值**：`dummy` 本身不存放有效資料，真正的合併結果是從 `dummy.next` 開始。
