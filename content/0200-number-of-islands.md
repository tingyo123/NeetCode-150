---
summary: 島嶼＝網格圖上「1」的連通分量；每遇到一個未造訪的陸地就計數一次，並用 DFS/BFS 把整個分量標記掉（沉島），或用併查集合併相鄰陸地。
tags: [graph, grid, DFS, BFS, union find, connected components]
---

## 題目本質

`m × n` 網格中 `"1"` 為陸地、`"0"` 為水。上下左右相鄰的陸地屬於同一座島，網格外圍都是水。求島嶼數量。

- `1 ≤ m, n ≤ 300`

```text title="範例：答案為 3"
11000
11000
00100
00011
```

## 解法探索

### 把網格看成圖

每個格子是節點，上下左右相鄰的兩個陸地之間有一條邊。一座島就是一個**連通分量**，問題變成：圖中有幾個由陸地構成的連通分量？

> [!key]
> 掃描每個格子；遇到尚未造訪的陸地，計數 +1，然後從它出發走訪整個連通分量並全部標記為已造訪。之後再遇到同一座島的格子時就會跳過。

每個格子最多被走訪一次，總時間 O(m·n)。

### 解法一：DFS 沉島（核心解法）

用原地把陸地改成 `"0"` 作為「已造訪」標記，省去 visited 集合。

```python solution title="DFS（迭代堆疊）"
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n = len(grid), len(grid[0])
        count = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] != "1":
                    continue
                count += 1
                grid[r][c] = "0"                  # 推入前就標記，避免重複推入
                stack = [(r, c)]
                while stack:
                    i, j = stack.pop()
                    for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= ni < m and 0 <= nj < n and grid[ni][nj] == "1":
                            grid[ni][nj] = "0"
                            stack.append((ni, nj))
        return count
```

**為何用迭代而非遞迴？** 300×300 全陸地時遞迴深度可達 9×10⁴，超過 Python 預設遞迴上限。迭代版沒有這個問題。

**在推入時標記**（而非彈出時）：否則同一格可能被多個鄰居重複推入，雖然結果正確但浪費。

**原地修改的取捨**：會破壞輸入。若不允許修改，改用 `visited` 集合或布林陣列。

時間 O(m·n)，空間 O(m·n)（最壞情況堆疊大小）。

### 解法二：BFS（補充寫法）

把堆疊換成佇列即為 BFS，結果相同。BFS 的堆疊/佇列大小最壞為 O(min(m, n))（波前寬度），在某些形狀上比 DFS 省空間。

```python solution title="BFS"
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n = len(grid), len(grid[0])
        count = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] == "1":
                    count += 1
                    grid[r][c] = "0"
                    q = deque([(r, c)])
                    while q:
                        i, j = q.popleft()
                        for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                            if 0 <= ni < m and 0 <= nj < n and grid[ni][nj] == "1":
                                grid[ni][nj] = "0"
                                q.append((ni, nj))
        return count
```

### 解法三：併查集（補充解法）

每塊陸地一開始自成一組，組數 = 陸地數；對每對相鄰陸地做 union，成功合併一次組數就減一。只需向右、向下檢查即可涵蓋所有相鄰關係。

```python solution title="併查集"
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n = len(grid), len(grid[0])
        parent = list(range(m * n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]     # 路徑減半
                x = parent[x]
            return x

        count = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] != "1":
                    continue
                count += 1
                for nr, nc in ((r + 1, c), (r, c + 1)):
                    if nr < m and nc < n and grid[nr][nc] == "1":
                        a, b = find(r * n + c), find(nr * n + nc)
                        if a != b:
                            parent[a] = b
                            count -= 1
        return count
```

併查集的優勢在**動態**情境：島嶼數 II（LeetCode 305）逐一把水變成陸地、每次都要回答島嶼數——DFS 每次重算是 O(mn)，併查集每次近乎 O(1)。

## 解法比較

| 解法 | 時間 | 空間 | 適用 |
|---|---|---|---|
| DFS | O(mn) | O(mn) | 靜態網格，最直觀 |
| BFS | O(mn) | O(min(m,n)) 波前 | 也可求最短距離類問題 |
| 併查集 | O(mn·α) | O(mn) | 動態加入陸地 |

## 知識遷移

**網格圖走訪模板**：方向陣列、邊界檢查、標記已造訪、計數連通分量。

- [[0695]]：每座島計算面積。
- [[0130]]、[[0417]]：從**邊界**出發走訪，反向思考。
- [[0994]]、[[0286]]：多源 BFS 求距離。
- [[0323]]、[[0261]]、[[0684]]：一般圖上的連通分量與併查集。
- [[0079]]：網格 DFS 的另一種形態——搜尋路徑時需要**還原**標記；走訪連通分量則不還原。

```python test
s = Solution()
g = lambda rows: [list(r) for r in rows]
assert s.numIslands(g(["11110","11010","11000","00000"])) == 1
assert s.numIslands(g(["11000","11000","00100","00011"])) == 3
assert s.numIslands(g(["0"])) == 0
assert s.numIslands(g(["1"])) == 1
assert s.numIslands(g(["101","010","101"])) == 5
assert s.numIslands(g(["111","010","111"])) == 1
assert s.numIslands([["1"] * 300 for _ in range(300)]) == 1
```
