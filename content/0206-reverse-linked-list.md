---
summary: 反轉＝把每個 next 指標改指向前一個節點；改指標前必須先保存原本的 next，否則會失去後續鏈結。
tags: [linked list, pointer manipulation, recursion]
---

## 題目本質

反轉單向鏈結串列，回傳新的頭節點。

- 節點數 `0 ≤ n ≤ 5000`
- `1→2→3→4→5 → 5→4→3→2→1`；`[] → []`
- 進階：迭代與遞迴兩種寫法都要會。

## 解法探索

### 反轉的本質是改指標

鏈結串列不能隨機存取，無法像陣列一樣交換兩端。但反轉後的結構其實只是：**每個節點的 `next` 改為指向原本的前一個節點**，原頭節點的 `next` 變成 `None`。

逐一處理節點時，需要知道三件事：
- `prev`：已反轉部分的頭（當前節點要指向它）；
- `cur`：正在處理的節點；
- `nxt`：未處理部分的頭——**改掉 `cur.next` 之前必須先存起來**，否則後面的串列就遺失了。

```diagram title="一步之內的指標變化"
之前：  prev ← ○   cur → nxt → …
之後：          ○ ← cur   nxt → …
                     ↑新的 prev  ↑新的 cur
```

### 解法一：迭代（核心解法）

```python solution title="迭代 O(n) / O(1)"
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev, cur = None, head
        while cur:
            nxt = cur.next        # 1. 保存未處理部分
            cur.next = prev       # 2. 反轉指標
            prev, cur = cur, nxt  # 3. 兩個指標前進
        return prev               # cur 為 None 時，prev 是新頭
```

**不變量**：`prev` 是 `head..cur 之前` 這段已反轉串列的頭，`cur` 是尚未處理部分的頭。迴圈結束時 `cur = None`，全部反轉完成。

Python 的多重賦值也可以寫成 `cur.next, prev, cur = prev, cur, cur.next`，但右側先全部求值、左側依序賦值，順序寫錯就會出錯；分開寫更安全。

時間 O(n)，空間 O(1)。

### 解法二：遞迴（核心解法）

#### 思路推導

信任遞迴：`reverseList(head.next)` 會把 `head.next` 之後的串列反轉好，並回傳新頭（原尾節點）。此時 `head.next` 仍指向原第二個節點，而它已經是反轉後串列的**尾巴**。只要把 head 接在它後面：`head.next.next = head`，再把 `head.next = None`。

```python solution title="遞迴 O(n) / O(n) 堆疊"
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        new_head = self.reverseList(head.next)
        head.next.next = head     # 原第二個節點（現為尾）指回 head
        head.next = None          # head 成為新的尾
        return new_head
```

時間 O(n)，空間 O(n)（遞迴深度）。n = 5000 會超過 Python 預設遞迴上限 1000——LeetCode 上有調高限制所以能通過，但在一般環境需注意 `sys.setrecursionlimit`。**實務上偏好迭代**。

## 解法比較

| 解法 | 時間 | 空間 | 備註 |
|---|---|---|---|
| 迭代 | O(n) | O(1) | 首選 |
| 遞迴 | O(n) | O(n) | 思路優雅；深串列有堆疊風險 |
| 存入陣列再重建 | O(n) | O(n) | 繞過指標操作，面試不建議 |

## 知識遷移

**三指標反轉**是許多鏈結串列題的基本零件：

- [[0143]]：找中點 → **反轉後半** → 交錯合併。
- [[0025]]：每 k 個一組反轉，需要額外處理組與組的接合。
- 反轉區間 `[left, right]`（LeetCode 92）：先走到 left−1，反轉一段，再接回兩端。
- 回文串列（LeetCode 234）：反轉後半段與前半比較。

**通用技巧**：修改指標前先保存需要的資訊；畫出「之前/之後」的指標圖再寫程式。

```python test
s = Solution()
assert list_to_arr(s.reverseList(build_list([1,2,3,4,5]))) == [5,4,3,2,1]
assert list_to_arr(s.reverseList(build_list([1,2]))) == [2,1]
assert s.reverseList(None) is None
assert list_to_arr(s.reverseList(build_list([7]))) == [7]
assert list_to_arr(s.reverseList(build_list(list(range(800))))) == list(range(799, -1, -1))
```
