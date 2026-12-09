---
summary: 時間 t 時能走的格子就是高度 ≤ t 的格子，答案是「從起點到終點所有路徑中，路徑最大高度的最小值」——用 Dijkstra（代價取 max）、二分 t + BFS，或依高度加入格子的併查集求解。
tags: [graph, Dijkstra, minimax path, binary search, union find]
---

## 題目本質

`n × n` 網格中 `grid[i][j]` 是高度（0 到 n²−1 的排列，互異）。時間 t 時水位為 t，你可以在**高度都 ≤ t** 的相鄰格子間瞬間游動。從 `(0,0)` 出發，求最早能到達 `(n−1,n−1)` 的時間。

- `1 ≤ n ≤ 50`
- `[[0,2],[1,3]] → 3`
- `[[0,1,2,3,4],[24,23,22,21,5],[12,13,14,15,16],[11,17,18,19,20],[10,9,8,7,6]] → 16`

## 解法探索

### 化簡成路徑問題

游動是瞬間的，所以真正的限制是：在時間 t 能走一條路徑 ⇔ 路徑上所有格子的高度 ≤ t。最早時間就是：

> [!key]
> `答案 = min over 所有路徑 P of max(grid[c] for c in P)`——**最小化路徑上的最大值**（minimax / bottleneck path）。

這不是最短路徑（不是加總），但可以套用三種熟悉的工具。

### 解法一：Dijkstra 變形（核心解法）

Dijkstra 的正確性依賴「沿著路徑延伸時代價不會減少」。路徑代價 = `max(高度)` 也滿足這點（加入一格，max 只會不變或變大）。所以把 Dijkstra 的 `d + w` 換成 `max(d, h)`：

```python solution title="Dijkstra（代價為路徑最大高度）"
class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)
        heap = [(grid[0][0], 0, 0)]
        seen = {(0, 0)}
        while heap:
            t, r, c = heapq.heappop(heap)
            if (r, c) == (n - 1, n - 1):
                return t
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    heapq.heappush(heap, (max(t, grid[nr][nc]), nr, nc))
        return -1
```

**為何推入時就標記 seen？** 一般 Dijkstra 應在彈出時才確定。此處可以提前標記，因為格子的代價 `max(t, h)` 中，h 是固定的，而 t 隨彈出順序單調不減——第一次被推入時的 t 就是最小的。（若不確定，改為彈出時標記也正確。）

直覺：這就像水位逐漸上升，每次淹沒「與已淹沒區域相鄰的最低格子」。

時間 O(n² log n)，空間 O(n²)。

### 解法二：二分答案 + BFS（核心解法）

`ok(t)` = 只走高度 ≤ t 的格子能否從起點到終點。t 越大越容易，判定單調 → 在 t ∈ [grid[0][0], n²−1] 上二分（[[0875]]），每次判定 O(n²)。

```python solution title="二分 t + BFS"
class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)

        def ok(t):
            if grid[0][0] > t:
                return False
            seen, stack = {(0, 0)}, [(0, 0)]
            while stack:
                r, c = stack.pop()
                if (r, c) == (n - 1, n - 1):
                    return True
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and grid[nr][nc] <= t:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            return False

        lo, hi = grid[0][0], n * n - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
```

時間 O(n² log n²)。

### 解法三：依高度遞增加入格子的併查集（補充解法）

高度是 0..n²−1 的排列。依時間 t = 0, 1, 2, … 逐一「點亮」高度為 t 的格子，並與已點亮的鄰居合併。第一次讓起點與終點連通的 t 就是答案。這是 Kruskal 的思路——也說明了**瓶頸路徑存在於最小生成樹上**（[[1584]]）。

```python solution title="併查集按高度點亮"
class Solution:
    def swimInWater(self, grid: List[List[int]]) -> int:
        n = len(grid)
        pos = [None] * (n * n)
        for r in range(n):
            for c in range(n):
                pos[grid[r][c]] = (r, c)
        parent = list(range(n * n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for t in range(n * n):
            r, c = pos[t]
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] <= t:
                    parent[find(r * n + c)] = find(nr * n + nc)
            if find(0) == find(n * n - 1):
                return t
        return -1
```

時間 O(n² · α)。

## 解法比較

| 解法 | 時間 | 思維模型 |
|---|---|---|
| Dijkstra（max 代價） | O(n² log n) | 水從起點往外淹 |
| 二分 + BFS | O(n² log n) | 判定單調性 |
| 併查集按高度加入 | O(n² α) | 時間軸上逐步連通 |

三種方法分別對應三個可遷移的工具，值得都理解。

## 知識遷移

- **Minimax 路徑**：最小體力消耗路徑（LeetCode 1631，代價為相鄰高度差的最大值）是同一題型，三種解法都適用。
- **Dijkstra 的推廣條件**：路徑代價沿路徑延伸時單調不減（加總非負權、取 max、乘以 ≥ 1 的數）。
- **離線依閾值加入 + 併查集**：處理「在閾值 t 下是否連通」的大量查詢（LeetCode 1697）。
- **相關題目**：[[0743]]（Dijkstra）、[[0875]]（二分答案）、[[1584]]（MST）、[[0994]]（擴散）。

```python test
s = Solution()
assert s.swimInWater([[0,2],[1,3]]) == 3
assert s.swimInWater([[0,1,2,3,4],[24,23,22,21,5],[12,13,14,15,16],[11,17,18,19,20],[10,9,8,7,6]]) == 16
assert s.swimInWater([[0]]) == 0
assert s.swimInWater([[3,2],[0,1]]) == 3
random.seed(101)
for _ in range(40):
    n = random.randint(1, 6)
    vals = list(range(n * n)); random.shuffle(vals)
    g = [vals[i * n:(i + 1) * n] for i in range(n)]
    best = None
    for t in range(n * n):
        if g[0][0] > t: continue
        seen = {(0, 0)}; st = [(0, 0)]
        while st:
            r, c = st.pop()
            for nr, nc in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and g[nr][nc] <= t:
                    seen.add((nr, nc)); st.append((nr, nc))
        if (n - 1, n - 1) in seen: best = t; break
    assert s.swimInWater(g) == best
```
