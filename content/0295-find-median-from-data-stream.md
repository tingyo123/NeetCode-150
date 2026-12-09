---
summary: 中位數把資料切成較小的一半與較大的一半；用最大堆積存較小半、最小堆積存較大半，維持兩者大小相差 ≤ 1，中位數就在兩個堆頂。
tags: [two heaps, stream, design, median]
---

## 題目本質

設計 `MedianFinder`：

- `addNum(num)`：加入一個整數。
- `findMedian()`：回傳目前所有數的中位數（個數為偶數時取中間兩數的平均）。

限制：最多 5×10⁴ 次呼叫；`findMedian` 前至少有一個數；值在 ±10⁵。
進階：若所有數都在 `[0, 100]`？若 99% 的數在 `[0, 100]`？

範例：`addNum(1), addNum(2), findMedian() → 1.5, addNum(3), findMedian() → 2.0`

## 解法探索

### 中位數只關心「中間」

維持排序陣列：查詢 O(1)，插入 O(n)（二分找位置 O(log n)，但搬移元素 O(n)）。

觀察：中位數只需要知道**較小那一半的最大值**與**較大那一半的最小值**。兩半內部的順序無關緊要。

> [!key]
> - `low`：最大堆積，存較小的一半，堆頂是其最大值。
> - `high`：最小堆積，存較大的一半，堆頂是其最小值。
> - 不變量一（有序）：`max(low) ≤ min(high)`。
> - 不變量二（平衡）：`len(low) == len(high)` 或 `len(low) == len(high) + 1`。
>
> 奇數個時中位數是 `low` 的堆頂；偶數個時是兩堆頂的平均。

### 插入時如何同時維持兩個不變量

一個簡潔的做法：**先放入 low，再把 low 的最大值移到 high**（保證有序），**若 high 變得比 low 大，再移回一個**（保證平衡）。每次固定三次堆積操作，不需要分情況討論。

### 解法一：雙堆積（核心解法）

```python solution title="雙堆積"
class MedianFinder:
    def __init__(self):
        self.low = []        # 最大堆積（存負值）：較小的一半
        self.high = []       # 最小堆積：較大的一半

    def addNum(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))   # low 的最大值移到 high：維持有序
        if len(self.high) > len(self.low):                     # 維持平衡：low 可以多一個
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
```

#### 正確性

新數先進 low，再把 low 的最大值送到 high：被送走的是「low ∪ {num}」的最大值，它 ≥ low 中剩下的所有數；而原本 high 的所有數 ≥ 原本 low 的所有數。因此有序不變量成立。之後的平衡調整只是把 high 的最小值移回 low，同樣保持有序。

#### 複雜度

`addNum` O(log n)，`findMedian` O(1)，空間 O(n)。

### 過渡解法：有序陣列 + 二分插入

```python solution title="bisect.insort"
class MedianFinder:
    def __init__(self):
        self.arr = []

    def addNum(self, num: int) -> None:
        insort(self.arr, num)                  # 二分找位置 O(log n)，插入搬移 O(n)

    def findMedian(self) -> float:
        n = len(self.arr)
        if n % 2:
            return float(self.arr[n // 2])
        return (self.arr[n // 2 - 1] + self.arr[n // 2]) / 2
```

在 n = 5×10⁴ 時，`insort` 底層是 C 的 memmove，實際上可以通過；但漸近上是 O(n)，資料量大時會被雙堆積拉開差距。

### 進階問題

- **所有數在 [0, 100]**：用長度 101 的計數陣列，`findMedian` 時從頭累加到第 n/2 個——O(101)。
- **99% 在 [0, 100]**：計數陣列處理範圍內的數，範圍外的少數用兩個小的有序容器（或計數字典）分別記錄 < 0 與 > 100 的數；中位數幾乎必然落在計數陣列內。

## 解法比較

| 解法 | addNum | findMedian | 備註 |
|---|---|---|---|
| 有序陣列 | O(n) | O(1) | 簡單 |
| 雙堆積 | O(log n) | O(1) | 標準解 |
| 計數陣列 | O(1) | O(值域) | 值域小時 |
| 平衡 BST / SortedList | O(log n) | O(log n) | 可支援刪除（滑動視窗中位數） |

## 知識遷移

- **雙堆積 = 動態維護一個「分界點」**：中位數、任意百分位數（調整兩堆的大小比例）、IPO（LeetCode 502：一個堆積存可負擔的專案、一個存其餘）。
- **滑動視窗中位數**（LeetCode 480）：需要刪除任意元素 → 雙堆積 + 延遲刪除（[[0239]] 解法二的技巧），或 SortedList。
- **相關題目**：[[0004]]（兩個有序陣列的中位數）、[[0703]]、[[0215]]。

```python test
mf = MedianFinder()
mf.addNum(1); mf.addNum(2)
assert mf.findMedian() == 1.5
mf.addNum(3)
assert mf.findMedian() == 2.0
import statistics
random.seed(79)
for _ in range(30):
    mf = MedianFinder(); vals = []
    for _ in range(60):
        v = random.randint(-20, 20); mf.addNum(v); vals.append(v)
        assert abs(mf.findMedian() - statistics.median(vals)) < 1e-9
```
