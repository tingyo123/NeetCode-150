---
summary: 已排序且不重疊的區間被新區間分成三段：完全在左邊的、與新區間重疊的（合併成一個）、完全在右邊的；一次線性掃描依序處理三段。
tags: [intervals, merge, linear scan]
---

## 題目本質

`intervals` 依起點排序且**互不重疊**，插入 `newInterval` 後，回傳仍然排序且不重疊的區間清單（必要時合併）。

- `0 ≤ len(intervals) ≤ 10⁴`，端點範圍 `0..10⁵`
- `[[1,3],[6,9]] + [2,5] → [[1,5],[6,9]]`
- `[[1,2],[3,5],[6,7],[8,10],[12,16]] + [4,8] → [[1,2],[3,10],[12,16]]`

> 端點相接（如 `[1,2]` 與 `[2,3]`）視為重疊，需要合併。

## 解法探索

### 兩個區間的關係

設新區間為 `[s, e]`，某個既有區間為 `[a, b]`：

- `b < s`：完全在新區間**左邊**，不重疊；
- `a > e`：完全在新區間**右邊**，不重疊；
- 否則重疊：合併為 `[min(a, s), max(b, e)]`。

### 利用「已排序且不重疊」

因為既有區間已排序且互不重疊，它們相對於新區間一定依序是：一段「全部在左」、一段「全部重疊」、一段「全部在右」。

> [!key]
> 一次掃描：先原樣輸出所有 `b < s` 的；再把所有與 `[s, e]` 重疊的吸收進來（不斷擴大 s、e）；輸出合併後的區間；最後原樣輸出其餘的。

### 解法一：三段式線性掃描（核心解法）

```python solution title="三段掃描 O(n)"
class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        s, e = newInterval
        res = []
        i, n = 0, len(intervals)
        while i < n and intervals[i][1] < s:          # 1. 完全在左邊
            res.append(intervals[i])
            i += 1
        while i < n and intervals[i][0] <= e:         # 2. 與新區間重疊：吸收
            s = min(s, intervals[i][0])
            e = max(e, intervals[i][1])
            i += 1
        res.append([s, e])
        res.extend(intervals[i:])                     # 3. 完全在右邊
        return res
```

**第二段的條件為何只檢查 `a ≤ e`？** 第一段結束後，剩下的區間都滿足 `b ≥ s`；再加上 `a ≤ e`，就是重疊的完整條件。

時間 O(n)，空間 O(n)（輸出）。

### 解法二：二分找邊界（補充解法）

用二分找出第一個 `b ≥ s` 的區間與第一個 `a > e` 的區間，中間那段就是需要合併的。找邊界 O(log n)，但輸出仍需 O(n)，總體漸近相同。在「只需要回傳合併後的區間」或資料結構支援 O(log n) 刪除插入（例如平衡樹儲存的區間集合）時更有意義。

```python solution title="二分找重疊範圍"
class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        s, e = newInterval
        ends = [b for _, b in intervals]
        starts = [a for a, _ in intervals]
        lo = bisect_left(ends, s)                     # 第一個 end >= s
        hi = bisect_right(starts, e)                  # 第一個 start > e
        if lo < hi:
            s = min(s, intervals[lo][0])
            e = max(e, intervals[hi - 1][1])
        return intervals[:lo] + [[s, e]] + intervals[hi:]
```

### 過渡解法：加入後重新合併

把新區間加入、排序、再套用 [[0056]]：O(n log n)。正確，但沒有利用「原本已排序且不重疊」的條件。

## 知識遷移

- **區間關係的三分法**（左、重疊、右）是所有區間題的基礎判斷。
- [[0056]]：一般情況（未排序、可能重疊）先排序再合併。
- 資料流中的不相交區間（LeetCode 352）、Range Module（LeetCode 715）：反覆插入，需要有序容器維護。
- **相關題目**：[[0056]]、[[0435]]、[[0252]]。

```python test
s = Solution()
assert s.insert([[1,3],[6,9]], [2,5]) == [[1,5],[6,9]]
assert s.insert([[1,2],[3,5],[6,7],[8,10],[12,16]], [4,8]) == [[1,2],[3,10],[12,16]]
assert s.insert([], [5,7]) == [[5,7]]
assert s.insert([[1,5]], [2,3]) == [[1,5]]
assert s.insert([[1,5]], [6,8]) == [[1,5],[6,8]]
assert s.insert([[3,5]], [1,2]) == [[1,2],[3,5]]
assert s.insert([[1,2],[3,4]], [2,3]) == [[1,4]]
```
