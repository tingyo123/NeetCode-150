---
summary: 連接所有點的最小總成本＝完全圖上的最小生成樹；稠密圖用 O(V²) 的陣列版 Prim 最適合，Kruskal（排序所有邊 + 併查集）則需要 O(V² log V)。
tags: [graph, minimum spanning tree, Prim, Kruskal, union find]
---

## 題目本質

平面上 n 個點，連接兩點的成本是**曼哈頓距離** `|x₁−x₂| + |y₁−y₂|`。求讓所有點連通（任兩點間恰有一條路徑）的最小總成本。

- `1 ≤ n ≤ 1000`，座標範圍 ±10⁶，點互異
- `[[0,0],[2,2],[3,10],[5,2],[7,0]] → 20`

## 解法探索

### 這是最小生成樹（MST）

點是節點，任兩點之間都有一條邊（完全圖，約 n²/2 = 5×10⁵ 條邊），權重為曼哈頓距離。「連通所有點且總成本最小」——最優解一定是一棵樹（若有環，刪掉環上最貴的邊仍連通且更便宜），也就是**最小生成樹**。

### MST 的切割性質

> [!key]
> 把節點分成任意兩群，跨越兩群的邊中最便宜的那條，一定屬於某棵 MST。

兩個經典演算法都是這個性質的應用：
- **Prim**：從一個點長出一棵樹；每次加入「樹內 → 樹外」最便宜的邊（切割 = 樹 vs. 其餘）。
- **Kruskal**：所有邊依權重排序，依序加入不會成環的邊（用併查集判斷，[[0684]]）。

### 解法一：Prim（陣列版，核心解法：稠密圖最優）

完全圖中 E ≈ V²。堆積版 Prim 是 O(E log V)；但**陣列版**每次線性掃描找最小值，O(V²)，在稠密圖上反而更好，而且不需要真的建出所有邊。

`dist[v]` = 點 v 到目前樹的最小連接成本。每次選 dist 最小的樹外點加入，再用它更新其他點的 dist。

```python solution title="Prim 陣列版 O(V²)"
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        INF = float("inf")
        dist = [INF] * n
        in_tree = [False] * n
        dist[0] = 0
        total = 0
        for _ in range(n):
            u = min((i for i in range(n) if not in_tree[i]), key=dist.__getitem__)
            in_tree[u] = True
            total += dist[u]
            ux, uy = points[u]
            for v in range(n):                     # 用新加入的 u 更新其他點到樹的距離
                if not in_tree[v]:
                    d = abs(ux - points[v][0]) + abs(uy - points[v][1])
                    if d < dist[v]:
                        dist[v] = d
        return total
```

時間 O(V²) = 10⁶，空間 O(V)。

### 解法二：Prim（堆積版，補充解法）

與 [[0743]] 的 Dijkstra 幾乎相同，只差在堆積中的鍵：Dijkstra 用「從起點累計的距離」，Prim 用「**單條連接邊**的權重」。

```python solution title="Prim 堆積版 O(V² log V)"
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        seen = set()
        heap = [(0, 0)]                            # (連接成本, 點)
        total = 0
        while len(seen) < n:
            cost, u = heapq.heappop(heap)
            if u in seen:
                continue
            seen.add(u)
            total += cost
            ux, uy = points[u]
            for v in range(n):
                if v not in seen:
                    heapq.heappush(heap, (abs(ux - points[v][0]) + abs(uy - points[v][1]), v))
        return total
```

### 解法三：Kruskal（補充解法）

```python solution title="Kruskal O(V² log V)"
class Solution:
    def minCostConnectPoints(self, points: List[List[int]]) -> int:
        n = len(points)
        edges = sorted((abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1]), i, j)
                       for i in range(n) for j in range(i + 1, n))
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        total, used = 0, 0
        for w, a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:                           # 不成環才加入
                parent[ra] = rb
                total += w
                used += 1
                if used == n - 1:
                    break
        return total
```

需要存所有 5×10⁵ 條邊並排序，時間與空間都較大。它在**稀疏圖**上是首選。

## 解法比較

| 演算法 | 時間 | 空間 | 適用 |
|---|---|---|---|
| Prim 陣列版 | O(V²) | O(V) | 稠密圖（本題） |
| Prim 堆積版 | O(E log V) | O(E) | 中等密度 |
| Kruskal | O(E log E) | O(E) | 稀疏圖、邊已給定 |

## 知識遷移

- **Prim ≈ Dijkstra**：同一骨架，只差「代價」的定義（單條邊 vs. 累計路徑）。[[0778]] 的代價則是「路徑上的最大值」——三者形成一個家族。
- **併查集 + 排序邊**：Kruskal、按閾值逐步連通的題目（例如「限制邊長的路徑是否存在」LeetCode 1697）。
- **MST 的其他性質**：MST 也是**最小瓶頸生成樹**——兩點間 MST 路徑上的最大邊，是所有路徑中最小的最大邊（與 [[0778]] 的關聯）。
- **相關題目**：[[0743]]、[[0684]]、[[0778]]。

```python test
s = Solution()
assert s.minCostConnectPoints([[0,0],[2,2],[3,10],[5,2],[7,0]]) == 20
assert s.minCostConnectPoints([[3,12],[-2,5],[-4,1]]) == 18
assert s.minCostConnectPoints([[0,0]]) == 0
assert s.minCostConnectPoints([[0,0],[1,1],[1,0],[-1,1]]) == 4
assert s.minCostConnectPoints([[-1000000,-1000000],[1000000,1000000]]) == 4000000
```
