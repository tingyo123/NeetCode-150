---
summary: 先計數，再「依頻率取前 k」；頻率上限是 n，所以可以用頻率當索引分桶，避開比較排序的 log。
tags: [counting, heap, bucket sort, quickselect]
---

## 題目本質

回傳陣列 `nums` 中出現頻率最高的 `k` 個元素（順序不限）。

- `1 ≤ n ≤ 10⁵`，`k` 介於 1 與「不同元素個數」之間
- 保證答案唯一（不會在第 k 名出現並列造成歧義）
- 進階：時間複雜度須優於 O(n log n)
- `nums=[1,1,1,2,2,3], k=2 → [1,2]`

## 解法探索

### 拆成兩步

1. **計數**：`Counter(nums)`，O(n)。設不同元素有 m 個。
2. **選前 k 大**：在 m 個 (元素, 頻率) 中選頻率最大的 k 個。

第一步沒有優化空間，難點全在第二步。「從 m 個元素選前 k 大」有一系列標準工具，取捨各不相同：

- 全部排序：O(m log m)。最直接，但做了多餘的事——我們不需要完整排名。
- 大小為 k 的最小堆積：O(m log k)。只維護「目前前 k 名」。
- 快速選擇（Quickselect）：平均 O(m)。只要求「分割」，不要求排序。
- **利用值域**：頻率是 `1..n` 的整數 → 可以用頻率當陣列索引分桶，O(n)。

### 解法一：計數 + 排序（過渡解法）

`sorted(cnt, key=cnt.get, reverse=True)[:k]`，O(n + m log m)。最壞 m = n 時就是 O(n log n)，不滿足進階要求。

### 解法二：計數 + 大小為 k 的最小堆積（核心解法）

#### 思路推導

維護「目前看到的前 k 名」。新元素要擠進前 k 名，只需要跟**前 k 名中最弱的那個**比——這正是最小堆積的堆頂。堆積大小超過 k 時彈出最小者，堆中永遠是目前的前 k 名。

```python solution title="最小堆積 O(n + m log k)"
class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        heap = []                                  # (頻率, 元素)，最小堆積
        for x, f in cnt.items():
            heapq.heappush(heap, (f, x))
            if len(heap) > k:
                heapq.heappop(heap)                # 淘汰前 k+1 名中最弱者
        return [x for _, x in heap]
```

`heapq.nlargest(k, cnt, key=cnt.get)` 內部就是這個做法，可直接使用。

**為何是最小堆積而非最大堆積？** 最大堆積需要放入全部 m 個元素再彈 k 次，O(m + k log m)；最小堆積只保留 k 個，空間 O(k)，適合**資料流**（元素陸續到來、無法全部存下）的情境。

#### 複雜度

時間 O(n + m log k)，空間 O(m)（計數）+ O(k)（堆積）。

### 解法三：頻率分桶（核心解法：線性時間）

#### 思路推導

比較排序有 Ω(m log m) 下界，但那是對「任意可比較的鍵」而言。這裡的鍵（頻率）是 **1 到 n 之間的整數**，可以直接當索引：`buckets[f]` 存所有頻率為 f 的元素。然後從最高頻率往下收集，湊滿 k 個即停。

```python solution title="桶排序 O(n)"
class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        buckets = [[] for _ in range(len(nums) + 1)]   # 頻率最多為 n
        for x, f in cnt.items():
            buckets[f].append(x)
        res = []
        for f in range(len(buckets) - 1, 0, -1):
            for x in buckets[f]:
                res.append(x)
                if len(res) == k:
                    return res
        return res
```

#### 正確性與複雜度

桶的索引就是頻率，由高往低遍歷等同於依頻率降序排列；題目保證答案唯一，所以第 k 個加入時恰好是完整答案。時間 O(n)，空間 O(n)。

### 解法四：快速選擇（補充解法）

對 m 個不同元素依頻率做 Hoare/Lomuto 分割，找到「第 k 大頻率」的分界點，左側即為答案。平均 O(m)、最壞 O(m²)（隨機化樞紐可避免刻意構造的最壞輸入）。分割邏輯在 [[0215]] 詳細推導，這裡不重複。

```python solution title="快速選擇（Lomuto 分割）"
class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        items = list(cnt)                     # m 個不同元素

        def partition(lo, hi):                # 以 items[hi] 的頻率為樞紐；頻率較高的放到左邊
            pivot = cnt[items[hi]]
            i = lo
            for j in range(lo, hi):
                if cnt[items[j]] > pivot:
                    items[i], items[j] = items[j], items[i]
                    i += 1
            items[i], items[hi] = items[hi], items[i]
            return i                          # 樞紐的最終位置：左邊都比它頻繁

        lo, hi = 0, len(items) - 1
        while lo <= hi:
            p = partition(lo, hi)
            if p == k - 1:                    # 樞紐恰好是第 k 頻繁：左側 k 個就是答案
                break
            if p < k - 1:
                lo = p + 1
            else:
                hi = p - 1
        return items[:k]
```

這裡固定取區間最後一個元素當樞紐，方便追蹤；實務上先把隨機一個元素換到 `hi`，就能避開刻意構造的最壞輸入。

## 解法比較

| 解法 | 時間 | 空間 | 適用情境 |
|---|---|---|---|
| 排序 | O(n log n) | O(n) | 簡單、n 小 |
| 最小堆積 | O(n + m log k) | O(m + k) | k ≪ m、資料流 |
| 分桶 | O(n) | O(n) | 鍵是小範圍整數 |
| 快速選擇 | 平均 O(n) | O(m) | 通用的「第 k 大」，不需額外值域假設 |

選擇依據：**k 相對 m 的大小**與**鍵的性質**。分桶依賴「頻率 ≤ n」這個值域性質；堆積不依賴任何值域假設，且能處理資料流。

## 知識遷移

**「前 k 個 / 第 k 個」問題工具箱**：
- 大小為 k 的反向堆積（要前 k 大用最小堆積）：[[0703]]、[[0973]]、[[0215]]。
- 快速選擇：[[0215]]、[[0973]]。
- 值域有限 → 計數/分桶。

**辨識線索**：「最常出現」「前 k」「第 k 大」「最接近的 k 個」。

**變形**
- 前 k 個高頻**單字**，並列時依字典序（LeetCode 692）：堆積的比較鍵要變成 `(-f, word)`；在最小堆積中處理「頻率高優先、字典序小優先」需要小心自訂比較。
- 資料流中的 top-k：只能用堆積，分桶需要預知 n。

```python test
s = Solution()
assert sorted(s.topKFrequent([1,1,1,2,2,3], 2)) == [1, 2]
assert s.topKFrequent([1], 1) == [1]
assert sorted(s.topKFrequent([4,1,-1,2,-1,2,3], 2)) == [-1, 2]
assert sorted(s.topKFrequent([5,5,6,6,6,7], 1)) == [6]
assert sorted(s.topKFrequent([1,2,3], 3)) == [1, 2, 3]
```
