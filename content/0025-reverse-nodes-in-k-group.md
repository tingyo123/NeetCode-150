---
summary: 先確認剩餘至少 k 個節點，再用三指標反轉這一組；關鍵是記住「上一組的尾巴」與「下一組的開頭」，把反轉後的組正確接回去。
tags: [linked list, reverse, dummy node, group]
---

## 題目本質

每 `k` 個節點為一組進行反轉；最後不足 k 個的節點**保持原樣**。只能改指標，不能改值。

- `1 ≤ k ≤ n ≤ 5000`
- `1→2→3→4→5, k=2 → 2→1→4→3→5`；`k=3 → 3→2→1→4→5`
- 進階：O(1) 額外空間。

## 解法探索

### 拆解：一組的反轉 + 組間接合

單看一組，就是 [[0206]]——但不是反轉到 `None`，而是反轉恰好 k 個節點。難點在於接合：

```diagram title="反轉一組（k=3）前後"
之前： prev_tail → [a → b → c] → nxt
之後： prev_tail → [c → b → a] → nxt
                    ↑新組頭      ↑a 成為新組尾，下一輪的 prev_tail
```

每一組需要知道：
- `group_prev`：上一組反轉後的尾巴（第一組用 dummy），它的 `next` 要改指向本組新的頭 `c`；
- `nxt`：下一組的開頭，本組原本的頭 `a` 反轉後變成尾巴，`a.next` 要指向它。

還有一個前置檢查：**剩餘節點不足 k 個時不反轉**。所以每組開始前，先從 `group_prev` 往前走 k 步確認。

### 解法一：迭代 + dummy（核心解法）

#### 一個巧妙的初始化

反轉這一組時，把 `prev` 初始化為 `nxt`（下一組的開頭）而不是 `None`。這樣反轉完成後，原組頭 `a` 自動指向 `nxt`，省掉一次接合。

```python solution title="迭代 O(n) / O(1)"
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        group_prev = dummy
        while True:
            kth = group_prev                  # 找到本組第 k 個節點
            for _ in range(k):
                kth = kth.next
                if not kth:
                    return dummy.next         # 不足 k 個：保持原樣，結束
            nxt = kth.next                    # 下一組的開頭

            prev, cur = nxt, group_prev.next  # prev 從 nxt 開始：反轉後組尾自動接上下一組
            while cur is not nxt:
                tmp = cur.next
                cur.next = prev
                prev, cur = cur, tmp

            first = group_prev.next           # 原組頭，反轉後成為組尾
            group_prev.next = kth             # 上一組的尾接到新組頭
            group_prev = first                # 下一輪的 group_prev
```

**實作陷阱**
- 迴圈條件是 `cur is not nxt`，不能是 `cur`（那會一直反轉到串列結尾）。
- `first = group_prev.next` 必須在修改 `group_prev.next` **之前**取出。

#### 複雜度

每個節點被「檢查 k 個」掃過一次、被反轉一次 → O(n)；空間 O(1)。

### 解法二：遞迴（補充解法）

先檢查前 k 個是否存在；若存在，反轉這 k 個，然後讓原組頭（現為組尾）的 `next` 指向「遞迴處理剩餘串列」的結果。

```python solution title="遞迴 O(n) / O(n/k) 堆疊"
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        node = head
        for _ in range(k):
            if not node:
                return head                   # 不足 k 個
            node = node.next
        prev, cur = self.reverseKGroup(node, k), head   # 先處理後面，再以其結果作為 prev
        for _ in range(k):
            tmp = cur.next
            cur.next = prev
            prev, cur = cur, tmp
        return prev
```

程式極短，但遞迴深度 n/k；k = 1 時深度 n = 5000，在一般 Python 環境可能需要調整遞迴上限。

## 解法比較

| 解法 | 空間 | 優點 | 風險 |
|---|---|---|---|
| 迭代 + dummy | O(1) | 符合進階要求 | 指標接合容易寫錯 |
| 遞迴 | O(n/k) | 極簡潔 | 深度大時堆疊溢位 |
| 存入陣列分段反轉 | O(n) | 好理解 | 不符合 O(1) 要求 |

## 知識遷移

- **局部反轉的三個要素**：前驅（接入點）、區段頭尾、後繼（接出點）。反轉區間 `[left, right]`（LeetCode 92）、兩兩交換節點（LeetCode 24，即 k = 2）都是本題的特例。
- **用 `prev = nxt` 初始化省一次接合**：在任何「反轉後要接回後段」的場景都適用。
- **相關題目**：[[0206]]（基本反轉）、[[0143]]（反轉後半 + 合併）、[[0019]]（dummy 處理頭節點變動）。

```python test
s = Solution()
assert list_to_arr(s.reverseKGroup(build_list([1,2,3,4,5]), 2)) == [2,1,4,3,5]
assert list_to_arr(s.reverseKGroup(build_list([1,2,3,4,5]), 3)) == [3,2,1,4,5]
assert list_to_arr(s.reverseKGroup(build_list([1,2,3,4,5]), 1)) == [1,2,3,4,5]
assert list_to_arr(s.reverseKGroup(build_list([1,2,3,4,5]), 5)) == [5,4,3,2,1]
assert list_to_arr(s.reverseKGroup(build_list([1]), 1)) == [1]
for n in range(1, 13):
    for k in range(1, n + 1):
        a = list(range(n)); exp = []
        for i in range(0, n, k):
            g = a[i:i+k]
            exp += g[::-1] if len(g) == k else g
        assert list_to_arr(s.reverseKGroup(build_list(a), k)) == exp
```
