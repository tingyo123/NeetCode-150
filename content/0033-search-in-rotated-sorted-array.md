---
summary: 旋轉陣列從任意中點切開，至少有一半是完整有序的；先判斷哪半有序，再看 target 是否落在那半的值域內，就能決定丟棄哪一半。
tags: [binary search, rotated array]
---

## 題目本質

升序、元素**互異**的陣列在未知的位置被旋轉，搜尋 `target` 的索引，不存在回傳 −1。要求 O(log n)。

- `1 ≤ n ≤ 5000`
- `[4,5,6,7,0,1,2], 0 → 4`；`[4,5,6,7,0,1,2], 3 → -1`；`[1], 0 → -1`

## 解法探索

### 普通二分為何失效

[[0704]] 中，`nums[m] < target` 就能斷定 target 在右半。但旋轉後，比 `nums[m]` 小的值可能在左段尾端，也可能在右段開頭——**單靠與 `nums[m]` 比較，無法決定方向**。

### 兩條路

1. **先找旋轉點再二分**：用 [[0153]] 找到最小值的索引 `p`，陣列被切成兩個有序段 `[0, p−1]` 與 `[p, n−1]`，判斷 target 屬於哪段後普通二分。兩次 O(log n)。
2. **一次二分**：利用一個觀察——

> [!key]
> 從任意 m 切開，`[l, m]` 與 `[m, r]` 中**至少一半是有序的**（旋轉點只有一個，最多落在其中一半）。對有序的那一半，可以用端點值精確判斷 target 是否在其中；若不在，就一定在另一半。

判斷哪半有序：若 `nums[l] ≤ nums[m]`，左半 `[l, m]` 有序（旋轉點不在左半）；否則右半有序。

### 解法一：一次二分（核心解法）

```python solution title="一次二分 O(log n)"
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums) - 1
        while l <= r:
            m = (l + r) // 2
            if nums[m] == target:
                return m
            if nums[l] <= nums[m]:                     # 左半 [l, m] 有序
                if nums[l] <= target < nums[m]:
                    r = m - 1                          # target 在有序的左半
                else:
                    l = m + 1
            else:                                      # 右半 [m, r] 有序
                if nums[m] < target <= nums[r]:
                    l = m + 1                          # target 在有序的右半
                else:
                    r = m - 1
        return -1
```

**邊界細節**
- `nums[l] <= nums[m]` 必須用 `<=`：當 `l == m`（區間只剩 1–2 個元素）時，左半只有一個元素，視為有序。用 `<` 會誤判為「右半有序」，在 `[3,1], target=1` 這類輸入上出錯。
- 值域判斷用半開：`nums[l] <= target < nums[m]`——`nums[m]` 已在前面檢查過不等於 target。

#### 複雜度

時間 O(log n)，空間 O(1)。

### 解法二：先找旋轉點（補充解法）

拆成兩個已解決的子問題：[[0153]] 找最小值索引，再對正確的段使用 `bisect`。思路更模組化、每一步都更容易驗證正確性。

```python solution title="找旋轉點 + 二分"
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums) - 1
        while l < r:                                   # 找最小值索引（0153）
            m = (l + r) // 2
            if nums[m] > nums[r]:
                l = m + 1
            else:
                r = m
        pivot = l
        lo, hi = (pivot, len(nums)) if nums[pivot] <= target <= nums[-1] else (0, pivot)
        i = bisect_left(nums, target, lo, hi)
        return i if i < hi and nums[i] == target else -1
```

### 補充：虛擬「取消旋轉」

知道 pivot 後，可以把「已排序的第 k 個元素」映射到 `nums[(k + pivot) % n]`，在虛擬的有序陣列上做標準二分——與 [[0074]] 的索引映射同一思想。

```python solution title="先找旋轉點，再在虛擬有序陣列上二分"
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        n = len(nums)
        lo, hi = 0, n - 1
        while lo < hi:                        # 第一次二分：找最小值的位置（旋轉點）
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        pivot = lo
        lo, hi = 0, n - 1
        while lo <= hi:                       # 第二次二分：在「取消旋轉」後的有序陣列上
            mid = (lo + hi) // 2
            real = (mid + pivot) % n          # 有序陣列的第 mid 個 = nums[(mid + pivot) % n]
            if nums[real] == target:
                return real
            if nums[real] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
```

## 解法比較

| 解法 | 二分次數 | 優點 |
|---|---|---|
| 一次二分 | 1 | 最精簡 |
| 找旋轉點 + 二分 | 2 | 拆成兩個熟悉子問題，不易出錯 |
| 虛擬取消旋轉 | 2 | 展示索引映射的通用性 |

時間都是 O(log n)。面試時若對一次二分的邊界沒把握，兩段式更穩妥。

## 知識遷移

- **「至少一半有序」的觀察**：在部分有序的結構上，找出可以精確判斷的那一部分，用它做決策。
- **有重複元素**（LeetCode 81）：`nums[l] == nums[m] == nums[r]` 時無法判斷哪半有序，只能 `l += 1; r −= 1`，最壞 O(n)。
- **相關題目**：[[0153]]（旋轉點）、[[0704]]（模板）、[[0074]]（索引映射）、[[0004]]（同樣是在二分過程中利用兩側資訊排除一半）。

```python test
s = Solution()
assert s.search([4,5,6,7,0,1,2], 0) == 4
assert s.search([4,5,6,7,0,1,2], 3) == -1
assert s.search([1], 0) == -1
assert s.search([1], 1) == 0
assert s.search([3,1], 1) == 1
assert s.search([5,1,3], 5) == 0
for n in range(1, 9):
    base = list(range(0, 2 * n, 2))
    for k in range(n):
        arr = base[k:] + base[:k]
        for t in range(-1, 2 * n + 1):
            assert s.search(arr, t) == (arr.index(t) if t in arr else -1), (arr, t)
```
