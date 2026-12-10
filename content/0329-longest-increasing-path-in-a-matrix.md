---
summary: 嚴格遞增讓路徑不可能回頭，網格隱含一個 DAG；從每格出發的最長路徑 = 1 + max(比它大的鄰居的答案)，記憶化 DFS 讓每格只算一次。也可以依「出度」做拓撲排序剝層。
tags: [DFS, memoization, DAG, topological sort, grid]
---

## 題目本質

`m × n` 整數矩陣中，求最長**嚴格遞增**路徑的長度。每一步可以往上下左右移動（不能斜走、不能出界）。

- `1 ≤ m, n ≤ 200`，`0 ≤ matrix[i][j] ≤ 2³¹ − 1`
- `[[9,9,4],[6,6,8],[2,1,1]] → 4`（1→2→6→9）；`[[3,4,5],[3,2,6],[2,2,1]] → 4`（3→4→5→6）

## 解法探索

### 為什麼不需要 visited

一般的網格路徑搜尋（[[0079]]）需要標記走過的格子並回溯，因為可能繞圈。但這裡路徑**嚴格遞增**——不可能回到值更小的格子，所以**不可能形成環**。

把「a 的值 < 鄰居 b 的值」看成有向邊 a → b，整張網格是一個**有向無環圖（DAG）**。最長遞增路徑 = DAG 上的最長路徑。

### DAG 上的最長路徑：記憶化

> [!key]
> `longest(r, c)` = 從 (r, c) 出發的最長遞增路徑長度 = `1 + max(longest(鄰居))`，只考慮值更大的鄰居。
> 因為無環，這個遞迴必然終止；而且從某格出發的答案與「怎麼走到這格」無關，可以記憶化——每格只算一次。

答案是所有格子的 `longest` 最大值。

### 解法一：記憶化 DFS（核心解法）

```python solution title="記憶化 DFS O(mn)"
class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        m, n = len(matrix), len(matrix[0])
        memo = [[0] * n for _ in range(m)]

        def dfs(r, c):
            if memo[r][c]:
                return memo[r][c]
            best = 1
            v = matrix[r][c]
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and matrix[nr][nc] > v:
                    best = max(best, 1 + dfs(nr, nc))
            memo[r][c] = best
            return best

        return max(dfs(r, c) for r in range(m) for c in range(n))
```

答案至少是 1，所以 `memo` 用 0 表示「尚未計算」。

時間 O(m·n)：每格計算一次、每次看 4 個鄰居。空間 O(m·n)。遞迴深度最多等於最長路徑長度，最壞為 m·n = 4×10⁴（蛇形遞增矩陣），LeetCode 環境可接受；一般 Python 環境需調高遞迴上限。

### 解法二：拓撲排序剝層（核心解法：無遞迴）

#### 思路推導

在 DAG 上，最長路徑的長度 = 依拓撲順序「剝洋蔥」的層數。定義每格的**出度** = 值比它大的鄰居數。出度為 0 的格子是局部最大值（路徑的終點）。

像 [[0207]] 的 Kahn 演算法一樣，從所有出度為 0 的格子開始，一層一層往回剝：剝掉一層後，某些格子的出度變成 0，成為下一層。總層數就是最長路徑的節點數。

```python solution title="Kahn 拓撲剝層"
class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        m, n = len(matrix), len(matrix[0])
        dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
        out = [[0] * n for _ in range(m)]
        for r in range(m):
            for c in range(n):
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < m and 0 <= nc < n and matrix[nr][nc] > matrix[r][c]:
                        out[r][c] += 1
        q = deque((r, c) for r in range(m) for c in range(n) if out[r][c] == 0)
        layers = 0
        while q:
            layers += 1
            for _ in range(len(q)):
                r, c = q.popleft()
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < m and 0 <= nc < n and matrix[nr][nc] < matrix[r][c]:
                        out[nr][nc] -= 1             # 較小的鄰居少了一個「往上走」的選擇
                        if out[nr][nc] == 0:
                            q.append((nr, nc))
        return layers
```

時間 O(m·n)，空間 O(m·n)，沒有遞迴深度問題。

### 補充：排序後 DP

把所有格子按值**由大到小**排序，依序計算 `dp[cell] = 1 + max(dp[更大的鄰居])`——排序保證算到某格時，它所有更大的鄰居都已算好（這正是一種拓撲順序）。O(mn log mn)。

```python solution title="由大到小排序後 DP"
class Solution:
    def longestIncreasingPath(self, matrix: List[List[int]]) -> int:
        m, n = len(matrix), len(matrix[0])
        dp = [[1] * n for _ in range(m)]      # dp[r][c]：從 (r, c) 出發的最長遞增路徑
        cells = sorted(((matrix[r][c], r, c) for r in range(m) for c in range(n)), reverse=True)
        for v, r, c in cells:                 # 由大到小：更大的鄰居都已算好
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < n and matrix[nr][nc] > v:
                    dp[r][c] = max(dp[r][c], dp[nr][nc] + 1)
        return max(max(row) for row in dp)
```

## 解法比較

| 解法 | 時間 | 遞迴 | 想法 |
|---|---|---|---|
| 記憶化 DFS | O(mn) | 有 | DAG 最長路徑 + 記憶化 |
| 拓撲剝層 | O(mn) | 無 | 層數 = 最長路徑 |
| 排序 + DP | O(mn log mn) | 無 | 按值排序即拓撲序 |

## 知識遷移

- **約束導致無環 → 可以記憶化**：遞增、遞減、時間單向流動等約束讓狀態圖成為 DAG。對比 [[0079]]：同樣是網格路徑，但沒有單調約束，只能回溯。
- **DAG 上的 DP 必須依拓撲序計算**：記憶化 DFS 自動處理順序；自底向上則需明確的拓撲序（Kahn 或排序）。
- **相關題目**：[[0300]]（一維的最長遞增子序列）、[[0207]]（Kahn）、[[0417]]（網格上依高度的搜尋）、[[0778]]。

```python test
s = Solution()
assert s.longestIncreasingPath([[9,9,4],[6,6,8],[2,1,1]]) == 4
assert s.longestIncreasingPath([[3,4,5],[3,2,6],[2,2,1]]) == 4
assert s.longestIncreasingPath([[1]]) == 1
assert s.longestIncreasingPath([[7,7],[7,7]]) == 1
assert s.longestIncreasingPath([[1,2,3],[6,5,4],[7,8,9]]) == 9
big = [[r * 20 + (c if r % 2 == 0 else 19 - c) for c in range(20)] for r in range(20)]
assert s.longestIncreasingPath(big) == 400
```
