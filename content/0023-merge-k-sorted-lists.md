---
summary: 下一個輸出永遠是 k 個串列頭中的最小值——最小堆積讓「取 k 個頭的最小」變成 O(log k)；或兩兩分治合併，讓每個節點只參與 log k 次合併。
tags: [heap, divide and conquer, merge]
---

## 題目本質

合併 `k` 個已排序的鏈結串列為一個排序串列。

- `0 ≤ k ≤ 10⁴`，每個串列長度 ≤ 500，總節點數 `N ≤ 10⁴`
- `[[1,4,5],[1,3,4],[2,6]] → 1→1→2→3→4→4→5→6`；`[] → []`；`[[]] → []`

## 解法探索

### 從 [[0021]] 推廣

兩個串列合併時，每一步比較兩個頭。k 個串列時，**下一個輸出是 k 個頭之中的最小值**。直接比較 k 個頭要 O(k)，總計 O(N·k)。

瓶頸是「反覆從一組會變動的候選中取最小值」——這正是**最小堆積**的用途：取最小 O(log k)，取走後把該串列的下一個節點放回 O(log k)。

另一條路：**不要一次合併 k 個**。逐一合併（結果 + 第 i 個串列）會讓早期的節點被反覆處理 → O(N·k)。若改成像歸併排序那樣**兩兩配對合併**，每一輪串列數減半，共 log k 輪，每輪處理全部 N 個節點 → O(N log k)。

### 解法一：最小堆積（核心解法）

```python solution title="最小堆積 O(N log k)"
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heapq.heappush(heap, (node.val, i, node))   # i 作為平手時的比較鍵
        dummy = tail = ListNode()
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next
```

**為什麼元組要放 `i`？** 值相同時，`heapq` 會繼續比較元組的下一個元素；`ListNode` 沒有定義 `<`，直接比較會拋出 `TypeError`。放入唯一的 `i` 保證比較在節點之前就分出勝負。

**`tail.next = tail = node`**：Python 的鏈式賦值由左至右賦值——先設 `tail.next = node`（此時 tail 還是舊的），再設 `tail = node`。看不慣的話拆成兩行更清楚。

#### 複雜度

堆積大小始終 ≤ k，每個節點進出堆積各一次 → 時間 O(N log k)，空間 O(k)。

### 解法二：分治兩兩合併（核心解法）

```python solution title="分治合併 O(N log k)"
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        def merge2(a, b):
            dummy = tail = ListNode()
            while a and b:
                if a.val <= b.val:
                    tail.next, a = a, a.next
                else:
                    tail.next, b = b, b.next
                tail = tail.next
            tail.next = a or b
            return dummy.next

        if not lists:
            return None
        while len(lists) > 1:
            merged = []
            for i in range(0, len(lists), 2):
                b = lists[i + 1] if i + 1 < len(lists) else None
                merged.append(merge2(lists[i], b))
            lists = merged
        return lists[0]
```

#### 為什麼是 O(N log k)

想像一棵合併樹：葉子是 k 個串列，樹高 ⌈log₂ k⌉。每個節點在每一層恰好參與一次合併，所以每個節點被處理 log k 次，總計 O(N log k)。空間 O(1)（迭代版，只需存放中間串列頭）。

### 過渡解法：依序合併

`result = merge2(result, lists[i])` 逐一合併：第一個串列的節點會被處理 k 次。總計 O(N·k)（各串列等長時約 N·k/2）。它揭示的瓶頸是**合併不平衡**——分治正是為了讓合併樹平衡。

### 補充：收集後排序

把所有值取出排序再重建：O(N log N)。簡單，但沒有利用「各串列已排序」的結構。

```python solution title="收集後排序 O(N log N)"
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        vals = []
        for node in lists:                    # 把所有值取出
            while node:
                vals.append(node.val)
                node = node.next
        vals.sort()
        dummy = tail = ListNode()
        for v in vals:                        # 依序重建一條串列
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```

## 解法比較

| 解法 | 時間 | 額外空間 | 特點 |
|---|---|---|---|
| 依序合併 | O(N·k) | O(1) | 合併樹退化成鏈 |
| 收集排序 | O(N log N) | O(N) | 忽略已排序結構 |
| 最小堆積 | O(N log k) | O(k) | 適合串流輸入、外部排序 |
| 分治合併 | O(N log k) | O(1) | 歸併排序的合併樹 |

**堆積 vs. 分治**：漸近複雜度相同。堆積法可以**線上**輸出（取一個輸出一個），適合 k 路歸併的外部排序；分治法不需額外資料結構。

## 知識遷移

- **k 路合併**：多個有序來源取全域前 k 小 → 堆積存每個來源的「目前頭」。有序矩陣中第 k 小（LeetCode 378）、找和最小的 k 對數（LeetCode 373）同型。
- **平衡的合併樹**：哈夫曼編碼、歸併排序、[[0004]] 中的分治思想都在處理「如何讓每個元素參與的次數最少」。
- **相關題目**：[[0021]]（基本合併）、[[0215]]（堆積選第 k 大）、[[0355]]（多個使用者推文的 k 路合併）、[[0295]]。

```python test
s = Solution()
assert list_to_arr(s.mergeKLists([build_list([1,4,5]), build_list([1,3,4]), build_list([2,6])])) == [1,1,2,3,4,4,5,6]
assert s.mergeKLists([]) is None
assert s.mergeKLists([None]) is None
assert list_to_arr(s.mergeKLists([None, build_list([1])])) == [1]
import random
random.seed(23)
for _ in range(100):
    arrs = [sorted(random.randint(-9, 9) for _ in range(random.randint(0, 5))) for _ in range(random.randint(0, 7))]
    got = list_to_arr(s.mergeKLists([build_list(a) for a in arrs]))
    assert got == sorted(v for a in arrs for v in a)
```
