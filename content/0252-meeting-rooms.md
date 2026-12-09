---
summary: 一個人能參加所有會議 ⇔ 沒有兩個會議重疊；依開始時間排序後，只需檢查每個會議是否在下一個會議開始前結束。
tags: [intervals, sorting]
---

## 題目本質

給定會議時間區間 `intervals[i] = [start, end]`，判斷一個人能否參加**所有**會議（任兩個會議時間不重疊）。

- `0 ≤ n ≤ 10⁴`
- `[[0,30],[5,10],[15,20]] → False`；`[[7,10],[2,4]] → True`
- 端點相接（一個會議 10 點結束、另一個 10 點開始）**不算**衝突。
- LeetCode 252 為付費題。NeetCode 版本的輸入是 `Interval` 物件串列（屬性 `start`、`end`），邏輯完全相同；下方解法以 LeetCode 的 `List[List[int]]` 介面撰寫。

## 解法探索

### 兩兩比較 vs. 排序

任兩個會議都檢查是否重疊是 O(n²)。

排序後問題變簡單：

> [!key]
> 依開始時間排序後，若存在任何重疊，必然存在**相鄰**的兩個會議重疊。
> 理由：若會議 i 與 j（i < j，排序後）重疊，即 `start[j] < end[i]`。看 i 與 i+1：`start[i+1] ≤ start[j] < end[i]`，所以 i 與 i+1 也重疊。

只需檢查 `n − 1` 對相鄰會議：`start[i+1] < end[i]` 即衝突。

### 解法一：排序 + 相鄰檢查（核心解法）

```python solution title="排序 O(n log n)"
class Solution:
    def canAttendMeetings(self, intervals: List[List[int]]) -> bool:
        intervals = sorted(intervals)
        for i in range(1, len(intervals)):
            if intervals[i][0] < intervals[i - 1][1]:   # 下一個在上一個結束前開始
                return False
        return True
```

時間 O(n log n)，空間 O(n)（排序副本；可改為原地排序）。

**NeetCode 介面**：把 `intervals[i][0]` 換成 `intervals[i].start`、`[1]` 換成 `.end`，排序鍵用 `key=lambda x: x.start`。

## 知識遷移

- **排序後只需檢查相鄰**：與 [[0217]]（排序後重複值相鄰）同樣的「排序帶來局部性」。
- [[0253]]：不只問「有沒有衝突」，而是問「最多同時有幾個會議」——需要堆積或掃描線。
- [[0435]]：有衝突時最少移除幾個。
- [[0056]]：合併重疊區間（端點相接算重疊）。

```python test
s = Solution()
assert s.canAttendMeetings([[0,30],[5,10],[15,20]]) is False
assert s.canAttendMeetings([[7,10],[2,4]]) is True
assert s.canAttendMeetings([]) is True
assert s.canAttendMeetings([[1,5],[5,10]]) is True
assert s.canAttendMeetings([[1,5],[4,10]]) is False
assert s.canAttendMeetings([[5,8],[1,2],[2,5]]) is True
```
