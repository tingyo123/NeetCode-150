---
summary: 每回合都要取出當前最大的兩個、再放回差值——「反覆取最大 + 插入」正是最大堆積的操作；Python 以負數模擬最大堆積。
tags: [heap, max heap, simulation]
---

## 題目本質

每回合取出**最重的兩顆**石頭 x ≤ y 互撞：相等則都消失；否則 x 消失、y 變成 `y − x`。直到剩下至多一顆，回傳其重量（沒有則 0）。

- `1 ≤ n ≤ 30`，`1 ≤ stones[i] ≤ 1000`
- `[2,7,4,1,8,1] → 1`（8,7→1；4,2→2；2,1→1；1,1→0；剩 1）

## 解法探索

### 找出主要操作

模擬本身沒有技巧，關鍵是**每回合需要的操作**：取最大、取次大、可能插入一個新值。這組操作反覆進行，資料動態變化。

- 每回合排序：O(n log n) × n 回合 = O(n² log n)。
- 有序陣列 + 二分插入：取最大 O(1)，插入 O(n)，總 O(n²)。
- **最大堆積**：取最大 O(log n)，插入 O(log n)，總 O(n log n)。

> [!key]
> 「反覆取出最大（或最小）元素，並且會插入新元素」→ 優先佇列（堆積）。

### 解法一：最大堆積（核心解法）

```python solution title="最大堆積（負值）"
class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        heap = [-s for s in stones]                # heapq 是最小堆積：存負值模擬最大堆積
        heapq.heapify(heap)
        while len(heap) > 1:
            y = -heapq.heappop(heap)               # 最重
            x = -heapq.heappop(heap)               # 次重
            if y != x:
                heapq.heappush(heap, -(y - x))
        return -heap[0] if heap else 0
```

每回合至少減少一顆石頭，最多 n−1 回合。時間 O(n log n)，空間 O(n)。

### 補充：計數排序（利用值域小）

重量 ≤ 1000，可以用桶計數，從最大的桶往下找兩顆。每回合尋找可能 O(W)，W = 最大重量；總 O(n + W) 量級的掃描（指標只往下移，差值必小於當前最大值）。在 n 很大、W 很小時優於堆積。

```python solution title="桶計數"
class Solution:
    def lastStoneWeight(self, stones: List[int]) -> int:
        W = max(stones)
        cnt = [0] * (W + 1)
        for s in stones:
            cnt[s] += 1
        cur = W                                    # 目前最大可能重量
        while True:
            while cur > 0 and cnt[cur] == 0:
                cur -= 1
            if cur == 0:
                return 0
            if cnt[cur] >= 2:                      # 兩顆最大且相等：一起消失
                cnt[cur] -= 2
                continue
            cnt[cur] -= 1                          # y = cur（唯一一顆）
            x = cur - 1
            while x > 0 and cnt[x] == 0:
                x -= 1
            if x == 0:
                return cur                         # 只剩一顆
            cnt[x] -= 1
            cnt[cur - x] += 1                      # 差值必 < cur，不需回頭
```

## 解法比較

| 解法 | 時間 | 前提 |
|---|---|---|
| 反覆排序 | O(n² log n) | — |
| 最大堆積 | O(n log n) | — |
| 桶計數 | O(n + W) 量級 | 值域小 |

## 知識遷移

- **優先佇列的辨識線索**：「每次處理最大/最小的」「事件依時間順序」「貪婪地挑當下最好的」。[[0621]]（每次排最多剩餘的任務）、[[0743]]（Dijkstra 每次取最近的節點）、[[1584]]（Prim 每次取最便宜的邊）。
- **只問最終結果時，可能有數學解**：「最後一塊石頭 II」（LeetCode 1049）允許任意配對，答案化為「把石頭分成兩堆使差最小」，是 [[0416]] 的子集和 DP，不再是模擬。
- Python `heapq` 技巧：最大堆積存負值；需要以多個欄位排序時存元組。

```python test
s = Solution()
assert s.lastStoneWeight([2,7,4,1,8,1]) == 1
assert s.lastStoneWeight([1]) == 1
assert s.lastStoneWeight([2,2]) == 0
assert s.lastStoneWeight([3,7,2]) == 2
import random
random.seed(61)
def sim(st):
    st = st[:]
    while len(st) > 1:
        st.sort(); y = st.pop(); x = st.pop()
        if y != x: st.append(y - x)
    return st[0] if st else 0
for _ in range(300):
    a = [random.randint(1, 20) for _ in range(random.randint(1, 10))]
    assert s.lastStoneWeight(a[:]) == sim(a), a
```
