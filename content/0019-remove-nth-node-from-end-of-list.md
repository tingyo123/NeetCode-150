---
summary: 讓前指標先走 n 步，再兩指標同速前進；前指標到尾時，後指標恰好停在倒數第 n 個的前一個節點——一次走訪完成刪除。
tags: [linked list, two pointers, gap, dummy node]
---

## 題目本質

刪除鏈結串列**倒數**第 `n` 個節點，回傳頭節點。

- 節點數 `1 ≤ sz ≤ 30`，`1 ≤ n ≤ sz`
- `1→2→3→4→5, n=2 → 1→2→3→5`；`[1], n=1 → []`；`[1,2], n=1 → [1]`
- 進階：只走訪一次。

## 解法探索

### 刪除需要的是「前一個節點」

刪除節點 X 的操作是 `prev.next = X.next`，所以真正要找的是**倒數第 n+1 個節點**。若刪的是頭節點，就沒有「前一個」——用 dummy 節點統一處理（[[0021]]）。

### 兩次走訪

先數長度 L，倒數第 n 個就是正數第 `L − n` 個（0-indexed），它的前一個從 dummy 走 `L − n` 步。簡單、正確，但要走兩次。

### 一次走訪：固定間距的雙指標

「倒數」很難直接處理，因為不知道尾在哪。但可以把「距離尾端 n」轉換成「兩個指標之間距離 n」：

> [!key]
> 讓 `fast` 先走 n+1 步，再讓 `fast`、`slow` 同速前進。`fast` 走到 `None` 時，`slow` 與 `None` 的距離是 n+1，也就是 `slow` 停在倒數第 n+1 個節點——要刪除節點的前一個。

從 dummy 出發，就能自然處理「刪除頭節點」的情況。

### 解法一：dummy + 間距雙指標（核心解法）

```python solution title="一次走訪 O(sz) / O(1)"
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        fast = slow = dummy
        for _ in range(n + 1):          # 拉開 n+1 的間距
            fast = fast.next
        while fast:
            fast = fast.next
            slow = slow.next
        slow.next = slow.next.next      # slow 是待刪節點的前一個
        return dummy.next
```

#### Dry Run（`1→2→3→4→5, n=2`）

| 階段 | slow | fast |
|---|---|---|
| fast 先走 3 步 | dummy | 3 |
| 同速前進 | 1 → 2 → 3 | 4 → 5 → None |
| 刪除 | `3.next = 5` | |

結果 `1→2→3→5`。

**為何是 n+1 步？** 若只走 n 步，`slow` 會停在待刪節點本身，無法修改其前驅。另一種等價寫法是走 n 步、迴圈條件改為 `while fast.next`。

#### 複雜度

時間 O(sz)，空間 O(1)。

### 解法二：先算長度（過渡解法）

```python solution title="兩次走訪"
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        length, cur = 0, head
        while cur:
            length += 1
            cur = cur.next
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(length - n):
            prev = prev.next
        prev.next = prev.next.next
        return dummy.next
```

時間同為 O(sz)，只是常數 2 倍。在實務上兩者差異很小；「一次走訪」的價值在於學會**用相對距離表達位置**。

## 解法比較

| 解法 | 走訪次數 | 思維 |
|---|---|---|
| 算長度 | 2 | 倒數轉正數 |
| 間距雙指標 | 1 | 距離尾端 n ⇔ 兩指標距離 n |

## 知識遷移

- **固定間距雙指標**：找倒數第 k 個節點、旋轉串列（LeetCode 61，找到倒數第 k 個作為新頭）。
- **快慢指標**（速度不同）vs. **前後指標**（速度相同、起點不同）：前者找中點與環（[[0141]]、[[0143]]），後者找相對位置。
- **dummy 節點**：只要操作可能影響頭節點就使用——[[0021]]、[[0025]]、[[0002]]。

```python test
s = Solution()
assert list_to_arr(s.removeNthFromEnd(build_list([1,2,3,4,5]), 2)) == [1,2,3,5]
assert list_to_arr(s.removeNthFromEnd(build_list([1]), 1)) == []
assert list_to_arr(s.removeNthFromEnd(build_list([1,2]), 1)) == [1]
assert list_to_arr(s.removeNthFromEnd(build_list([1,2]), 2)) == [2]
for L in range(1, 9):
    for n in range(1, L + 1):
        exp = list(range(L)); del exp[L - n]
        assert list_to_arr(s.removeNthFromEnd(build_list(list(range(L))), n)) == exp
```
