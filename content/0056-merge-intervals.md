---
summary: 依起點排序後，能與目前合併區間重疊的只可能是緊接在後的區間；逐一比較「下一個起點 ≤ 目前終點」就延伸終點，否則開新區間。
tags: [intervals, sorting, merge]
---

## 題目本質

合併所有重疊的區間，回傳不重疊、且覆蓋所有輸入的區間清單。

- `1 ≤ n ≤ 10⁴`
- `[[1,3],[2,6],[8,10],[15,18]] → [[1,6],[8,10],[15,18]]`；`[[1,4],[4,5]] → [[1,5]]`（端點相接視為重疊）

## 解法探索

### 未排序時的困難

任兩個區間都可能重疊，而且合併是會**傳遞**的：A 與 B 重疊、B 與 C 重疊，則 A、B、C 要合成一個（即使 A 與 C 本身不重疊）。兩兩比較並反覆合併是 O(n²) 甚至更多。

### 排序帶來的結構

> [!key]
> 依起點排序後，若區間 `[a, b]` 與目前正在合併的區間 `[s, e]`（e 是目前為止的最大終點）不重疊（`a > e`），那麼之後的區間起點都 ≥ a > e，也都不可能與 `[s, e]` 重疊——`[s, e]` 已經完成，可以輸出。

所以排序後只需要「和最後一個合併區間比較」：
- `a ≤ e`：重疊，延伸 `e = max(e, b)`（注意要取 max，因為 `[a, b]` 可能被完全包含）；
- `a > e`：開始新的合併區間。

### 解法一：排序 + 線性合併（核心解法）

```python solution title="排序合併 O(n log n)"
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        intervals.sort(key=lambda x: x[0])
        res = []
        for a, b in intervals:
            if res and a <= res[-1][1]:               # 與最後一個合併區間重疊
                res[-1][1] = max(res[-1][1], b)       # 取 max：可能被完全包含
            else:
                res.append([a, b])
        return res
```

**常見錯誤**：寫成 `res[-1][1] = b`，在 `[[1,10],[2,3]]` 這種包含關係上會把終點縮小成 3。

時間 O(n log n)（排序），空間 O(n)（輸出）。

### 補充：掃描線（端點事件）

把每個區間拆成「+1（起點）」與「−1（終點）」兩個事件，排序後掃描，計數由 0 變正時開始一個合併區間、由正變 0 時結束。端點相接要算重疊時，相同座標的起點事件必須排在終點事件之前。這個方法可以推廣到 [[0253]]（同時重疊的最大數量）。

```python solution title="掃描線"
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        events = []
        for a, b in intervals:
            events.append((a, 0))                     # 起點排在同座標的終點之前
            events.append((b, 1))
        events.sort()
        res, count, start = [], 0, 0
        for x, kind in events:
            if kind == 0:
                if count == 0:
                    start = x
                count += 1
            else:
                count -= 1
                if count == 0:
                    res.append([start, x])
        return res
```

## 解法比較

| 解法 | 時間 | 推廣性 |
|---|---|---|
| 兩兩合併 | O(n²) 以上 | — |
| 排序 + 合併 | O(n log n) | 最常用 |
| 掃描線 | O(n log n) | 可求重疊數量、覆蓋長度 |

## 知識遷移

- **區間題的第一步通常是排序**：按起點排序（合併、插入）或按終點排序（[[0435]] 選最多不重疊區間）——排序鍵的選擇取決於貪婪的方向。
- [[0057]]：已排序時的線性插入。
- [[0763]]：先把字母轉成區間，再合併。
- [[0253]]：掃描線求最大重疊數。
- 區間交集（LeetCode 986）：兩個已排序清單的雙指標。

```python test
s = Solution()
assert s.merge([[1,3],[2,6],[8,10],[15,18]]) == [[1,6],[8,10],[15,18]]
assert s.merge([[1,4],[4,5]]) == [[1,5]]
assert s.merge([[1,4]]) == [[1,4]]
assert s.merge([[1,10],[2,3],[4,5]]) == [[1,10]]
assert s.merge([[4,7],[1,4]]) == [[1,7]]
assert s.merge([[1,4],[0,0]]) == [[0,0],[1,4]]
random.seed(233)
for _ in range(200):
    iv = []
    for _ in range(random.randint(1, 8)):
        a = random.randint(0, 15); iv.append([a, a + random.randint(0, 4)])
    cover = set()
    for a, b in iv:
        cover |= {x / 2 for x in range(2 * a, 2 * b + 1)}
    got = s.merge([x[:] for x in iv])
    got_cover = set()
    for a, b in got:
        got_cover |= {x / 2 for x in range(2 * a, 2 * b + 1)}
    assert got_cover == cover and all(got[i][1] < got[i+1][0] for i in range(len(got) - 1))
```
