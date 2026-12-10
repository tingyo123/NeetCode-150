---
summary: 與島嶼計數同一個走訪框架，只是把「計數分量」改成「計算每個分量的大小」取最大值；遞迴 DFS 回傳 1 + 四個方向的面積和。
tags: [graph, grid, DFS, BFS, connected components]
---

## 題目本質

`m × n` 二元網格，`1` 為陸地、上下左右相連者為同一座島。回傳最大島嶼面積（格子數），沒有島則為 0。

- `1 ≤ m, n ≤ 50`

## 解法探索

### 從 [[0200]] 延伸

[[0200]] 的走訪每次會完整覆蓋一座島。現在要的不是島的數量，而是**每座島的格子數**——只要在走訪時計數即可。

> [!key]
> `area(r, c)` = 0（越界、水、已造訪）；否則標記後回傳 `1 + area(上) + area(下) + area(左) + area(右)`。答案是所有起點中的最大值。

這是「**連通分量 + 聚合統計**」的通用形態：走訪時可以累計任何可加的量（面積、周長、權重和）。

### 解法一：遞迴 DFS（核心解法）

網格最大 50×50 = 2500 格，遞迴深度在 Python 上限內（LeetCode 環境），寫法最直接。

```python solution title="遞迴 DFS"
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])

        def area(r, c):
            if not (0 <= r < m and 0 <= c < n) or grid[r][c] != 1:
                return 0
            grid[r][c] = 0                         # 沉島：標記已造訪
            return 1 + area(r + 1, c) + area(r - 1, c) + area(r, c + 1) + area(r, c - 1)

        return max((area(r, c) for r in range(m) for c in range(n)), default=0)
```

時間 O(m·n)：每格只會被計入一次。空間 O(m·n)（遞迴深度最壞情況）。

### 解法二：迭代 BFS（補充解法）

```python solution title="BFS 計數"
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        best = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] != 1:
                    continue
                grid[r][c] = 0
                q, size = deque([(r, c)]), 0
                while q:
                    i, j = q.popleft()
                    size += 1
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and grid[ni][nj] == 1:
                            grid[ni][nj] = 0
                            q.append((ni, nj))
                best = max(best, size)
        return best
```

不受遞迴深度限制，適合更大的網格。

### 補充：併查集 + 分量大小

[[0200]] 的併查集版本加上 `size` 陣列：合併時 `size[root] += size[other]`，答案為最大的 size。在需要「動態加入陸地並隨時查詢最大島」時特別有用。

```python solution title="併查集 + 分量大小"
class Solution:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        parent = list(range(m * n))           # 格子 (r, c) 編號為 r * n + c
        size = [1] * (m * n)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]     # 路徑減半
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra == rb:
                return
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra                   # 小的接到大的底下
            size[ra] += size[rb]              # 分量大小跟著合併

        for r in range(m):
            for c in range(n):
                if grid[r][c] == 1:
                    if r + 1 < m and grid[r + 1][c] == 1:
                        union(r * n + c, (r + 1) * n + c)
                    if c + 1 < n and grid[r][c + 1] == 1:
                        union(r * n + c, r * n + c + 1)
        best = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] == 1:
                    best = max(best, size[find(r * n + c)])
        return best
```

## 知識遷移

- **分量統計**：島嶼周長（LeetCode 463：每塊陸地貢獻 4，減去相鄰陸地對的 2）、封閉島嶼數（LeetCode 1254：不碰邊界的島）、[[0130]]。
- **最大人工島**（LeetCode 827）：先標記每座島的編號與面積，再對每個水格子合併其四周不同島的面積——「分量標記 + 雜湊表」的組合。
- **相關題目**：[[0200]]、[[0130]]、[[0417]]、[[0323]]。

```python test
s = Solution()
g = [[0,0,1,0,0,0,0,1,0,0,0,0,0],[0,0,0,0,0,0,0,1,1,1,0,0,0],[0,1,1,0,1,0,0,0,0,0,0,0,0],[0,1,0,0,1,1,0,0,1,0,1,0,0],[0,1,0,0,1,1,0,0,1,1,1,0,0],[0,0,0,0,0,0,0,0,0,0,1,0,0],[0,0,0,0,0,0,0,1,1,1,0,0,0],[0,0,0,0,0,0,0,1,1,0,0,0,0]]
assert s.maxAreaOfIsland([r[:] for r in g]) == 6
assert s.maxAreaOfIsland([[0,0,0,0,0,0,0,0]]) == 0
assert s.maxAreaOfIsland([[1]]) == 1
assert s.maxAreaOfIsland([[1,1],[1,0]]) == 3
assert s.maxAreaOfIsland([[1,0,1],[0,1,0],[1,0,1]]) == 1
assert s.maxAreaOfIsland([[1] * 50 for _ in range(50)]) == 2500
```
