---
summary: 快指標每步走 2、慢指標走 1；若有環，進環後兩者距離每步縮小 1，必定相遇；無環則快指標先走到 None。
tags: [fast slow pointers, Floyd, cycle detection]
---

## 題目本質

判斷鏈結串列中是否存在環（某節點的 `next` 指回先前的節點）。

- 節點數 `0 ≤ n ≤ 10⁴`
- 進階：O(1) 空間。
- LeetCode 用 `pos` 表示尾節點接回的位置，但 `pos` **不是函式參數**——只能從串列本身判斷。

## 解法探索

### 直接記錄走過的節點

沿著 `next` 走，若遇到走過的節點就有環；走到 `None` 就無環。用集合記錄**節點物件本身**（不是值，值可能重複），O(n) 時間、O(n) 空間。

### O(1) 空間：讓兩個指標賽跑

沒有額外空間記錄歷史，就需要另一種方式「感知」到繞圈。想像環形跑道上兩個速度不同的跑者：快的終究會**從後面追上**慢的。

> [!key]
> 快指標每步 2、慢指標每步 1。若無環，快指標會先到達 `None`。若有環，兩者都進環後，快指標相對慢指標每步**拉近 1 格**，距離從 d 遞減到 0，不會跳過——必然相遇。

為什麼速度差要是 1？若速度差為 2（例如 3 與 1），距離每步減 2，可能從 1 直接變成 −1 而錯過；速度差 1 保證距離逐格遞減，一定精確到 0。

### 解法一：Floyd 快慢指標（核心解法）

```python solution title="快慢指標 O(n) / O(1)"
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:       # 快指標需要走兩步，兩步都要存在
            slow = slow.next
            fast = fast.next.next
            if slow is fast:            # 比較節點身分，不是值
                return True
        return False
```

#### 複雜度分析

- 無環：快指標走 n/2 步到結尾，O(n)。
- 有環：設環外長度 a、環長 c。慢指標走 a 步進環時，快指標已在環中；之後最多 c 步內追上。總步數 ≤ a + c ≤ n，O(n)。
- 空間 O(1)。

### 解法二：雜湊集合（過渡解法）

```python solution title="雜湊集合 O(n) / O(n)"
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        seen = set()
        while head:
            if head in seen:            # ListNode 預設依物件身分雜湊
                return True
            seen.add(head)
            head = head.next
        return False
```

## 解法比較

| 解法 | 時間 | 空間 | 額外能力 |
|---|---|---|---|
| 雜湊集合 | O(n) | O(n) | 可直接得到環的入口（第一個重複節點） |
| 快慢指標 | O(n) | O(1) | 延伸後也能找入口（見下） |

## 知識遷移

**找環的入口**（LeetCode 142）：相遇後，把一個指標放回 head，兩者都改為每步 1，再次相遇處即入口。
證明：設環外長度 a、相遇點在入口後 b 步、環長 c。相遇時慢指標走了 `a + b`，快指標走了 `2(a + b)`；快指標多走的 `a + b` 必是整圈數 `kc`，所以 `a = kc − b`。從相遇點（入口後 b 步）再走 a 步，位置是入口後 `b + kc − b = kc` 步，正好回到入口——與從 head 出發走 a 步的指標同時抵達。

**快慢指標的其他用途**
- 找中點：快指標到尾時慢指標在中間，見 [[0143]]。
- [[0287]]：把陣列看成「索引 → 值」的函式圖，重複數就是環的入口——本題技巧的最漂亮應用。
- [[0202]]：「數位平方和」的迭代序列若不收斂到 1 就會進入環——同樣用 Floyd 判環。
- [[0019]]：前後指標保持固定距離（另一種雙指標）。

```python setup
def build_cycle(vals, pos):
    nodes = [ListNode(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if pos >= 0 and nodes:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None
```

```python test
s = Solution()
assert s.hasCycle(build_cycle([3,2,0,-4], 1)) is True
assert s.hasCycle(build_cycle([1,2], 0)) is True
assert s.hasCycle(build_cycle([1], -1)) is False
assert s.hasCycle(build_cycle([1], 0)) is True
assert s.hasCycle(None) is False
assert s.hasCycle(build_cycle([1,1,1,1], -1)) is False
assert s.hasCycle(build_cycle(list(range(1000)), 500)) is True
```
