---
summary: 所有腐爛橘子同時向外擴散，每過一分鐘擴散一層——多源 BFS 的層數就是分鐘數；結束後若仍有新鮮橘子則回傳 −1。
tags: [graph, grid, multi-source BFS, levels]
---

## 題目本質

網格中 `0` 空格、`1` 新鮮橘子、`2` 腐爛橘子。每分鐘，腐爛橘子會讓上下左右相鄰的新鮮橘子腐爛。求所有橘子都腐爛所需的最少分鐘數；不可能則回傳 −1。

- `1 ≤ m, n ≤ 10`
- `[[2,1,1],[1,1,0],[0,1,1]] → 4`；`[[2,1,1],[0,1,1],[1,0,1]] → -1`（左下角的橘子被隔離）；`[[0,2]] → 0`

## 解法探索

### 「同時擴散」＝多源 BFS 的層

每一分鐘，**所有**目前腐爛的橘子同時感染鄰居。這正是 BFS 的一層：第 t 層是第 t 分鐘新腐爛的橘子。

- 起點：所有初始腐爛橘子（多源，見 [[0286]]）。
- 答案：BFS 擴散的層數（最後一個新鮮橘子腐爛的時間）。
- 失敗：BFS 結束時仍有新鮮橘子 → 它們與任何腐爛橘子都不連通。

> [!key]
> 先統計新鮮橘子數 `fresh`；分層 BFS，每一層把所有能感染的新鮮橘子變爛、`fresh` 遞減，並把分鐘數加一。結束時 `fresh == 0` 回傳分鐘數，否則 −1。

### 解法一：分層多源 BFS（核心解法）

```python solution title="多源 BFS 分層"
class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        q = deque()
        fresh = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] == 2:
                    q.append((r, c))
                elif grid[r][c] == 1:
                    fresh += 1
        minutes = 0
        while q and fresh:                       # fresh 為 0 時不必再擴散
            for _ in range(len(q)):              # 處理本分鐘的所有腐爛橘子
                r, c = q.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        fresh -= 1
                        q.append((nr, nc))
            minutes += 1
        return minutes if fresh == 0 else -1
```

**為何迴圈條件包含 `fresh`？** 若不加，最後一層腐爛橘子出隊時沒有任何感染，但 minutes 仍會多加一。加上 `and fresh` 讓新鮮橘子清空後立刻停止。另一種寫法是記錄每個節點的時間，答案取最大值。

**邊界情況**
- 一開始就沒有新鮮橘子 → 0（即使沒有腐爛橘子）。
- 有新鮮橘子但沒有腐爛橘子 → −1。

時間 O(m·n)，空間 O(m·n)。

### 補充：記錄時間而非分層

佇列中存 `(r, c, t)`，新感染的橘子時間為 `t + 1`，答案為最後一次感染的時間。與分層寫法等價，在需要知道每個格子具體時間時更方便。

```python solution title="佇列記錄感染時間"
class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        grid = [row[:] for row in grid]
        q = deque()
        fresh = 0
        for r in range(m):
            for c in range(n):
                if grid[r][c] == 2:
                    q.append((r, c, 0))       # 一開始就腐爛：時間 0
                elif grid[r][c] == 1:
                    fresh += 1
        last = 0
        while q:
            r, c, t = q.popleft()
            last = t                          # 佇列依時間非遞減出隊：最後一個就是答案
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                    grid[nr][nc] = 2
                    fresh -= 1
                    q.append((nr, nc, t + 1))
        return -1 if fresh else last
```

## 知識遷移

- **分層 BFS = 時間步模擬**：每一層代表一個時間單位。[[0102]]（樹）、[[0127]]（每層一次字母變換）。
- **多源 BFS**：[[0286]]（距離填表）、01 矩陣（LeetCode 542）。
- **「全部完成」的判定**：計數剩餘目標，比 BFS 後再掃描一次網格更乾淨。
- **相關題目**：[[0200]]（連通性）、[[0286]]、[[0778]]（擴散但有高度門檻，需要堆積）。

```python test
s = Solution()
assert s.orangesRotting([[2,1,1],[1,1,0],[0,1,1]]) == 4
assert s.orangesRotting([[2,1,1],[0,1,1],[1,0,1]]) == -1
assert s.orangesRotting([[0,2]]) == 0
assert s.orangesRotting([[0]]) == 0
assert s.orangesRotting([[1]]) == -1
assert s.orangesRotting([[2,2],[1,1],[0,0],[2,0]]) == 1
assert s.orangesRotting([[2,1,1],[1,1,1],[0,1,2]]) == 2
```
