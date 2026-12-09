---
summary: 第 k 大不需要完整排序：大小 k 的最小堆積 O(n log k)；快速選擇只遞迴進入包含答案的一側，平均 O(n)；三路分割處理大量重複值。
tags: [quickselect, heap, partition, counting]
---

## 題目本質

回傳陣列中**第 k 大**的元素（排序後的第 k 大，不是第 k 個不同值）。題目希望不使用排序。

- `1 ≤ k ≤ n ≤ 10⁵`，`-10⁴ ≤ nums[i] ≤ 10⁴`
- `[3,2,1,5,6,4], k=2 → 5`；`[3,2,3,1,2,4,5,5,6], k=4 → 4`

## 解法探索

### 排序做了多餘的工作

排序後取 `nums[n−k]`，O(n log n)。但我們只需要**一個位置**上的值，不需要其他元素之間的順序。

三種只做必要工作的方法：

1. **大小為 k 的最小堆積**：保存前 k 大，堆頂即答案（[[0703]]）。O(n log k)。
2. **快速選擇**：分割後只處理答案所在的一側。平均 O(n)。
3. **計數**：值域只有 2×10⁴+1 種，計數後從大往小累加。O(n + 值域)。

### 解法一：最小堆積（核心解法）

```python solution title="大小 k 最小堆積"
class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        heap = nums[:k]
        heapq.heapify(heap)
        for x in nums[k:]:
            if x > heap[0]:
                heapq.heapreplace(heap, x)
        return heap[0]
```

時間 O(n log k)，空間 O(k)。

### 解法二：快速選擇 + 三路分割（核心解法）

#### 思路推導

選一個樞紐 p，把陣列分成三部分：`> p`、`== p`、`< p`（以第 k **大**為目標，把大的放左邊較直觀）。設 `> p` 的有 G 個、`== p` 的有 E 個：

- `k ≤ G`：答案在 `> p` 那一段，繼續在其中找第 k 大；
- `k ≤ G + E`：答案就是 p；
- 否則：答案在 `< p` 那一段，找第 `k − G − E` 大。

**為何要三路分割？** 若有大量重複值（例如全部相同），兩路分割每次只排除一個元素，退化為 O(n²)。三路分割一次把所有等於樞紐的元素排除。

```python solution title="快速選擇（三路分割）平均 O(n)"
class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        arr = nums
        while True:
            p = random.choice(arr)
            greater = [x for x in arr if x > p]
            equal_cnt = sum(1 for x in arr if x == p)
            if k <= len(greater):
                arr = greater
            elif k <= len(greater) + equal_cnt:
                return p
            else:
                k -= len(greater) + equal_cnt
                arr = [x for x in arr if x < p]
```

這個版本為了清晰使用了額外串列（O(n) 空間）。期望時間：每輪期望保留約一半元素，n + n/2 + … = O(n)。

**原地版本**（O(1) 額外空間）用荷蘭國旗分割（Dutch National Flag）：三個指標 `lt, i, gt` 一次掃描完成三路分割，邏輯與 LeetCode 75「顏色分類」相同。面試時說明原地分割的思路通常即可。

### 解法三：計數排序（補充解法：利用值域）

```python solution title="計數 O(n + 值域)"
class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        lo = min(nums)
        cnt = [0] * (max(nums) - lo + 1)
        for x in nums:
            cnt[x - lo] += 1
        for v in range(len(cnt) - 1, -1, -1):     # 從最大值往下累計
            k -= cnt[v]
            if k <= 0:
                return v + lo
```

值域 W = 2×10⁴，O(n + W)。最穩定、最快，但依賴題目給的值域限制。

## 解法比較

| 解法 | 時間 | 空間 | 前提 / 風險 |
|---|---|---|---|
| 排序 | O(n log n) | O(n) | — |
| 最小堆積 | O(n log k) | O(k) | 適合資料流 |
| 快速選擇（兩路） | 平均 O(n)、最壞 O(n²) | O(1) | 重複值多時退化 |
| 快速選擇（三路） | 平均 O(n) | O(1)～O(n) | 隨機樞紐 |
| 計數 | O(n + W) | O(W) | 值域小 |

## 知識遷移

- **分割（partition）是比排序更基本的操作**：快速選擇、快速排序、[[0973]]、三路分割處理重複。
- **最壞情況保證**：median of medians 演算法能在最壞 O(n) 選出第 k 個，但常數大，實務上用隨機化。
- **「第 k 個」的工具選擇**：資料流 → 堆積（[[0703]]）；一次性 → 快速選擇；值域小 → 計數；兩個有序陣列 → 二分（[[0004]]）；BST → 中序（[[0230]]）。

```python test
s = Solution()
assert s.findKthLargest([3,2,1,5,6,4], 2) == 5
assert s.findKthLargest([3,2,3,1,2,4,5,5,6], 4) == 4
assert s.findKthLargest([1], 1) == 1
assert s.findKthLargest([2,2,2,2], 3) == 2
assert s.findKthLargest([-1,-1], 2) == -1
random.seed(71)
for _ in range(300):
    a = [random.randint(-5, 5) for _ in range(random.randint(1, 15))]
    k = random.randint(1, len(a))
    assert s.findKthLargest(a[:], k) == sorted(a)[-k]
assert s.findKthLargest([7] * 100000, 50000) == 7
```
