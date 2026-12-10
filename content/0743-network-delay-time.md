---
summary: 訊號同時沿所有邊傳播，每個節點收到的時間 = 從 k 出發的最短路徑長；邊權非負 → Dijkstra。答案是所有最短距離的最大值，有節點到不了則 −1。
tags: [graph, shortest path, Dijkstra, Bellman-Ford, heap]
---

## 題目本質

`n` 個節點（1 到 n），`times[i] = (u, v, w)` 是**有向**邊、傳遞需時 w。從節點 `k` 發出訊號，求**所有**節點都收到訊號的最短時間；若有節點收不到，回傳 −1。

- `1 ≤ k ≤ n ≤ 100`，`1 ≤ len(times) ≤ 6000`，`0 ≤ w ≤ 100`，無重邊
- `times=[[2,1,1],[2,3,1],[3,4,1]], n=4, k=2 → 2`

## 解法探索

### 化為單源最短路徑

訊號沿所有路徑同時傳播，節點 v 第一次收到訊號的時間就是 k 到 v 的**最短路徑長** `dist[v]`。所有節點都收到 ⇔ 時間到達 `max(dist)`。

邊有權重，BFS 不再適用（BFS 假設每條邊等長）。邊權**非負**，是 Dijkstra 的適用條件。

### Dijkstra 的核心想法

> [!key]
> 維護「已確定最短距離」的節點集合。每次從尚未確定的節點中，取出**目前估計距離最小**的那個 u——它的距離已經是最終值，因為任何其他路徑都要先經過某個估計距離 ≥ dist[u] 的節點，再加上非負的邊權，不可能更短。然後用 u 鬆弛（relax）它的出邊。

「反覆取最小」用最小堆積實作。同一節點可能被多次推入堆積（每次發現更短的距離），彈出時若已確定就跳過——**延遲刪除**。

### 解法一：Dijkstra + 最小堆積（核心解法）

```python solution title="Dijkstra O(E log V)"
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        graph = defaultdict(list)
        for u, v, w in times:
            graph[u].append((v, w))
        dist = {}                                   # 已確定的最短距離
        heap = [(0, k)]
        while heap:
            d, u = heapq.heappop(heap)
            if u in dist:
                continue                            # 已確定：此為過期的堆積項目
            dist[u] = d
            for v, w in graph[u]:
                if v not in dist:
                    heapq.heappush(heap, (d + w, v))
        return max(dist.values()) if len(dist) == n else -1
```

**最後一個被確定的節點，其距離就是答案**——因為 Dijkstra 按距離遞增的順序確定節點。`max(dist.values())` 與「最後一個 d」等價。

#### 複雜度

每條邊最多推入一次堆積：時間 O(E log E) = O(E log V)，空間 O(V + E)。

### 解法二：Bellman-Ford（補充解法）

對所有邊重複鬆弛 V−1 輪。任何最短路徑最多有 V−1 條邊，第 i 輪之後，所有「最多 i 條邊」的最短路徑都已正確。時間 O(V·E) = 6×10⁵，本題可行。

```python solution title="Bellman-Ford O(VE)"
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        INF = float("inf")
        dist = [INF] * (n + 1)
        dist[k] = 0
        for _ in range(n - 1):
            changed = False
            for u, v, w in times:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
            if not changed:                         # 提早收斂
                break
        best = max(dist[1:])
        return best if best < INF else -1
```

Bellman-Ford 的價值：**允許負權邊**、可偵測負環，以及能限制「最多使用 k 條邊」（[[0787]]）。

### 補充：Floyd-Warshall

所有點對最短路徑，`dist[i][j] = min(dist[i][j], dist[i][m] + dist[m][j])`，三重迴圈 O(V³) = 10⁶。只需單源時浪費，但程式極短，在 V 很小、需要多個查詢時好用。

```python solution title="Floyd-Warshall O(V³)"
class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        dist = [[inf] * (n + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            dist[i][i] = 0
        for u, v, w in times:
            dist[u][v] = w
        for m in range(1, n + 1):             # 允許以 1..m 當中繼點
            for i in range(1, n + 1):
                for j in range(1, n + 1):
                    if dist[i][m] + dist[m][j] < dist[i][j]:
                        dist[i][j] = dist[i][m] + dist[m][j]
        ans = max(dist[k][1:])
        return -1 if ans == inf else ans
```

## 解法比較

| 演算法 | 時間 | 負權邊 | 適用 |
|---|---|---|---|
| BFS | O(V + E) | — | 無權圖 |
| Dijkstra（堆積） | O(E log V) | 不可 | 非負權單源 |
| Bellman-Ford | O(VE) | 可 | 負權、限制邊數 |
| Floyd-Warshall | O(V³) | 可（無負環） | 所有點對 |

## 知識遷移

- **Dijkstra 模板**是 [[0778]]（路徑代價改為路徑上的最大值）、[[1584]] Prim（代價改為單條邊權）的共同骨架——三者都是「每次從堆積取出代價最小的前沿節點」，只是代價的定義不同。
- **延遲刪除**：Python `heapq` 不支援 decrease-key，改為重複推入並在彈出時跳過過期項目（[[0239]] 也用了同樣的技巧）。
- **相關題目**：[[0787]]（限制中轉次數）、[[0778]]、[[1584]]、[[0127]]（無權最短路徑用 BFS）。

```python test
s = Solution()
assert s.networkDelayTime([[2,1,1],[2,3,1],[3,4,1]], 4, 2) == 2
assert s.networkDelayTime([[1,2,1]], 2, 1) == 1
assert s.networkDelayTime([[1,2,1]], 2, 2) == -1
assert s.networkDelayTime([[1,2,1],[2,3,2],[1,3,4]], 3, 1) == 3
assert s.networkDelayTime([[1,2,0]], 2, 1) == 0
assert s.networkDelayTime([], 1, 1) == 0
```
