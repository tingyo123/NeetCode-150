---
summary: 從每格模擬水往下流要重複搜尋；反過來從海洋沿「不下降」的方向往內爬，標出能流到太平洋與能流到大西洋的格子，兩者的交集就是答案。
tags: [graph, grid, reverse search, multi-source DFS]
---

## 題目本質

`m × n` 高度矩陣，太平洋在**上方與左方**邊界外、大西洋在**下方與右方**邊界外。雨水可以從一格流向相鄰（上下左右）且**高度 ≤ 自己**的格子，邊界格子可以直接流入相鄰的海洋。回傳所有能同時流到兩個海洋的格子座標。

- `1 ≤ m, n ≤ 200`，`0 ≤ heights ≤ 10⁵`
- 範例：`[[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]]` → `[[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]]`

## 解法探索

### 正向：從每格出發

對每格做 DFS/BFS（只往不高於自己的鄰格走），檢查能否碰到兩個海洋。每次 O(mn)，共 O((mn)²) = 1.6×10⁹，太慢。而且大量的搜尋是重複的。

### 反向：從海洋往內爬

「格子 X 能流到太平洋」⇔「存在一條從 X 到太平洋邊界的路徑，沿途高度不增」⇔「存在一條從太平洋邊界到 X 的路徑，沿途高度**不減**」。

> [!key]
> 從太平洋邊界的所有格子同時出發（多源），只往**高度 ≥ 目前格子**的鄰居走，能到達的格子集合 = 能流到太平洋的格子。大西洋同理。答案 = 兩個集合的交集。

只需兩次走訪，每次 O(mn)。這與 [[0286]] 的「從目標反向搜尋」是同一個思路。

### 解法一：兩次反向 DFS（核心解法）

```python solution title="從海洋反向搜尋"
class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        m, n = len(heights), len(heights[0])

        def reach(starts):
            seen = set(starts)
            stack = list(starts)
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if (0 <= nr < m and 0 <= nc < n and (nr, nc) not in seen
                            and heights[nr][nc] >= heights[r][c]):   # 反向：只往不低的地方走
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            return seen

        pacific = reach([(0, c) for c in range(n)] + [(r, 0) for r in range(m)])
        atlantic = reach([(m - 1, c) for c in range(n)] + [(r, n - 1) for r in range(m)])
        return [list(p) for p in pacific & atlantic]
```

起點清單中角落格子可能重複（例如 `(0,0)` 出現兩次），`set(starts)` 自動去重。

時間 O(m·n)，空間 O(m·n)。

### 過渡解法：從每格正向搜尋

```python solution title="正向逐格搜尋（對照用）"
class Solution:
    def pacificAtlantic(self, heights: List[List[int]]) -> List[List[int]]:
        m, n = len(heights), len(heights[0])
        res = []
        for sr in range(m):
            for sc in range(n):
                pac = atl = False
                seen, stack = {(sr, sc)}, [(sr, sc)]
                while stack and not (pac and atl):
                    r, c = stack.pop()
                    pac |= r == 0 or c == 0
                    atl |= r == m - 1 or c == n - 1
                    for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                        if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in seen \
                                and heights[nr][nc] <= heights[r][c]:
                            seen.add((nr, nc))
                            stack.append((nr, nc))
                if pac and atl:
                    res.append([sr, sc])
        return res
```

O((mn)²)，在 200×200 時會超時；但它清楚呈現了正向問題，讓反向的價值一目了然。

## 解法比較

| 解法 | 時間 | 想法 |
|---|---|---|
| 逐格正向搜尋 | O((mn)²) | 每格各自問「能到哪裡」 |
| 兩次反向搜尋 | O(mn) | 從目標出發問「誰能到我這裡」 |

## 知識遷移

- **反向思考**：當「從每個起點出發」的搜尋重複度很高，而目標集合很小或很規則時，從目標反向搜尋。[[0130]]（從邊界的 O 反向標記不被包圍的區域）、[[0286]]（從門出發）。
- **集合交集**：兩個條件各自求出可行集合再取交集，是拆解「同時滿足 A 與 B」問題的常見方法。
- **相關題目**：[[0200]]、[[0130]]、[[0286]]、[[0329]]（同樣在高度網格上，但要求嚴格遞增的最長路徑）。

```python test
s = Solution()
norm = lambda r: sorted(map(tuple, r))
h = [[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]]
assert norm(s.pacificAtlantic(h)) == sorted([(0,4),(1,3),(1,4),(2,2),(3,0),(3,1),(4,0)])
assert norm(s.pacificAtlantic([[1]])) == [(0,0)]
assert norm(s.pacificAtlantic([[2,1],[1,2]])) == [(0,0),(0,1),(1,0),(1,1)]
assert norm(s.pacificAtlantic([[1,2,3],[8,9,4],[7,6,5]])) == [(0,2),(1,0),(1,1),(1,2),(2,0),(2,1),(2,2)]
```
