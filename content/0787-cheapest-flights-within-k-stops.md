---
summary: 限制「最多 k 次中轉」＝路徑最多 k+1 條邊；Bellman-Ford 第 i 輪恰好算出「最多 i 條邊」的最短路徑，跑 k+1 輪（每輪用上一輪的副本）就是答案。標準 Dijkstra 會因為只保留最便宜路徑而出錯。
tags: [graph, Bellman-Ford, shortest path with constraint, BFS, Dijkstra]
---

## 題目本質

`n` 個城市、`flights[i] = [from, to, price]` 為有向航班。求從 `src` 到 `dst`、**最多經過 k 個中轉站**的最便宜價格；不存在則 −1。

- `1 ≤ n ≤ 100`，`0 ≤ k < n`，`1 ≤ price ≤ 10⁴`，無重邊
- `n=4, flights=[[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], src=0, dst=3, k=1 → 700`（0→1→3；0→1→2→3 便宜但要 2 次中轉）

## 解法探索

### 為什麼標準 Dijkstra 不行

Dijkstra 對每個節點只保留**最便宜**的到達方式。但在中轉次數受限時，一條「較貴但中轉較少」的路徑可能才是唯一合法的延伸：

例：到達城市 X 有兩種方式——便宜但用了 k 次中轉、較貴但只用 1 次中轉。若 X 到 dst 還需要一段航班，只有後者能延伸成合法路徑。Dijkstra 會因為「X 已確定」而丟棄後者。

狀態必須是 **(城市, 已用邊數)**，而不只是城市。

### Bellman-Ford 天然對應「邊數限制」

> [!key]
> Bellman-Ford 第 i 輪鬆弛後，`dist[v]` 是「**最多使用 i 條邊**」到達 v 的最小成本——前提是每輪鬆弛都只用**上一輪**的值（否則同一輪內可能連續走好幾條邊）。
> 最多 k 次中轉 = 最多 k+1 條邊 → 跑 k+1 輪。

### 解法一：Bellman-Ford（有限輪數，核心解法）

```python solution title="Bellman-Ford k+1 輪"
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        INF = float("inf")
        dist = [INF] * n
        dist[src] = 0
        for _ in range(k + 1):
            prev = dist[:]                           # 本輪只能從上一輪的結果延伸
            for u, v, w in flights:
                if prev[u] + w < dist[v]:
                    dist[v] = prev[u] + w
        return dist[dst] if dist[dst] < INF else -1
```

**為什麼需要 `prev` 副本？** 若直接用 `dist[u]`，在同一輪中，`0→1` 更新了 `dist[1]` 之後，`1→2` 會立刻用新的 `dist[1]`，等於一輪走了兩條邊，破壞了「第 i 輪最多 i 條邊」的不變量。測試案例 `0→1→2` 中就會出錯。

時間 O(k · E)，空間 O(n)。

### 解法二：BFS 按層（補充解法）

按「邊數」分層做 BFS，每層最多擴展 k+1 次；只有在找到更便宜的價格時才把節點放入下一層。本質上與 Bellman-Ford 相同，只是只處理「上一層有變化」的節點。

```python solution title="分層 BFS"
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        graph = defaultdict(list)
        for u, v, w in flights:
            graph[u].append((v, w))
        best = [float("inf")] * n
        best[src] = 0
        q = deque([(src, 0)])
        for _ in range(k + 1):                       # 最多 k+1 條邊
            for _ in range(len(q)):
                u, cost = q.popleft()
                for v, w in graph[u]:
                    if cost + w < best[v]:
                        best[v] = cost + w
                        q.append((v, cost + w))
        return best[dst] if best[dst] < float("inf") else -1
```

注意佇列中攜帶的是**當時的成本** `cost`，而不是讀取 `best[u]`——後者可能已被同層其他路徑更新成「用了更多邊的較低成本」。

### 解法三：Dijkstra + 狀態（城市, 邊數）（補充解法）

堆積依成本排序，狀態加入已用邊數；`stops[v]` 記錄到達 v 時用過的**最少**邊數，只有當新路徑用的邊更少時才值得再展開（成本更高但中轉更少）。

```python solution title="Dijkstra（擴充狀態）"
class Solution:
    def findCheapestPrice(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        graph = defaultdict(list)
        for u, v, w in flights:
            graph[u].append((v, w))
        heap = [(0, src, 0)]                         # (成本, 城市, 已用邊數)
        fewest = [float("inf")] * n
        while heap:
            cost, u, edges = heapq.heappop(heap)
            if u == dst:
                return cost                          # 依成本彈出：第一次到達即最便宜
            if edges >= fewest[u] or edges == k + 1:
                continue                             # 同城市已以更少（或相同）邊數、更低成本處理過
            fewest[u] = edges
            for v, w in graph[u]:
                heapq.heappush(heap, (cost + w, v, edges + 1))
        return -1
```

**剪枝的理由**：先彈出的狀態成本較低；之後同一城市的狀態成本不會更低，只有在邊數更少時才可能延伸出新的合法路徑。

## 解法比較

| 解法 | 時間 | 處理限制的方式 |
|---|---|---|
| Bellman-Ford | O(k·E) | 輪數 = 邊數上限 |
| 分層 BFS | O(k·E) 最壞 | 層數 = 邊數上限 |
| Dijkstra + 狀態 | O(E·k·log) 最壞 | 把邊數放進狀態 |

## 知識遷移

- **帶約束的最短路徑**：當約束影響「哪條路徑能延伸」時，把約束量加入狀態（狀態空間擴充）。例如有燃料限制、需要收集鑰匙的最短路徑（LeetCode 864）。
- **Bellman-Ford 的「輪」= 邊數**：負權最短路、偵測負環（第 V 輪仍可鬆弛 ⇒ 有負環）。
- 這題也可以看成 DP：`dp[i][v]` = 最多 i 條邊到 v 的最低成本，`dp[i][v] = min(dp[i−1][u] + w)`——Bellman-Ford 就是它的滾動陣列版本。
- **相關題目**：[[0743]]（無限制時用 Dijkstra）、[[0778]]、[[0322]]（「最多用幾個」的 DP 思維）。

```python test
s = Solution()
F = [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]]
assert s.findCheapestPrice(4, F, 0, 3, 1) == 700
assert s.findCheapestPrice(3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 1) == 200
assert s.findCheapestPrice(3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 0) == 500
assert s.findCheapestPrice(3, [[0,1,100]], 0, 2, 1) == -1
assert s.findCheapestPrice(4, [[0,1,1],[0,2,5],[1,2,1],[2,3,1]], 0, 3, 1) == 6
assert s.findCheapestPrice(5, [[0,1,5],[1,2,5],[0,3,2],[3,1,2],[1,4,1],[4,2,1]], 0, 2, 2) == 7
random.seed(103)
for _ in range(100):
    n = random.randint(2, 6)
    fl = {}
    for _ in range(random.randint(0, 12)):
        u, v = random.sample(range(n), 2); fl[(u, v)] = random.randint(1, 20)
    flights = [[u, v, w] for (u, v), w in fl.items()]
    src, dst = random.sample(range(n), 2); k = random.randint(0, n - 1)
    best = float("inf")
    def dfs(u, cost, edges):
        global best
        if u == dst: best = min(best, cost); return
        if edges == k + 1: return
        for a, b, w in flights:
            if a == u: dfs(b, cost + w, edges + 1)
    dfs(src, 0, 0)
    exp = best if best < float("inf") else -1
    assert s.findCheapestPrice(n, flights, src, dst, k) == exp, (n, flights, src, dst, k)
```
