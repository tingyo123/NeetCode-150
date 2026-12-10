---
summary: 一個元素若被右邊更大的元素「看到」，就永遠不可能再當最大值；維護值遞減的單調佇列，佇列頭就是視窗最大值。
tags: [monotonic deque, sliding window, heap]
---

## 題目本質

陣列 `nums` 上有一個大小為 `k` 的視窗從左滑到右，回傳每個位置的視窗最大值。

- `1 ≤ n ≤ 10⁵`，`1 ≤ k ≤ n`
- `nums=[1,3,-1,-3,5,3,6,7], k=3 → [3,3,5,5,6,7]`

## 解法探索

### 移出元素是困難點

維護視窗的和很容易：加右減左。但**最大值不可減**——移出的若剛好是最大值，新的最大值是誰？重新掃描要 O(k)，總計 O(nk)，n = k = 5×10⁴ 等級時會超時。

需要一個資料結構支援：右端加入、左端移出、查詢最大值。

- **最大堆積**：加入 O(log n)、查詢 O(1)，但無法高效刪除任意元素 → 改用**延遲刪除**：堆頂若已出界才彈出。
- 更深入的觀察 → **單調佇列**。

### 關鍵觀察：被支配的元素可以丟棄

若 `i < j` 且 `nums[i] ≤ nums[j]`，那麼在 j 進入視窗之後，**i 永遠不可能成為最大值**：i 比 j 早離開視窗，而且值不比 j 大。

> [!key]
> 新元素進入時，把佇列尾端所有 ≤ 它的元素都移除——它們已被支配。佇列因此保持**值嚴格遞減**，最大值就在佇列頭。

佇列中存索引（才能判斷是否出界）。

### 解法一：單調遞減佇列（核心解法）

```python solution title="單調佇列 O(n)"
class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        dq = deque()                      # 存索引，對應值嚴格遞減
        res = []
        for i, x in enumerate(nums):
            while dq and nums[dq[-1]] <= x:   # 移除被 x 支配的元素
                dq.pop()
            dq.append(i)
            if dq[0] <= i - k:                # 佇列頭已滑出視窗
                dq.popleft()
            if i >= k - 1:
                res.append(nums[dq[0]])
        return res
```

#### 核心原理

不變量：佇列中的索引都在目前視窗內，且對應的值嚴格遞減；所有被移除的元素都被某個更晚、更大（或相等）的元素支配。視窗最大值必然未被支配，因此在佇列中，且是值最大的那個——佇列頭。

為何出界檢查只需看佇列頭？因為索引在佇列中是遞增的，最舊的元素在頭部；每步視窗左端只移動一格，最多一個元素出界。

#### 複雜度

時間 O(n)：每個索引最多入隊、出隊各一次（攤銷）。空間 O(k)。

### 解法二：最大堆積 + 延遲刪除（補充解法）

堆積存 `(-值, 索引)`。每次查詢前，若堆頂索引已出界就彈出。出界但不在堆頂的元素暫時留著，不影響正確性。

```python solution title="最大堆積 O(n log n)"
class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        heap, res = [], []
        for i, x in enumerate(nums):
            heapq.heappush(heap, (-x, i))
            if i >= k - 1:
                while heap[0][1] <= i - k:    # 延遲刪除：只清理堆頂的過期元素
                    heapq.heappop(heap)
                res.append(-heap[0][0])
        return res
```

時間 O(n log n)，空間 O(n)。這是「需要刪除但堆積不支援」時的通用技巧，[[0295]] 的進階變形也會用到。

### 補充：分塊前後綴最大值

把陣列切成長度 k 的塊，預先算每塊內的前綴最大 `L[i]` 與後綴最大 `R[i]`。任一視窗 `[i, i+k−1]` 最多跨兩塊，最大值為 `max(R[i], L[i+k−1])`。O(n) 時間、O(n) 空間，無需資料結構，可平行化。

```python solution title="分塊前後綴最大值 O(n)"
class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        n = len(nums)
        L, R = nums[:], nums[:]
        for i in range(1, n):                 # L[i]：i 所在區塊中，區塊開頭到 i 的最大值
            if i % k:
                L[i] = max(L[i - 1], nums[i])
        for i in range(n - 2, -1, -1):        # R[i]：i 所在區塊中，i 到區塊結尾的最大值
            if (i + 1) % k:
                R[i] = max(R[i + 1], nums[i])
        return [max(R[i], L[i + k - 1]) for i in range(n - k + 1)]
```

## 解法比較

| 解法 | 時間 | 空間 | 特點 |
|---|---|---|---|
| 暴力 | O(nk) | O(1) | 過渡 |
| 堆積 + 延遲刪除 | O(n log n) | O(n) | 通用，易推廣到第 k 大等 |
| 單調佇列 | O(n) | O(k) | 最優，需理解「支配」 |
| 分塊前後綴 | O(n) | O(n) | 無狀態、可平行 |

## 知識遷移

**單調佇列 = 單調堆疊 + 左端出界**。單調堆疊（[[0739]]、[[0084]]）回答「下一個/上一個更大元素」；加上左端出界，就能回答「滑動視窗最值」。

**辨識線索**：「視窗/區間內的最值」且視窗兩端單調移動；或 DP 轉移形如 `dp[i] = max(dp[j]) + …, j ∈ [i−k, i−1]`（LeetCode 1696 Jump Game VI、1425）——單調佇列把 DP 轉移從 O(k) 降為 O(1)。

**變形**
- 視窗最小值：把比較反過來（維護遞增佇列）。
- 「最長子陣列使得 max − min ≤ limit」（LeetCode 1438）：同時維護一個遞減佇列與一個遞增佇列，配合可變視窗。

**相關題目**：[[0739]]、[[0084]]、[[0042]]、[[0295]]。

```python test
s = Solution()
assert s.maxSlidingWindow([1,3,-1,-3,5,3,6,7], 3) == [3,3,5,5,6,7]
assert s.maxSlidingWindow([1], 1) == [1]
assert s.maxSlidingWindow([1,-1], 1) == [1,-1]
assert s.maxSlidingWindow([9,8,7,6], 2) == [9,8,7]
assert s.maxSlidingWindow([4,4,4], 2) == [4,4]
import random
random.seed(12)
for _ in range(200):
    a = [random.randint(-5, 5) for _ in range(random.randint(1, 12))]
    k = random.randint(1, len(a))
    assert s.maxSlidingWindow(a, k) == [max(a[i:i+k]) for i in range(len(a) - k + 1)]
```
