---
summary: 所需會議室數 = 任一時刻同時進行的會議數最大值。掃描線：把開始與結束分開排序，雙指標計算同時進行數；或依開始時間處理會議，用最小堆積追蹤各會議室最早空出的時間。
tags: [intervals, sweep line, heap, two pointers]
---

## 題目本質

給定會議時間 `intervals[i] = [start, end]`，求**最少需要幾間會議室**才能容納所有會議。

- `1 ≤ n ≤ 10⁴`
- `[[0,30],[5,10],[15,20]] → 2`；`[[7,10],[2,4]] → 1`
- 會議在 end 時刻結束，另一個會議可以在同一時刻開始使用同一間（端點相接不衝突）。
- LeetCode 253 為付費題；NeetCode 版本使用 `Interval` 物件（`.start`、`.end`），邏輯相同。

## 解法探索

### 答案的本質

> [!key]
> 最少會議室數 = 某一時刻**同時進行**的會議數的最大值。
> - 下界：若某時刻有 k 個會議同時進行，至少需要 k 間。
> - 可達：依開始時間分配，每次使用任一空出的房間（區間圖的著色問題，貪婪即最優）。

所以問題是：求區間的**最大重疊數**。

### 解法一：掃描線 + 雙指標（核心解法）

只關心「某時刻有幾個會議在進行」，不需要知道是哪一個會議。把所有開始時間、結束時間**分開**排序，按時間順序處理事件：遇到開始 +1、遇到結束 −1。

同一時刻同時有開始與結束時，要**先處理結束**（會議室先空出來，才能讓同時開始的會議使用）。雙指標寫法中，`start < end` 才算新增，`start ≥ end` 就先釋放。

```python solution title="開始/結束分別排序 O(n log n)"
class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        starts = sorted(a for a, _ in intervals)
        ends = sorted(b for _, b in intervals)
        rooms = best = 0
        j = 0
        for s in starts:
            while j < len(ends) and ends[j] <= s:   # 先釋放已結束的（含同時刻結束）
                rooms -= 1
                j += 1
            rooms += 1
            best = max(best, rooms)
        return best
```

**為何可以把開始與結束拆開排序？** 計數只需要事件的時間順序，與事件屬於哪個會議無關。

時間 O(n log n)，空間 O(n)。

### 解法二：最小堆積追蹤房間結束時間（核心解法）

依開始時間處理會議。最小堆積存放每間使用中會議室的**結束時間**，堆頂是最早空出的房間：

- 若堆頂 ≤ 目前會議的開始時間：那間房已空，重複使用（彈出後放入新的結束時間）；
- 否則：所有房間都還在使用中，必須開新房間。

堆積的大小就是使用過的房間數。

```python solution title="最小堆積 O(n log n)"
class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        heap = []                                     # 各房間目前會議的結束時間
        for a, b in sorted(intervals):
            if heap and heap[0] <= a:
                heapq.heapreplace(heap, b)            # 重用最早空出的房間
            else:
                heapq.heappush(heap, b)               # 開新房間
        return len(heap)
```

這個解法除了數量，也模擬了**實際的分配**，可以延伸成「輸出每個會議分配到哪間房」。

### 補充：差分陣列

若時間範圍不大，可以開陣列 `diff[start] += 1`、`diff[end] −= 1`，前綴和的最大值即答案。O(n + T)。

```python solution title="差分陣列 + 前綴和"
class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        diff = [0] * (max(e for _, e in intervals) + 1)
        for s, e in intervals:
            diff[s] += 1                      # 會議開始：佔用一間
            diff[e] -= 1                      # 結束時刻立即釋放（半開區間 [s, e)）
        rooms = best = 0
        for d in diff:
            rooms += d                        # 前綴和 = 這個時刻同時進行的會議數
            best = max(best, rooms)
        return best
```

## 解法比較

| 解法 | 時間 | 特點 |
|---|---|---|
| 掃描線雙指標 | O(n log n) | 只計數，最簡潔 |
| 最小堆積 | O(n log n) | 模擬分配，可輸出房間指派 |
| 差分陣列 | O(n + T) | 時間範圍小時 |

## 知識遷移

- **最大重疊數 = 掃描線**：飛機上的乘客數、同時線上人數、最多可容納的事件。
- **會議室 III**（LeetCode 2402）：房間有編號、延遲的會議要排隊——需要兩個堆積（空閒房間編號、使用中房間的結束時間）。
- **區間題總覽**：[[0252]]（有無衝突）→ 本題（最大重疊）→ [[0435]]（最多不重疊）→ [[0056]]（合併）→ [[1851]]（查詢點的最小覆蓋區間）。

```python test
s = Solution()
assert s.minMeetingRooms([[0,30],[5,10],[15,20]]) == 2
assert s.minMeetingRooms([[7,10],[2,4]]) == 1
assert s.minMeetingRooms([[1,5],[5,10]]) == 1
assert s.minMeetingRooms([[1,5],[2,6],[3,7]]) == 3
assert s.minMeetingRooms([[13,15],[1,13]]) == 1
random.seed(241)
for _ in range(200):
    iv = []
    for _ in range(random.randint(1, 8)):
        a = random.randint(0, 10); iv.append([a, a + random.randint(1, 5)])
    exp = max(sum(1 for a, b in iv if a <= t < b) for t in range(0, 20))
    assert s.minMeetingRooms(iv) == exp
```
