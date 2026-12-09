---
summary: 離線處理：查詢與區間都按左端排序，查詢點由小到大時把「左端 ≤ q」的區間依長度放入最小堆積，並延遲彈出「右端 < q」的過期區間，堆頂就是包含 q 的最短區間。
tags: [intervals, offline queries, heap, sweep line, sorting]
---

## 題目本質

`intervals[i] = [l, r]`（閉區間，長度 `r − l + 1`），`queries[j]` 是一個點。對每個查詢，回傳**包含該點**的區間中最短的長度；沒有則為 −1。

- `1 ≤ len(intervals), len(queries) ≤ 10⁵`，端點與查詢值 `1..10⁷`
- `intervals=[[1,4],[2,4],[3,6],[4,4]], queries=[2,3,4,5] → [3,3,1,4]`

## 解法探索

### 暴力

每個查詢掃描所有區間：O(n·q) = 10¹⁰，太慢。

### 離線：調整處理順序

查詢之間互相獨立，可以**按任意順序回答**再放回原位——這叫離線處理（offline）。按查詢點由小到大處理時，區間的「可用性」會單調變化：

- 區間 `[l, r]` 在 `q ≥ l` 之後才「開始」可能包含 q——**一旦加入就不會因為 l 而失效**；
- 在 `q > r` 之後永遠不再包含 q——**一旦過期就永遠過期**。

> [!key]
> 把區間按 l 排序、查詢按值排序。掃描查詢 q 時：
> 1. 把所有 `l ≤ q` 的區間加入最小堆積，鍵為 `(長度, r)`；
> 2. 彈出堆頂中 `r < q` 的過期區間（延遲刪除：只清理堆頂）；
> 3. 堆頂若存在，它就是包含 q 的最短區間。

**延遲刪除為何正確**：過期的區間若不在堆頂，它不影響答案；等到它浮到堆頂時再清掉。而因為查詢遞增，已過期的區間對之後的查詢也都過期，彈出是永久安全的。

### 解法一：排序 + 最小堆積（核心解法）

```python solution title="離線 + 堆積 O((n + q) log n)"
class Solution:
    def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:
        intervals.sort()
        heap = []                                         # (長度, 右端)
        ans = {}
        i = 0
        for q in sorted(set(queries)):                    # 相同查詢只算一次
            while i < len(intervals) and intervals[i][0] <= q:
                l, r = intervals[i]
                heapq.heappush(heap, (r - l + 1, r))
                i += 1
            while heap and heap[0][1] < q:                # 清除堆頂的過期區間
                heapq.heappop(heap)
            ans[q] = heap[0][0] if heap else -1
        return [ans[q] for q in queries]
```

時間 O(n log n + q log q)：排序加上每個區間進出堆積一次。空間 O(n + q)。

### 解法二：按長度處理區間 + 跳躍指標的併查集（補充解法）

反過來：把區間按**長度**由短到長處理，每個區間把它覆蓋的、**還沒有答案**的查詢點全部填上答案（最先填的就是最短的）。要快速跳過已經有答案的查詢點，用併查集讓 `nxt[k]` 指向「k 之後第一個尚未填答案的查詢位置」。每個查詢只被填一次。

```python solution title="按長度 + 併查集跳躍"
class Solution:
    def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:
        qs = sorted(set(queries))
        m = len(qs)
        nxt = list(range(m + 1))                          # 指向下一個尚未填的查詢位置

        def find(x):
            while nxt[x] != x:
                nxt[x] = nxt[nxt[x]]
                x = nxt[x]
            return x

        res = [-1] * m
        for l, r in sorted(intervals, key=lambda x: x[1] - x[0]):
            k = find(bisect_left(qs, l))
            while k < m and qs[k] <= r:
                res[k] = r - l + 1
                nxt[k] = k + 1                            # 填好後跳過
                k = find(k + 1)
        pos = {q: i for i, q in enumerate(qs)}
        return [res[pos[q]] for q in queries]
```

時間 O((n + q) log(n + q))。這個「**跳過已處理元素**」的併查集技巧，在區間染色、按順序填空的問題中很常用。

## 解法比較

| 解法 | 處理順序 | 核心結構 |
|---|---|---|
| 暴力 | — | O(n·q) |
| 按查詢排序 + 堆積 | 查詢由小到大 | 延遲刪除的最小堆積 |
| 按長度排序 + 併查集 | 區間由短到長 | 跳躍指標 |

## 知識遷移

- **離線查詢**：允許重排查詢時，常能讓資料結構只需「單調地加入 / 移除」。最近的房間（LeetCode 1847）、帶限制的最大 XOR（LeetCode 1707）都是「查詢排序 + 逐步加入元素」。
- **延遲刪除的堆積**：[[0239]] 解法二、[[0743]] Dijkstra 中跳過過期項目。
- **相關題目**：[[0253]]（掃描線 + 堆積）、[[0056]]、[[0435]]。

```python test
s = Solution()
assert s.minInterval([[1,4],[2,4],[3,6],[4,4]], [2,3,4,5]) == [3,3,1,4]
assert s.minInterval([[2,3],[2,5],[1,8],[20,25]], [2,19,5,22]) == [2,-1,4,6]
assert s.minInterval([[1,1]], [1,2,1]) == [1,-1,1]
random.seed(251)
for _ in range(150):
    iv = []
    for _ in range(random.randint(1, 8)):
        a = random.randint(1, 15); iv.append([a, a + random.randint(0, 5)])
    qs = [random.randint(0, 22) for _ in range(random.randint(1, 8))]
    exp = [min([b - a + 1 for a, b in iv if a <= q <= b], default=-1) for q in qs]
    assert s.minInterval([x[:] for x in iv], qs) == exp
```
