---
summary: 每一步比較兩串列的頭，較小者一定是剩餘元素的最小值，接到結果尾端；dummy 節點讓「第一個節點」不需特判。
tags: [linked list, merge, dummy node]
---

## 題目本質

合併兩個**已排序**的單向鏈結串列，回傳合併後的有序串列（重用原節點）。

- 每個串列 `0 ≤ len ≤ 50`
- `1→2→4` + `1→3→4` → `1→1→2→3→4→4`；`[] + [0] → [0]`

## 解法探索

### 為什麼每次只需比較兩個頭

兩串列各自有序，所以剩下的所有元素中，最小值一定是 `l1` 或 `l2` 的頭節點之一。取較小者接到結果尾端，問題縮小為「合併剩下的部分」——這同時給出迭代與遞迴兩種寫法。

### dummy（哨兵）節點

結果串列的頭在第一次比較後才確定，若不用技巧，就要特判「結果為空時直接設 head」。引入一個假的頭節點 `dummy`，所有節點都統一「接在 tail 後面」，最後回傳 `dummy.next`。

> [!tip]
> 只要「頭節點可能改變」或「需要在頭之前插入」，就考慮 dummy 節點。

### 解法一：迭代 + dummy（核心解法）

```python solution title="迭代 O(m+n) / O(1)"
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        while list1 and list2:
            if list1.val <= list2.val:     # <= 保持穩定性：相等時先取 list1
                tail.next, list1 = list1, list1.next
            else:
                tail.next, list2 = list2, list2.next
            tail = tail.next
        tail.next = list1 or list2         # 剩下的直接整段接上
        return dummy.next
```

**最後一行的意義**：一旦某一串列用完，另一串列剩餘部分已經有序且都 ≥ 已合併部分，不需逐一處理，直接接上，O(1)。

時間 O(m+n)，空間 O(1)。

### 解法二：遞迴（補充解法）

```python solution title="遞迴 O(m+n) / O(m+n) 堆疊"
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        if not list1 or not list2:
            return list1 or list2
        if list1.val <= list2.val:
            list1.next = self.mergeTwoLists(list1.next, list2)
            return list1
        list2.next = self.mergeTwoLists(list1, list2.next)
        return list2
```

直接對應「取較小的頭，其餘遞迴合併」的定義，簡潔但使用 O(m+n) 堆疊空間。

## 解法比較

| 解法 | 時間 | 空間 | 備註 |
|---|---|---|---|
| 迭代 + dummy | O(m+n) | O(1) | 首選 |
| 遞迴 | O(m+n) | O(m+n) | 最貼近定義 |

## 知識遷移

- **合併是歸併排序的核心步驟**：鏈結串列排序（LeetCode 148）＝ 找中點拆半（快慢指標）+ 遞迴排序 + 本題合併，O(n log n) 且只用 O(log n) 空間。
- [[0023]]：合併 k 個串列——兩兩合併（分治）或用最小堆積同時比較 k 個頭。
- [[0004]]：兩個有序陣列的「合併」思維，但要求對數時間。
- [[0002]]：同樣兩串列並行走訪，用 dummy 建構結果。
- **dummy 節點**：[[0019]]（刪除可能是頭節點）、[[0143]]、[[0025]] 都會用到。

```python test
s = Solution()
assert list_to_arr(s.mergeTwoLists(build_list([1,2,4]), build_list([1,3,4]))) == [1,1,2,3,4,4]
assert s.mergeTwoLists(None, None) is None
assert list_to_arr(s.mergeTwoLists(None, build_list([0]))) == [0]
assert list_to_arr(s.mergeTwoLists(build_list([5]), build_list([1,2,3]))) == [1,2,3,5]
assert list_to_arr(s.mergeTwoLists(build_list([-3,0,9]), build_list([-5,10]))) == [-5,-3,0,9,10]
```
