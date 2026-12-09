---
summary: 第 k 大只關心「前 k 大」這 k 個元素；用大小為 k 的最小堆積保存它們，堆頂就是第 k 大，新元素只需和堆頂比較。
tags: [heap, min heap of size k, stream]
---

## 題目本質

設計 `KthLargest(k, nums)`，之後每次 `add(val)` 加入一個數，並回傳目前所有數中**第 k 大**的元素（排序後的第 k 大，重複值分別計算）。

- `0 ≤ len(nums) ≤ 10⁴`，`1 ≤ k ≤ 10⁴`，`add` 最多 10⁴ 次
- 保證每次 `add` 之後至少有 k 個元素
- `k=3, nums=[4,5,8,2]`：`add(3)→4, add(5)→5, add(10)→5, add(9)→8, add(4)→8`

## 解法探索

### 不需要記住全部

每次排序 O(n log n)；維持有序陣列並二分插入，插入本身 O(n)。

關鍵觀察：第 k 大只取決於**最大的 k 個數**，比它們小的數永遠不會再影響答案（資料只增不減）。

> [!key]
> 用**最小堆積**保存目前最大的 k 個數。堆頂是這 k 個中最小的——也就是第 k 大。新數 x 到來時：若堆未滿就放入；若 x > 堆頂，它擠掉堆頂；否則 x 不在前 k 大之列，直接忽略。

為什麼是**最小**堆積？因為要快速找到並淘汰「前 k 大中最弱的那個」。這與 [[0347]] 的大小 k 堆積相同。

### 解法一：大小為 k 的最小堆積（核心解法）

```python solution title="最小堆積"
class KthLargest:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.heap = nums[:]
        heapq.heapify(self.heap)                    # O(n)
        while len(self.heap) > k:
            heapq.heappop(self.heap)

    def add(self, val: int) -> int:
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, val)
        elif val > self.heap[0]:
            heapq.heapreplace(self.heap, val)       # 彈出堆頂並放入 val，一次 O(log k)
        return self.heap[0]
```

`heapreplace` 比先 `heappop` 再 `heappush` 少一次調整。

#### 複雜度

初始化 O(n + (n−k) log n)；每次 `add` O(log k)。空間 O(k)。

### 過渡解法：有序陣列 + 二分插入

`bisect.insort` 維持排序，答案是 `arr[-k]`。查詢 O(1)，但插入需要搬移元素 O(n)。對照之下，堆積把插入成本降到 O(log k)，並把空間限制在 k。

```python solution title="bisect.insort（對照用）"
class KthLargest:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.arr = sorted(nums)

    def add(self, val: int) -> int:
        insort(self.arr, val)
        return self.arr[-self.k]
```

## 解法比較

| 結構 | add | 空間 | 備註 |
|---|---|---|---|
| 每次排序 | O(n log n) | O(n) | 過渡 |
| 有序陣列 + 二分插入 | O(n) | O(n) | 搬移成本 |
| 大小 k 最小堆積 | O(log k) | O(k) | 標準解 |

## 知識遷移

- **「前 k 大」用最小堆積、「前 k 小」用最大堆積**——反向堆積只保留 k 個，堆頂是門檻。[[0347]]、[[0973]]、[[0215]]。
- **資料流 + 統計量**：中位數需要兩個堆積（[[0295]]）；滑動視窗中的第 k 大需要支援刪除（有序容器或延遲刪除堆積，見 [[0239]]）。
- Python `heapq` 只有最小堆積；需要最大堆積時存負值。

```python test
k = KthLargest(3, [4,5,8,2])
assert [k.add(v) for v in (3,5,10,9,4)] == [4,5,5,8,8]
k = KthLargest(1, [])
assert [k.add(v) for v in (-3,-2,-4,0,4)] == [-3,-2,-2,0,4]
k = KthLargest(2, [0])
assert [k.add(v) for v in (-1,1,-2,-4,3)] == [-1,0,0,0,1]
k = KthLargest(4, [7,7,7,7,8,3])
assert [k.add(v) for v in (2,10,9,9)] == [7,7,7,8]
```
